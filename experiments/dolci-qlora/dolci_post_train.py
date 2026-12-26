"""Local QLoRA comparison. Install torch (CUDA), transformers, peft, bitsandbytes, math-verify, accelerate.
Run with python dolci_post_train.py. Edit the paths and settings below first.
"""
from pathlib import Path

# JSONL files, one example per line. Change these paths for your computer.
COMMON_FILE = Path("data/common.jsonl.gz")
FLAGGED_FILE = Path("data/flagged.jsonl")
MATCHED_FILE = Path("data/matched.jsonl")
BENCHMARK_FILE = Path("data/benchmark.jsonl")
OUTPUT_DIR = Path("runs/dolci")
MODEL = "Qwen/Qwen3-4B"
SEED = 17
CALIBRATION_QUESTIONS = 8  # Untouched-model sample size.
TRAIN_LIMIT = 32768  # Complete training chat tokens; over-limit rows stop the run.
OUTPUT_LIMIT = 32768  # Maximum new tokens per benchmark answer, including reasoning.
ACCUMULATION = 16
LEARNING_RATE = 0.0001  # Starting LoRA step size, also used in the earlier pilot.
SAVE_EVERY = 20
QUESTION_TIMEOUT = 1800  # Seconds per question; allow up to 30 minutes.
FAILURE_THRESHOLD = 0.25  # Pause if more than 25% of answers are incomplete.
MIN_EVAL_BEFORE_PAUSE = 8  # Wait for eight answers before applying that threshold.

import gzip
import json
import random
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, StoppingCriteria, StoppingCriteriaList
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from peft import get_peft_model_state_dict, set_peft_model_state_dict
from math_verify import parse, verify


def read_rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def messages(row):
    if "messages" in row:
        return row["messages"]
    return [{"role": "user", "content": row["prompt"]},
            {"role": "assistant", "content": row["response"]}]


def encode(row):
    chat = messages(row)
    if [m["role"] for m in chat] != ["user", "assistant"]:
        raise ValueError("Expected one user and one assistant message")
    full = tokenizer.apply_chat_template(chat, tokenize=True, enable_thinking=True)
    prompt = tokenizer.apply_chat_template(chat[:1], tokenize=True, add_generation_prompt=True, enable_thinking=True)
    if full[:len(prompt)] != prompt or len(full) <= len(prompt) or len(full) > TRAIN_LIMIT:
        raise ValueError(f"Invalid or over-limit training sequence ({len(full)} tokens)")
    labels = [-100] * len(prompt) + full[len(prompt):]
    return full, labels


def loss_for(encoded):
    ids, labels = encoded
    return model(input_ids=torch.tensor([ids], device="cuda"),
                 labels=torch.tensor([labels], device="cuda"), use_cache=False).loss


def save_checkpoint(folder, optimizer, step, order):
    folder.mkdir(parents=True, exist_ok=True)
    temp = folder / "checkpoint.tmp"
    torch.save({"adapter": get_peft_model_state_dict(model), "optimizer": optimizer.state_dict(),
                "step": step, "order": order, "cpu_rng": torch.get_rng_state(),
                "gpu_rng": torch.cuda.get_rng_state(), "seed": SEED}, temp)
    temp.replace(folder / "checkpoint.pt")


def train(rows, folder):
    model.train()
    optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=LEARNING_RATE)
    order = list(range(len(rows)))
    random.Random(SEED).shuffle(order)
    step = 0
    checkpoint = folder / "checkpoint.pt"
    if checkpoint.exists():
        state = torch.load(checkpoint, map_location="cpu", weights_only=False)
        if state["order"] != order or state["seed"] != SEED:
            raise ValueError("Checkpoint order or seed changed")
        set_peft_model_state_dict(model, state["adapter"])
        optimizer.load_state_dict(state["optimizer"])
        torch.set_rng_state(state["cpu_rng"])
        torch.cuda.set_rng_state(state["gpu_rng"])
        step = state["step"]
    optimizer.zero_grad(set_to_none=True)
    started = time.monotonic()
    while step < len(order):
        batch = order[step:step + ACCUMULATION]
        total = 0.0
        for index in batch:
            loss = loss_for(encode(rows[index]))
            if not torch.isfinite(loss):
                raise RuntimeError("Non-finite training loss; last checkpoint retained")
            total += loss.detach().item()
            (loss / len(batch)).backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        optimizer.zero_grad(set_to_none=True)
        step += len(batch)
        if (step // ACCUMULATION) % SAVE_EVERY == 0 or step == len(order):
            save_checkpoint(folder, optimizer, step, order)
        print(f"{folder.name} {step}/{len(order)} loss={total / len(batch):.4f} elapsed={time.monotonic()-started:.0f}s", flush=True)
    save_checkpoint(folder, optimizer, step, order)


class TimeLimit(StoppingCriteria):
    def __init__(self):
        self.start = time.monotonic()
        self.expired = False

    def __call__(self, input_ids, scores, **kwargs):
        self.expired = time.monotonic() - self.start >= QUESTION_TIMEOUT
        return self.expired


@torch.inference_mode()
def evaluate(questions, folder, calibration=False):
    model.eval()
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / "answers.jsonl"
    previous = read_rows(output) if output.exists() else []
    done = {r["id"] for r in previous}
    failures = sum(r["status"] != "complete" for r in previous)
    for q in questions:
        if q["id"] in done:
            continue
        prompt = tokenizer.apply_chat_template([{"role": "user", "content": q["problem"] + "\nPut your final answer in \\boxed{}."}],
                    add_generation_prompt=True, enable_thinking=True, return_tensors="pt").to("cuda")
        budget = min(OUTPUT_LIMIT, model.config.max_position_embeddings - prompt.shape[1])
        if budget <= 0:
            raise ValueError("Benchmark prompt exceeds model context")
        timer = TimeLimit()
        torch.manual_seed(SEED + questions.index(q))
        started = time.monotonic()
        generated = model.generate(prompt, max_new_tokens=budget, do_sample=True, use_cache=True, temperature=0.6,
                    top_p=0.95, top_k=20, stopping_criteria=StoppingCriteriaList([timer]),
                    pad_token_id=tokenizer.eos_token_id)
        tokens = generated[0, prompt.shape[1]:]
        text = tokenizer.decode(tokens, skip_special_tokens=True)
        final = text.split("</think>", 1)[-1].strip() if "</think>" in text else ""
        status = "timeout" if timer.expired else "length" if len(tokens) >= budget and tokens[-1].item() != tokenizer.eos_token_id else "complete" if final else "no_answer"
        try:
            answer = parse(final) if final else []
            gold = parse("$" + str(q["answer"]) + "$")
            if status == "complete" and (not answer or "\\boxed{" not in final):
                status = "no_answer"
            correct = bool(status == "complete" and answer and gold and verify(gold, answer))
        except Exception:
            correct = False
        row = {"id": q["id"], "status": status, "tokens": len(tokens), "correct": correct,
               "seconds": time.monotonic() - started, "text": text}
        with output.open("a") as stream:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
        previous.append(row)
        failures += status != "complete"
        print(q["id"], status, correct, flush=True)
        if not calibration and len(previous) >= MIN_EVAL_BEFORE_PAUSE and failures / len(previous) > FAILURE_THRESHOLD:
            print(f"PAUSED E02: {failures}/{len(previous)} incomplete. Saved to {output}", flush=True)
            raise SystemExit(2)
    summary = {"questions": len(previous), "correct": sum(r["correct"] for r in previous),
               "statuses": {s: sum(r["status"] == s for r in previous)
                            for s in ("complete", "length", "timeout", "no_answer")},
               "mean_tokens": sum(r["tokens"] for r in previous) / max(1, len(previous)),
               "seconds": sum(r.get("seconds", 0) for r in previous)}
    (folder / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary), flush=True)


def main():
    global model, tokenizer
    if not torch.cuda.is_available():
        raise SystemExit("E01: CUDA GPU unavailable")
    questions = read_rows(BENCHMARK_FILE)
    if len({q["id"] for q in questions}) != len(questions):
        raise ValueError("Benchmark IDs must be unique")
    common, flagged, matched = map(read_rows, (COMMON_FILE, FLAGGED_FILE, MATCHED_FILE))
    if (len(common), len(flagged), len(matched)) != (9900, 50, 50):
        raise ValueError("Expected 9900 common, 50 flagged and 50 matched rows")
    references = {i for row in flagged for i in row["benchmark_ids"]}
    if len(references) < 15 or not references <= {q["id"] for q in questions}:
        raise ValueError("Flagged rows must cover at least 15 benchmark IDs in the benchmark file")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(torch.cuda.get_device_name(), torch.cuda.get_device_properties(0).total_memory / 2**30, "GiB", flush=True)
    torch.manual_seed(SEED)
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                               bnb_4bit_compute_dtype=torch.bfloat16)

    def load_model(base_only=False):
        base = AutoModelForCausalLM.from_pretrained(MODEL, quantization_config=quant, device_map={"": 0},
                                                     attn_implementation="sdpa")
        if base_only:
            return base
        base.config.use_cache = False
        base = prepare_model_for_kbit_training(base, use_gradient_checkpointing=True)
        return get_peft_model(base, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05,
                                              target_modules="all-linear", task_type="CAUSAL_LM"))

    model = load_model(base_only=True)
    sample = random.Random(SEED).sample(questions, min(CALIBRATION_QUESTIONS, len(questions)))
    calibration_folder = OUTPUT_DIR / "calibration"
    evaluate(sample, calibration_folder, calibration=True)
    summary = json.loads((calibration_folder / "summary.json").read_text())
    incomplete = summary["questions"] - summary["statuses"]["complete"]
    if incomplete / max(1, summary["questions"]) > FAILURE_THRESHOLD:
        raise SystemExit(f"E04: Calibration incomplete for {incomplete}/{summary['questions']} questions. "
                         f"Review {calibration_folder} before training.")
    del model
    torch.cuda.empty_cache()
    model = load_model()
    # Probe the longest rendered sequence through an optimizer update.
    longest = max(common + flagged + matched, key=lambda r: len(tokenizer.apply_chat_template(
        messages(r), tokenize=True, enable_thinking=True)))
    try:
        probe_optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=LEARNING_RATE)
        start = time.monotonic()
        loss_for(encode(longest)).backward()
        probe_optimizer.step()
        print(f"Hardware probe passed, peak {torch.cuda.max_memory_allocated()/2**30:.2f} GiB, {time.monotonic()-start:.1f}s", flush=True)
    except torch.cuda.OutOfMemoryError:
        raise SystemExit("E03: GPU out of memory during hardware probe")
    del probe_optimizer, model
    torch.cuda.empty_cache()
    for name, extra in (("matched", matched), ("flagged", flagged)):
        folder = OUTPUT_DIR / name
        folder.mkdir(exist_ok=True)
        torch.manual_seed(SEED)
        model = load_model()
        train(common + extra, folder)
        evaluate(questions, folder)
        del model
        torch.cuda.empty_cache()


if __name__ == "__main__":
    try:
        main()
    except torch.cuda.OutOfMemoryError:
        raise SystemExit("E03: GPU out of memory. Resume from the last saved checkpoint.")
