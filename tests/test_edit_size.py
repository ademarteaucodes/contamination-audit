"""Edit size, the matched gap, and how rankings move with the planted mix."""

from itertools import combinations

import numpy as np
import pytest

from contamination_audit.experiments.denominators import expected_documents
from contamination_audit.experiments.edit_size import (
    BINS,
    bin_of,
    character_distance,
    matched_gap,
    resampled_counts,
    supported_bins,
    word_distance,
)
from contamination_audit.experiments.rankings import Rankings, kendall


def test_both_measures_are_zero_for_a_verbatim_copy_and_one_for_unrelated_text():
    assert character_distance("find x", "find x") == word_distance("find x", "find x") == 0
    assert word_distance("alpha beta", "gamma delta") == 1


def test_word_distance_ignores_order_and_typesetting_but_not_numbers():
    assert word_distance(r"\frac{a}{b} of 3", "3 of $a$ $b$") == 0
    assert word_distance("add 3 and 4", "add 3 and 5") == pytest.approx(0.25)


def test_bins_include_their_lower_end_and_the_last_includes_one():
    assert bin_of(BINS).tolist() == [0, 1, 2, 3, 4, 4]


def test_a_bin_needs_enough_of_both_kinds_of_copy():
    labelled = np.array([0] * 5 + [1] * 4 + [2] * 9)
    planted = np.array([[0] * 20 + [1] * 20 + [2] * 19])
    assert supported_bins(labelled, planted) == [0]


def test_matching_removes_a_gap_that_edit_size_explains():
    # Both kinds of copy are found when lightly edited and missed otherwise, but the
    # planted ones are mostly light.
    labelled_bins, planted_bins = np.array([0, 0, 1, 1]), np.array([[0, 0, 0, 1]])
    ones, counts = np.ones(4), resampled_counts(list("abcd"), 500)
    arguments = labelled_bins == 0, labelled_bins, planted_bins == 0, planted_bins, ones
    assert matched_gap(*arguments, [0, 1], counts)["gap"] == pytest.approx(0)
    pooled = np.zeros(4, int), np.zeros((1, 4), int)
    raw = matched_gap(arguments[0], pooled[0], arguments[2], pooled[1], ones, [0], counts)
    assert raw["gap"] == pytest.approx(25)


def test_matching_keeps_a_gap_that_edit_size_does_not_explain():
    bins = np.zeros(4, int)
    found = np.array([True, False, False, False])
    gap = matched_gap(
        found, bins, np.ones((1, 4), bool), bins[None], np.ones(4), [0], resampled_counts("abcd")
    )
    assert (gap["planted"], gap["labelled"], gap["gap"]) == pytest.approx((100, 25, 75))
    assert 0 < gap["ci"][0] < 75 < gap["ci"][1] <= 100


def test_weights_move_the_labelled_side():
    bins, found = np.zeros(2, int), np.array([True, False])
    gap = matched_gap(
        found,
        bins,
        np.ones((1, 2), bool),
        bins[None],
        np.array([3.0, 1.0]),
        [0],
        resampled_counts("ab", 50),
    )
    assert gap["labelled"] == pytest.approx(75)


def test_pairs_about_one_question_are_drawn_together():
    counts = resampled_counts(["a", "a", "b"], 200)
    assert (counts[:, 0] == counts[:, 1]).all()
    assert (counts[:, 0] + counts[:, 2] == 2).all()


def test_kendall_orders():
    assert kendall([1, 2, 3], [10, 20, 30]) == pytest.approx(1)
    assert kendall([1, 2, 3], [3, 2, 1]) == pytest.approx(-1)
    assert kendall([1, 1, 1], [1, 2, 3]) is None


def test_a_reversal_between_planted_and_labelled_copies_is_counted():
    from contamination_audit.experiments.rankings import ALL_FORMS, RULES

    phrase, fuzzy = RULES.index("phrase 0.20"), RULES.index("fuzz 65")
    planted, labelled = np.zeros((len(RULES), 6)), np.zeros((len(RULES), 6))
    planted[phrase] = labelled[fuzzy] = 1
    row = Rankings._rank(
        {"labelled": labelled} | dict.fromkeys(ALL_FORMS, planted), np.array(list("abcdef"))
    )
    assert row["best_on_labelled"] == ["fuzz 65"]
    assert row["named_mixes"]["mechanical"]["best"] == ["phrase 0.20"]
    assert row["phrase_minus_fuzzy"]["reversed_in_resamples_pct"] == 100
    mix = row["random_mixes"]["mechanical, concentration 1.0"]
    assert mix["wrong_order_pct"]["fuzz 65 vs phrase 0.20"] == 100


def test_expected_documents_is_the_mean_over_every_possible_benchmark():
    matched = [{1, 2}, {2, 3}, set(), {4}]
    exact = np.mean([len(a | b) for a, b in combinations(matched, 2)])
    assert expected_documents(matched, 2) == pytest.approx(exact)
    assert expected_documents(matched, 4) == 4
