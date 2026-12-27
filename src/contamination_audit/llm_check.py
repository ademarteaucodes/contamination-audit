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

The first run read only the closest document of each new question. The second reads the
ten closest at or above the threshold, with the same prompt and model, and was fixed
the same way before its first call. Dolci repeats many questions word for word, so ten
documents are often one text. The ten are therefore ten different texts, which include
every text among the ten closest documents. Answers from the first run are reused.

    python -m contamination_audit.llm_check pairs-top10
    python -m contamination_audit.llm_check ask-top10
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import threading
import time
from collections import Counter
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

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
TOP = 10
TOP_VERDICTS = "llm_check_top10_verdicts.jsonl"
TOP_PROTOCOL = "llm_check_top10_protocol.json"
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


def closest(shards: Iterable[np.ndarray], questions: np.ndarray, k: int):
    """Each question's k most similar documents, best first, and how similar they are.

    Equal similarities go to the earlier document.
    """
    n = len(questions)
    best, where = np.full((n, k), -np.inf, np.float32), np.zeros((n, k), np.int64)
    start = 0
    for shard in shards:
        for at in range(0, len(shard), 50_000):
            block = questions @ shard[at : at + 50_000].astype(np.float32).T
            here = np.broadcast_to(np.arange(block.shape[1]) + start + at, block.shape)
            if block.shape[1] > k:
                keep = np.sort(np.argpartition(-block, k - 1, axis=1)[:, :k], axis=1)
                block, here = (np.take_along_axis(x, keep, 1) for x in (block, here))
            scores, places = np.hstack([best, block]), np.hstack([where, here])
            order = np.argsort(-scores, axis=1, kind="stable")[:, :k]
            best, where = (np.take_along_axis(x, order, 1) for x in (scores, places))
        start += len(shard)
    return best, where


def retrieved_top(paths: ProjectPaths) -> list[dict]:
    """The ten closest different texts at the threshold, for the questions of `retrieved`."""
    from .experiments.base import Study
    from .experiments.code_domain import PARTS, CodeDomain, documents_in
    from .experiments.strata import kind_of
    from .filters.embedding import Encoder

    study = Study(paths)
    questions = [
        ("contest", item.id, item.problem)
        for item in study.split(DOLCI).control
        if kind_of(item) == "competition"
    ] + [("leetcode", p.id, p.description) for p in CodeDomain(study)._groups()["leetcode_2026"]]
    encoder = Encoder()
    ids: list[str] = []
    firsts: list[int] = []  # where each different text first occurs
    copies: Counter[bytes] = Counter()
    names_of: list[bytes] = []
    whole = encoder.digest()
    for part in range(PARTS):
        names, texts = documents_in(paths.corpora / DOLCI.filename, part, PARTS)
        for position, text in enumerate(texts, len(ids)):
            key = hashlib.sha256(text.encode()).digest()[:16]
            if key not in copies:
                firsts.append(position)
                names_of.append(key)
            copies[key] += 1
        ids += names
        encoder.add_to(whole, texts)
    saved = paths.work / "embeddings" / f"dolci-{whole.hexdigest()[:16]}"
    kept, shards, start = np.array(firsts), [], 0
    for file in sorted(saved.glob("[0-9]*[0-9].npy")):
        shard = np.load(file)
        inside = kept[(kept >= start) & (kept < start + len(shard))] - start
        shards.append(shard[inside])
        start += len(shard)
    if start != len(ids):
        raise MissingDataError(f"{saved} does not hold one embedding per document")
    best, among = closest(shards, encoder.encode([text for _, _, text in questions]), TOP)
    where = kept[among]
    wanted = {int(d) for d in where[best >= THRESHOLD]}
    found: dict[int, str] = {}
    position = 0
    for part in range(PARTS):
        for text in documents_in(paths.corpora / DOLCI.filename, part, PARTS)[1]:
            if position in wanted:
                found[position] = text
            position += 1
    return [
        {
            "group": group,
            "id": f"{name}#{rank + 1}",
            "question_id": name,
            "cosine": round(float(best[i, rank]), 4),
            "document_id": ids[where[i, rank]],
            "copies": copies[names_of[among[i, rank]]],
            "question": text,
            "document": found[int(where[i, rank])],
        }
        for i, (group, name, text) in enumerate(questions)
        for rank in range(TOP)
        if best[i, rank] >= THRESHOLD
    ]


def freeze_top(paths: ProjectPaths, pairs: list[dict]) -> list[dict]:
    """Write down every match and its message. Returns the pairs that still need a call."""
    first = read_json(paths.benchmarks / PROTOCOL)
    if (first["prompt"], first["model"], first["threshold"]) != (PROMPT, MODEL, THRESHOLD):
        raise ValueError("the prompt, model or threshold differs from the first run")
    matches = [
        {k: p[k] for k in ("group", "id", "question_id", "cosine", "document_id", "copies")}
        | {"message": digest(message(p["question"], p["document"]))}
        for p in pairs
    ]
    known = {
        h for name, h in first["messages"].items() if name.startswith(("contest/", "leetcode/"))
    }
    closest_ones = {m["message"] for m in matches if m["id"].endswith("#1")}
    if known != closest_ones:
        raise ValueError("the closest documents are not the ones the first run asked about")
    waiting = {}
    for pair, match in zip(pairs, matches, strict=True):
        if match["message"] not in known:
            waiting.setdefault(match["message"], pair)
    protocol = {
        "model": MODEL,
        "threshold": THRESHOLD,
        "top": TOP,
        "prompt": f"as in {PROTOCOL}",
        "messages": {f"{p['group']}/{p['id']}": h for h, p in waiting.items()},
        "matches": matches,
    }
    path = paths.benchmarks / TOP_PROTOCOL
    if path.exists() and read_json(path) != protocol:
        raise ValueError(f"{path} already fixes a different protocol")
    write_json(protocol, path)
    write_jsonl(pairs, paths.work / "llm_check" / "pairs_top10.jsonl")
    return list(waiting.values())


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
    parser.add_argument("step", choices=("pairs", "ask", "pairs-top10", "ask-top10"))
    parser.add_argument("--budget", type=float, default=20.0, help="dollars, over every run")
    options = parser.parse_args()
    paths = ProjectPaths.at(".")
    if options.step == "pairs":
        print(freeze(paths, labelled(paths) + retrieved(paths))["groups"])
        return 0
    if options.step == "pairs-top10":
        pairs = retrieved_top(paths)
        print(f"{len(pairs)} matches, {len(freeze_top(paths, pairs))} calls to make")
        return 0
    if options.step == "ask-top10":
        waiting = freeze_top(paths, read_jsonl(paths.work / "llm_check" / "pairs_top10.jsonl"))
        # The budget covers both runs.
        before = sum(map(cost, read_jsonl(paths.benchmarks / VERDICTS)))
        ask(waiting, paths.benchmarks / TOP_VERDICTS, options.budget - before)
        return 0
    pairs = read_jsonl(paths.work / "llm_check" / "pairs.jsonl")
    freeze(paths, pairs)
    ask(pairs, paths.benchmarks / VERDICTS, options.budget)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
