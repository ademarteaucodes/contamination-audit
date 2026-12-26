"""Where a false alarm comes from, on texts small enough to count by hand."""

from contamination_audit.experiments.flag_causes import cause, shared_in

QUESTION = "a b c d e f g h i j"  # three 8-grams


def test_documents_are_counted_once_per_phrase():
    documents = ["a b c d e f g h and a b c d e f g h", "x a b c d e f g h", "nothing", ""]
    with_phrase, closest = shared_in(documents, ["d0", "d1", "d2", "d3"], [QUESTION])
    assert with_phrase == {tuple("abcdefgh"): 2}
    assert closest == {0: (1, "d0")}


def test_the_closest_document_holds_the_most_phrases():
    documents = ["a b c d e f g h", QUESTION]
    _, closest = shared_in(documents, ["part", "whole"], [QUESTION])
    assert closest == {0: (3, "whole")}


def test_a_question_held_by_one_document_is_never_called_stock():
    assert cause(1000, 0.51, 10) == "most of the question in one document"
    assert cause(10, 0.5, 10) == "stock phrase"
    assert cause(9, 0.1, 10) == "rarer phrase"
