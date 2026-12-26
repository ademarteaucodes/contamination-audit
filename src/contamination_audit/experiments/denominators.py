"""The same matches counted over benchmark questions and over training documents.

OpenThoughts reports that its filter throws out 1.4% of clean training samples. Our
false-positive rate is the share of clean benchmark questions that anything in the
corpus matches. A question is checked against every document, so a filter can remove
few documents and still flag many questions. This reports both for the controls, and
how they move as the benchmark grows.
"""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Collection, Sequence
from math import comb

import numpy as np

from ..data import DOLCI
from .base import Experiment
from .rates import SEED
from .strata import kind_of

KINDS = ("competition", "research")
SIZES = (10, 25, 50, 100, 200)
DRAWS = 200
TOP = 5


def expected_documents(matched: Sequence[Collection], size: int) -> float:
    """How many documents a benchmark of `size` questions drawn from these removes on average.

    Exact, because a few questions match most of the documents and the mean of a few
    hundred draws depends on how often they come up. A document that k questions match
    stays only if none of the k is drawn.
    """
    n = len(matched)
    matching = Counter(Counter(d for documents in matched for d in documents).values())
    return sum(m * (1 - comb(n - k, size) / comb(n, size)) for k, m in matching.items())


class Denominators(Experiment):
    name = "denominators"
    title = "Control questions flagged against training documents removed"

    def run(self):
        control = self.study.split(DOLCI).control
        filters = {}
        for published in self.study.filters:
            scan = self.study.scan(published)
            by_item = {item.id: scan.documents([item]) for item in control}
            groups = {"all": control} | {
                kind: [item for item in control if kind_of(item) == kind] for kind in KINDS
            }
            filters[published.name] = {
                "groups": {
                    name: self._both(items, by_item, scan.corpus_n)
                    for name, items in groups.items()
                    if items
                },
                "by_benchmark_size": self._sizes(control, by_item, scan.corpus_n),
            }
        return {"corpus_n": scan.corpus_n, "draws": DRAWS, "filters": filters}

    @staticmethod
    def _both(items, by_item, corpus_n) -> dict:
        matched = [by_item[item.id] for item in items]
        documents = set().union(*matched)
        per_question = sorted((len(m) for m in matched), reverse=True)
        return {
            "questions": len(items),
            "questions_flagged": sum(bool(m) for m in matched),
            "questions_flagged_pct": 100 * sum(bool(m) for m in matched) / len(items),
            "documents_removed": len(documents),
            "documents_removed_pct": 100 * len(documents) / corpus_n,
            "removed_for_the_top_questions": len(
                set().union(*sorted(matched, key=len, reverse=True)[:TOP])
            ),
            "most_documents_for_one_question": per_question[0],
        }

    @staticmethod
    def _sizes(items, by_item, corpus_n) -> dict:
        rng = random.Random(SEED)
        matched = [by_item[item.id] for item in items]
        # Every question is equally likely to be drawn, so its expected share is the full one.
        flagged = 100 * sum(bool(m) for m in matched) / len(matched)
        result = {}
        for size in SIZES:
            if size > len(items):
                continue
            questions, documents = [], []
            for _ in range(DRAWS):
                chosen = [by_item[item.id] for item in rng.sample(list(items), size)]
                questions.append(100 * sum(bool(m) for m in chosen) / size)
                documents.append(100 * len(set().union(*chosen)) / corpus_n)
            result[str(size)] = {
                name: {
                    "mean": mean,
                    "central_95": [float(v) for v in np.quantile(values, [0.025, 0.975])],
                }
                for name, mean, values in (
                    ("questions_flagged_pct", flagged, questions),
                    (
                        "documents_removed_pct",
                        100 * expected_documents(matched, size) / corpus_n,
                        documents,
                    ),
                )
            }
        return result

    def report(self, result):
        lines = []
        for name, row in result["filters"].items():
            for group, r in row["groups"].items():
                lines.append(
                    f"{name:28s} {group:12s} questions {r['questions_flagged']}/{r['questions']} "
                    f"({r['questions_flagged_pct']:.1f}%)  documents {r['documents_removed']:,} "
                    f"({r['documents_removed_pct']:.3f}%), top {TOP} questions "
                    f"{r['removed_for_the_top_questions']:,}"
                )
            for size, r in row["by_benchmark_size"].items():
                lines.append(
                    f"    {size:>4s} questions: {r['questions_flagged_pct']['mean']:.1f}% flagged, "
                    f"{r['documents_removed_pct']['mean']:.3f}% removed"
                )
        return lines
