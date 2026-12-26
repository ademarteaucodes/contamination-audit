"""Programming problems with known contest dates, a second domain for the audit.

LeetCode problems come from an open mirror whose dates are approximate, so each is
dated by the contest it was used in: weekly contests are numbered and held every
Sunday. The ICPC-style problems carry their contest date and a CC BY-SA licence.

LeetCode's text has no stated licence. Both sets are therefore downloaded to
data/benchmarks/code/, which git ignores, and results hold ids only.
"""

from __future__ import annotations

import html
import io
import json
import re
import urllib.request
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from ..errors import MissingDataError
from ..jsonio import read_jsonl, write_jsonl
from .benchmarks import BenchmarkItem

LEETCODE = (
    "https://huggingface.co/datasets/whiskwhite/leetcode-complete/resolve/"
    "54892fb18c9f0ece681826e0e507db3ae0059d4e/{split}.jsonl"
)
LEETCODE_SPLITS = ("train", "test", "validation")
CONTESTS = (
    "https://raw.githubusercontent.com/doocs/leetcode/"
    "3b20ff82063d253c1187e1950f9ae8469f89fae7/solution/CONTEST_README_EN.md"
)
ICPC = (
    "https://huggingface.co/datasets/xiaoyuanwang/fresh-contest-problems-2026/resolve/"
    "c1fc77b9c54e7bc4f2ca733e9f8140fd92a41a23/data/test-00000-of-00001.parquet"
)

# Weekly Contest 430 was held on Sunday 29 December 2024.
KNOWN_WEEKLY = (430, date(2024, 12, 29))

# The same margins around Dolci's release as the mathematics items.
CONTROL_FROM = date(2026, 1, 1)
EARLIER = (date(2025, 1, 1), date(2025, 9, 30))


@dataclass(frozen=True)
class CodeProblem:
    id: str
    site: str
    title: str
    held: date  # when its contest took place
    description: str  # without examples, constraints or input and output sections
    full: str  # the whole statement
    markdown: str  # the description as a markdown copy would carry it

    def item(self, text: str) -> BenchmarkItem:
        return BenchmarkItem(id=self.id, benchmark=self.site, problem=text)


def contest_dates(listing: str) -> dict[str, date]:
    """Problem number -> contest date, from the contest listing, newest first.

    A biweekly contest is held on a Saturday. It is listed below the weekly
    contest of the next day.
    """
    number, sunday = KNOWN_WEEKLY
    dates: dict[str, date] = {}
    weekly = held = None
    for line in listing.splitlines():
        if heading := re.match(r"#### (Weekly|Biweekly) Contest (\d+)", line):
            if heading[1] == "Weekly":
                weekly = held = sunday + timedelta(weeks=int(heading[2]) - number)
            else:
                held = weekly - timedelta(days=1) if weekly else None
        elif held and (entry := re.match(r"\s*-\s*\[(\d+)\.", line)):
            dates.setdefault(entry[1], held)
    return dates


def _text(fragment: str) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", "", fragment))
    return text.replace("\xa0", " ").replace("\u200b", "").strip()


def plain(content: str) -> str:
    """LeetCode's HTML as plain text, with exponents written as 10^5."""
    return _text(re.sub(r"<sup>(.*?)</sup>", r"^\1", content))


def as_markdown(content: str) -> str:
    """The same HTML as markdown: code in backticks, emphasis in asterisks."""
    text = re.sub(r"</?code>", "`", content)
    text = re.sub(r"</?(?:strong|b)>", "**", text)
    text = re.sub(r"</?(?:em|i)>", "*", text)
    return plain(text)


def before_examples(statement: str) -> str:
    return re.split(r"\n\s*\**Example\s*1?\s*:", statement)[0].strip()


def leetcode_problem(row: dict, dates: dict[str, date]) -> CodeProblem | None:
    """A free algorithms problem used in a contest, or None."""
    number = str(int(row["frontend_id"])) if str(row["frontend_id"]).isdigit() else ""
    if row["category"] != "Algorithms" or row["is_paid_only"] or number not in dates:
        return None
    full = plain(row["content"])
    return CodeProblem(
        id=f"leetcode_{number}",
        site="leetcode",
        title=row["title"],
        held=dates[number],
        description=before_examples(full),
        full=full,
        markdown=before_examples(as_markdown(row["content"])),
    )


def icpc_problem(row: dict) -> CodeProblem:
    from ..experiments.planted import retypeset

    # A title and two resource limits come first, then the story, then "Input".
    body = re.split(r"\nMemory limit:[^\n]*\n", row["problem_statement"], maxsplit=1)[-1].strip()
    description = re.split(r"\n\s*(?:Input|Interaction)\s*\n", body, maxsplit=1)[0].strip()
    return CodeProblem(
        id=row["problem_id"],
        site="icpc",
        title=row["problem_title"],
        held=date.fromisoformat(str(row["contest_date"])[:10]),
        description=description,
        full=body,
        markdown=retypeset(description),
    )


def _download(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def fetch_code_problems(directory: Path) -> dict[str, int]:
    """Download both sites at pinned revisions into directory/code/."""
    import pyarrow.parquet as pq

    dates = contest_dates(_download(CONTESTS).decode("utf-8"))
    leetcode = {}
    for split in LEETCODE_SPLITS:
        for line in _download(LEETCODE.format(split=split)).decode("utf-8").split("\n"):
            if line.strip() and (problem := leetcode_problem(json.loads(line), dates)):
                leetcode[problem.id] = problem
    icpc = [icpc_problem(row) for row in pq.read_table(io.BytesIO(_download(ICPC))).to_pylist()]

    kept = [p for p in leetcode.values() if p.held >= EARLIER[0]]
    written = {}
    for site, problems in (("leetcode", kept), ("icpc", icpc)):
        records = (
            p.__dict__ | {"held": p.held.isoformat()} for p in sorted(problems, key=lambda p: p.id)
        )
        path = directory / "code" / f"{site}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        written[site] = write_jsonl(records, path)
    return written


@dataclass(frozen=True)
class CodeProblems:
    controls: tuple[CodeProblem, ...]  # LeetCode, contests held in 2026
    icpc: tuple[CodeProblem, ...]  # ICPC-style, contests held in autumn 2026
    earlier: tuple[CodeProblem, ...]  # LeetCode, contests held January to September 2025

    @property
    def groups(self) -> dict[str, tuple[CodeProblem, ...]]:
        return {
            "leetcode_2026": self.controls,
            "icpc_2026": self.icpc,
            "leetcode_2025": self.earlier,
        }


def load_code_problems(directory: Path) -> CodeProblems:
    sites = {}
    for site in ("leetcode", "icpc"):
        path = directory / "code" / f"{site}.jsonl"
        if not path.exists():
            raise MissingDataError(f"{path} is missing; run `contamination-audit fetch code`")
        sites[site] = [
            CodeProblem(**(row | {"held": date.fromisoformat(row["held"])}))
            for row in read_jsonl(path)
        ]
    return CodeProblems(
        controls=tuple(p for p in sites["leetcode"] if p.held >= CONTROL_FROM),
        icpc=tuple(sites["icpc"]),
        earlier=tuple(p for p in sites["leetcode"] if EARLIER[0] <= p.held <= EARLIER[1]),
    )
