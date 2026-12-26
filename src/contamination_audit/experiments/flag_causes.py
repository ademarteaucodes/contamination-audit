"""What each of s1's false alarms on new questions comes from, over all of Dolci.

`mechanism` counts shared phrases in the first 100,000 documents. This takes every
flag s1 raises on the whole corpus, for the mathematics controls and for the 2026
LeetCode problems, and asks whether a stock phrase is enough to explain it.

The rule was fixed before any flag was traced. A flag comes from a stock phrase when
some 8-gram the question shares with Dolci occurs in at least 10 documents, and no
single document holds more than half of the question's distinct 8-grams. The second
condition sets aside a question that may really be in the corpus. Counts at 5 and 50
documents show how much the cutoff matters.

LeetCode's text has no licence, so its phrases stay in work/ and only counts are saved.
"""

from __future__ import annotations

import logging
from collections import Counter, defaultdict
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ..data import DOLCI
from ..filters import S1, ngrams
from ..jsonio import read_json, write_jsonl
from .base import Experiment
from .code_domain import PARTS, WORKERS, CodeDomain, documents_in
from .strata import kind_of

log = logging.getLogger(__name__)

CUTOFFS = (5, 10, 50)
MAIN_CUTOFF = 10
MOST_OF_A_QUESTION = 0.5
GROUPS = ("contest", "research", "leetcode")


def shared_in(documents: Sequence[str], names: Sequence[str], texts: Sequence[str]):
    """How many documents hold each of the texts' n-grams, and the closest document to each.

    Closest means holding the most of a text's distinct n-grams. Ties go to the first.
    """
    n, tokenize = S1.rule.n, S1.rule.tokenizer
    texts_with: defaultdict[tuple, set[int]] = defaultdict(set)
    for i, text in enumerate(texts):
        for gram in ngrams(tokenize(text), n):
            texts_with[gram].add(i)
    documents_with: Counter[tuple] = Counter()
    closest: dict[int, tuple[int, str]] = {}
    for name, document in zip(names, documents, strict=True):
        if not document.strip():
            continue
        held: Counter[int] = Counter()
        for gram in ngrams(tokenize(document), n):
            if gram in texts_with:
                documents_with[gram] += 1
                held.update(texts_with[gram])
        for i, count in held.items():
            if count > closest.get(i, (0, ""))[0]:
                closest[i] = (count, name)
    return documents_with, closest


def shared_part(path: Path, part: int, texts: Sequence[str]):
    names, documents = documents_in(path, part, PARTS)
    return len(names), *shared_in(documents, names, texts)


def cause(most_documents: int, held: float, cutoff: int) -> str:
    """Why a question was flagged, by the rule above."""
    if held > MOST_OF_A_QUESTION:
        return "most of the question in one document"
    return "stock phrase" if most_documents >= cutoff else "rarer phrase"


class FlagCauses(Experiment):
    name = "flag_causes"
    title = "Where s1's flags on new questions come from, on all of Dolci"

    def _questions(self) -> list[tuple[str, str, str]]:
        controls = [
            ("contest" if kind_of(item) == "competition" else "research", item.id, item.problem)
            for item in self.study.split(DOLCI).control
        ]
        problems = CodeDomain(self.study)._groups()["leetcode_2026"]
        return controls + [("leetcode", p.id, p.description) for p in problems]

    def _shared(self, texts: Sequence[str]):
        path = self.study.paths.corpora / DOLCI.filename
        documents_with: Counter[tuple] = Counter()
        closest: dict[int, tuple[int, str]] = {}
        read = 0
        with ProcessPoolExecutor(WORKERS) as pool:
            jobs = [pool.submit(shared_part, path, part, texts) for part in range(PARTS)]
            for part, job in enumerate(jobs):
                count, grams, best = job.result()
                log.info("part %d of %d", part + 1, PARTS)
                read += count
                documents_with.update(grams)
                for i, found in best.items():
                    if found[0] > closest.get(i, (0, ""))[0]:
                        closest[i] = found
        expected = read_json(DOLCI.completion_marker(self.study.paths.corpora))["documents"]
        if read != expected:
            raise RuntimeError(f"read {read:,} documents of {expected:,}")
        return documents_with, closest

    def run(self):
        questions = self._questions()
        documents_with, closest = self._shared([text for _, _, text in questions])
        flags, private = [], []
        for i, (group, name, text) in enumerate(questions):
            if i not in closest:
                continue
            own = ngrams(S1.rule.tokenizer(text), S1.rule.n)
            shared = {g: documents_with[g] for g in own if g in documents_with}
            phrase, most = min(shared.items(), key=lambda pair: (-pair[1], pair[0]))
            row = {
                "group": group,
                "id": name,
                "ngrams": len(own),
                "shared_ngrams": len(shared),
                "most_documents": most,
                "closest_document": closest[i][1],
                "held_by_closest": round(closest[i][0] / len(own), 4),
            }
            flags.append(row)
            private.append(row | {"phrase": " ".join(phrase), "question": text})
        self._check(flags)
        write_jsonl(private, self.study.paths.work / "flag_causes" / "flags.jsonl")
        phrases = Counter(r["phrase"] for r in private if r["group"] != "leetcode")
        return {
            "groups": {
                group: {
                    "n": sum(g == group for g, _, _ in questions),
                    "flagged": sum(r["group"] == group for r in flags),
                    "causes": {
                        str(cutoff): dict(
                            sorted(
                                Counter(
                                    cause(r["most_documents"], r["held_by_closest"], cutoff)
                                    for r in flags
                                    if r["group"] == group
                                ).items()
                            )
                        )
                        for cutoff in CUTOFFS
                    },
                }
                for group in GROUPS
            },
            "most_common_math_phrases": [
                {"ngram": p, "docs": documents_with[tuple(p.split(" "))], "questions": n}
                for p, n in sorted(phrases.items(), key=lambda pair: (-pair[1], pair[0]))[:15]
            ],
            "flags": flags,
        }

    def _check(self, flags: list[dict]) -> None:
        """The same questions must be flagged as in the results the paper reports."""
        control = self.study.split(DOLCI).control
        saved = self.study.load_result("flag_counts")["filters"][S1.name]["control"]
        code = self.study.load_result("code_domain")["rates"]["description"]["leetcode_2026"]["s1"]
        math = {r["id"] for r in flags if r["group"] != "leetcode"}
        if math != {control[i].id for i in saved} or code["flagged"] != len(flags) - len(math):
            raise RuntimeError("these are not the flags flag_counts and code_domain report")

    def report(self, result):
        lines = []
        for group, row in result["groups"].items():
            lines.append(f"{group}: {row['flagged']} of {row['n']} flagged")
            for cutoff, causes in row["causes"].items():
                cells = ", ".join(f"{name} {count}" for name, count in causes.items())
                lines.append(f"  a phrase in {cutoff} documents or more: {cells}")
        for row in result["most_common_math_phrases"]:
            lines.append(f'{row["docs"]:6d} documents, {row["questions"]:2d} q  "{row["ngram"]}"')
        return lines
