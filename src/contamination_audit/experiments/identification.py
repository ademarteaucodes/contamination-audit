"""How much contamination the matched comparison allows, once a recall is assumed.

`matched` cannot say how many flagged questions were copied, because a copied
question may also be flagged for its stock wording. A mixture makes the missing
assumption explicit. If a share pi of the earlier editions is contaminated, a
filter flags contaminated questions at rate r and all others at the background
rate f, then the earlier editions are flagged at

    p = (1 - pi) f + pi r,

so pi = (p - f) / (r - f), and contaminated questions make up pi r / p of the
flags. The flag on a contaminated question counts whatever set it off, stock
wording included.

What this assumes:

- The 2026 editions give the background rate of the earlier ones. Nothing here
  can tell a drift in wording between years from contamination.
- r is given. These data do not identify it.
- r is the same for every contaminated question, and items are independent.

r is not the recall of `planted` or `real_pairs`. Those ask whether a copy sets off
the flag, and here any document may. If a copy is found with probability d, and
the rest of the corpus flags the question at the background rate whether or not a
copy is there, then r = d + (1 - d) f. `from_labelled_pairs` uses that with d taken
from the labelled duplicates of `real_pairs`, and f resampled along with p. It
borrows d from other corpora and benchmarks and treats it as known.

Series are weighted as in `matched`. The mixture holds within each series, and
the weighted rates give an average of the series' prevalences in which each
counts by its weight times r - f, so series with a low background count for more.
It is the common prevalence if they share one.

The share divides by the resampled p rather than the observed one. It is a
function of the two underlying rates, and the p in its denominator is the p in
its numerator, so fixing one and not the other would ignore their correlation.

A resample with r <= f leaves pi unidentified. It is counted, and enters the
interval as 0 at the lower end and 1 at the upper, so it can only widen it. The
same goes for the share when a resample has no earlier flag.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence

from ..data import BenchmarkItem
from .base import Experiment
from .matched import SERIES
from .rates import RESAMPLES, SEED, central_interval, weighted_rate

RECALLS = (1.0, 0.9, 0.8, 0.7, 0.6, 0.5)

# Groups of labelled duplicates in `real_pairs` whose recall can stand in for a copy's own.
LABELLED = ("same", "same, edited")


def clip(value: float) -> float:
    return min(max(value, 0.0), 1.0)


def prevalence(p: float, f: float, r: float) -> float | None:
    """The contaminated share of items, or None where the mixture does not identify it."""
    return clip((p - f) / (r - f)) if r > f else None


def share_of_flags(p: float, f: float, r: float) -> float | None:
    """The share of flagged items that are contaminated, or None if unidentified."""
    pi = prevalence(p, f, r)
    return None if pi is None or p == 0 else clip(pi * r / p)


def any_document_recall(d: float, f: float) -> float:
    """The rate at which a copied question is flagged by its copy or by anything else."""
    return d + (1 - d) * f


def resampled_rates(
    earlier: Sequence[Sequence[int]], later: Sequence[Sequence[int]], weights: Sequence[float]
) -> list[tuple[float, float]]:
    """Bootstrap draws of (p, f), resampling items within each series and period."""
    rng = random.Random(SEED)
    return [
        (
            weighted_rate([rng.choices(c, k=len(c)) for c in earlier], weights),
            weighted_rate([rng.choices(c, k=len(c)) for c in later], weights),
        )
        for _ in range(RESAMPLES)
    ]


def estimate(
    quantity,
    p: float,
    f: float,
    recall: Callable[[float], float],
    draws: Sequence[tuple[float, float]],
) -> dict:
    """A percentage with its central 95% interval; unidentified draws widen both ends.

    `recall` gives r from the background rate, which most assumptions ignore.
    """
    values = [quantity(p_draw, f_draw, recall(f_draw)) for p_draw, f_draw in draws]
    value = quantity(p, f, recall(f))
    low, _ = central_interval([0.0 if v is None else v for v in values])
    _, high = central_interval([1.0 if v is None else v for v in values])
    return {
        "value": None if value is None else 100 * value,
        "ci": [100 * low, 100 * high],
        "unidentified_resamples": sum(v is None for v in values),
    }


def bounds(
    earlier: Sequence[Sequence[int]],
    later: Sequence[Sequence[int]],
    weights: Sequence[float],
    copies_found: dict[str, float] | None = None,
) -> dict:
    """Both estimates for every assumed recall, from flag indicators as in `matched`.

    `copies_found` holds shares of copies that set off the flag themselves, by name.
    """
    p, f = weighted_rate(earlier, weights), weighted_rate(later, weights)
    draws = resampled_rates(earlier, later, weights)
    later_flags = sum(map(sum, later))

    def both(recall: Callable[[float], float]) -> dict:
        return {
            "prevalence": estimate(prevalence, p, f, recall, draws),
            # With no later flag every resample has f = 0, which makes the share 1
            # by construction. For the prevalence f = 0 is the conservative case,
            # so its upper end still stands.
            "share_of_flags": (
                estimate(share_of_flags, p, f, recall, draws) if later_flags else None
            ),
        }

    return {
        "earlier": {"flagged": sum(map(sum, earlier)), "n": sum(map(len, earlier))},
        "later": {"flagged": later_flags, "n": sum(map(len, later))},
        "earlier_pct": 100 * p,
        "later_pct": 100 * f,
        "by_recall": {str(r): both(lambda _, r=r: r) for r in RECALLS},
        "from_labelled_pairs": {
            name: {
                "copies_found_pct": 100 * d,
                "recall_pct": 100 * any_document_recall(d, f),
                **both(lambda f_draw, d=d: any_document_recall(d, f_draw)),
            }
            for name, d in (copies_found or {}).items()
        },
    }


class Identification(Experiment):
    name = "identification"
    title = "Contamination compatible with the matched comparison, for an assumed recall"

    def run(self):
        library = self.study.benchmarks
        by_edition: dict[str, list[BenchmarkItem]] = {}
        for item in library.measurement + library.control + library.earlier_editions:
            by_edition.setdefault(item.benchmark, []).append(item)
        later_sizes = [len(by_edition[later]) for _, later in SERIES.values()]
        weights = [size / sum(later_sizes) for size in later_sizes]

        labelled = self.study.load_result("real_pairs")["groups"]
        filters = {}
        for published in self.study.filters:
            scan = self.study.scan(published)

            def indicator(editions, scan=scan) -> list[int]:
                items = [item for edition in editions for item in by_edition[edition]]
                flagged = scan.flagged(items)
                return [int(i in flagged) for i in range(len(items))]

            # The same groups in the same order as `matched`, so the same resamples.
            filters[published.name] = bounds(
                [indicator(earlier) for earlier, _ in SERIES.values()],
                [indicator([later]) for _, later in SERIES.values()],
                weights,
                {
                    group: labelled[group]["rules"][published.name]["unweighted"]["pct"] / 100
                    for group in LABELLED
                },
            )
        return {
            "resamples": RESAMPLES,
            "interval": "central 95% of the resamples, so the upper end is their 97.5th percentile",
            "filters": filters,
        }

    def report(self, result):
        def cell(row) -> str:
            if row is None:
                return "not estimable"
            low, high = row["ci"]
            value = "  -  " if row["value"] is None else f"{row['value']:4.1f}%"
            return f"{value} [{low:4.1f}, {high:5.1f}]"

        lines = [f"{'filter':28s} {'r':>4s} {'prevalence':>21s} {'share of flags':>21s}  r <= f"]
        for name, row in result["filters"].items():
            for r, estimates in row["by_recall"].items():
                unidentified = estimates["prevalence"]["unidentified_resamples"]
                lines.append(
                    f"{name:28s} {r:>4s} {cell(estimates['prevalence']):>21s} "
                    f"{cell(estimates['share_of_flags']):>21s}  {unidentified:,}"
                )
            for group, estimates in row["from_labelled_pairs"].items():
                lines.append(
                    f"{name:28s} {estimates['recall_pct'] / 100:4.2f} "
                    f"{cell(estimates['prevalence']):>21s} "
                    f"{cell(estimates['share_of_flags']):>21s}  from pairs labelled {group}"
                )
        return lines
