"""Recall on planted copies edited the way real leaks are.

The forms in `planted` are clean rewrites, and they overstate recall: a decon
setting that recovers nearly all of them finds one of the twelve real leaks. These
forms copy the edits seen in those leaks, on the same planted items, so the gap can
be measured on copies whose answer is known. They are modeled on the leaks, so they
are a check on the planted forms and not an unbiased sample of real contamination.
"""

from __future__ import annotations

import tiktoken

from ..filters.embedding import Encoder
from .base import Experiment
from .embedding import THRESHOLDS
from .planted import REALISTIC_FORMS, planted_documents
from .rates import bootstrap_rate

# Items above a cosine of 0.90 that read as the same problem as the training question
# they retrieve. Chosen by reading the pairs, so this list is not computed anywhere.
READ_AS_LEAKS = (
    "usamo_2024_0000",
    "aime_2023_I_0002",
    "hmmt_feb_2024_0004",
    "aime_2023_II_0003",
    "hmmt_feb_2024_0024",
    "hmmt_feb_2023_0022",
    "olym_en_easy_0073",
    "olym_en_hard_0077",
    "olym_en_easy_0011",
    "olym_en_hard_0011",
    "olym_en_hard_0063",
    "olym_en_easy_0002",
    "olym_en_hard_0017",
    "olym_en_easy_0033",
    "olym_en_easy_0056",
    "olym_en_easy_0052",
)


def kept_ngrams(item: str, document: str, n: int = 5) -> float:
    """The share of the item's cl100k n-grams that survive in the document."""
    encoding = tiktoken.get_encoding("cl100k_base")

    def grams(text: str) -> set[tuple[int, ...]]:
        tokens = encoding.encode(text, disallowed_special=())
        return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}

    in_item = grams(item)
    return len(in_item & grams(document)) / len(in_item) if in_item else 0.0


class RealisticRecall(Experiment):
    name = "realistic"
    title = "Recall on planted copies edited the way real leaks are"

    def run(self):
        control, planted, forms = planted_documents(self.study, realistic=True)
        texts = [item.problem for item in control]
        encoder = Encoder()
        vectors = encoder.encode([control[i].problem for i in planted])
        results = {}
        for form in REALISTIC_FORMS:
            documents = forms[form]
            results[form] = {"filters": {}, "embedding": {}}
            for published in self.study.filters:
                found = published.rule.flag(documents, texts) & set(planted)
                within = {planted.index(i) for i in found}
                results[form]["filters"][published.name] = bootstrap_rate(within, len(planted))
            best = (encoder.encode(documents) @ vectors.T).max(axis=0)
            for t in THRESHOLDS:
                within = {k for k, similarity in enumerate(best) if similarity >= t}
                results[form]["embedding"][f"{t:.2f}"] = bootstrap_rate(within, len(planted))
        return {"planted": len(planted), "forms": results}

    def report(self, result):
        lines = [f"{result['planted']} items planted"]
        for form, row in result["forms"].items():
            cells = [f"{name} {r['pct']:.0f}%" for name, r in row["filters"].items()]
            cells += [
                f"cos {t} {r['pct']:.0f}%"
                for t, r in row["embedding"].items()
                if t in ("0.85", "0.80")
            ]
            lines.append(f"{form:14s} " + "  ".join(cells))
        return lines
