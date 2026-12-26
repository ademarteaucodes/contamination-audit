"""The labelled duplicate pairs, and the rates computed on them."""

from dataclasses import asdict

import numpy as np
import pytest

from contamination_audit.data.labelled_pairs import FILENAME, LabelledPair, load
from contamination_audit.errors import MissingDataError
from contamination_audit.experiments.real_pairs import as_item, clustered_rate
from contamination_audit.jsonio import write_jsonl
from contamination_audit.paths import ProjectPaths


def pair(id="a", weight=2.0, label="equivalent"):
    return LabelledPair(
        id, "corpus", "math500", f"q-{id}", "document", "question", "1", label, label, label, weight
    )


def test_the_committed_pairs_match_what_the_paper_reports_about_them():
    pairs = load(ProjectPaths.at(".").benchmarks)
    labels = [p.label for p in pairs]
    assert len(pairs) == 594
    assert labels.count("equivalent") == 126
    assert labels.count("changed_instance") == 141
    # 5,464 calibration and 3,737 held-out candidates were eligible to be drawn.
    assert sum(p.weight for p in pairs) == pytest.approx(5464 + 3737)
    # The paper reports the two reviewers agreeing on 531 of the 594.
    assert sum(p.first_label == p.second_label for p in pairs) == 531


@pytest.mark.parametrize("bad", [[pair("a"), pair("a")], [pair("a", weight=0.5)]])
def test_malformed_pairs_are_refused(tmp_path, bad):
    write_jsonl((asdict(p) for p in bad), tmp_path / FILENAME)
    with pytest.raises(MissingDataError):
        load(tmp_path)


def test_a_missing_file_says_so(tmp_path):
    with pytest.raises(MissingDataError, match="missing"):
        load(tmp_path)


def test_weights_move_the_rate_toward_heavier_pairs():
    flags = np.array([True, False])
    rate = clustered_rate(flags, np.array([3.0, 1.0]), ["a", "b"], draws=200)
    assert rate["pct"] == pytest.approx(75.0)


def test_pairs_about_one_question_are_resampled_together():
    # Twenty copies of one question are one observation, so its rate cannot vary.
    flags = np.array([True] * 10 + [False] * 10)
    one = clustered_rate(flags, np.ones(20), ["a"] * 20, draws=200)
    assert one["ci"] == pytest.approx([50.0, 50.0])
    many = clustered_rate(flags, np.ones(20), [str(i) for i in range(20)], draws=2000)
    assert many["ci"][0] < 40 < 60 < many["ci"][1]


def test_an_item_carries_the_benchmark_side_of_the_pair():
    item = as_item(pair("a"))
    assert (item.id, item.problem, item.answer) == ("q-a", "question", "1")
