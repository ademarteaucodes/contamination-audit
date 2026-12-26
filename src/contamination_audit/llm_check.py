"""The LLM Decontaminator's second stage, asked about pairs that retrieval returned.

Yang et al. (2023) retrieve each test question's most similar training text and ask a
language model whether the two are the same question. `experiments/embedding.py`
reproduces the retrieval. This asks the model, with their prompt for mathematics word
for word and their message format (lm-sys/llm-decontaminator, detect_instruct.py and
llm_detect.py at 931834a). Their code counts a call that fails as "not the same", which
would hide errors, so here it is asked again and otherwise left without an answer.

The prompt, the model and the list of pairs are written down before the first call and
checked at every later one. Each answer is saved as it arrives, and a run stops before
its own count of the cost reaches the budget.

Makes paid API calls and needs OPENAI_API_KEY, from the environment or an ignored .env
file. The verdicts are committed with ids only, since LeetCode's text has no licence, so
`experiments/llm_check.py` never calls an API.

    python -m contamination_audit.llm_check pairs
    python -m contamination_audit.llm_check ask
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import threading
import time
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .data import DOLCI
from .data.labelled_pairs import ALTERED, SAME, load
from .errors import MissingDataError
from .jsonio import read_json, read_jsonl, write_json, write_jsonl
from .paths import ProjectPaths

MODEL = "gpt-6-astra"
THRESHOLD = 0.70
# The backslashes are in the published prompt.
PROMPT = r"""I will now give you two questions. I will enclose the two questions with curly braces \{\}.
Please help me determine if the following two questions are the same.
Disregard the names and minor changes in word order that appear within.
If they are, please answer 'True', otherwise answer 'False'. Do not respond with anything else.
If their question prompts are very similar and, without considering the solution process, they produce the same answer, we consider them to be the same question.
"""  # noqa: E501

VERDICTS = "llm_check_verdicts.jsonl"
PROTOCOL = "llm_check_protocol.json"
DOLLARS_IN, DOLLARS_OUT = 10 / 1e6, 50 / 1e6  # per token, December 2026
ATTEMPTS = 5
WORKERS = 6


def message(question: str, document: str) -> str:
    return "part1: \\{\n" + question + "\n\\}\npart2: \\{\n" + document + "\n\\}"


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def verdict(text: str) -> bool | None:
    """Their rule: exactly True or False, and anything else is no answer."""
    return {"True": True, "False": False}.get(text.strip())


# ------------------------------------------------------------------- pairs


def labelled(paths: ProjectPaths) -> list[dict]:
    return [
        {"group": group, "id": pair.id, "question": pair.question, "document": pair.document}
        for label, group in ((SAME, "same"), (ALTERED, "altered"))
        for pair in load(paths.benchmarks)
        if pair.label == label
    ]


def retrieved(paths: ProjectPaths) -> list[dict]:
    """The closest Dolci document of each new contest and LeetCode question at the threshold."""
    from .experiments.base import Study
    from .experiments.code_domain import PARTS, CodeDomain, documents_in
    from .experiments.strata import kind_of

    study = Study(paths)
    nearest = study.load_result("embedding")["nearest"]
    contest = [
        (item, nearest[item.id][1])
        for item in study.split(DOLCI).control
        if kind_of(item) == "competition" and nearest[item.id][0] >= THRESHOLD
    ]
    code = CodeDomain(study)
    keys, texts = code._texts()
    scan = code.cosine_scan()
    problems = code._groups()["leetcode_2026"]
    leetcode = [
        (problems[i].id, texts[n], scan[n]["shown"][0])
        for n, (group, form, i) in enumerate(keys)
        if (group, form) == ("leetcode_2026", "description") and scan[n]["cosine"] >= THRESHOLD
    ]
    positions, names = {d for _, d in contest}, {d for _, _, d in leetcode}
    found: dict[int | str, str] = {}
    position = 0
    for part in range(PARTS):
        for name, question in zip(
            *documents_in(paths.corpora / DOLCI.filename, part, PARTS), strict=True
        ):
            if position in positions:
                found[position] = question
            if name in names:
                found[name] = question
            position += 1
    return [
        {"group": "contest", "id": item.id, "question": item.problem, "document": found[d]}
        for item, d in contest
    ] + [
        {"group": "leetcode", "id": i, "question": text, "document": found[d]}
        for i, text, d in leetcode
    ]


def freeze(paths: ProjectPaths, pairs: list[dict]) -> dict:
    """Write down what will be asked. Refuses to change it once it is written."""
    protocol = {
        "model": MODEL,
        "threshold": THRESHOLD,
        "prompt": PROMPT,
        "prompt_source": "lm-sys/llm-decontaminator@931834a, detect_instruct.py, math_instruct",
        "groups": {
            g: sum(p["group"] == g for p in pairs)
            for g in ("same", "altered", "contest", "leetcode")
        },
        "messages": {
            f"{p['group']}/{p['id']}": digest(message(p["question"], p["document"])) for p in pairs
        },
    }
    if len(protocol["messages"]) != len(pairs):
        raise ValueError("two pairs share a name")
    path = paths.benchmarks / PROTOCOL
    if path.exists() and read_json(path) != protocol:
        raise ValueError(f"{path} already fixes a different protocol")
    write_json(protocol, path)
    write_jsonl(pairs, paths.work / "llm_check" / "pairs.jsonl")
    return protocol


# --------------------------------------------------------------------- ask


def api_key(root: Path = Path(".")) -> str:
    if key := os.environ.get("OPENAI_API_KEY"):
        return key
    path = root / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "OPENAI_API_KEY" and value.strip():
                return value.strip().strip("\"'")
    raise MissingDataError("OPENAI_API_KEY is not set, in the environment or in .env")


def cost(record: dict) -> float:
    return record["input_tokens"] * DOLLARS_IN + record["output_tokens"] * DOLLARS_OUT


def ask(pairs: Iterable[dict], output: Path, budget: float, workers: int = WORKERS) -> None:
    """Ask about every pair that has no saved answer yet, until done or out of budget."""
    from openai import OpenAI

    client = OpenAI(api_key=api_key(), max_retries=4, timeout=300)
    saved = read_jsonl(output) if output.exists() else []
    answered = {(r["group"], r["id"]) for r in saved if r["verdict"] is not None}
    lock = threading.Lock()
    spent = sum(map(cost, saved))
    # Room for the calls already under way when the budget runs out.
    ceiling = budget - 0.15 * workers

    def one(pair: dict) -> None:
        nonlocal spent
        text = message(pair["question"], pair["document"])
        for attempt in range(ATTEMPTS):
            with lock:
                if spent >= ceiling:
                    return
            started = time.time()
            response = client.responses.create(
                model=MODEL, instructions=PROMPT, input=text, store=False
            )
            record = {
                "group": pair["group"],
                "id": pair["id"],
                "verdict": verdict(response.output_text),
                "attempt": attempt + 1,
                "model": response.model,
                "response_id": response.id,
                "message_sha256": digest(text),
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
                "reasoning_tokens": response.usage.output_tokens_details.reasoning_tokens,
                "seconds": round(time.time() - started, 1),
            }
            with lock:
                spent += cost(record)
                with open(output, "a", encoding="utf-8", newline="\n") as out:
                    out.write(json.dumps(record) + "\n")
            if record["verdict"] is not None:
                return

    waiting = [p for p in pairs if (p["group"], p["id"]) not in answered]
    output.parent.mkdir(parents=True, exist_ok=True)
    failures = []
    with ThreadPoolExecutor(workers) as pool:
        for pair, job in [(p, pool.submit(one, p)) for p in waiting]:
            if error := job.exception():
                failures.append(f"{pair['group']}/{pair['id']}: {type(error).__name__}")
    records = read_jsonl(output) if output.exists() else []
    done = {(r["group"], r["id"]) for r in records if r["verdict"] is not None}
    print(f"{len(done)} answered, ${sum(map(cost, records)):.2f} spent, failures {failures[:5]}")


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m contamination_audit.llm_check")
    parser.add_argument("step", choices=("pairs", "ask"))
    parser.add_argument("--budget", type=float, default=20.0, help="dollars, over every run")
    options = parser.parse_args()
    paths = ProjectPaths.at(".")
    if options.step == "pairs":
        print(freeze(paths, labelled(paths) + retrieved(paths))["groups"])
        return 0
    pairs = read_jsonl(paths.work / "llm_check" / "pairs.jsonl")
    freeze(paths, pairs)
    ask(pairs, paths.benchmarks / VERDICTS, options.budget)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
