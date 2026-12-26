"""The question put to the model, and what counts as its answer. No test calls an API."""

import pytest

from contamination_audit import llm_check
from contamination_audit.experiments.llm_check import answers


def test_the_message_is_the_published_format():
    assert llm_check.message("Q", "D") == "part1: \\{\nQ\n\\}\npart2: \\{\nD\n\\}"


def test_only_an_exact_true_or_false_is_an_answer():
    assert llm_check.verdict(" True\n") is True
    assert llm_check.verdict("False") is False
    assert llm_check.verdict("true") is None
    assert llm_check.verdict("True, since both ask for x") is None


def record(name, verdict, sha="x"):
    group, _, i = name.partition("/")
    return {"group": group, "id": i, "verdict": verdict, "message_sha256": sha}


def test_an_unusable_answer_is_not_a_no():
    messages = {"same/1": "x"}
    with pytest.raises(ValueError, match="no answer"):
        answers([record("same/1", None)], messages)
    assert answers([record("same/1", None), record("same/1", True)], messages) == {"same/1": True}


def test_answers_to_other_messages_are_refused():
    with pytest.raises(ValueError, match="protocol"):
        answers([record("same/1", True, "y")], {"same/1": "x"})


def test_a_changed_protocol_is_refused(tmp_path):
    paths = llm_check.ProjectPaths.at(tmp_path)
    paths.benchmarks.mkdir(parents=True)
    pair = {"group": "same", "id": "1", "question": "q", "document": "d"}
    llm_check.freeze(paths, [pair])
    llm_check.freeze(paths, [pair])
    with pytest.raises(ValueError, match="already fixes"):
        llm_check.freeze(paths, [pair | {"document": "other"}])


def test_the_key_can_come_from_an_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(llm_check.MissingDataError):
        llm_check.api_key(tmp_path)
    (tmp_path / ".env").write_text('OPENAI_API_KEY="made-up"\n')
    assert llm_check.api_key(tmp_path) == "made-up"
