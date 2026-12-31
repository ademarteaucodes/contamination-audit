"""Sorting edits into kinds, and what the filters find of each."""

import pytest

from contamination_audit.experiments import EXPERIMENTS
from contamination_audit.experiments.base import Study
from contamination_audit.experiments.edit_type import (
    EditType,
    kind_of_edit,
    letter_bag,
    shares,
)
from contamination_audit.paths import ProjectPaths

QUESTION = r"Find the minimum value of $\frac{a}{b}$ for positive integers $a$ and $b$."


@pytest.fixture(scope="module")
def study():
    return Study(ProjectPaths.at("."))


@pytest.fixture(scope="module")
def saved(study):
    return study.load_result("edit_type")


@pytest.mark.parametrize(
    "document, kind",
    [
        (r"Find the minimum value of \(\dfrac{a}{b}\) for positive integers \(a, b\) and.", "same"),
        (QUESTION + " Express your answer as an integer.", "words added"),
        (r"Find the minimum value of $\frac{a}{b}$.", "words removed"),
        (r"Given that $a, b$ are natural numbers, how small can $a/b$ be?", "reworded"),
    ],
)
def test_each_kind_of_edit(document, kind):
    assert kind_of_edit(document, QUESTION).startswith(kind)


def test_a_share_counts_from_the_cut_and_a_cut_of_zero_still_needs_a_change():
    question = " ".join(f"w{'x' * i}" for i in range(20))
    document = question + " extra"
    assert shares(document, question) == (0, pytest.approx(1 / 21))
    assert kind_of_edit(document, question) == "same words"
    assert kind_of_edit(document, question, cut=0) == "words added"
    assert kind_of_edit(question, question, cut=0) == "same words"


def test_formulas_can_be_read_letter_by_letter():
    closed, spaced = r"Solve $ax^2 + bx = 12$ for x.", r"Solve \(a x^{2}+b x=12\) for x."
    assert letter_bag(closed) == letter_bag(spaced)
    assert letter_bag("the $ab$") == {"the": 1, "a": 1, "b": 1}
    assert kind_of_edit(closed, spaced) == "reworded"
    assert kind_of_edit(closed, spaced, bag=letter_bag) == "same words"


def test_it_reads_the_flags_edit_size_saved():
    order = list(EXPERIMENTS)
    assert order.index("edit_size") < order.index("edit_type")


def test_the_committed_result_can_be_recomputed(study, saved):
    assert EditType(study).run() == saved


def test_the_kinds_cover_every_copy(study, saved):
    kinds = saved["kinds"].values()
    assert sum(k["labelled"]["n"] for k in kinds) == len(saved["labelled_kinds"]) == 126
    assert sum(k["planted"]["n"] for k in kinds) == 5 * 126
    # Split by kind or not, s1 finds the same labelled duplicates.
    digits = study.load_result("edit_size")["flags"]["labelled"]["s1-8gram-word"]
    found = sum(k["labelled"]["recall"]["s1-8gram-word"]["found"] for k in kinds)
    assert found == digits.count("1")
