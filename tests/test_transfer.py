"""The fixed pair's third-corpus result, and what it must agree with."""

import pytest

from contamination_audit.experiments import EXPERIMENTS
from contamination_audit.experiments.base import Study
from contamination_audit.paths import ProjectPaths


@pytest.fixture(scope="module")
def study():
    return Study(ProjectPaths.at("."))


def test_searching_distinct_questions_flags_what_searching_every_row_did(study):
    distinct = study.load_result("transfer")["all_controls"]
    every_row = study.load_result("nemotron")["filters"]
    for name in ("s1-8gram-word", "ot3-13gram-qwen-or-fuzz75"):
        assert distinct[name]["flagged"] == every_row[name]["n_fp"]
        assert distinct[name]["n"] == 241


def test_results_that_read_another_result_come_after_it():
    order = list(EXPERIMENTS)
    assert order.index("transfer") < order.index("certification")
    assert order.index("real_pairs") < order.index("identification")
