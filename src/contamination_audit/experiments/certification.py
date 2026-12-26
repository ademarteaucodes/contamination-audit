"""What the controls can certify about a filter's false-positive rate.

A filter with no flags on n controls has not shown a rate of zero. The first part
puts a one-sided 95% Clopper-Pearson upper bound on each published filter and on
the fixed pair, from the counts other experiments saved, and gives the number of
clean controls needed before no flags at all certify a given rate.

The second part repeats the choice in `stability` on the same splits, but allows
a setting only if the upper bound on its tuning rate is within the limit, in
place of the rate itself. A bound that holds for one setting fixed in advance does
not hold for the best of many, so the choice is made with three sets of allowed
settings:

- `bound` tests every setting at 5%. Its guarantee ignores the search.
- `bonferroni` divides the 5% by the number of settings in the family.
- `fixed_sequence` orders settings from strict to loose along chains laid out in
  advance, stops each chain at its first failure, and divides the 5% by the number
  of chains only. Any setting it allows is within the limit with 95% confidence.

Splits are drawn from the 280 controls, so for this resampling the true rate of a
setting is its rate on all 280. How often the chosen setting exceeds the limit
there is the failure the bounds are meant to control. The test half is a second,
noisier reading. Its planted items count too, since their flags on unmodified
Dolci are as clean as the others'.

A bound covers controls like those tested, in the same proportions. Three in four
are research-derived, and those are flagged least.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Hashable, Sequence
from functools import cache
from math import ceil, log

import numpy as np

from ..data import DOLCI
from .base import Experiment
from .combined import STRING_RULES, best_under_budget
from .embedding import THRESHOLDS
from .frozen import COSINE, PHRASE
from .rates import exact_interval
from .stability import Stability, score, spread
from .strata import kind_of

DELTA = 0.05  # one minus the confidence of each upper bound
RATES = (0.05, 0.02, 0.01, 0.005)
LIMITS = (0.02, 0.05, 0.10)

# Strict to loose, so that along a chain each setting flags all that the last one did.
STRING_CHAINS = (
    ("word n=15", "word n=13", "word n=10", "word n=8"),
    ("qwen n=20", "qwen n=15", "qwen n=13", "qwen n=10"),
    ("fuzz 95", "fuzz 75", "fuzz 70", "fuzz 65"),
    ("phrase 0.20", "phrase 0.10"),
)
COSINES = tuple(sorted(THRESHOLDS, reverse=True))
CHAINS = {
    "string": [[(label, None) for label in chain] for chain in STRING_CHAINS],
    "embedding": [[(None, t) for t in COSINES]],
    "combined": [[(label, t) for t in COSINES] for label in STRING_RULES],
}


@cache
def upper_bound(flagged: int, total: int, delta: float = DELTA) -> float:
    """The one-sided Clopper-Pearson upper bound, at confidence 1 - delta."""
    return exact_interval(flagged, total, alpha=2 * delta)[1]


def controls_needed(rate: float, delta: float = DELTA) -> int:
    """The fewest controls on which no flags at all put the upper bound at `rate`."""
    return ceil(log(delta) / log(1 - rate))


def most_flags_allowed(total: int, limit: float, delta: float = DELTA) -> int | None:
    """The most flags that leave the upper bound within `limit`, or None if none do."""
    allowed = [k for k in range(total + 1) if upper_bound(k, total, delta) <= limit]
    return max(allowed, default=None)


def certified(
    flagged: dict[Hashable, int],
    total: int,
    limit: float,
    chains: Sequence[Sequence[Hashable]],
    delta: float = DELTA,
) -> set:
    """The settings whose false-positive rate is shown to be within `limit`.

    Each chain gets an equal part of `delta` and is walked until a setting fails.
    With one setting per chain this is Bonferroni's correction.
    """
    allowed = set()
    for chain in chains:
        for key in chain:
            if upper_bound(flagged[key], total, delta / len(chains)) > limit:
                break
            allowed.add(key)
    return allowed


def bounded(flagged: int, total: int) -> dict:
    return {
        "flagged": flagged,
        "n": total,
        "pct": 100 * flagged / total,
        "upper_pct": 100 * upper_bound(flagged, total),
    }


class Certification(Experiment):
    name = "certification"
    title = "Upper bounds on false positives, and settings chosen by them"

    def run(self):
        return {
            "confidence": 1 - DELTA,
            "published": self._published(),
            "fixed_pair": self._fixed_pair(),
            "controls_needed": {str(rate): controls_needed(rate) for rate in RATES},
            "selection": self._selection(),
        }

    def _published(self) -> dict:
        kinds = [kind_of(item) for item in self.study.split(DOLCI).control]
        sizes = Counter(kinds)
        counts = {
            name: {kind: row["flagged"] for kind, row in groups["control"].items()}
            for name, groups in self.study.load_result("strata")["filters"].items()
        }
        decon = self.study.decon_result("decon", self.study.load_result("flag_counts")["corpus_n"])
        if decon is not None:
            hits = Counter(kinds[i] for i in decon["control"])
            counts["decon"] = {kind: hits[kind] for kind in sizes}
        return {
            name: {
                "all": bounded(sum(by_kind.values()), len(kinds)),
                **{kind: bounded(by_kind[kind], n) for kind, n in sorted(sizes.items())},
            }
            for name, by_kind in counts.items()
        }

    def _fixed_pair(self) -> dict:
        """The pair on held-out controls, and on the controls that chose it."""
        frozen = self.study.load_result("frozen")
        nemotron = self.study.load_result("transfer")["unseen"]["pair"]
        split = self.study.split(DOLCI)
        phrases = next(
            row for row in self.study.load_result("phrases") if row["required"] == PHRASE
        )
        by_phrase = set(phrases["flagged"])
        nearest = self.study.load_result("embedding")["nearest"]
        kinds = Counter(kind_of(item) for item in split.control)
        hits = Counter(
            kind_of(item)
            for i, item in enumerate(split.control, start=len(split.measurement))
            if i in by_phrase or nearest[item.id][0] >= COSINE
        )
        return {
            "held_out": {
                "tulu_competition": bounded(*self._count(frozen["tulu"])),
                "dolci_research": bounded(*self._count(frozen["dolci_late"])),
                "nemotron_research": bounded(nemotron["flagged"], nemotron["n"]),
            },
            "chose_the_pair": {
                "tulu_competition": bounded(*self._count(frozen["competition_controls_on_tulu"])),
                "dolci_all": bounded(sum(hits.values()), len(split.control)),
                **{f"dolci_{kind}": bounded(hits[kind], n) for kind, n in sorted(kinds.items())},
            },
        }

    @staticmethod
    def _count(result: dict) -> tuple[int, int]:
        return result["all"]["flagged"], result["all"]["n"]

    def _selection(self) -> dict:
        stability = Stability(self.study)
        control, forms, splits = stability.inputs()
        families, flags = stability.settings(control, forms)
        competition = np.array([kind_of(item) == "competition" for item in control])

        n = len(splits[0]["tune_clean"])
        feasibility = {}
        for family, keys in families.items():
            tests = {"bound": 1, "bonferroni": len(keys), "fixed_sequence": len(CHAINS[family])}
            feasibility[family] = {
                rule: {
                    "tests": m,
                    "upper_pct_at_zero_flags": 100 * upper_bound(0, n, DELTA / m),
                    "controls_needed": {str(a): controls_needed(a, DELTA / m) for a in LIMITS},
                    "most_flags_allowed": {
                        str(a): most_flags_allowed(n, a, DELTA / m) for a in LIMITS
                    },
                }
                for rule, m in tests.items()
            }

        outcomes: dict[tuple, list] = {}
        for cells in splits:
            clean = cells["tune_clean"]
            for family, keys in families.items():
                scores = {key: score(flags[key], cells, "tune") for key in keys}
                counts = {key: int(flags[key][0][clean].sum()) for key in keys}
                each = [[key] for key in keys]
                for limit in LIMITS:
                    allowed = {
                        "rate": {key for key in keys if scores[key]["fp"] <= 100 * limit},
                        "bound": {k for k in keys if upper_bound(counts[k], len(clean)) <= limit},
                        "bonferroni": certified(counts, len(clean), limit, each),
                        "fixed_sequence": certified(counts, len(clean), limit, CHAINS[family]),
                    }
                    for rule, within in allowed.items():
                        # In grid order, which breaks ties as `stability` does.
                        key = best_under_budget({k: scores[k] for k in keys if k in within}, 100.0)
                        outcomes.setdefault((limit, family, rule), []).append((key, cells))

        selected: dict[str, dict] = {str(limit): {} for limit in LIMITS}
        for (limit, family, rule), choices in outcomes.items():
            selected[str(limit)].setdefault(family, {})[rule] = self._summary(
                [(key, cells) for key, cells in choices if key is not None],
                flags,
                competition,
                limit,
            )
        return {
            "splits": len(splits),
            "tune_clean": n,
            # What the pooled tuning items could at best say about each kind alone.
            "tune_clean_by_kind": {
                kind: {"n": members, "upper_pct_at_zero_flags": 100 * upper_bound(0, members)}
                for kind, members in sorted(
                    Counter(kind_of(control[i]) for i in splits[0]["tune_clean"]).items()
                )
            },
            "test_clean": len(splits[0]["test_clean"]),
            "test_half": len(splits[0]["test_clean"]) + len(splits[0]["test_planted"]),
            "pool": len(control),
            "feasibility": feasibility,
            "limits": selected,
        }

    @staticmethod
    def _summary(choices, flags, competition, limit: float) -> dict:
        """The splits on which some setting qualified; the rest are in `chosen` by omission."""
        tests = [score(flags[key], cells, "test") for key, cells in choices]
        half = [
            100 * flags[key][0][cells["test_clean"] + cells["test_planted"]].mean()
            for key, cells in choices
        ]
        pool = [100 * flags[key][0].mean() for key, _ in choices]

        def over(rates) -> int:
            return sum(bool(rate > 100 * limit) for rate in rates)

        chosen = Counter(f"{key[0] or '-'} + {key[1] or '-'}" for key, _ in choices)
        return {
            "splits_with_a_choice": len(choices),
            "chosen": dict(chosen.most_common()),
            "test_fp": spread([test["fp"] for test in tests]),
            "pool_fp": spread(pool),
            "pool_competition_fp": spread(
                [100 * flags[key][0][competition].mean() for key, _ in choices]
            ),
            "over_limit": {
                "test_clean": over(test["fp"] for test in tests),
                "test_half": over(half),
                "pool": over(pool),
            },
            "test_recall": {
                form: spread([test["forms"][form] for test in tests])
                for form in next(iter(flags.values()))[1]
            },
        }

    def report(self, result):
        lines = ["one-sided 95% upper bounds on the false-positive rate"]
        groups = result["published"] | {
            f"pair, {name}": rows for name, rows in result["fixed_pair"].items()
        }
        for name, rows in groups.items():
            cells = [
                f"{group} {row['flagged']}/{row['n']} <= {row['upper_pct']:.2f}%"
                for group, row in rows.items()
            ]
            lines.append(f"{name}: " + ";  ".join(cells))
        needed = [f"{100 * float(rate):g}%: {n}" for rate, n in result["controls_needed"].items()]
        lines.append("controls needed with no flags: " + ", ".join(needed))

        selection = result["selection"]
        lines.append(
            f"{selection['splits']} splits, {selection['tune_clean']} clean tuning items; "
            "over = splits above the limit on clean test items / test half / all controls"
        )
        for family, rules in selection["feasibility"].items():
            cells = [
                f"{rule} {row['upper_pct_at_zero_flags']:.2f}% ({row['tests']} tests)"
                for rule, row in rules.items()
            ]
            lines.append(f"{family:10s} upper bound at no flags: " + ", ".join(cells))
        for limit, families in selection["limits"].items():
            for family, rules in families.items():
                for rule, row in rules.items():
                    label = f"{100 * float(limit):3g}% {family:10s} {rule:14s}"
                    if not row["splits_with_a_choice"]:
                        lines.append(f"{label} nothing qualifies on any split")
                        continue
                    over = row["over_limit"]
                    recall = row["test_recall"]
                    paraphrases = [
                        f"{recall[form]['mean']:.1f}" for form in recall if "paraphrase" in form
                    ]
                    lines.append(
                        f"{label} chose on {row['splits_with_a_choice']}; "
                        f"test false pos {row['test_fp']['mean']:.1f}%, "
                        f"competition {row['pool_competition_fp']['mean']:.1f}%; "
                        f"over {over['test_clean']}/{over['test_half']}/{over['pool']}; "
                        f"paraphrases {' '.join(paraphrases)}"
                    )
        return lines
