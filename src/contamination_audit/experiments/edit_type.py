"""Which kind of edit hides a duplicate, for labelled duplicates and planted copies.

`edit_size` asks how much of a question was changed. This asks what the change was,
because planted copies could differ from labelled duplicates in kind as well as in
size. Two shares describe an edit: the question's words the copy drops, and the copy's
words the question lacks. A share counts from 5%, the lowest edge of the ranges in
`edit_size`. The rule was fixed after reading the pairs and before looking at which
filter finds which pair.

Kind and size overlap, since a copy that keeps nearly every word cannot be heavily
edited. `by_size` therefore compares reworded duplicates with the others at one size.

The flags come from `edit_size`, so nothing is scored again. First halves and copies in
long prompts stay out, as they do there: each is a pure case of one kind by design.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Sequence

import numpy as np

from ..data import DOLCI
from ..data.labelled_pairs import SAME, load
from ..errors import MissingDataError
from .base import Experiment
from .edit_size import BINS, WHOLE_QUESTION, bin_of, word_bag, word_distance
from .planted import FORMS, REALISTIC_FORMS, load_paraphrases
from .real_pairs import as_item, clustered_rate

CUT = BINS[1]
OTHER_CUTS = (0.0, 0.10)
KINDS = ("same words", "words added", "words removed", "reworded")
# Formulas are the odd parts of a text split at every math delimiter.
MATH_EDGE = re.compile(r"\\[()\[\]]|\\(?:begin|end)\{[a-z*]+\}|\$+")

Bag = Callable[[str], Counter]


def letter_bag(text: str) -> Counter[str]:
    """`word_bag` with formulas read letter by letter, so that "ax" and "a x" agree."""
    bag: Counter[str] = Counter()
    for i, part in enumerate(MATH_EDGE.split(text)):
        for word, n in word_bag(part).items():
            for symbol in word if i % 2 and word.isalpha() else [word]:
                bag[symbol] += n
    return bag


def shares(document: str, question: str, bag: Bag = word_bag) -> tuple[float, float]:
    """The share of the question's words dropped, and of the document's words added."""
    asked, given = bag(question), bag(document)
    dropped = (asked - given).total() / asked.total() if asked else 0.0
    added = (given - asked).total() / given.total() if given else 0.0
    return dropped, added


def kind_of_edit(document: str, question: str, cut: float = CUT, bag: Bag = word_bag) -> str:
    """One of KINDS. With a cut of zero, any dropped or added word counts."""
    dropped, added = (share >= cut and share > 0 for share in shares(document, question, bag))
    return KINDS[added + 2 * dropped]


class EditType(Experiment):
    name = "edit_type"
    title = "Recall by kind of edit, planted copies against labelled duplicates"

    def run(self):
        source = self.study.load_result("edit_size")
        pairs = [pair for pair in load(self.study.paths.benchmarks) if pair.label == SAME]
        if [pair.id for pair in pairs] != source["pairs"]["id"]:
            raise MissingDataError("edit_size.json holds other pairs; run edit_size again")
        flags = {
            form: {rule: np.array([d == "1" for d in digits]) for rule, digits in by_rule.items()}
            for form, by_rule in source["flags"].items()
        }
        questions = [pair.question for pair in pairs]
        clusters = np.array([pair.benchmark_id for pair in pairs])
        documents = [pair.document for pair in pairs]
        # These forms never use the unrelated question that the others are built around.
        copies = {
            form: [(FORMS | REALISTIC_FORMS)[form](as_item(pair), "") for pair in pairs]
            for form in WHOLE_QUESTION
        }

        def kinds(texts: Sequence[str], cut: float = CUT, bag: Bag = word_bag) -> np.ndarray:
            return np.array(
                [kind_of_edit(d, q, cut, bag) for d, q in zip(texts, questions, strict=True)]
            )

        labelled = kinds(documents)
        planted = np.array([kinds(copies[form]) for form in WHOLE_QUESTION])
        distance = np.array(
            [word_distance(d, q) for d, q in zip(documents, questions, strict=True)]
        )

        reworded = labelled == "reworded"
        [(top, _)] = Counter(clusters[reworded].tolist()).most_common(1)

        def recall(mask: np.ndarray) -> dict:
            return self._labelled(mask, flags["labelled"], clusters)

        return {
            "cut": CUT,
            # In the order of `pairs` in edit_size.json.
            "labelled_kinds": labelled.tolist(),
            "kinds": {
                kind: {
                    "labelled": recall(labelled == kind),
                    "planted": self._planted(planted == kind, flags),
                }
                for kind in KINDS
            },
            "reworded_without_top_question": recall(reworded & (clusters != top)),
            # The same split by other rules, since 5% and the word measure are choices.
            "other_rules": {
                name: {kind: recall(found == kind) for kind in KINDS}
                for name, found in {
                    **{f"cut {cut:g}": kinds(documents, cut) for cut in OTHER_CUTS},
                    "formulas letter by letter": kinds(documents, bag=letter_bag),
                }.items()
            },
            "by_size": [
                {
                    "from": BINS[b],
                    "to": BINS[b + 1],
                    "reworded": recall(here & reworded),
                    "other": recall(here & ~reworded),
                }
                for b in range(len(BINS) - 1)
                for here in [bin_of(distance) == b]
            ],
            "paraphrases": self._paraphrases(),
        }

    def _paraphrases(self) -> dict[str, dict[str, int]]:
        """How many of the language model's restatements of the controls are of each kind."""
        control = self.study.split(DOLCI).control
        return {
            form: {kind: count[kind] for kind in KINDS}
            for form, texts in load_paraphrases(self.study.paths.benchmarks).items()
            for count in [Counter(kind_of_edit(texts[i.id], i.problem) for i in control)]
        }

    @staticmethod
    def _labelled(mask, flags, clusters) -> dict:
        n = int(mask.sum())
        summary = {"n": n, "questions": len(set(clusters[mask]))}
        if not n:
            return summary
        return summary | {
            "recall": {
                rule: {"found": int(hits[mask].sum())}
                | clustered_rate(hits[mask], np.ones(n), clusters[mask])
                for rule, hits in flags.items()
            }
        }

    @staticmethod
    def _planted(mask, flags) -> dict:
        """`mask` has one row per form in WHOLE_QUESTION and one column per pair."""
        n = int(mask.sum())
        summary = {
            "n": n,
            "by_form": dict(zip(WHOLE_QUESTION, map(int, mask.sum(axis=1)), strict=True)),
        }
        if not n:
            return summary
        return summary | {
            "recall": {
                rule: float(
                    100 * (np.array([flags[f][rule] for f in WHOLE_QUESTION]) & mask).sum() / n
                )
                for rule in flags["labelled"]
            }
        }

    def report(self, result):
        def cells(part: dict) -> str:
            return "  ".join(
                f"{rule} {r['found']}/{part['n']} {r['pct']:.0f}"
                if isinstance(r, dict)
                else f"{rule} {r:.0f}"
                for rule, r in part.get("recall", {}).items()
            )

        lines = []
        for kind, row in result["kinds"].items():
            known, planted = row["labelled"], row["planted"]
            lines += [
                f"== {kind}: {known['n']} labelled ({known['questions']} questions), "
                f"{planted['n']} planted {planted['by_form']}",
                f"  labelled  {cells(known)}",
                f"  planted   {cells(planted)}",
            ]
        part = result["reworded_without_top_question"]
        lines.append(f"reworded, without the top question: {part['n']}  {cells(part)}")
        for name, by_kind in result["other_rules"].items():
            for kind, part in by_kind.items():
                lines.append(f"{name}, {kind}: {part['n']}  {cells(part)}")
        for row in result["by_size"]:
            for group in ("reworded", "other"):
                part = row[group]
                lines.append(
                    f"words {row['from']}-{row['to']}, {group}: {part['n']}  {cells(part)}"
                )
        lines.append(f"paraphrases {result['paraphrases']}")
        return lines
