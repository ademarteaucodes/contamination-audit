"""One pair of settings, fixed in advance, on items that played no part in choosing it.

`stability` picked phrase agreement at 0.20 and a cosine of 0.85 from repeated
splits of the 280 Dolci controls, so its figures on those controls are not an
independent test. Here the pair is frozen and scored on what remains: the Tulu 3
controls that are not Dolci controls, mostly 2025 competitions, which is the kind
of question all its false positives fall on, on a corpus it has not seen; and the
Dolci late controls that are not Dolci controls, which are research-derived and so
a weaker test. Paraphrases of these items do not exist, so recall covers only the
mechanical forms.
"""

from __future__ import annotations

import random
from collections import Counter

import numpy as np

from ..data import DOLCI, TULU, BenchmarkItem, TrainingCorpus
from ..filters import S1_WORDS, PhraseAgreement, SharedNgram
from ..filters.embedding import Encoder, nearest
from .base import Experiment
from .planted import FORMS, REALISTIC_FORMS
from .rates import SEED, exact_interval
from .strata import kind_of

PHRASE = 0.20
COSINE = 0.85
SHOWN_DOCUMENTS = 3  # enough to read a flag by, when a phrase matches many documents


def held_out_on_tulu(study) -> list[BenchmarkItem]:
    chosen_on = {item.id for item in study.split(DOLCI).control}
    return [item for item in study.split(TULU).control if item.id not in chosen_on]


def held_out_on_dolci(study) -> list[BenchmarkItem]:
    chosen_on = {item.id for item in study.split(DOLCI).control}
    return [
        item
        for item in study.benchmarks.late_control
        if item.id not in chosen_on
        and (item.first_posted is None or item.first_posted > DOLCI.released)
    ]


def rate_with_interval(flagged: int, n: int) -> dict:
    low, high = exact_interval(flagged, n)
    return {"flagged": flagged, "n": n, "pct": 100 * flagged / n, "ci": [100 * low, 100 * high]}


class FrozenPair(Experiment):
    name = "frozen"
    title = "Phrase 0.20 and cosine 0.85, fixed in advance, on items that did not choose them"

    def _false_positives(self, corpus: TrainingCorpus, items: list[BenchmarkItem]) -> dict:
        documents = self.study.full_questions(corpus)
        encoder = Encoder()
        vectors = encoder.encode([item.problem for item in items])
        embedded = encoder.encode_cached(
            documents, self.study.paths.work / "embeddings", corpus.name.split("-")[0].lower()
        )
        found = nearest(embedded, vectors, {})
        by_cosine = {
            i for i, similarity in enumerate(found.item_similarity) if similarity >= COSINE
        }

        matches = PhraseAgreement(required_fraction=PHRASE).match(
            documents, [item.problem for item in items]
        )
        documents_of: dict[int, list[int]] = {}
        for document, matched in sorted(matches.items()):
            for i in matched:
                documents_of.setdefault(i, []).append(document)

        flagged = by_cosine | set(documents_of)
        kinds = Counter(kind_of(item) for item in items)
        return {
            "corpus_n": len(documents),
            "all": rate_with_interval(len(flagged), len(items)),
            "distinct_texts": len({item.problem for item in items}),
            "by_kind": {
                kind: rate_with_interval(sum(kind_of(items[i]) == kind for i in flagged), members)
                for kind, members in sorted(kinds.items())
            },
            "by_benchmark": dict(Counter(item.benchmark for item in items)),
            "flags": [
                {
                    "id": items[i].id,
                    "benchmark": items[i].benchmark,
                    "cosine": round(float(found.item_similarity[i]), 4),
                    "nearest_document": int(found.item_document[i]),
                    "by_cosine": i in by_cosine,
                    "by_phrase": i in documents_of,
                    "phrase_documents": documents_of.get(i, [])[:SHOWN_DOCUMENTS],
                }
                for i in sorted(flagged)
            ],
        }

    def _recall(self, items: list[BenchmarkItem]) -> dict:
        """Whether each item's own planted copy flags it, form by form."""
        corpus = [q for q in self.study.full_questions(TULU) if q.strip()]
        fillers = random.Random(SEED + 1).sample(corpus, len(items))
        texts = [item.problem for item in items]
        rule = PhraseAgreement(required_fraction=PHRASE)
        encoder = Encoder()
        vectors = encoder.encode(texts)
        recall = {}
        for form, make in (FORMS | REALISTIC_FORMS).items():
            documents = [make(item, f) for item, f in zip(items, fillers, strict=True)]
            matches = rule.match(documents, texts)
            by_phrase = np.array([i in matches.get(i, ()) for i in range(len(items))])
            by_cosine = (encoder.encode(documents) * vectors).sum(axis=1) >= COSINE
            recall[form] = rate_with_interval(int((by_phrase | by_cosine).sum()), len(items))
        return recall

    def run(self):
        tulu = held_out_on_tulu(self.study)
        # Context for reading the Tulu rate, neither of which tunes anything. Is the
        # corpus quiet for every filter, and do the items that chose the pair behave
        # differently on it? Tulu 3 is much smaller than Dolci, and rates grow with size.
        s1_flags = SharedNgram(8, S1_WORDS).flag(
            self.study.full_questions(TULU), [item.problem for item in tulu]
        )
        chosen_on = [i for i in self.study.split(DOLCI).control if kind_of(i) == "competition"]
        return {
            "phrase": PHRASE,
            "cosine": COSINE,
            "dolci_late": self._false_positives(DOLCI, held_out_on_dolci(self.study)),
            "tulu": self._false_positives(TULU, tulu),
            "recall_on_tulu_items": self._recall(tulu),
            "s1_on_tulu_items": rate_with_interval(len(s1_flags), len(tulu)),
            "competition_controls_on_tulu": self._false_positives(TULU, chosen_on),
        }

    def report(self, result):
        lines = [f"phrase {result['phrase']:.2f} or cosine {result['cosine']:.2f}"]
        for label, key in (
            ("Tulu 3 (primary)", "tulu"),
            ("Dolci late", "dolci_late"),
            (
                "Tulu 3, the competition controls that chose the pair",
                "competition_controls_on_tulu",
            ),
        ):
            row = result[key]
            whole = row["all"]
            lines.append(
                f"{label}: {whole['flagged']}/{whole['n']} = {whole['pct']:.1f}% "
                f"[{whole['ci'][0]:.1f}, {whole['ci'][1]:.1f}] on {row['corpus_n']:,} documents"
            )
            for kind, rate in row["by_kind"].items():
                lines.append(f"  {kind}: {rate['flagged']}/{rate['n']} = {rate['pct']:.1f}%")
            for flag in row["flags"]:
                rule = "+".join(
                    name
                    for name, on in (("cos", flag["by_cosine"]), ("phr", flag["by_phrase"]))
                    if on
                )
                lines.append(f"  {flag['id']} cosine {flag['cosine']:.3f} ({rule})")
        s1 = result["s1_on_tulu_items"]
        lines.append(f"s1 on the same Tulu items: {s1['flagged']}/{s1['n']} = {s1['pct']:.1f}%")
        lines.append("recall on the Tulu items' planted copies")
        for form, rate in result["recall_on_tulu_items"].items():
            lines.append(f"  {form:16s} {rate['flagged']}/{rate['n']} = {rate['pct']:.1f}%")
        return lines
