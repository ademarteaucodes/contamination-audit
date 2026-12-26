"""The audit on programming problems, with every threshold carried over from mathematics.

Dolci holds about 670,000 code prompts. LeetCode and ICPC-style problems from
contests held after its release cannot be in it, so they serve as controls just as
the 2026 mathematics competitions do. LeetCode problems from 2025 contests are the
earlier editions. No threshold is tuned here: the fixed pair is the one `frozen`
tests, phrase agreement at 0.20 or a cosine of 0.85.

There are no labelled duplicates for code, so recall covers planted copies only.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import random
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ..data import DOLCI, BenchmarkItem
from ..data.code_problems import CodeProblem, load_code_problems
from ..errors import MissingDataError
from ..filters import OPENTHOUGHTS_114K, S1, TULU3, FuzzyRatio, MatchingRule, PhraseAgreement
from ..filters.embedding import Encoder, nearest
from ..filters.published import OPENTHOUGHTS3_NGRAM
from ..filters.rules import fuzzy_score_chunks
from ..jsonio import read_json, write_json
from .base import Experiment
from .frozen import COSINE, PHRASE, rate_with_interval
from .rates import SEED

log = logging.getLogger(__name__)

TEXTS = ("description", "full")
CODE_SOURCES = (
    "Dolci Think Python Algorithms",
    "Nemotron Code",
    "Dolci Think OpenThoughts3 Code",
)
WORKERS = 5
PARTS = 20
SHOWN_DOCUMENTS = 3
BOOTSTRAPS = 10_000

# One pass each. OpenThoughts3 is its n-gram branch or its fuzzy branch.
RULES: dict[str, MatchingRule] = {
    "s1": S1.rule,
    "ot3_ngram": OPENTHOUGHTS3_NGRAM,
    "ot3_fuzzy": FuzzyRatio(75.0),
    "ot114k": OPENTHOUGHTS_114K.rule,
    "tulu3": TULU3.rule,
    "phrase": PhraseAgreement(required_fraction=PHRASE),
}
# Both compare whole strings with fuzz.ratio, so one pass at the lower cutoff scores them.
FUZZY = {name: rule.threshold for name, rule in RULES.items() if isinstance(rule, FuzzyRatio)}
FILTERS = {
    "s1": ("s1",),
    "ot3": ("ot3_ngram", "ot3_fuzzy"),
    "ot114k": ("ot114k",),
    "tulu3": ("tulu3",),
    "phrase": ("phrase",),
    "cosine": ("cosine",),
    "pair": ("phrase", "cosine"),
}


def documents_in(path: Path, part: int, parts: int) -> tuple[list[str], list[str]]:
    """The ids and questions of the lines that start in one byte range of the corpus."""
    size = os.path.getsize(path)
    start, end = size * part // parts, size * (part + 1) // parts
    ids, questions = [], []
    with path.open("rb") as file:
        if start:
            # Finish the line the previous part owns.
            file.seek(start - 1)
            file.readline()
        while file.tell() < end:
            row = json.loads(file.readline())
            ids.append(row["train_id"])
            questions.append(row["problem"])
    return ids, questions


def scan_part(rule: str, path: Path, part: int, texts: Sequence[str]) -> tuple[int, dict]:
    """How many documents were read, and for each matched text its documents' ids."""
    ids, questions = documents_in(path, part, PARTS)
    found: dict[int, list[str]] = {}
    for document, matched in sorted(RULES[rule].match(questions, texts).items()):
        for i in matched:
            found.setdefault(i, []).append(ids[document])
    return len(ids), found


def fuzzy_part(
    path: Path, part: int, texts: Sequence[str], floor: float = min(FUZZY.values())
) -> tuple[int, dict]:
    """`scan_part` for every fuzzy cutoff at once: each match with its score."""
    ids, questions = documents_in(path, part, PARTS)
    found: dict[int, list[tuple[str, float]]] = {}
    for start, scores in fuzzy_score_chunks(questions, texts, floor):
        for document, i in np.argwhere(scores >= floor).tolist():
            found.setdefault(i, []).append((ids[start + document], float(scores[document, i])))
    return len(ids), found


def planted_forms(problems: Sequence[CodeProblem], fillers: Sequence[str]) -> dict[str, list[str]]:
    def first_half(text: str) -> str:
        words = text.split()
        return " ".join(words[: len(words) // 2])

    return {
        "verbatim": [p.description for p in problems],
        "markdown": [p.markdown for p in problems],
        "full_page": [p.full for p in problems],
        "first_half": [first_half(p.description) for p in problems],
        "in_prompt": [
            f"{filler}\n\nNext problem. {p.description}\nWrite a solution in Python."
            for p, filler in zip(problems, fillers, strict=True)
        ],
    }


def difference_interval(
    later: Sequence[bool], earlier: Sequence[bool], draws: int = BOOTSTRAPS
) -> dict:
    """Earlier minus later flag rate in points, resampling items within each group."""
    rng = np.random.default_rng(SEED)
    a, b = np.asarray(later, dtype=float), np.asarray(earlier, dtype=float)
    means = [rng.binomial(len(group), group.mean(), size=draws) / len(group) for group in (a, b)]
    low, high = np.percentile(means[1] - means[0], [2.5, 97.5])
    return {"points": 100 * float(b.mean() - a.mean()), "ci": [100 * float(low), 100 * float(high)]}


EACH_PART = range(PARTS)  # stands for the part number in `_over_corpus`


def summary(ids: Sequence[str]) -> dict:
    return {"documents": len(ids), "shown": list(ids[:SHOWN_DOCUMENTS])}


class CodeDomain(Experiment):
    name = "code_domain"
    title = "Every filter on programming problems, with thresholds from mathematics"

    @property
    def work(self) -> Path:
        return self.study.paths.work / "code_domain"

    def _groups(self) -> dict[str, tuple[CodeProblem, ...]]:
        return load_code_problems(self.study.paths.benchmarks).groups

    def _texts(self) -> tuple[list[tuple[str, str, int]], list[str]]:
        """Every group in both forms, as one list, with where each text came from."""
        keys, texts = [], []
        for group, problems in self._groups().items():
            for form in TEXTS:
                for i, problem in enumerate(problems):
                    keys.append((group, form, i))
                    texts.append(getattr(problem, form))
        return keys, texts

    def _saved(self, name: str, texts: Sequence[str]) -> Path:
        digest = hashlib.sha256("\0".join([name, *texts]).encode()).hexdigest()[:16]
        return self.work / f"{name}-{digest}.json"

    def _over_corpus(self, label: str, function, *arguments, workers: int) -> dict[int, list]:
        """Every match a function finds in the parts of Dolci, in corpus order."""
        directory = self.study.paths.corpora
        expected = read_json(DOLCI.completion_marker(directory))["documents"]
        found: dict[int, list] = {}
        read = 0
        with ProcessPoolExecutor(workers) as pool:
            jobs = [
                pool.submit(function, *(a[part] if a is EACH_PART else a for a in arguments))
                for part in range(PARTS)
            ]
            for part, job in enumerate(jobs):
                count, matches = job.result()
                log.info("%s: part %d of %d", label, part + 1, PARTS)
                read += count
                for i, entries in matches.items():
                    found.setdefault(i, []).extend(entries)
        if read != expected:
            raise RuntimeError(f"read {read:,} documents of {expected:,}")
        return found

    def scan(self, rule: str, workers: int = WORKERS) -> dict[int, dict]:
        """Which texts a rule flags anywhere in Dolci, saved once computed."""
        keys, texts = self._texts()
        if rule in FUZZY:
            flagged = {}
            for form in TEXTS:
                members = [n for n, key in enumerate(keys) if key[1] == form]
                scored = self.fuzzy_scan(form)
                for i, entries in scored.items():
                    ids = [d for d, score in entries if score >= FUZZY[rule]]
                    if ids:
                        flagged[members[i]] = summary(ids)
            return flagged
        path = self._saved(rule, texts)
        if not path.exists():
            corpus = self.study.paths.corpora / DOLCI.filename
            found = self._over_corpus(
                rule, scan_part, rule, corpus, EACH_PART, texts, workers=workers
            )
            write_json({i: summary(ids) for i, ids in found.items()}, path)
        return {int(i): entry for i, entry in read_json(path).items()}

    def fuzzy_scan(self, form: str) -> dict[int, list]:
        """Every document near one form of each text, with its fuzz.ratio.

        rapidfuzz spreads one call over every core, so parts run one at a time. The
        full statements take several times longer than the descriptions.
        """
        keys, texts = self._texts()
        texts = [text for key, text in zip(keys, texts, strict=True) if key[1] == form]
        path = self._saved(f"fuzzy-{form}", texts)
        if not path.exists():
            corpus = self.study.paths.corpora / DOLCI.filename
            label = f"fuzzy {form}"
            write_json(
                self._over_corpus(label, fuzzy_part, corpus, EACH_PART, texts, workers=1), path
            )
        return {int(i): entries for i, entries in read_json(path).items()}

    def cosine_scan(self) -> dict[int, dict]:
        """Each text's most similar document, for every text.

        Reads the embeddings `embedding` saved one shard at a time, since all of them
        beside all of Dolci would need about 8 GB.
        """
        _, texts = self._texts()
        path = self._saved("cosine", texts)
        if not path.exists():
            encoder = Encoder()
            corpus = self.study.paths.corpora / DOLCI.filename
            ids: list[str] = []
            digest = encoder.digest()
            for part in range(PARTS):
                part_ids, questions = documents_in(corpus, part, PARTS)
                ids += part_ids
                encoder.add_to(digest, questions)
            saved = self.study.paths.work / "embeddings" / f"dolci-{digest.hexdigest()[:16]}"
            shards = sorted(saved.glob("[0-9]*[0-9].npy"))
            if not shards:
                raise MissingDataError(
                    f"{saved} is missing; run `contamination-audit run embedding`"
                )

            vectors = encoder.encode(texts)
            best = np.full(len(texts), -np.inf, dtype=np.float32)
            where = np.zeros(len(texts), dtype=np.int64)
            start = 0
            for shard in shards:
                embedded = np.load(shard).astype(np.float32)
                found = nearest(embedded, vectors, {})
                better = found.item_similarity > best
                best[better] = found.item_similarity[better]
                where[better] = start + found.item_document[better]
                start += len(embedded)
            if start != len(ids):
                raise RuntimeError(f"{start:,} embeddings for {len(ids):,} documents")
            write_json(
                {
                    i: {"cosine": float(best[i]), "shown": [ids[where[i]]]}
                    for i in range(len(texts))
                },
                path,
            )
        return {int(i): entry for i, entry in read_json(path).items()}

    def _fillers(self, n: int) -> list[str]:
        """Unrelated code prompts from Dolci, to bury planted problems in."""
        rng = random.Random(SEED + 1)
        documents = self.study.documents(DOLCI)
        prompts = [d.problem for d in documents if d.source in CODE_SOURCES and d.problem.strip()]
        return rng.sample(prompts, n)

    def _recall(self, problems: Sequence[CodeProblem]) -> dict:
        """Whether each problem's own planted copy flags its description, form by form."""
        texts = [p.description for p in problems]
        encoder = Encoder()
        vectors = encoder.encode(texts)
        recall: dict[str, dict] = {}
        for form, documents in planted_forms(problems, self._fillers(len(problems))).items():
            own = {}
            for rule, matcher in RULES.items():
                matches = matcher.match(documents, texts)
                own[rule] = {i for i in range(len(texts)) if i in matches.get(i, ())}
            similarity = (encoder.encode(documents) * vectors).sum(axis=1)
            own["cosine"] = {i for i, s in enumerate(similarity) if s >= COSINE}
            recall[form] = {
                name: rate_with_interval(len(set().union(*(own[r] for r in rules))), len(texts))
                for name, rules in FILTERS.items()
            }
        return recall

    def run(self):
        groups = self._groups()
        keys, _ = self._texts()
        position = {key: n for n, key in enumerate(keys)}
        scans = {rule: self.scan(rule) for rule in RULES}
        cosine = self.cosine_scan()
        hits = {rule: set(found) for rule, found in scans.items()}
        hits["cosine"] = {i for i, entry in cosine.items() if entry["cosine"] >= COSINE}
        flagged = {name: set().union(*(hits[r] for r in rules)) for name, rules in FILTERS.items()}

        rates: dict[str, dict] = {}
        for form in TEXTS:
            rates[form] = {}
            for group, problems in groups.items():
                members = [position[group, form, i] for i in range(len(problems))]
                rates[form][group] = {
                    name: rate_with_interval(sum(m in found for m in members), len(members))
                    for name, found in flagged.items()
                }

        def is_flagged(name: str, group: str) -> list[bool]:
            return [
                position[group, "description", i] in flagged[name]
                for i in range(len(groups[group]))
            ]

        pair_flags = []
        for group in ("leetcode_2026", "icpc_2026"):
            for i, problem in enumerate(groups[group]):
                n = position[group, "description", i]
                if n in flagged["pair"]:
                    pair_flags.append(
                        {
                            "id": problem.id,
                            "group": group,
                            "held": problem.held.isoformat(),
                            "cosine": round(cosine[n]["cosine"], 4),
                            "by_cosine": n in hits["cosine"],
                            "nearest_document": cosine[n]["shown"][0],
                            "by_phrase": n in hits["phrase"],
                            "phrase_documents": scans["phrase"].get(n, {}).get("shown", []),
                        }
                    )
        return {
            "phrase": PHRASE,
            "cosine": COSINE,
            "groups": {
                group: {
                    "n": len(problems),
                    "distinct_descriptions": len({p.description for p in problems}),
                    "first_contest": min(p.held for p in problems).isoformat(),
                    "last_contest": max(p.held for p in problems).isoformat(),
                }
                for group, problems in groups.items()
            },
            "rates": rates,
            "earlier_minus_2026": {
                name: difference_interval(
                    is_flagged(name, "leetcode_2026"), is_flagged(name, "leetcode_2025")
                )
                for name in FILTERS
            },
            "pair_flags": pair_flags,
            "recall": {
                group: self._recall(groups[group]) for group in ("leetcode_2026", "icpc_2026")
            },
        }

    def report(self, result):
        lines = []
        for form, by_group in result["rates"].items():
            for group, by_filter in by_group.items():
                n = result["groups"][group]["n"]
                cells = [f"{name} {rate['flagged']}" for name, rate in by_filter.items()]
                lines.append(f"{form:12s} {group:14s} of {n}: " + "  ".join(cells))
        for name, gap in result["earlier_minus_2026"].items():
            low, high = gap["ci"]
            lines.append(f"2025 minus 2026 {name}: {gap['points']:+.1f} [{low:.1f}, {high:.1f}]")
        for group, forms in result["recall"].items():
            for form, by_filter in forms.items():
                cells = [f"{name} {rate['pct']:.0f}%" for name, rate in by_filter.items()]
                lines.append(f"planted {group} {form:11s} " + "  ".join(cells))
        return lines


def text_items(problems: Sequence[CodeProblem]) -> list[BenchmarkItem]:
    """The descriptions as benchmark items, for decon's eval files."""
    return [p.item(p.description) for p in problems]
