"""The fixed pair on a third corpus.

`frozen` scores phrase agreement at 0.20 or a cosine of 0.85 on Tulu 3 and Dolci.
Nemotron was released later than both, so its controls are research-derived
questions posted after it, and most of them played no part in choosing the pair.
Its rows repeat each question once per solution. Whether an item is flagged
depends only on the distinct questions, so only those are searched.
"""

from __future__ import annotations

from ..data import DOLCI, NEMOTRON
from ..filters import OPENTHOUGHTS3, S1, PhraseAgreement
from ..filters.embedding import Encoder, nearest
from .base import Experiment
from .frozen import COSINE, PHRASE, rate_with_interval


class NemotronTransfer(Experiment):
    name = "transfer"
    title = "Phrase 0.20 and cosine 0.85, fixed in advance, on Nemotron"

    def run(self):
        chosen_on = {item.id for item in self.study.split(DOLCI).control}
        items = self.study.split(NEMOTRON).control
        unseen = {i for i, item in enumerate(items) if item.id not in chosen_on}
        texts = [item.problem for item in items]
        rows = self.study.full_questions(NEMOTRON)
        questions = list(dict.fromkeys(rows))

        encoder = Encoder()
        embedded = encoder.encode_cached(
            questions, self.study.paths.work / "embeddings", "nemotron-distinct"
        )
        found = nearest(embedded, encoder.encode(texts), {})
        by_cosine = {i for i, s in enumerate(found.item_similarity) if s >= COSINE}
        by_phrase = PhraseAgreement(required_fraction=PHRASE).flag(questions, texts)

        flagged = {
            "pair": by_cosine | by_phrase,
            "cosine": by_cosine,
            "phrase": by_phrase,
            S1.name: S1.flag(questions, texts),
            OPENTHOUGHTS3.name: OPENTHOUGHTS3.flag(questions, texts),
        }
        return {
            "phrase": PHRASE,
            "cosine": COSINE,
            "corpus_n": len(rows),
            "distinct_questions": len(questions),
            "unseen": {
                rule: rate_with_interval(len(hits & unseen), len(unseen))
                for rule, hits in flagged.items()
            },
            "all_controls": {
                rule: rate_with_interval(len(hits), len(items)) for rule, hits in flagged.items()
            },
            "pair_flags": [
                {
                    "id": items[i].id,
                    "unseen": i in unseen,
                    "cosine": round(float(found.item_similarity[i]), 4),
                    "by_phrase": i in by_phrase,
                }
                for i in sorted(flagged["pair"])
            ],
        }

    def report(self, result):
        lines = [
            f"{result['corpus_n']:,} documents, {result['distinct_questions']:,} distinct questions"
        ]
        for group in ("unseen", "all_controls"):
            for rule, rate in result[group].items():
                low, high = rate["ci"]
                lines.append(
                    f"{group:12s} {rule:26s} {rate['flagged']}/{rate['n']} = "
                    f"{rate['pct']:.1f}% [{low:.1f}, {high:.1f}]"
                )
        return lines
