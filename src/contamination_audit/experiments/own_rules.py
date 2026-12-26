"""False alarms of the rules this paper adds, by type of new question.

Averaged over all 280 mathematics controls these rules look clean, but most of those
controls are research questions that hardly any rule flags. This splits each rate the
way the published filters' rates are split, on all of Dolci. The mathematics flags come
from the saved sweeps. Only Fuzzy 65 on programming problems needs its own pass.
"""

from __future__ import annotations

import numpy as np

from ..data import DOLCI
from ..jsonio import read_json, write_json
from .base import Experiment
from .code_domain import EACH_PART, CodeDomain, fuzzy_part
from .frozen import COSINE, PHRASE, rate_with_interval
from .strata import kind_of

FUZZY = 65.0
WORDS = 13
CODE = ("leetcode_2026", "icpc_2026")


class OwnRules(Experiment):
    name = "own_rules"
    title = "False alarms of the rules this paper adds, by type of question"

    def run(self):
        math, code = self._mathematics(), self._programming()
        return {
            rule: {
                group: rate_with_interval(int(hits.sum()), len(hits))
                for group, hits in (math[rule] | code.get(rule, {})).items()
            }
            for rule in math
        }

    def _mathematics(self) -> dict[str, dict[str, np.ndarray]]:
        split = self.study.split(DOLCI)
        first = len(split.measurement)
        contest = np.array([kind_of(item) == "competition" for item in split.control])
        nearest = self.study.load_result("embedding")["nearest"]
        items = split.measurement + split.control
        cosine = np.array([nearest[item.id][0] >= COSINE for item in items])

        def listed(rows: list[dict], key: str, setting: float) -> np.ndarray:
            [row] = [r for r in rows if r[key] == setting]
            flagged = set(row["flagged"])
            return np.array([i in flagged for i in range(len(items))])

        sweeps = self.study.load_result("tuning")
        phrase = listed(self.study.load_result("phrases"), "required", PHRASE)
        rules = {
            "fuzz 65": listed(sweeps["fuzz"], "threshold", FUZZY),
            "word n=13": listed(sweeps["word"], "n", WORDS),
            "phrase 0.20": phrase,
            "cosine 0.85": cosine,
            "pair": phrase | cosine,
        }
        return {
            rule: {
                "earlier": hits[:first],
                "all": hits[first:],
                "contest": hits[first:][contest],
                "research": hits[first:][~contest],
            }
            for rule, hits in rules.items()
        }

    def _programming(self) -> dict[str, dict[str, np.ndarray]]:
        experiment = CodeDomain(self.study)
        keys, texts = experiment._texts()
        members = [n for n, (g, form, _) in enumerate(keys) if g in CODE and form == "description"]
        group = np.array([keys[n][0] for n in members])
        phrase = experiment.scan("phrase")
        cosine = experiment.cosine_scan()
        near = self._near([texts[n] for n in members])
        hits = {
            "fuzz 65": np.array([i in near for i in range(len(members))]),
            "phrase 0.20": np.array([n in phrase for n in members]),
            "cosine 0.85": np.array([cosine[n]["cosine"] >= COSINE for n in members]),
        }
        hits["pair"] = hits["phrase 0.20"] | hits["cosine 0.85"]
        return {rule: {g: flags[group == g] for g in CODE} for rule, flags in hits.items()}

    def _near(self, texts: list[str]) -> set[int]:
        """The texts with a document at 65 or more. rapidfuzz uses every core, so one part a time.

        Takes about 15 minutes the first time."""
        experiment = CodeDomain(self.study)
        path = experiment._saved(f"fuzzy-{FUZZY:.0f}-description", texts)
        if not path.exists():
            corpus = self.study.paths.corpora / DOLCI.filename
            write_json(
                experiment._over_corpus(
                    "fuzzy 65", fuzzy_part, corpus, EACH_PART, texts, FUZZY, workers=1
                ),
                path,
            )
        return {int(i) for i in read_json(path)}

    def report(self, result):
        return [
            f"{rule:12s} "
            + "  ".join(f"{g} {r['flagged']}/{r['n']} {r['pct']:.1f}%" for g, r in groups.items())
            for rule, groups in result.items()
        ]
