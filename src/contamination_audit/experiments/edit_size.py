"""Recall by how much a copy was changed, for planted copies and labelled duplicates.

`real_pairs` finds that planted copies overstate recall on labelled duplicates. The
planted copies may simply be edited less. Here both are placed on the same scale of
edit size, and planted recall is reweighted to the edit sizes of the labelled
duplicates before the two are compared.

Two measures of edit size, since no measure is unrelated to every filter:

- `characters`: Levenshtein distance over the length of the longer text. It is close
  to fuzz.ratio, so a fuzzy rule passes small edits nearly by construction.
- `words`: one minus the Dice overlap of the two bags of words and numbers, once
  LaTeX commands are dropped. It ignores order and typesetting.

First halves and copies in long prompts change the length far more than the content,
so neither measure describes them and they stay out of the comparison.
"""

from __future__ import annotations

import random
import re
from collections import Counter
from collections.abc import Sequence

import numpy as np
from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein

from ..data import DOLCI
from ..data.labelled_pairs import SAME, load
from ..errors import MissingDataError
from ..filters.embedding import Encoder
from .planted import FORMS, REALISTIC_FORMS, load_paraphrases
from .rates import RESAMPLES, SEED
from .real_pairs import NEAR_VERBATIM, RealPairs, as_item, clustered_rate

BINS = (0.0, 0.05, 0.15, 0.30, 0.50, 1.0)
WHOLE_QUESTION = ("verbatim", "with_answer", "retypeset", "spacing", "contest_paper")
MIN_LABELLED, MIN_PLANTED = 5, 20
HEAVIEST = len(BINS) - 2


def character_distance(document: str, question: str) -> float:
    return Levenshtein.normalized_distance(document, question)


def word_bag(text: str) -> Counter[str]:
    return Counter(re.findall(r"[^\W\d_]+|\d+", re.sub(r"\\[A-Za-z]+", " ", text).lower()))


def word_distance(document: str, question: str) -> float:
    a, b = word_bag(document), word_bag(question)
    total = a.total() + b.total()
    return 1 - 2 * (a & b).total() / total if total else 0.0


MEASURES = {"characters": character_distance, "words": word_distance}


def bin_of(distances: Sequence[float]) -> np.ndarray:
    """Which bin each distance falls in. Every bin includes its lower end."""
    return np.clip(np.searchsorted(BINS, distances, side="right") - 1, 0, HEAVIEST)


def supported_bins(labelled: np.ndarray, planted: np.ndarray) -> list[int]:
    """The bins with enough of both kinds of copy to compare."""
    return [
        b
        for b in range(len(BINS) - 1)
        if (labelled == b).sum() >= MIN_LABELLED and (planted == b).sum() >= MIN_PLANTED
    ]


def resampled_counts(clusters: Sequence[str], draws: int = RESAMPLES) -> np.ndarray:
    """For each bootstrap draw, how often each pair counts when questions are resampled."""
    names = sorted(set(clusters))
    index = np.array([names.index(c) for c in clusters])
    picks = np.random.default_rng(SEED).integers(0, len(names), (draws, len(names)))
    counts = np.zeros((draws, len(names)))
    np.add.at(counts, (np.arange(draws)[:, None], picks), 1)
    return counts[:, index]


def matched_gap(
    labelled: np.ndarray,
    labelled_bins: np.ndarray,
    planted: np.ndarray,
    planted_bins: np.ndarray,
    weights: np.ndarray,
    bins: Sequence[int],
    counts: np.ndarray,
) -> dict:
    """Planted recall at the labelled pairs' edit sizes, against labelled recall.

    `planted` and `planted_bins` have one row per form and one column per pair. The
    first row of the bootstrap is the sample itself. A draw that loses one side of a
    bin drops that bin.
    """
    counts = np.vstack([np.ones(len(labelled)), counts]) * weights
    mass, found, expected = 0.0, 0.0, 0.0
    for b in bins:
        here = counts @ (labelled_bins == b)
        copies = counts @ (planted_bins == b).sum(axis=0)
        hits = counts @ ((planted_bins == b) & planted).sum(axis=0)
        usable = (here > 0) & (copies > 0)
        here = np.where(usable, here, 0.0)
        rate = np.divide(hits, copies, out=np.zeros_like(hits), where=usable)
        mass = mass + here
        expected = expected + here * rate
        found = found + np.where(usable, counts @ ((labelled_bins == b) & labelled), 0.0)
    with np.errstate(invalid="ignore"):
        real, synthetic = 100 * found / mass, 100 * expected / mass
    gap = synthetic - real
    low, high = np.nanquantile(gap[1:], [0.025, 0.975])
    return {
        "labelled": float(real[0]),
        "planted": float(synthetic[0]),
        "gap": float(gap[0]),
        "ci": [float(low), float(high)],
    }


def shown(gap: dict) -> str:
    low, high = gap["ci"]
    return (
        f"{gap['gap']:5.1f} [{low:.0f}, {high:.0f}] ({gap['planted']:.0f} vs {gap['labelled']:.0f})"
    )


class EditSize(RealPairs):
    name = "edit_size"
    title = "Recall by edit size, planted copies against labelled duplicates"

    def run(self):
        if not self.binary.exists():
            raise MissingDataError(f"{self.binary} is missing; build decon as the README describes")
        self.encoder = Encoder()
        pairs = [pair for pair in load(self.study.paths.benchmarks) if pair.label == SAME]
        items = [as_item(pair) for pair in pairs]
        questions = [pair.question for pair in pairs]
        corpus = [q for q in self.study.questions(DOLCI) if q.strip()]
        fillers = random.Random(SEED + 1).sample(corpus, len(items))

        documents = {"labelled": [pair.document for pair in pairs]} | {
            form: [make(item, filler) for item, filler in zip(items, fillers, strict=True)]
            for form, make in (FORMS | REALISTIC_FORMS).items()
        }
        flags = {
            form: self.score(f"edit_size_{form}", texts, items) for form, texts in documents.items()
        }
        distances = {
            measure: {
                form: np.array([f(d, q) for d, q in zip(texts, questions, strict=True)])
                for form, texts in documents.items()
            }
            for measure, f in MEASURES.items()
        }

        # The paraphrases restate the controls, which are other questions, so they are
        # reported beside the comparison and never enter it.
        control = list(self.study.split(DOLCI).control)
        paraphrased = {}
        for form, texts in load_paraphrases(self.study.paths.benchmarks).items():
            restated = [texts[item.id] for item in control]
            paraphrased[form] = (
                self.score(f"edit_size_{form}", restated, control),
                {
                    measure: np.array(
                        [f(d, i.problem) for d, i in zip(restated, control, strict=True)]
                    )
                    for measure, f in MEASURES.items()
                },
            )

        clusters = np.array([pair.benchmark_id for pair in pairs])
        weights = np.array([pair.weight for pair in pairs])
        similarity = np.array([fuzz.ratio(pair.document, pair.question) for pair in pairs])
        edited = similarity < NEAR_VERBATIM
        frequent = [q for q, _ in Counter(clusters[edited].tolist()).most_common(2)]
        populations = {
            "all": (np.ones(len(pairs), bool), False),
            "all, weighted": (np.ones(len(pairs), bool), True),
            "all, without the two most frequent questions": (~np.isin(clusters, frequent), False),
            "edited": (edited, False),
        }
        return {
            "bins": list(BINS),
            "pairs": {
                "id": [pair.id for pair in pairs],
                "question": clusters.tolist(),
                "edited": edited.astype(int).tolist(),
            },
            # One digit per pair, in the order of `pairs`.
            "flags": {
                form: {rule: "".join(map(str, hits.astype(int))) for rule, hits in by_rule.items()}
                for form, by_rule in flags.items()
            },
            "median_distance": {
                measure: {form: float(np.median(d)) for form, d in by_form.items()}
                for measure, by_form in distances.items()
            },
            "measures": {
                measure: {
                    name: self._compare(by_form, flags, mask, weights, clusters, weighted)
                    for name, (mask, weighted) in populations.items()
                }
                | {"paraphrases": self._paraphrases(paraphrased, measure)}
                for measure, by_form in distances.items()
            },
        }

    @staticmethod
    def _compare(distances, flags, mask, weights, clusters, weighted) -> dict:
        labelled_bins = bin_of(distances["labelled"][mask])
        planted_bins = np.array([bin_of(distances[form][mask]) for form in WHOLE_QUESTION])
        use = weights[mask] if weighted else np.ones(int(mask.sum()))
        names = clusters[mask]
        bins = supported_bins(labelled_bins, planted_bins)
        counts = resampled_counts(names)
        rules = list(flags["labelled"])

        def planted(rule):
            return np.array([flags[form][rule][mask] for form in WHOLE_QUESTION])

        by_bin = []
        for b in range(len(BINS) - 1):
            here, copies = labelled_bins == b, planted_bins == b
            by_bin.append(
                {
                    "from": BINS[b],
                    "to": BINS[b + 1],
                    "labelled": int(here.sum()),
                    "questions": len(set(names[here])),
                    "planted": int(copies.sum()),
                    "recall_labelled": {
                        rule: clustered_rate(
                            flags["labelled"][rule][mask][here], use[here], names[here]
                        )
                        for rule in rules
                    }
                    if here.any()
                    else {},
                    "recall_planted": {
                        rule: float(100 * (planted(rule) & copies).sum() / copies.sum())
                        for rule in rules
                    }
                    if copies.any()
                    else {},
                }
            )
        inside = np.isin(labelled_bins, bins)
        heavier = labelled_bins > max(bins, default=-1)
        return {
            "n": int(mask.sum()),
            "questions": len(set(names)),
            "by_bin": by_bin,
            "compared_bins": bins,
            "compared_pairs": int(inside.sum()),
            "compared_questions": len(set(names[inside])),
            "heavier_than_compared": int(heavier.sum()),
            "heavier_pct": float(100 * use[heavier].sum() / use.sum()),
            "planted_heavier_than_compared": int((planted_bins > max(bins, default=-1)).sum()),
            "planted_total": int(planted_bins.size),
            "matched": {
                rule: matched_gap(
                    flags["labelled"][rule][mask],
                    labelled_bins,
                    planted(rule),
                    planted_bins,
                    use,
                    bins,
                    counts,
                )
                for rule in rules
            },
            # The same with no regard to edit size, for the difference matching makes.
            "unmatched": {
                rule: matched_gap(
                    flags["labelled"][rule][mask],
                    np.zeros(int(mask.sum()), int),
                    planted(rule),
                    np.zeros_like(planted_bins),
                    use,
                    [0],
                    counts,
                )
                for rule in rules
            },
        }

    @staticmethod
    def _paraphrases(paraphrased, measure) -> dict:
        result = {}
        for form, (flags, distances) in paraphrased.items():
            bins = bin_of(distances[measure])
            result[form] = {
                "n": len(bins),
                "median_distance": float(np.median(distances[measure])),
                "recall": {rule: float(100 * hits.mean()) for rule, hits in flags.items()},
                "by_bin": [
                    {
                        "n": int((bins == b).sum()),
                        "recall": {
                            rule: float(100 * hits[bins == b].mean())
                            for rule, hits in flags.items()
                        }
                        if (bins == b).any()
                        else {},
                    }
                    for b in range(len(BINS) - 1)
                ],
            }
        return result

    def report(self, result):
        lines = []
        for measure, populations in result["measures"].items():
            for name, row in populations.items():
                if name == "paraphrases":
                    for form, p in row.items():
                        cells = [f"{rule} {pct:.0f}" for rule, pct in p["recall"].items()]
                        lines.append(
                            f"{measure} {form}: median {p['median_distance']:.2f}  "
                            + "  ".join(cells)
                        )
                    continue
                lines.append(
                    f"== {measure}, {name}: {row['n']} pairs, compared {row['compared_pairs']} "
                    f"in bins {row['compared_bins']}, heavier {row['heavier_than_compared']} "
                    f"({row['heavier_pct']:.0f}%); planted heavier "
                    f"{row['planted_heavier_than_compared']}/{row['planted_total']}"
                )
                for b in row["by_bin"]:
                    lines.append(
                        f"  [{b['from']}, {b['to']}) labelled {b['labelled']} "
                        f"({b['questions']} questions), planted {b['planted']}"
                    )
                    for kind in ("labelled", "planted"):
                        cells = [
                            f"{rule} {(r['pct'] if isinstance(r, dict) else r):.0f}"
                            for rule, r in b[f"recall_{kind}"].items()
                        ]
                        lines.append(f"    {kind:8s} " + "  ".join(cells))
                for rule, after in row["matched"].items():
                    before = row["unmatched"][rule]
                    lines.append(f"  {rule:26s} gap {shown(before)} -> matched {shown(after)}")
        return lines
