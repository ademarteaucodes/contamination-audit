"""Both errors of one setting, read from the sweeps and the labelled pairs."""

import numpy as np

from contamination_audit.experiments.loosening import COSINES, pair_flags
from contamination_audit.filters import FuzzyRatio


def test_a_document_is_scored_against_its_own_question_only():
    documents = ["find the value of x", "nothing alike here"]
    questions = ["compute the area", "find the value of x"]
    # The first document matches the second question, which is not its pair.
    assert pair_flags(FuzzyRatio(90.0), documents, questions).tolist() == [False, False]
    assert pair_flags(FuzzyRatio(90.0), documents, documents).tolist() == [True, True]


def test_cosines_run_from_strict_to_loose():
    assert COSINES[0] == 0.95 and COSINES[-1] == 0.6
    assert (np.diff(COSINES) < 0).all()
