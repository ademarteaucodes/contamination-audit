"""Can a looser setting reach the heavily edited duplicates, and what does it cost?

The sweeps in `tuning`, `phrases` and `embedding` give the controls each setting flags
on all of Dolci. This adds the labelled duplicates each setting finds, by edit size, so
both errors of one setting stand side by side. The two sides hold different questions:
the controls are 2026 problems, the duplicates mostly come from MATH-500.

Pairs that reviewers called altered or distinct are reported too, since a rule loose
enough to accept a rewrite may also accept a different problem.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence

import numpy as np
from rapidfuzz import fuzz

from ..data import DOLCI
from ..data.labelled_pairs import ALTERED, DISTINCT, SAME, load
from ..filters import QWEN2, S1_WORDS, MatchingRule, PhraseAgreement, SharedNgram
from ..filters.embedding import Encoder
from .base import Experiment
from .code_domain import CodeDomain
from .edit_size import HEAVIEST, bin_of, character_distance
from .phrases import REQUIRED_FRACTIONS
from .rates import Rate
from .real_pairs import clustered_rate
from .strata import kind_of
from .tuning import FUZZY_THRESHOLDS, NGRAM_SIZES

COSINES = tuple(round(0.95 - 0.05 * i, 2) for i in range(8))
NEWER_CODE = ("leetcode_2026", "icpc_2026")
WITHOUT_TOP = "heaviest, without the most frequent question"
FAMILIES = ("word", "qwen", "fuzz", "phrase", "cosine")


def pair_flags(rule: MatchingRule, documents: Sequence[str], questions: Sequence[str]):
    """Whether each document flags its own question."""
    matches = rule.match(documents, questions)
    return np.array([i in matches.get(i, ()) for i in range(len(questions))])


class Loosening(Experiment):
    name = "loosening"
    title = "Heavily edited duplicates found against controls flagged, as each setting loosens"

    def run(self):
        pairs = load(self.study.paths.benchmarks)
        documents, questions = [p.document for p in pairs], [p.question for p in pairs]
        labels = np.array([p.label for p in pairs])
        clusters = np.array([p.benchmark_id for p in pairs])
        same = labels == SAME
        distance = np.array(
            [character_distance(d, q) for d, q in zip(documents, questions, strict=True)]
        )
        heaviest = same & (bin_of(distance) == HEAVIEST)
        [(top, _)] = Counter(clusters[heaviest].tolist()).most_common(1)
        groups = {
            "same": same,
            "heaviest": heaviest,
            WITHOUT_TOP: heaviest & (clusters != top),
            "altered": labels == ALTERED,
            "distinct": np.isin(labels, DISTINCT),
        }
        encoder = Encoder()
        cosine = (encoder.encode(documents) * encoder.encode(questions)).sum(axis=1)
        ratio = np.array([fuzz.ratio(d, q) for d, q in zip(documents, questions, strict=True)])

        def found(family: str, setting: float) -> np.ndarray:
            if family == "cosine":
                return cosine >= setting
            if family == "fuzz":
                return ratio >= setting
            rule = (
                PhraseAgreement(required_fraction=setting)
                if family == "phrase"
                else SharedNgram(setting, S1_WORDS if family == "word" else QWEN2)
            )
            return pair_flags(rule, documents, questions)

        controls = self._controls()
        return {
            "groups": {
                name: {"n": int(mask.sum()), "questions": len(set(clusters[mask]))}
                for name, mask in groups.items()
            },
            "families": {
                family: [
                    {"setting": setting, "controls": rates}
                    | {
                        name: {"found": int(hits[mask].sum())}
                        | clustered_rate(hits[mask], np.ones(int(mask.sum())), clusters[mask])
                        for name, mask in groups.items()
                    }
                    for setting, rates in controls[family]
                    for hits in [found(family, setting)]
                ]
                for family in FAMILIES
            },
            "cosine_on_newer_code": self._newer_code(),
            # The rules of `edit_size` at their own settings, on the same two groups.
            "single_rules": self._single_rules(
                {name: groups[name][same] for name in ("heaviest", WITHOUT_TOP)}, clusters[same]
            ),
        }

    def _newer_code(self) -> list[dict]:
        """The share of 2026 programming problems each cosine threshold flags on all of Dolci."""
        code = CodeDomain(self.study)
        keys, _ = code._texts()
        scan = code.cosine_scan()
        best = {
            group: np.array(
                [
                    scan[n]["cosine"]
                    for n, (g, form, _) in enumerate(keys)
                    if (g, form) == (group, "description")
                ]
            )
            for group in NEWER_CODE
        }
        return [
            {"setting": c} | {g: Rate(int((b >= c).sum()), len(b)).percent for g, b in best.items()}
            for c in COSINES
        ]

    def _single_rules(self, masks: dict[str, np.ndarray], clusters: np.ndarray) -> dict:
        flags = self.study.load_result("edit_size")["flags"]["labelled"]
        return {
            rule: {
                name: {"found": int(hits[mask].sum())}
                | clustered_rate(hits[mask], np.ones(int(mask.sum())), clusters[mask])
                for name, mask in masks.items()
            }
            for rule, digits in flags.items()
            for hits in [np.array([d == "1" for d in digits])]
        }

    def _controls(self) -> dict[str, list[tuple[float, dict]]]:
        """For each setting, strict to loose, the controls it flags on all of Dolci."""
        split = self.study.split(DOLCI)
        first = len(split.measurement)
        contest = np.array([kind_of(item) == "competition" for item in split.control])

        def rates(flagged: np.ndarray) -> dict:
            return {
                name: Rate(int(flagged[mask].sum()), int(mask.sum())).percent
                for name, mask in {
                    "all": np.ones(len(contest), bool),
                    "contest": contest,
                    "research": ~contest,
                }.items()
            }

        def listed(rows: list[dict], key: str, order: Sequence[float]):
            by_setting = {row[key]: set(row["flagged"]) for row in rows}
            return [
                (s, rates(np.array([first + i in by_setting[s] for i in range(len(contest))])))
                for s in order
            ]

        sweeps, phrases = self.study.load_result("tuning"), self.study.load_result("phrases")
        nearest = self.study.load_result("embedding")["nearest"]
        best = np.array([nearest[item.id][0] for item in split.control])
        return {
            "word": listed(sweeps["word"], "n", NGRAM_SIZES[::-1]),
            "qwen": listed(sweeps["qwen"], "n", NGRAM_SIZES[::-1]),
            "fuzz": listed(sweeps["fuzz"], "threshold", FUZZY_THRESHOLDS),
            "phrase": listed(phrases, "required", REQUIRED_FRACTIONS),
            "cosine": [(c, rates(best >= c)) for c in COSINES],
        }

    def report(self, result):
        lines = [f"{name}: {row}" for name, row in result["groups"].items()]
        for family, rows in result["families"].items():
            for row in rows:
                control = "  ".join(f"{k} {v:5.1f}" for k, v in row["controls"].items())
                pairs = "  ".join(f"{k} {row[k]['pct']:5.1f}" for k in result["groups"])
                lines.append(f"{family:7s} {row['setting']:>5}  {control}  |  {pairs}")
        lines += [f"cosine on code: {row}" for row in result["cosine_on_newer_code"]]
        for rule, row in result["single_rules"].items():
            found = "  ".join(f"{k} {r['found']} ({r['pct']:.1f}%)" for k, r in row.items())
            lines.append(f"{rule:26s} {found}")
        return lines
