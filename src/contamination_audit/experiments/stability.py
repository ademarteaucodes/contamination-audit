"""Do the chosen settings hold up on other splits of the controls?

`rare_ngrams` and `combined` each report one split into tuning and test items, and
one split of about 70 items cannot tell a poor choice from an unlucky draw. This
repeats the choice on many random splits and reports how often each setting is
chosen and how its held-out results vary. The splits share the same 280 controls,
so this measures the choice and the split, not new items.

Recall counts an item when its own planted copy flags it, so each item's result
can be computed once and read off for any split. A rare n-gram's document count
does depend on what is planted, so that part is recomputed for each split.
"""

from __future__ import annotations

import random
from collections import Counter

import numpy as np

from ..data import DOLCI
from ..filters import S1_WORDS, ngrams
from ..filters.embedding import Encoder
from ..filters.rules import shared_ngrams
from .base import Experiment
from .combined import STRING_RULES, best_under_budget
from .embedding import THRESHOLDS
from .planted import FORMS, load_paraphrases, swept_rules
from .rare_ngrams import COPIES, CUTOFFS, N, split_items
from .rates import SEED
from .strata import kind_of

SPLITS = 200


def rate(flagged: set[int], members: list[int]) -> float:
    return 100 * sum(i in flagged for i in members) / len(members)


def spread(values) -> dict | None:
    """Mean and central 95% over the splits; None when no split chose anything."""
    values = np.asarray(values, dtype=float)
    if not values.size:
        return None
    return {
        "mean": float(values.mean()),
        "low": float(np.percentile(values, 2.5)),
        "high": float(np.percentile(values, 97.5)),
    }


def score(flags, cells: dict[str, list[int]], half: str) -> dict:
    """One setting on one half of a split, from its flags on every control."""
    clean, planted = flags
    members, targets = np.array(cells[f"{half}_clean"]), np.array(cells[f"{half}_planted"])
    recalls = {form: 100 * hit[targets].mean() for form, hit in planted.items()}
    return {
        "fp": 100 * clean[members].mean(),
        "recall": sum(recalls.values()) / len(recalls),
        "forms": recalls,
    }


class Stability(Experiment):
    name = "stability"
    title = "The combined filter and rare n-grams over many tuning and test splits"

    def inputs(self):
        """The controls, every control planted in each form, and the splits."""
        control = list(self.study.split(DOLCI).control)
        kinds = [kind_of(item) for item in control]
        corpus = self.study.full_questions(DOLCI)
        fillers = random.Random(SEED + 1).sample([q for q in corpus if q.strip()], len(control))
        forms = {
            name: [form(item, f) for item, f in zip(control, fillers, strict=True)]
            for name, form in FORMS.items()
        }
        for form, paraphrases in load_paraphrases(self.study.paths.benchmarks).items():
            forms[form] = [paraphrases[item.id] for item in control]
        splits = [split_items(kinds, random.Random(seed)) for seed in range(SPLITS)]
        return control, forms, splits

    def run(self):
        control, forms, splits = self.inputs()
        corpus = self.study.full_questions(DOLCI)
        return {
            "splits": SPLITS,
            "combined": self._combined(control, forms, splits),
            "rare_ngrams": self._rare(control, corpus, forms, splits),
        }

    def settings(self, control, forms):
        """Each family's settings, and each setting's flags on the controls.

        The flags are a pair, those on unmodified Dolci and, by form, those raised
        by each control's own planted copy.
        """
        n_measure = len(self.study.split(DOLCI).measurement)
        tuning = self.study.load_result("tuning")
        positions = {}
        for block, prefix in (("word", "word n="), ("qwen", "qwen n=")):
            for row in tuning[block]:
                positions[f"{prefix}{row['n']}"] = row["flagged"]
        for row in tuning["fuzz"]:
            positions[f"fuzz {row['threshold']}"] = row["flagged"]
        for row in self.study.load_result("phrases"):
            positions[f"phrase {row['required']:.2f}"] = row["flagged"]

        def mask(indices) -> np.ndarray:
            flags = np.zeros(len(control), dtype=bool)
            flags[[i - n_measure for i in indices if i >= n_measure]] = True
            return flags

        string_corpus = {label: mask(positions[label]) for label in STRING_RULES}
        nearest = self.study.load_result("embedding")["nearest"]
        similarity = np.array([nearest[item.id][0] for item in control])
        embedding_corpus = {t: similarity >= t for t in THRESHOLDS}

        # Whether each item's own planted copy flags it, for every rule and form.
        rules = swept_rules()
        texts = [item.problem for item in control]
        encoder = Encoder()
        vectors = encoder.encode(texts)
        string_own = {label: {} for label in STRING_RULES}
        embedding_own = {t: {} for t in THRESHOLDS}
        for form, documents in forms.items():
            for label in STRING_RULES:
                matches = rules[label].match(documents, texts)
                string_own[label][form] = np.array(
                    [i in matches.get(i, ()) for i in range(len(control))]
                )
            own = (encoder.encode(documents) * vectors).sum(axis=1)
            for t in THRESHOLDS:
                embedding_own[t][form] = own >= t

        def flags(key):
            label, t = key
            clean = np.zeros(len(control), dtype=bool)
            planted = {form: np.zeros(len(control), dtype=bool) for form in forms}
            if label:
                clean |= string_corpus[label]
                for form in forms:
                    planted[form] |= string_own[label][form]
            if t:
                clean |= embedding_corpus[t]
                for form in forms:
                    planted[form] |= embedding_own[t][form]
            return clean, planted

        families = {
            "string": [(label, None) for label in STRING_RULES],
            "embedding": [(None, t) for t in THRESHOLDS],
            "combined": [(label, t) for label in STRING_RULES for t in THRESHOLDS],
        }
        return families, {key: flags(key) for keys in families.values() for key in keys}

    def _combined(self, control, forms, splits):
        families, flags = self.settings(control, forms)
        results = {}
        for family, keys in families.items():
            chosen, tune_fp, test_fp, within, recalls = Counter(), [], [], 0, {f: [] for f in forms}
            none = 0
            for cells in splits:
                key = best_under_budget({k: score(flags[k], cells, "tune") for k in keys})
                if key is None:
                    none += 1
                    continue
                chosen[f"{key[0] or '-'} + {key[1] or '-'}"] += 1
                test = score(flags[key], cells, "test")
                tune_fp.append(score(flags[key], cells, "tune")["fp"])
                test_fp.append(test["fp"])
                within += int(test["fp"] <= 2.0)
                for form, value in test["forms"].items():
                    recalls[form].append(value)
            results[family] = {
                "chosen": dict(chosen.most_common()),
                "nothing_within_budget": none,
                "tune_fp": spread(tune_fp),
                "test_fp": spread(test_fp),
                "test_within_budget": within,
                "test_recall": {form: spread(values) for form, values in recalls.items()},
            }
        # Two pairs held fixed, on every split's test half: the one chosen on the
        # split `combined` reports, and the one these splits choose most often.
        for name, pair in (
            ("reported_pair", ("phrase 0.20", 0.80)),
            ("most_chosen_pair", ("phrase 0.20", 0.85)),
        ):
            tests = [score(flags[pair], cells, "test") for cells in splits]
            results[name] = {
                "test_fp": spread([t["fp"] for t in tests]),
                "test_recall": {f: spread([t["forms"][f] for t in tests]) for f in forms},
            }
        return results

    def _rare(self, control, corpus, forms, splits):
        items_with: dict[tuple, set[int]] = {}
        for item, entry in enumerate(control):
            for gram in ngrams(S1_WORDS(entry.problem), N):
                items_with.setdefault(gram, set()).add(item)
        in_corpus = shared_ngrams(corpus, items_with, N, S1_WORDS)
        corpus_frequency = Counter(gram for grams in in_corpus.values() for gram in grams)

        def grams_of(document: str) -> set:
            return {g for g in ngrams(S1_WORDS(document), N) if g in items_with}

        grams = {form: [grams_of(d) for d in documents] for form, documents in forms.items()}
        grams["five_copies"] = grams["verbatim"]
        copies = {form: COPIES if form == "five_copies" else 1 for form in grams}

        chosen, test_fp, s1_fp, within, recalls = Counter(), [], [], [], {f: [] for f in grams}
        for cells in splits:
            planted = cells["tune_planted"] + cells["test_planted"]
            flagged = {}
            for form in grams:
                frequency = Counter(corpus_frequency)
                for i in planted:
                    for gram in grams[form][i]:
                        frequency[gram] += copies[form]
                flagged[form] = {}
                by_count = sorted(frequency.items(), key=lambda pair: pair[1])
                so_far: set[int] = set()
                position = 0
                for cutoff in (*CUTOFFS, None):
                    while position < len(by_count) and (
                        cutoff is None or by_count[position][1] <= cutoff
                    ):
                        so_far |= items_with[by_count[position][0]]
                        position += 1
                    flagged[form][cutoff] = set(so_far)

            scores = {
                cutoff: sum(
                    rate(flagged[f][cutoff], cells["tune_planted"])
                    - rate(flagged[f][cutoff], cells["tune_clean"])
                    for f in grams
                )
                / len(grams)
                for cutoff in CUTOFFS
            }
            best = max(CUTOFFS, key=scores.get)
            chosen[str(best)] += 1
            test_fp.append(rate(flagged["verbatim"][best], cells["test_clean"]))
            s1_fp.append(rate(flagged["verbatim"][None], cells["test_clean"]))
            within.append(test_fp[-1] < s1_fp[-1])
            for form in grams:
                recalls[form].append(rate(flagged[form][best], cells["test_planted"]))
        return {
            "chosen": dict(chosen.most_common()),
            "test_fp": spread(test_fp),
            "s1_test_fp": spread(s1_fp),
            "splits_below_s1": int(sum(within)),
            "test_recall": {form: spread(values) for form, values in recalls.items()},
        }

    def report(self, result):
        lines = [f"{result['splits']} random splits"]
        combined = result["combined"]
        for family in ("string", "embedding", "combined"):
            row = combined[family]
            top = list(row["chosen"].items())[:4]
            fp = row["test_fp"]
            if fp is None:
                lines.append(f"{family:10s} nothing within budget on any split")
                continue
            lines.append(
                f"{family:10s} chosen {top}; test false pos {fp['mean']:.1f}% "
                f"[{fp['low']:.1f}, {fp['high']:.1f}], within budget in "
                f"{row['test_within_budget']} splits; "
                f"nothing allowed {row['nothing_within_budget']}"
            )
        for name in ("reported_pair", "most_chosen_pair"):
            fp = combined[name]["test_fp"]
            lines.append(
                f"{name}: test false pos {fp['mean']:.1f}% [{fp['low']:.1f}, {fp['high']:.1f}]"
            )
        rare = result["rare_ngrams"]
        fp, s1 = rare["test_fp"], rare["s1_test_fp"]
        lines.append(
            f"rare n-grams: chosen {rare['chosen']}; test false pos {fp['mean']:.1f}% "
            f"[{fp['low']:.1f}, {fp['high']:.1f}] against s1 {s1['mean']:.1f}%; "
            f"below s1 in {rare['splits_below_s1']} splits"
        )
        return lines
