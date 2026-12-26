"""The mixture bounds, the exact upper bounds, and the choice of settings by them."""

import pytest

from contamination_audit.experiments.certification import (
    CHAINS,
    Certification,
    certified,
    controls_needed,
    most_flags_allowed,
    upper_bound,
)
from contamination_audit.experiments.combined import STRING_RULES, best_under_budget
from contamination_audit.experiments.embedding import THRESHOLDS
from contamination_audit.experiments.flag_counts import FlagCounts
from contamination_audit.experiments.identification import (
    any_document_recall,
    bounds,
    estimate,
    prevalence,
    resampled_rates,
    share_of_flags,
)
from contamination_audit.experiments.rates import central_interval, matched_comparison
from contamination_audit.experiments.strata import Strata


def test_the_mixture_is_inverted_exactly():
    pi, f, r = 0.2, 0.5, 0.9
    p = (1 - pi) * f + pi * r
    assert prevalence(p, f, r) == pytest.approx(pi)
    assert share_of_flags(p, f, r) == pytest.approx(pi * r / p)


def test_the_mixture_is_clipped_to_shares():
    assert prevalence(0.4, 0.5, 0.9) == 0  # flagged less often than the background
    assert prevalence(0.95, 0.5, 0.9) == 1  # flagged more often than contamination would
    assert share_of_flags(0.4, 0.5, 0.9) == 0


def test_the_mixture_is_unidentified_when_contamination_is_flagged_no_more_than_background():
    assert prevalence(0.4, 0.5, 0.5) is None
    assert share_of_flags(0.4, 0.5, 0.45) is None
    assert prevalence(0.0, 0.0, 0.5) == 0
    assert share_of_flags(0.0, 0.0, 0.5) is None  # no flags to be a share of


def test_a_copy_found_with_certainty_or_never_gives_the_limits_of_recall():
    assert any_document_recall(1.0, 0.3) == 1.0
    assert any_document_recall(0.0, 0.3) == pytest.approx(0.3)
    assert any_document_recall(0.5, 0.4) == pytest.approx(0.7)


def test_recall_from_labelled_pairs_matches_the_same_recall_assumed():
    # Without any background flags in either period, r is the copies' own recall.
    earlier, later = [[1] * 20 + [0] * 80], [[0] * 100]
    result = bounds(earlier, later, [1.0], {"pairs": 0.8})
    labelled = result["from_labelled_pairs"]["pairs"]
    assert labelled["recall_pct"] == pytest.approx(80.0)
    assert labelled["prevalence"] == result["by_recall"]["0.8"]["prevalence"]


def test_unidentified_resamples_widen_the_interval_and_are_counted():
    draws = [(0.5, 0.5)] * 90 + [(0.5, 0.95)] * 10
    result = estimate(prevalence, 0.5, 0.5, lambda _: 0.9, draws)
    assert result == {"value": 0.0, "ci": [0.0, 100.0], "unidentified_resamples": 10}


def test_bounds_loosen_as_the_assumed_recall_falls():
    noisy = bounds([[1] * 60 + [0] * 40], [[1] * 50 + [0] * 50], [1.0])
    assert noisy["earlier"] == {"flagged": 60, "n": 100}
    rows = noisy["by_recall"]
    assert rows["1.0"]["prevalence"]["value"] == pytest.approx(20)
    assert rows["1.0"]["share_of_flags"]["value"] == pytest.approx(100 / 3)
    uppers = [row["prevalence"]["ci"][1] for row in rows.values()]
    assert uppers == sorted(uppers)
    assert rows["0.5"]["prevalence"]["value"] is None
    assert rows["0.5"]["prevalence"]["unidentified_resamples"] > 0


def test_the_share_of_flags_needs_a_later_flag():
    silent = bounds([[1] * 3 + [0] * 97], [[0] * 100], [1.0])["by_recall"]["1.0"]
    assert silent["share_of_flags"] is None
    assert silent["prevalence"]["value"] == pytest.approx(3)


def test_the_bounds_use_the_resamples_of_the_matched_comparison():
    earlier, later = [[1, 0, 1, 1, 0], [0, 0, 1]], [[1, 0, 0], [0, 1]]
    weights = [0.6, 0.4]
    excess = [100 * (p - f) for p, f in resampled_rates(earlier, later, weights)]
    matched = matched_comparison(earlier, later, weights)
    assert list(central_interval(excess)) == matched["excess_pp"]["ci"]


def test_upper_bounds_match_known_values():
    assert round(100 * upper_bound(2, 242), 2) == 2.58
    assert round(100 * upper_bound(0, 159), 2) == 1.87
    assert upper_bound(0, 69) == pytest.approx(1 - 0.05 ** (1 / 69))
    assert upper_bound(5, 5) == 1.0


def test_the_fewest_controls_that_certify_a_rate():
    assert [controls_needed(rate) for rate in (0.05, 0.02, 0.01, 0.005)] == [59, 149, 299, 598]
    assert upper_bound(0, 59) <= 0.05 < upper_bound(0, 58)
    assert [most_flags_allowed(69, limit) for limit in (0.02, 0.05, 0.10)] == [None, 0, 2]


def test_a_chain_stops_at_its_first_failure():
    flagged = {"strict": 0, "middle": 2, "loose": 0}
    assert certified(flagged, 69, 0.05, [["strict", "middle", "loose"]]) == {"strict"}
    assert certified(flagged, 69, 0.02, [["strict", "middle", "loose"]]) == set()


def test_each_chain_gets_an_equal_part_of_the_error():
    # At 5%, no flags on 69 items is enough for one test and too little for two.
    flagged = {"a": 0, "b": 0}
    assert certified(flagged, 69, 0.05, [["a", "b"]]) == {"a", "b"}
    assert certified(flagged, 69, 0.05, [["a"], ["b"]]) == set()
    assert certified(flagged, 69, 0.10, [["a"], ["b"]]) == {"a", "b"}


def test_the_choice_takes_the_most_recall_among_certified_settings():
    scores = {
        "certified": {"fp": 0.0, "recall": 60.0},
        "within the rate only": {"fp": 100 / 69, "recall": 90.0},
    }
    flagged = {"certified": 0, "within the rate only": 1}
    allowed = certified(flagged, 69, 0.05, [["certified", "within the rate only"]])
    assert best_under_budget(scores, 5.0) == "within the rate only"
    assert best_under_budget({key: scores[key] for key in allowed}, 100.0) == "certified"


def test_the_chains_cover_every_setting_once():
    settings = {
        "string": [(label, None) for label in STRING_RULES],
        "embedding": [(None, t) for t in THRESHOLDS],
        "combined": [(label, t) for label in STRING_RULES for t in THRESHOLDS],
    }
    for family, keys in settings.items():
        chained = [key for chain in CHAINS[family] for key in chain]
        assert len(chained) == len(keys) and set(chained) == set(keys)


def test_published_bounds_pool_the_kinds_of_question(tiny_study):
    tiny_study.run(FlagCounts)
    tiny_study.run(Strata)
    published = Certification(tiny_study)._published()
    words = published["words-8gram"]
    assert (words["all"]["flagged"], words["all"]["n"]) == (1, 3)
    assert (words["competition"]["flagged"], words["research"]["flagged"]) == (1, 0)
    assert published["decon"]["all"]["flagged"] == 0
    assert published["decon"]["competition"]["upper_pct"] == pytest.approx(100 * (1 - 0.05**0.5))
