"""Which filter looks best, depending on the planted copies one chooses to average.

Planted recall is an average over forms, and the weights are a choice. This takes
each rule's recall by form from `edit_size` and asks how its rank moves with the
weights, and whether the order agrees with the one on labelled duplicates of the
same questions. Two kinds of uncertainty stay apart: the mixes vary the weights with
the questions fixed, and the bootstrap varies the questions with the weights fixed.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from itertools import combinations

import numpy as np

from .base import Experiment
from .edit_size import WHOLE_QUESTION, resampled_counts
from .planted import FORMS, REALISTIC_FORMS
from .rates import SEED

MECHANICAL = tuple(FORMS)
ALL_FORMS = MECHANICAL + tuple(REALISTIC_FORMS)
NAMED = {
    "mechanical": MECHANICAL,
    "mechanical, no verbatim": tuple(f for f in MECHANICAL if f != "verbatim"),
    "whole question": WHOLE_QUESTION,
    "formatting": ("retypeset", "spacing", "contest_paper"),
    "truncated or embedded": ("stem", "in_conversation"),
    "all": ALL_FORMS,
}
CONCENTRATIONS = (0.5, 1.0, 5.0)
MIXES = 20_000
# Single rules. The pair is a union of two of them, and decon with answers scores
# the question on its own below its threshold whatever the copy.
RULES = (
    "s1-8gram-word",
    "ot3-13gram-qwen-or-fuzz75",
    "ot114k-fuzz95",
    "tulu3-8gram-50pct",
    "decon, no answers",
    "word n=13",
    "fuzz 65",
    "phrase 0.20",
    "cosine 0.85",
)
CLEAR = 5.0  # points of labelled recall that make an order worth getting right
REVERSAL = ("phrase 0.20", "fuzz 65")
LEADERS = ("cosine 0.85", "ot3-13gram-qwen-or-fuzz75")  # best on labelled, best on planted


def kendall(a: Sequence[float], b: Sequence[float]) -> float | None:
    """Kendall's tau-b, or None when one side is all ties."""
    signs = [
        (np.sign(a[i] - a[j]), np.sign(b[i] - b[j])) for i, j in combinations(range(len(a)), 2)
    ]
    untied = [sum(s[k] != 0 for s in signs) for k in (0, 1)]
    if not all(untied):
        return None
    return float(sum(x * y for x, y in signs) / np.sqrt(untied[0] * untied[1]))


class Rankings(Experiment):
    name = "rankings"
    title = "How the ranking of filters depends on the planted copies"

    def run(self):
        source = self.study.load_result("edit_size")
        clusters = np.array(source["pairs"]["question"])
        edited = np.array(source["pairs"]["edited"], bool)
        flags = {
            form: np.array([[int(c) for c in by_rule[rule]] for rule in RULES], float)
            for form, by_rule in source["flags"].items()
        }
        return {
            "rules": list(RULES),
            "populations": {
                name: self._rank({f: hits[:, mask] for f, hits in flags.items()}, clusters[mask])
                for name, mask in {"all": np.ones(len(edited), bool), "edited": edited}.items()
            },
        }

    @staticmethod
    def _rank(flags: dict[str, np.ndarray], clusters: np.ndarray) -> dict:
        labelled = 100 * flags["labelled"].mean(axis=1)
        recall = {form: 100 * flags[form].mean(axis=1) for form in ALL_FORMS}

        def by_rule(values) -> dict[str, float]:
            return {rule: float(v) for rule, v in zip(RULES, values, strict=True)}

        def best(values) -> list[str]:
            return [r for r, v in zip(RULES, values, strict=True) if v >= max(values) - 1e-9]

        named = {}
        for name, forms in NAMED.items():
            mean = np.mean([recall[f] for f in forms], axis=0)
            named[name] = {
                "recall": by_rule(mean),
                "best": best(mean),
                "tau_with_labelled": kendall(mean, labelled),
            }

        clear = [
            (i, j)
            for i, j in combinations(range(len(RULES)), 2)
            if abs(labelled[i] - labelled[j]) >= CLEAR
        ]
        random_mixes = {}
        for forms_name, forms in {"mechanical": MECHANICAL, "all": ALL_FORMS}.items():
            matrix = np.array([recall[f] for f in forms])
            for concentration in CONCENTRATIONS:
                rng = np.random.default_rng(SEED)
                means = rng.dirichlet(np.full(len(forms), concentration), MIXES) @ matrix
                wrong = {
                    (i, j): float(
                        100 * np.mean((means[:, i] - means[:, j]) * (labelled[i] - labelled[j]) < 0)
                    )
                    for i, j in clear
                }
                first = Counter(RULES[k] for k in means.argmax(axis=1))
                random_mixes[f"{forms_name}, concentration {concentration}"] = {
                    "ranked_first_pct": {r: 100 * n / MIXES for r, n in first.most_common()},
                    "wrong_order_pct": {
                        f"{RULES[i]} vs {RULES[j]}": share for (i, j), share in wrong.items()
                    },
                    "mean_wrong_order_pct": float(np.mean(list(wrong.values()))),
                }

        # Resampling questions with the weights fixed.
        counts = resampled_counts(clusters)
        a, b = (RULES.index(rule) for rule in REVERSAL)
        planted = np.mean([flags[f] for f in MECHANICAL], axis=0)
        size = counts.sum(axis=1)
        planted_draws = 100 * (counts @ (planted[a] - planted[b])) / size
        labelled_draws = 100 * (counts @ (flags["labelled"][a] - flags["labelled"][b])) / size

        c, d = (RULES.index(rule) for rule in LEADERS)
        leaders = flags["labelled"][c] - flags["labelled"][d]

        def interval(value, draws):
            low, high = np.quantile(draws, [0.025, 0.975])
            return {"value": float(value), "ci": [float(low), float(high)]}

        return {
            "n": int(len(clusters)),
            "labelled": by_rule(labelled),
            "best_on_labelled": best(labelled),
            "by_form": {form: by_rule(values) for form, values in recall.items()},
            "named_mixes": named,
            "random_mixes": random_mixes,
            "cosine_minus_ot3": interval(100 * leaders.mean(), 100 * (counts @ leaders) / size),
            "phrase_minus_fuzzy": {
                "planted": interval(100 * (planted[a] - planted[b]).mean(), planted_draws),
                "labelled": interval(labelled[a] - labelled[b], labelled_draws),
                "reversed_in_resamples_pct": float(
                    100 * np.mean((planted_draws > 0) & (labelled_draws < 0))
                ),
            },
        }

    def report(self, result):
        lines = []
        for name, row in result["populations"].items():
            lines.append(f"== {name}, {row['n']} pairs; best on labelled {row['best_on_labelled']}")
            for form, values in {"labelled": row["labelled"], **row["by_form"]}.items():
                lines.append(
                    f"  {form:16s} " + "  ".join(f"{r} {v:.0f}" for r, v in values.items())
                )
            for mix, values in row["named_mixes"].items():
                tau = values["tau_with_labelled"]
                lines.append(
                    f"  {mix}: best {values['best']}, tau {'-' if tau is None else f'{tau:.2f}'}"
                )
            for mix, values in row["random_mixes"].items():
                lines.append(
                    f"  {mix}: first {values['ranked_first_pct']}, "
                    f"wrong order {values['mean_wrong_order_pct']:.0f}%"
                )
            lines.append(f"  phrase minus fuzzy: {row['phrase_minus_fuzzy']}")
            lines.append(f"  cosine minus OT3 on labelled: {row['cosine_minus_ot3']}")
        return lines
