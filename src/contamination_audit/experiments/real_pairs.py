"""Recall on labelled duplicates, against recall on planted copies.

Planted copies show what a filter recovers after an edit we chose. These pairs show
what it recovers after edits nobody chose, on questions labelled as the same
problem. The pairs come from other corpora and other benchmarks than the controls,
so a gap could come from the questions as well as from the edits. Planting each
labelled question in the usual forms and scoring it the same way separates the two.

Every rule sees only the pair, one document and one question. Two limits follow from
how the pairs were found. Recall covers duplicates that some retriever proposed, one
of them an embedding model, which favours the cosine rules. And the pairs were drawn
to cover score bands evenly, so unweighted rates describe the sample and weighted
ones the candidates it was drawn from. Neither is a rate over a whole corpus.
"""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from rapidfuzz import fuzz

from ..data import DOLCI, BenchmarkItem, TrainingDocument
from ..data.labelled_pairs import ALTERED, DISTINCT, SAME, LabelledPair, load
from ..errors import MissingDataError
from ..filters import S1_WORDS, FuzzyRatio, MatchingRule, PhraseAgreement, SharedNgram
from ..filters.embedding import Encoder
from .base import Experiment
from .frozen import COSINE, PHRASE
from .planted import FORMS, REALISTIC_FORMS
from .rates import RESAMPLES, SEED

# Below this the training text differs from the question by more than a few characters.
# It is OpenThoughts-114K's cutoff, so that filter scores zero on edited pairs.
NEAR_VERBATIM = 95.0
MECHANICAL = tuple(FORMS)


def lexical_rules() -> dict[str, MatchingRule]:
    return {
        "word n=13": SharedNgram(13, S1_WORDS),
        "fuzz 65": FuzzyRatio(65.0),
        "phrase 0.20": PhraseAgreement(required_fraction=PHRASE),
    }


def share(flags: np.ndarray, weights: np.ndarray) -> float:
    return float(100 * (flags * weights).sum() / weights.sum())


def clustered_rate(
    flags: np.ndarray, weights: np.ndarray, clusters: Sequence[str], draws: int = RESAMPLES
) -> dict:
    """A weighted rate with a 95% interval that resamples whole benchmark questions.

    One question can appear in several pairs, often with the same training text from
    several corpora, so pairs are not independent.
    """
    names = sorted(set(clusters))
    index = np.array([names.index(c) for c in clusters])
    hit = np.bincount(index, flags * weights, len(names))
    mass = np.bincount(index, weights, len(names))
    rng = np.random.default_rng(SEED)
    picks = rng.integers(0, len(names), (draws, len(names)))
    rates = 100 * hit[picks].sum(axis=1) / mass[picks].sum(axis=1)
    low, high = np.quantile(rates, [0.025, 0.975])
    return {"pct": share(flags, weights), "ci": [float(low), float(high)]}


class RealPairs(Experiment):
    name = "real_pairs"
    title = "Recall on labelled duplicates from other corpora"

    def __init__(self, study, binary: Path | None = None) -> None:
        super().__init__(study)
        # Beside this checkout by default. The README says how to build it.
        built = Path("../decon/target/release")
        self.binary = binary or next(
            (p for p in (built / "decon.exe", built / "decon") if p.exists()), built / "decon"
        )

    # ------------------------------------------------------------- scoring

    def _decon(self, name: str, documents: Sequence[str], items: Sequence[BenchmarkItem]) -> dict:
        """Whether decon links each document to its own question, at both answer settings."""
        # Imported here because decon.py itself imports this package.
        from ..decon import DeconBinary, report_rows, write_eval_set, write_training_set

        # By text, since decon reports only the first of several identical questions.
        distinct = list({item.problem: item for item in items}.values())
        position = {item.problem: i for i, item in enumerate(distinct)}
        work = self.study.paths.work / "decon_real_pairs" / name
        write_eval_set(distinct, "pairs", work / "evals")
        write_training_set(
            (TrainingDocument(f"pair-{i}", text, "pairs") for i, text in enumerate(documents)),
            work / "training",
        )
        flags = {}
        for setting, options in {
            "decon": {},
            "decon, no answers": {"index_answers": False},
        }.items():
            report = work / setting.replace(", ", "_").replace(" ", "_")
            DeconBinary(self.binary).detect(work / "training", work / "evals", report, **options)
            linked = {(r["training_line"], r["eval_instance_index"]) for r in report_rows(report)}
            flags[setting] = np.array(
                [(i, position[item.problem]) in linked for i, item in enumerate(items)]
            )
        return flags

    def score(
        self, name: str, documents: Sequence[str], items: Sequence[BenchmarkItem]
    ) -> dict[str, np.ndarray]:
        """For every rule, whether each document flags its own question."""
        rules = {f.name: f.rule for f in self.study.filters} | lexical_rules()
        texts = [item.problem for item in items]
        flags = {}
        for label, rule in rules.items():
            # Every rule decides each document and item alone, so one pass over all of
            # them answers for the pairs, which are the diagonal.
            matches = rule.match(documents, texts)
            flags[label] = np.array([i in matches.get(i, ()) for i in range(len(texts))])
        questions = self.encoder.encode(texts)
        cosine = (self.encoder.encode(documents) * questions).sum(axis=1)
        flags[f"cosine {COSINE:.2f}"] = cosine >= COSINE
        flags["pair"] = flags["phrase 0.20"] | flags[f"cosine {COSINE:.2f}"]
        return flags | self._decon(name, documents, items)

    # ----------------------------------------------------------------- run

    def run(self):
        if not self.binary.exists():
            raise MissingDataError(f"{self.binary} is missing; build decon as the README describes")
        self.encoder = Encoder()
        pairs = load(self.study.paths.benchmarks)
        items = [as_item(pair) for pair in pairs]
        flags = self.score("labelled", [pair.document for pair in pairs], items)

        labels = np.array([pair.label for pair in pairs])
        weights = np.array([pair.weight for pair in pairs])
        clusters = np.array([pair.benchmark_id for pair in pairs])
        similarity = np.array([fuzz.ratio(pair.document, pair.question) for pair in pairs])
        same = labels == SAME
        edited = same & (similarity < NEAR_VERBATIM)
        # A few questions were duplicated by many corpora and could carry the result.
        frequent = [q for q, _ in Counter(clusters[edited].tolist()).most_common(2)]
        groups = {
            "same": same,
            "same, near verbatim": same & (similarity >= NEAR_VERBATIM),
            "same, edited": edited,
            "same, edited, without the two most frequent questions": edited
            & ~np.isin(clusters, frequent),
            "altered": labels == ALTERED,
            "distinct": np.isin(labels, DISTINCT),
            # Reviewers who had to be reconciled may have read a hard pair either way.
            "same, edited, both reviewers": edited
            & np.array([p.first_label == p.second_label == SAME for p in pairs]),
        }
        return {
            "pairs": len(pairs),
            "labels": dict(Counter(labels.tolist())),
            "groups": {
                name: self._describe(mask, flags, weights, clusters, pairs)
                for name, mask in groups.items()
            },
            "planted_on_the_same_questions": self._planted(
                [
                    item
                    for item, edited in zip(items, groups["same, edited"], strict=True)
                    if edited
                ],
                clusters[groups["same, edited"]],
                {label: hits[groups["same, edited"]] for label, hits in flags.items()},
            ),
        }

    @staticmethod
    def _describe(mask, flags, weights, clusters, pairs) -> dict:
        chosen = [pair for pair, keep in zip(pairs, mask, strict=True) if keep]
        ones = np.ones(int(mask.sum()))
        return {
            "n": len(chosen),
            "questions": len({pair.benchmark_id for pair in chosen}),
            "distinct_texts": len({(pair.document, pair.question) for pair in chosen}),
            "by_benchmark": dict(Counter(pair.benchmark for pair in chosen)),
            "median_words": float(np.median([len(pair.question.split()) for pair in chosen])),
            "rules": {
                label: {
                    "flagged": int(hits[mask].sum()),
                    "unweighted": clustered_rate(hits[mask], ones, clusters[mask]),
                    "weighted": clustered_rate(hits[mask], weights[mask], clusters[mask]),
                }
                for label, hits in flags.items()
            },
        }

    def _planted(
        self, items: list[BenchmarkItem], clusters: np.ndarray, real: dict[str, np.ndarray]
    ) -> dict:
        """Recall on the edited pairs' questions when each document is a planted copy.

        A question stays in as often as it has an edited pair, so both sides of the
        comparison hold the same questions in the same proportions.
        """
        corpus = [q for q in self.study.questions(DOLCI) if q.strip()]
        fillers = random.Random(SEED + 1).sample(corpus, len(items))
        by_form = {
            form: self.score(
                f"planted_{form}",
                [make(item, filler) for item, filler in zip(items, fillers, strict=True)],
                items,
            )
            for form, make in (FORMS | REALISTIC_FORMS).items()
        }
        ones = np.ones(len(items))
        result = {
            form: {rule: clustered_rate(hits, ones, clusters) for rule, hits in flags.items()}
            for form, flags in by_form.items()
        }
        mechanical = {
            rule: np.mean([by_form[form][rule] for form in MECHANICAL], axis=0) for rule in real
        }
        result["mean of the mechanical forms"] = {
            rule: clustered_rate(found, ones, clusters) for rule, found in mechanical.items()
        }
        # Paired by question, so the interval is on the gap itself.
        result["mechanical minus real"] = {
            rule: clustered_rate(found - real[rule], ones, clusters)
            for rule, found in mechanical.items()
        }
        return result

    def report(self, result):
        lines = [f"{result['pairs']} pairs, labels {result['labels']}"]
        for group, row in result["groups"].items():
            lines.append(f"{group}: {row['n']} pairs, {row['questions']} questions")
            for rule, rate in row["rules"].items():
                cells = [
                    f"{kind} {rate[kind]['pct']:5.1f} "
                    f"[{rate[kind]['ci'][0]:.1f}, {rate[kind]['ci'][1]:.1f}]"
                    for kind in ("unweighted", "weighted")
                ]
                lines.append(f"  {rule:26s} {rate['flagged']:4d}  " + "  ".join(cells))
        lines.append("planted copies of the edited pairs' questions")
        for form, rules in result["planted_on_the_same_questions"].items():
            cells = [
                f"{rule} {rate['pct']:.0f} [{rate['ci'][0]:.0f}, {rate['ci'][1]:.0f}]"
                for rule, rate in rules.items()
            ]
            lines.append(f"  {form}: " + ", ".join(cells))
        return lines


def as_item(pair: LabelledPair) -> BenchmarkItem:
    return BenchmarkItem(
        id=pair.benchmark_id, benchmark=pair.benchmark, problem=pair.question, answer=pair.answer
    )
