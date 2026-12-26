"""Embedding retrieval followed by the LLM Decontaminator's question to a language model.

`loosening` shows that a cosine of 0.70 finds most heavily edited duplicates and flags
over half of the new contest problems. The LLM Decontaminator (Yang et al., 2023) puts a
language model behind that retrieval. Here a question counts as flagged when the cosine
is at least 0.70 and the model answers True.

On the labelled pairs both steps see the pair itself. For the new questions the model
sees the closest Dolci document, which is what the released code does by default
(top_k = 1), so a match further down the list would go unnoticed.

`contamination_audit.llm_check` asked the model and saved its answers. This reads them
and never calls an API. The reviewers' labels are the reference and the model is under test.
"""

from __future__ import annotations

from collections import Counter

import numpy as np

from ..data import DOLCI
from ..data.labelled_pairs import ALTERED, SAME, load
from ..filters.embedding import Encoder
from ..jsonio import read_json, read_jsonl
from ..llm_check import PROTOCOL, THRESHOLD, VERDICTS, cost
from .base import Experiment
from .edit_size import BINS, HEAVIEST, MEASURES, bin_of
from .frozen import rate_with_interval
from .loosening import WITHOUT_TOP
from .real_pairs import clustered_rate
from .strata import kind_of


def answers(records: list[dict], messages: dict[str, str]) -> dict[str, bool]:
    """The model's answer to each pair, once every one is there and matches the protocol."""
    found = {}
    for record in records:
        name = f"{record['group']}/{record['id']}"
        if messages.get(name) != record["message_sha256"]:
            raise ValueError(f"{name} was not asked as the protocol fixes it")
        if record["verdict"] is not None:
            found[name] = record["verdict"]
    if missing := messages.keys() - found.keys():
        raise ValueError(f"{len(missing)} pairs have no answer")
    return found


class LLMCheck(Experiment):
    name = "llm_check"
    title = "Cosine 0.70 followed by a language model that reads each match"

    def run(self):
        benchmarks = self.study.paths.benchmarks
        protocol, records = read_json(benchmarks / PROTOCOL), read_jsonl(benchmarks / VERDICTS)
        said = answers(records, protocol["messages"])
        return {
            "model": sorted({r["model"] for r in records}),
            "threshold": THRESHOLD,
            "calls": len(records),
            "unusable_answers": sum(r["verdict"] is None for r in records),
            "input_tokens": sum(r["input_tokens"] for r in records),
            "output_tokens": sum(r["output_tokens"] for r in records),
            "dollars": round(sum(map(cost, records)), 2),
            "pairs": self._pairs(said),
            "new_questions": self._new_questions(said),
        }

    def _pairs(self, said: dict[str, bool]) -> dict:
        pairs = [p for p in load(self.study.paths.benchmarks) if p.label in (SAME, ALTERED)]
        same = np.array([p.label == SAME for p in pairs])
        clusters = np.array([p.benchmark_id for p in pairs])
        encoder = Encoder()
        documents = encoder.encode([p.document for p in pairs])
        cosine = (documents * encoder.encode([p.question for p in pairs])).sum(axis=1)
        retrieved = cosine >= THRESHOLD
        accepted = np.array([said[f"{'same' if s else 'altered'}/{p.id}"]
                             for p, s in zip(pairs, same, strict=True)])  # fmt: skip
        bins = {
            measure: bin_of(np.array([distance(p.document, p.question) for p in pairs]))
            for measure, distance in MEASURES.items()
        }
        heaviest = same & (bins["characters"] == HEAVIEST)
        [(top, _)] = Counter(clusters[heaviest].tolist()).most_common(1)
        groups = {
            "same": same,
            "heaviest": heaviest,
            WITHOUT_TOP: heaviest & (clusters != top),
            "altered": ~same,
        }
        for measure, where in bins.items():
            for b in range(len(BINS) - 1):
                groups[f"same, {measure} {BINS[b]:g} to {BINS[b + 1]:g}"] = same & (where == b)

        def rate(hits: np.ndarray, mask: np.ndarray) -> dict:
            ones = np.ones(int(mask.sum()))
            return {"found": int(hits[mask].sum())} | clustered_rate(
                hits[mask], ones, clusters[mask]
            )

        both = retrieved & accepted
        return {
            "groups": {
                name: {
                    "n": int(mask.sum()),
                    "questions": len(set(clusters[mask])),
                    "retrieved": rate(retrieved, mask),
                    "accepted": rate(accepted, mask),
                    "flagged": rate(both, mask),
                }
                for name, mask in groups.items()
            },
            "duplicates_missed": [
                {"id": p.id, "retrieved": bool(r), "accepted": bool(a)}
                for p, s, r, a in zip(pairs, same, retrieved, accepted, strict=True)
                if s and not (r and a)
            ],
            "altered_flagged": [
                p.id for p, s, b in zip(pairs, same, both, strict=True) if b and not s
            ],
        }

    def _new_questions(self, said: dict[str, bool]) -> dict:
        control = self.study.split(DOLCI).control
        code = self.study.load_result("code_domain")["groups"]["leetcode_2026"]["n"]
        sizes = {"contest": sum(kind_of(i) == "competition" for i in control), "leetcode": code}
        result = {}
        for group, n in sizes.items():
            asked = {name: yes for name, yes in said.items() if name.startswith(f"{group}/")}
            result[group] = {
                "retrieved": rate_with_interval(len(asked), n),
                "flagged": rate_with_interval(sum(asked.values()), n),
                "accepted": sorted(name.partition("/")[2] for name, yes in asked.items() if yes),
            }
        return result

    def report(self, result):
        def cell(rate: dict, n: int, count: str = "found") -> str:
            low, high = rate["ci"]
            return f"{rate[count]}/{n} {rate['pct']:.1f}% [{low:.1f}, {high:.1f}]"

        lines = [f"{result['calls']} calls to {result['model']}, ${result['dollars']}"]
        for name, row in result["pairs"]["groups"].items():
            steps = (f"{s} {cell(row[s], row['n'])}" for s in ("retrieved", "accepted", "flagged"))
            lines.append(f"{name}: " + "  ".join(steps))
        for name, row in result["new_questions"].items():
            steps = (
                f"{s} {cell(row[s], row[s]['n'], 'flagged')}" for s in ("retrieved", "flagged")
            )
            lines.append(f"new {name}: " + "  ".join(steps))
        return lines
