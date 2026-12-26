"""The code-domain audit: contest dates, text extraction, and the partitioned scan."""

import json
from datetime import date

import pytest

from contamination_audit.data.code_problems import (
    as_markdown,
    before_examples,
    contest_dates,
    icpc_problem,
    leetcode_problem,
    plain,
)
from contamination_audit.decon import with_identical_texts
from contamination_audit.experiments.code_domain import (
    difference_interval,
    documents_in,
    planted_forms,
)

LISTING = """
#### Weekly Contest 431

- [3411. Maximum Subarray](/solution/a)

#### Biweekly Contest 147

- [3407. Substring Matching Pattern](/solution/b)

#### Weekly Contest 430

- [3402. Minimum Operations](/solution/c)
- [3411. Listed Twice](/solution/d)
"""

CONTENT = (
    "<p>You are given an integer array <code>nums</code>.</p>\n\n"
    "<p>Return <em>the</em> <strong>sum</strong> modulo <code>10<sup>9</sup></code>.</p>\n\n"
    "<p>&nbsp;</p>\n<p><strong class='example'>Example 1:</strong></p>\n<p>Input: 1 &lt; 2</p>"
)


def test_contests_are_dated_from_their_number():
    dates = contest_dates(LISTING)
    assert dates["3402"] == date(2024, 12, 29)
    assert dates["3411"] == date(2025, 1, 5)  # a repeated number keeps the newest contest
    assert dates["3407"] == date(2025, 1, 4)  # the Saturday before the weekly above it


def test_statement_text_is_plain_and_stops_before_the_examples():
    full = plain(CONTENT)
    assert "Input: 1 < 2" in full and "<code>" not in full
    assert before_examples(full) == (
        "You are given an integer array nums.\n\nReturn the sum modulo 10^9."
    )
    assert before_examples(as_markdown(CONTENT)) == (
        "You are given an integer array `nums`.\n\nReturn *the* **sum** modulo `10^9`."
    )


def test_only_free_algorithms_problems_from_contests_are_kept():
    row = {
        "frontend_id": "3402",
        "category": "Algorithms",
        "is_paid_only": False,
        "title": "Minimum Operations",
        "content": CONTENT,
    }
    dates = contest_dates(LISTING)
    assert leetcode_problem(row, dates).held == date(2024, 12, 29)
    assert leetcode_problem(row | {"is_paid_only": True}, dates) is None
    assert leetcode_problem(row | {"category": "Database"}, dates) is None
    assert leetcode_problem(row | {"frontend_id": "1"}, dates) is None


def test_icpc_description_leaves_out_limits_and_input_format():
    problem = icpc_problem(
        {
            "problem_id": "x",
            "problem_title": "Jogging",
            "contest_date": "2026-09-26",
            "problem_statement": "Jogging\n\nTime limit: 1 second\nMemory limit: 512 megabytes\n\n"
            "Run $n$ laps.\n\nInput\n\nOne line.\n\nOutput\n\nOne line.",
        }
    )
    assert problem.description == "Run $n$ laps."
    assert problem.markdown == "Run \\(n\\) laps."
    assert problem.full.endswith("Output\n\nOne line.")


@pytest.mark.parametrize("parts", [1, 2, 3, 7, 40])
def test_parts_cover_every_line_exactly_once(tmp_path, parts):
    path = tmp_path / "corpus.jsonl"
    rows = [{"train_id": str(i), "problem": "é" * (i % 5) + "x" * (i * 7 % 31)} for i in range(25)]
    path.write_bytes(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
    )
    read = [documents_in(path, part, parts) for part in range(parts)]
    assert [i for ids, _ in read for i in ids] == [r["train_id"] for r in rows]
    assert [q for _, questions in read for q in questions] == [r["problem"] for r in rows]


def test_every_planted_form_holds_the_problem_it_came_from():
    problem = leetcode_problem(
        {
            "frontend_id": "3402",
            "category": "Algorithms",
            "is_paid_only": False,
            "title": "Minimum Operations",
            "content": CONTENT,
        },
        contest_dates(LISTING),
    )
    forms = planted_forms([problem], ["Sort a list."])
    assert forms["verbatim"] == [problem.description]
    assert problem.description in forms["full_page"][0]
    assert problem.description in forms["in_prompt"][0]
    assert forms["in_prompt"][0].startswith("Sort a list.")
    assert problem.description.split()[:5] == forms["first_half"][0].split()[:5]


def test_equal_rates_give_an_interval_around_zero():
    gap = difference_interval([True, False] * 100, [True, False] * 100)
    assert gap["points"] == 0
    assert gap["ci"][0] < 0 < gap["ci"][1]


def test_identical_questions_are_flagged_together():
    assert with_identical_texts([1], ["a", "b", "c", "b"]) == [1, 3]
    assert with_identical_texts([], ["a", "a"]) == []
