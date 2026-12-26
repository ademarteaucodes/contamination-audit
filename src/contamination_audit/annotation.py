"""Real question pairs for two people to label, and what their labels say.

The study's two error estimates rest on constructed evidence: controls that cannot
be in the corpus, and copies planted by a script. Here two annotators label real
pairs of a benchmark question and a training question, blind to where a pair comes
from. The pairs answer three questions.

    past        Are flags on earlier contest problems wrong as often as on the 2026
                ones? Every earlier problem comes with its best candidates in Dolci.
                Some 2026 problems are mixed in, to check the temporal assumption.
    duplicate   How many real edited duplicates does each filter find? Questions of
                Tulu 3's NuminaMath source stand in for a benchmark, and several
                retrievers propose their near-duplicates in Dolci.
    published   Do these annotators agree with labels others have published?

`build` writes annotation/: the blind pairs, the page that shows them, and a key
with everything the page must not show. `analyse` needs the key, two exported CSV
files and, where they disagree, a third. No label in this project comes from a model.

    python -m contamination_audit.annotation build
    python -m contamination_audit.annotation analyse labels_a.csv labels_b.csv
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from statistics import median
from typing import Any

import numpy as np

from .annotation_retrieval import (
    RETRIEVERS,
    SEARCHES,
    CharacterTfidf,
    CorpusFile,
    cosine_candidates,
    coverage,
    lexical_candidates,
    load_best,
    save_best,
)
from .data import DOLCI, TULU, BenchmarkItem, labelled_pairs
from .errors import MissingDataError
from .experiments.base import Study
from .experiments.frozen import COSINE, PHRASE, rate_with_interval
from .experiments.matched import SERIES
from .experiments.rates import SEED, central_interval, matched_comparison
from .filters import OPENTHOUGHTS3, OPENTHOUGHTS_114K, S1, TULU3, PhraseAgreement
from .filters.embedding import Encoder
from .jsonio import read_json, read_jsonl, write_json, write_jsonl
from .paths import ProjectPaths

LABELS = ("same", "altered", "different", "unsure")
PUBLISHED = (S1, OPENTHOUGHTS3, OPENTHOUGHTS_114K, TULU3)
PHRASE_RULE = PhraseAgreement(required_fraction=PHRASE)
FILTERS = (*(f.name for f in PUBLISHED), "phrase-0.20", "cosine-0.85", "pair")

BATCHES = 6
CONTROL_ITEMS = 40
PSEUDO_ITEMS = 3_000
SHORTEST, LONGEST = 8, 2_000  # words and characters of a pseudo-benchmark question
LONGEST_DOCUMENT = 3_000  # characters; longer ones would cost the annotators minutes each
NEAR_VERBATIM = 95.0  # fuzz.ratio from which a duplicate is not an edited one
ATTENTION_CHECKS = 6
DOLCI_EMBEDDINGS = "dolci-e5f6bc2d9aac5254"
TULU_EMBEDDINGS = "tulu_math-af3e76f8df689db8"

# How many pairs to draw from each stratum of duplicate candidates; see `stratum_of`.
DUPLICATE_DRAWS = {
    "near_both": 60,
    "near_cosine": 24,
    "contained": 44,
    "near_fuzz": 20,
    "middle": 36,
    "far": 12,
}
# Published labels: (label, near-verbatim or not) -> pairs. `solution_exposure`, four
# pairs in all, has no counterpart among the labels here and is left out.
PUBLISHED_DRAWS = {
    ("equivalent", False): 20,
    ("equivalent", True): 6,
    ("changed_instance", False): 13,
    ("changed_instance", True): 5,
    ("related_distinct", False): 10,
    ("unrelated", False): 3,
    ("uncertain", False): 3,
}
PUBLISHED_MEANING = {
    "equivalent": "same",
    "changed_instance": "altered",
    "related_distinct": "different",
    "unrelated": "different",
    "uncertain": "unsure",
}

KEY_NOTICE = (
    "DO NOT OPEN BEFORE BOTH ANNOTATORS HAVE EXPORTED THEIR LABELS. "
    "This file says where every pair comes from and what each filter decides."
)


class AnnotationError(ValueError):
    """The labels cannot be analysed as they are."""


# ------------------------------------------------------------------- decisions


def pair_decisions(question: str, document: str, cosine: float) -> dict[str, bool]:
    """What each filter says of this one document, whatever else the corpus holds."""
    decided = {f.name: bool(f.flag([document], [question])) for f in PUBLISHED}
    return with_pair(decided, bool(PHRASE_RULE.flag([document], [question])), cosine >= COSINE)


def with_pair(decided: dict[str, bool], phrase: bool, cosine: bool) -> dict[str, bool]:
    return decided | {
        "phrase-0.20": bool(phrase),
        "cosine-0.85": bool(cosine),
        "pair": bool(phrase or cosine),
    }


def fuzz_ratio(a: str, b: str) -> float:
    from rapidfuzz import fuzz

    return float(fuzz.ratio(a, b))


# ------------------------------------------------- earlier contests, 2026 contests


def series_of(item: BenchmarkItem) -> tuple[str, str]:
    """The item's contest series, and whether it predates the corpus."""
    for series, (earlier, later) in SERIES.items():
        if item.benchmark in earlier:
            return series, "past"
        if item.benchmark == later:
            return series, "control"
    raise KeyError(item.benchmark)


def cached_matches(study: Study, corpus_n: int) -> dict[str, dict[int, set[int]]]:
    """Each published filter's saved scan of Dolci: item position -> documents.

    Reads the files `Study.scan` wrote without loading the corpus. The name carries
    the corpus size and every question, so a stale scan cannot be picked up.
    """
    found = {}
    for published in PUBLISHED:
        parts = [published.name, str(corpus_n)] + [i.problem for i in study.scan_items]
        digest = hashlib.sha256("\n".join(parts).encode()).hexdigest()[:16]
        path = study.paths.work / "scans" / f"{published.name}-{digest}.json"
        if not path.exists():
            raise MissingDataError(f"{path} is missing; run `contamination-audit run matched`")
        documents: dict[int, set[int]] = defaultdict(set)
        for document, positions in read_json(path).items():
            for position in positions:
                documents[position].add(int(document))
        found[published.name] = documents
    return found


def contest_pairs(study: Study, corpus: CorpusFile, shards: Path) -> tuple[list[dict], dict]:
    """Every earlier contest problem and a sample of the 2026 ones, with candidates.

    A problem gets its nearest document by cosine, and among the documents that any
    published filter matched, the one covering most of it. A problem that no filter
    matches shares no long passage with the corpus, so it has the first one only.
    """
    contests = {b for earlier, later in SERIES.values() for b in (*earlier, later)}
    positions = [p for p, i in enumerate(study.scan_items) if i.benchmark in contests]
    items = {p: study.scan_items[p] for p in positions}
    matches = cached_matches(study, len(corpus))
    vectors = Encoder().encode([items[p].problem for p in positions])
    nearest = cosine_candidates(shards, vectors)

    matched = {p: sorted(set().union(*(m.get(p, ()) for m in matches.values()))) for p in positions}
    texts = corpus.questions(
        [d for ds in matched.values() for d in ds] + list(nearest.documents[:, 0])
    )
    past = [p for p in positions if series_of(items[p])[1] == "past"]
    controls = [p for p in positions if series_of(items[p])[1] == "control"]
    shown = set(past) | set(random.Random(SEED).sample(controls, CONTROL_ITEMS))

    pairs, decisions = [], {}
    for row, position in enumerate(positions):
        item = items[position]
        series, group = series_of(item)
        cosine = float(nearest.scores[row, 0])
        # Phrase agreement needs a shared word 8-gram, so s1's documents are all it can match.
        candidates = [texts[d] for d in sorted(matches[S1.name].get(position, ()))]
        decisions[item.id] = {
            "group": group,
            "series": series,
            "shown": position in shown,
            "flags": with_pair(
                {name: bool(m.get(position)) for name, m in matches.items()},
                bool(PHRASE_RULE.flag(candidates, [item.problem])),
                cosine >= COSINE,
            ),
        }
        if position not in shown:
            continue
        proposed = {texts[int(nearest.documents[row, 0])]: ["cosine"]}
        documents = {texts[int(nearest.documents[row, 0])]: int(nearest.documents[row, 0])}
        if matched[position]:
            best = max(
                matched[position],
                key=lambda d: (
                    coverage(item.problem, texts[d]),
                    fuzz_ratio(item.problem, texts[d]),
                    -d,
                ),
            )
            proposed.setdefault(texts[best], []).append("string")
            documents.setdefault(texts[best], best)
        for text, retrievers in proposed.items():
            pairs.append(
                {
                    "set": group,
                    "item": item.id,
                    "document": documents[text],
                    "stratum": group,
                    "inclusion": 1.0 if group == "past" else CONTROL_ITEMS / len(controls),
                    "proposed_by": retrievers,
                    "a": item.problem,
                    "b": text,
                }
            )
    return pairs, decisions


# ------------------------------------------------------------- edited duplicates


def pseudo_benchmark(tulu: CorpusFile) -> tuple[list[int], int]:
    """A random sample of the distinct NuminaMath questions, and how many there are."""
    first: dict[str, int] = {}
    for index, record in enumerate(tulu.records(0, len(tulu))):
        if "numinamath" in (record.get("source") or ""):
            first.setdefault(record["problem"].strip(), index)
    frame = sorted(
        index
        for text, index in first.items()
        if len(text.split()) >= SHORTEST and len(text) <= LONGEST
    )
    return sorted(random.Random(SEED).sample(frame, PSEUDO_ITEMS)), len(frame)


def search_dolci(
    corpus: CorpusFile, questions: list[str], vectors: np.ndarray, shards: Path, saved: Path
) -> tuple[dict, CharacterTfidf]:
    """Every search's candidates for every question, resuming from what is saved."""
    saved.mkdir(parents=True, exist_ok=True)
    weights = saved / "idf.npy"
    if not weights.exists():
        sample = random.Random(SEED).sample(range(len(corpus)), 50_000)
        np.save(weights, CharacterTfidf.fit(list(corpus.questions(sample).values())).idf)
    tfidf = CharacterTfidf(np.load(weights))
    if not (saved / "cosine.npz").exists():
        save_best(cosine_candidates(shards, vectors), saved / "cosine.npz")
    if not all((saved / f"{name}.npz").exists() for name in SEARCHES):
        for name, best in lexical_candidates(corpus, questions, tfidf).items():
            save_best(best, saved / f"{name}.npz")
    return {name: load_best(saved / f"{name}.npz") for name in SEARCHES}, tfidf


def read_embeddings(shards: Path, documents: Sequence[int]) -> dict[int, np.ndarray]:
    """The cached vectors of some documents, without loading the rest."""
    paths = sorted(shards.glob("[0-9]*.npy"))
    if not paths:
        raise MissingDataError(f"{shards} holds no embeddings")
    maps = [np.load(path, mmap_mode="r") for path in paths]
    size = len(maps[0])
    return {
        d: np.asarray(maps[d // size][d % size], dtype=np.float32) for d in sorted(set(documents))
    }


# Cosine, coverage and fuzz.ratio from which a candidate counts as near or middling.
# TF-IDF proposes candidates but sets no stratum: on formula-heavy questions it is high
# for unrelated pairs, which share the same LaTeX commands.
NEAR = {"cosine": 0.90, "coverage": 0.60, "fuzz": 80.0}
MIDDLE = {"cosine": 0.80, "coverage": 0.35, "fuzz": 70.0}


def stratum_of(scores: Mapping[str, float]) -> str:
    """How close a candidate is, and which kind of similarity says so.

    `contained` candidates hold most of the question but read differently as a whole,
    as a question inside a longer prompt does.
    """
    near = {name for name, bar in NEAR.items() if scores[name] >= bar}
    if "cosine" in near:
        return "near_both" if len(near) > 1 else "near_cosine"
    if near:
        return "contained" if "coverage" in near else "near_fuzz"
    return "middle" if any(scores[name] >= bar for name, bar in MIDDLE.items()) else "far"


def duplicate_pool(
    questions: list[str],
    found: Mapping[str, Any],
    corpus: CorpusFile,
    tfidf: CharacterTfidf,
    vectors: np.ndarray,
    shards: Path,
) -> tuple[list[dict], list[dict]]:
    """Each retriever's best edited candidate per question, and near-verbatim ones.

    A retriever proposes its highest-ranked document that is not near-verbatim. The
    same text proposed twice is one candidate with two retrievers.
    """
    texts = corpus.questions([int(d) for best in found.values() for d in best.documents.flat])
    pool, verbatim = [], []
    for row, question in enumerate(questions):
        # A score of zero means nothing in common, so such a document is no proposal.
        ranked = {
            name: found[name].documents[row][found[name].scores[row] > 0].tolist()
            for name in SEARCHES
        }
        ratio = {d: fuzz_ratio(question, texts[d]) for ds in ranked.values() for d in ds}
        ranked["fuzz"] = sorted(ratio, key=lambda d: (-ratio[d], d))
        proposed: dict[str, dict] = {}
        for name in RETRIEVERS:
            for d in ranked[name]:
                if ratio[d] >= NEAR_VERBATIM:
                    continue
                entry = proposed.setdefault(texts[d], {"document": d, "proposed_by": []})
                entry["proposed_by"].append(name)
                entry["fuzz"] = ratio[d]
                break
        for text, entry in proposed.items():
            pool.append({"row": row, "a": question, "b": text, **entry})
        if ratio[ranked["fuzz"][0]] >= NEAR_VERBATIM:
            d = ranked["fuzz"][0]
            verbatim.append(
                {"row": row, "a": question, "b": texts[d], "document": d, "fuzz": ratio[d]}
            )
    embedded = read_embeddings(shards, [c["document"] for c in pool + verbatim])
    pairs = pool + verbatim
    left, right = tfidf([c["a"] for c in pairs]), tfidf([c["b"] for c in pairs])
    characters = np.asarray(left.multiply(right).sum(axis=1)).ravel()
    for candidate, similarity in zip(pairs, characters, strict=True):
        candidate["scores"] = {
            "cosine": round(float(embedded[candidate["document"]] @ vectors[candidate["row"]]), 4),
            "coverage": round(coverage(candidate["a"], candidate["b"]), 4),
            "tfidf": round(float(similarity), 4),
            "fuzz": round(candidate.pop("fuzz"), 2),
        }
    return pool, verbatim


def duplicate_pairs(paths: ProjectPaths, corpus: CorpusFile, shards: Path, saved: Path):
    tulu = CorpusFile.index(paths.corpora / TULU.filename)
    chosen, frame = pseudo_benchmark(tulu)
    by_index = tulu.questions(chosen)
    questions = [by_index[i] for i in chosen]
    embedded = read_embeddings(paths.work / "embeddings" / TULU_EMBEDDINGS, chosen)
    vectors = np.stack([embedded[i] for i in chosen])
    found, tfidf = search_dolci(corpus, questions, vectors, shards, saved)
    pool, verbatim = duplicate_pool(questions, found, corpus, tfidf, vectors, shards)

    readable = [c for c in pool if len(c["b"]) <= LONGEST_DOCUMENT]
    strata: dict[str, list[dict]] = {name: [] for name in DUPLICATE_DRAWS}
    for candidate in readable:
        strata[stratum_of(candidate["scores"])].append(candidate)
    rng, pairs, sizes = random.Random(SEED), [], {}
    for name, members in strata.items():
        drawn = rng.sample(members, min(DUPLICATE_DRAWS[name], len(members)))
        sizes[name] = {"population": len(members), "drawn": len(drawn)}
        for candidate in drawn:
            pairs.append(
                candidate
                | {"set": "duplicate", "stratum": name, "inclusion": len(drawn) / len(members)}
            )
    # Texts that differ in spacing and punctuation at most, so the right label is known.
    letters = re.compile(r"[\W_]+")
    known = [c for c in verbatim if letters.sub("", c["a"]) == letters.sub("", c["b"])]
    for candidate in rng.sample(known, ATTENTION_CHECKS):
        pairs.append(candidate | {"set": "attention", "stratum": "attention", "inclusion": None})
    for candidate in pairs:
        candidate["item"] = f"tulu_{chosen[candidate.pop('row')]}"
    return pairs, {
        "source_questions": frame,
        "sampled_questions": PSEUDO_ITEMS,
        "candidates": len(pool),
        "candidates_too_long": len(pool) - len(readable),
        "questions_with_near_verbatim_copy": len(verbatim),
        "strata": sizes,
        "near": NEAR,
        "middle": MIDDLE,
    }


# ------------------------------------------------------------- published labels


def published_pairs(paths: ProjectPaths) -> list[dict]:
    """A stratified sample of pairs that others have labelled already."""
    cells = defaultdict(list)
    for pair in labelled_pairs.load(paths.benchmarks):
        close = fuzz_ratio(pair.question, pair.document) >= NEAR_VERBATIM
        cells[pair.label, close].append(pair)
    rng, pairs = random.Random(SEED), []
    for (label, close), count in PUBLISHED_DRAWS.items():
        members = cells[label, close]
        for pair in rng.sample(members, count):
            pairs.append(
                {
                    "set": "published",
                    "item": pair.benchmark_id,
                    "document": pair.id,
                    "stratum": f"{label}{'_near_verbatim' if close else ''}",
                    "inclusion": count / len(members),
                    "proposed_by": [],
                    "published_label": pair.label,
                    "a": pair.question,
                    "b": pair.document,
                }
            )
    return pairs


# ----------------------------------------------------------------------- build


def deal(pairs: Sequence[dict], batches: int, rng: random.Random) -> list[list[dict]]:
    """Split pairs into batches that are each a random sample of every stratum.

    Dealing each shuffled stratum round the batches gives every batch its share, so
    the first few batches are a smaller sample of the same design. The candidates of
    one contest problem stay together, since a verdict on it needs them all.
    """
    dealt: list[list[dict]] = [[] for _ in range(batches)]
    strata: dict[tuple[str, str], dict[str, list[dict]]] = {}
    for number, pair in enumerate(pairs):
        whole_item = pair["set"] in ("past", "control")
        unit = pair["item"] if whole_item else str(number)
        units = strata.setdefault((pair["set"], pair["stratum"]), {})
        units.setdefault(unit, []).append(pair)
    turn = 0
    for units in strata.values():
        order = list(units.values())
        rng.shuffle(order)
        for unit in order:
            dealt[turn % batches].extend(unit)
            turn += 1
    for batch in dealt:
        rng.shuffle(batch)
    return dealt


def page(pairs: Sequence[dict], build: str, tool: Path) -> str:
    """The labelling page as one file, with the pairs, KaTeX and its fonts inside."""

    def font(match: re.Match) -> str:
        data = base64.b64encode((tool / "katex" / "fonts" / match[1]).read_bytes()).decode()
        return f'src:url(data:font/woff2;base64,{data}) format("woff2")'

    styles = (tool / "katex" / "katex.min.css").read_text(encoding="utf-8")
    styles, fonts = re.subn(r"src:url\(fonts/([\w-]+\.woff2)\)[^;}]*", font, styles)
    if not fonts or "url(fonts/" in styles:
        raise AnnotationError("the KaTeX stylesheet does not have the expected font rules")
    data = json.dumps({"build": build, "pairs": pairs}, ensure_ascii=False)
    # Inside a script element only "<" can end the data early.
    fields = {
        "__KATEX_LICENSE__": (tool / "katex" / "LICENSE").read_text(encoding="utf-8"),
        "__KATEX_CSS__": styles,
        "__KATEX_JS__": (tool / "katex" / "katex.min.js").read_text(encoding="utf-8"),
        "__DATA__": data.replace("<", "\\u003c"),
    }
    template = (tool / "template.html").read_text(encoding="utf-8")
    return re.sub("|".join(fields), lambda m: fields[m[0]], template)


def publish(pairs: Sequence[dict], header: dict, directory: Path) -> dict:
    """Shuffle, name and write the pairs. Returns the key's header."""
    rng = random.Random(SEED)
    batches = deal(pairs, BATCHES, rng)
    # Drawn at random rather than derived from the text, so an id says nothing.
    numbers = rng.sample(range(16**6), len(pairs))
    blind, key = [], []
    for number, batch in enumerate(batches, start=1):
        for pair in batch:
            name = f"p{numbers.pop():06x}"
            blind.append({"id": name, "batch": number, "a": pair["a"], "b": pair["b"]})
            hidden = {k: v for k, v in pair.items() if k not in ("a", "b")}
            key.append({"id": name, "batch": number, **hidden})
    build = hashlib.sha256(json.dumps(blind).encode()).hexdigest()[:12]
    html = page(blind, build, directory / "tool")
    header = {"notice": KEY_NOTICE, "build": build, "seed": SEED, "batches": BATCHES, **header}
    write_jsonl(blind, directory / "pairs.jsonl", ensure_ascii=False)
    write_jsonl([header, *key], directory / "key.jsonl")
    (directory / "annotate.html").write_text(html, encoding="utf-8", newline="\n")
    return header


def build(root: Path, saved: Path | None = None) -> dict:
    """Make the annotation set. Needs both corpora, their embeddings and the scans."""
    paths = ProjectPaths.at(root)
    saved = saved or paths.work / "annotation"
    corpus = CorpusFile.index(paths.corpora / DOLCI.filename)
    shards = paths.work / "embeddings" / DOLCI_EMBEDDINGS
    duplicates, frame = duplicate_pairs(paths, corpus, shards, saved)
    contests, decisions = contest_pairs(Study(paths), corpus, shards)
    pairs = contests + duplicates + published_pairs(paths)

    unscored = [p for p in pairs if "scores" not in p]
    encoder = Encoder(batch_size=16)
    left = encoder.encode([p["a"] for p in unscored])
    right = encoder.encode([p["b"] for p in unscored])
    for pair, cosine in zip(unscored, (left * right).sum(axis=1), strict=True):
        pair["scores"] = {
            "cosine": round(float(cosine), 4),
            "coverage": round(coverage(pair["a"], pair["b"]), 4),
            "fuzz": round(fuzz_ratio(pair["a"], pair["b"]), 2),
        }
    for pair in pairs:
        pair["flags"] = pair_decisions(pair["a"], pair["b"], pair["scores"]["cosine"])
    header = {"filters": list(FILTERS), "duplicates": frame, "contest_items": decisions}
    return publish(pairs, header, paths.data.parent / "annotation")


# ---------------------------------------------------------------- reading labels


def load_key(directory: Path) -> tuple[dict, dict[str, dict]]:
    path = directory / "key.jsonl"
    if not path.exists():
        raise MissingDataError(f"{path} is missing")
    header, *rows = read_jsonl(path)
    return header, {row["id"]: row for row in rows}


def _rows(path: Path, needed: Iterable[str]) -> list[dict[str, str]]:
    with open(path, encoding="utf-8-sig", newline="") as lines:
        # Excel saves with semicolons where the comma is the decimal mark.
        header = lines.readline()
        lines.seek(0)
        separator = ";" if header.count(";") > header.count(",") else ","
        reader = csv.DictReader(lines, delimiter=separator)
        missing = set(needed) - set(reader.fieldnames or ())
        if missing:
            raise AnnotationError(f"{path.name} has no column {', '.join(sorted(missing))}")
        return list(reader)


def _labels(path: Path, rows: list[dict], known: Iterable[str], expected: set[str]):
    """Label by pair, for exactly the expected pairs."""
    known, labels = set(known), {}
    for row in rows:
        name, label = row["pair_id"], (row["label"] or "").strip().lower()
        if name not in known:
            raise AnnotationError(f"{path.name} labels {name}, which is not a pair of this set")
        if name in labels:
            raise AnnotationError(f"{path.name} labels {name} twice")
        if label not in LABELS:
            raise AnnotationError(f"{path.name} gives {name} the label {label!r}")
        labels[name] = label
    absent = sorted(expected - labels.keys())
    if absent:
        raise AnnotationError(
            f"{path.name} has no label for {len(absent)} pairs, {', '.join(absent[:5])} among "
            "them; to stop early, name the batches both annotators finished with --batches"
        )
    return {name: labels[name] for name in sorted(expected)}


def load_annotator(path: Path, header: dict, key: Mapping[str, dict], expected: set[str]) -> dict:
    """One annotator's export, checked against the key."""
    rows = _rows(path, ("pair_id", "label", "note", "seconds", "annotator", "build"))
    if {row["build"] for row in rows} != {header["build"]}:
        raise AnnotationError(f"{path.name} was not made with this version of the pairs")
    names = {row["annotator"].strip().lower() for row in rows}
    if len(names) != 1 or "" in names:
        raise AnnotationError(f"{path.name} should hold the labels of one annotator")
    labels = _labels(path, rows, key, expected)
    return {
        "annotator": names.pop(),
        "labels": labels,
        "notes": {row["pair_id"]: row["note"] for row in rows},
        "seconds": {row["pair_id"]: float(row["seconds"]) for row in rows},
    }


# -------------------------------------------------------------------- agreement


def cohen_kappa(first: Sequence[str], second: Sequence[str]) -> float | None:
    """Agreement beyond chance, or None when chance alone gives full agreement."""
    n = len(first)
    observed = sum(a == b for a, b in zip(first, second, strict=True)) / n
    one, two = Counter(first), Counter(second)
    chance = sum(one[label] * two[label] for label in one) / n**2
    return None if chance == 1 else (observed - chance) / (1 - chance)


def agreement(first: Mapping[str, str], second: Mapping[str, str], pairs: Iterable[str]) -> dict:
    pairs = sorted(pairs)
    one, two = [first[p] for p in pairs], [second[p] for p in pairs]
    same = [[label == "same" for label in labels] for labels in (one, two)]
    crossed = Counter(zip(one, two, strict=True))
    return {
        "pairs": len(pairs),
        "agree": rate(sum(a == b for a, b in zip(one, two, strict=True)), len(pairs)),
        "kappa": cohen_kappa(one, two) if pairs else None,
        "kappa_same_or_not": cohen_kappa(*same) if pairs else None,
        "table": {a: {b: crossed[a, b] for b in LABELS} for a in LABELS},
    }


def rate(count: int, total: int) -> dict:
    """A proportion with its exact interval; an empty one says so rather than reading 0."""
    if total == 0:
        return {"flagged": 0, "n": 0, "pct": None, "ci": None}
    return rate_with_interval(count, total)


# --------------------------------------------------- earlier contests (question A)


def verdicts(key: Mapping[str, dict], final: Mapping[str, str], group: str) -> dict[str, dict]:
    """What the labels say of each contest problem.

    One candidate that is the same problem makes it contaminated. With none, a
    candidate nobody could decide leaves it unresolved, and otherwise it is clean.
    """
    labels: dict[str, set[str]] = defaultdict(set)
    for name, label in final.items():
        if key[name]["set"] == group:
            labels[key[name]["item"]].add(label)
    return {
        item: {
            "verdict": "contaminated"
            if "same" in found
            else "unresolved"
            if "unsure" in found
            else "clean",
            "altered": "altered" in found,
        }
        for item, found in labels.items()
    }


def past_against_controls(header: dict, key: Mapping[str, dict], final: Mapping[str, str]) -> dict:
    items = header["contest_items"]
    past, shown = verdicts(key, final, "past"), verdicts(key, final, "control")
    controls = [i for i, item in items.items() if item["group"] == "control"]
    status = {
        name: [i for i, v in past.items() if v["verdict"] == name]
        for name in ("clean", "contaminated", "unresolved")
    }
    unaltered = [i for i in status["clean"] if not past[i]["altered"]]
    sizes = {s: sum(items[i]["series"] == s for i in controls) for s in SERIES}
    weights = [size / len(controls) for size in sizes.values()]

    def flagged(members: Sequence[str], name: str) -> dict:
        return rate(sum(items[i]["flags"][name] for i in members), len(members))

    def cells(members: Sequence[str], name: str) -> list[list[int]]:
        return [
            [int(items[i]["flags"][name]) for i in members if items[i]["series"] == s]
            for s in SERIES
        ]

    filters = {}
    for name in header["filters"]:
        clean, control = cells(status["clean"], name), cells(controls, name)
        hits = [i for i in past if items[i]["flags"][name]]
        filters[name] = {
            "clean_past": flagged(status["clean"], name),
            "clean_past_without_altered": flagged(unaltered, name),
            "clean_or_unresolved_past": flagged(status["clean"] + status["unresolved"], name),
            "controls": flagged(controls, name),
            # Weighted by series as in the matched comparison; needs every series.
            "matched": matched_comparison(clean, control, weights)
            if all(clean) and all(control)
            else None,
            "contaminated_past": flagged(status["contaminated"], name),
            "flagged_past": {
                "n": len(hits),
                **Counter(past[i]["verdict"] for i in hits),
            },
        }
    return {
        "past_items": len(past),
        "verdicts": {name: len(members) for name, members in status.items()},
        "clean_with_altered_candidate": len(status["clean"]) - len(unaltered),
        "contaminated_items": sorted(status["contaminated"]),
        "control_items_read": len(shown),
        # Each of these breaks the temporal assumption and needs a look.
        "controls_found_in_corpus": sorted(
            i for i, v in shown.items() if v["verdict"] == "contaminated"
        ),
        "controls_unresolved": sorted(i for i, v in shown.items() if v["verdict"] == "unresolved"),
        "filters": filters,
    }


# --------------------------------------------------- edited duplicates (question B)


def weighted_share(
    strata: Sequence[tuple[float, Sequence[tuple[bool, bool]]]],
) -> float | None:
    """The share of hits among counted pairs, each stratum scaled to its population.

    Every pair is (counted, hit), and a stratum's weight is population over sample.
    """
    counted = sum(weight * sum(c for c, _ in pairs) for weight, pairs in strata)
    hits = sum(weight * sum(c and h for c, h in pairs) for weight, pairs in strata)
    return hits / counted if counted else None


def weighted_rate_with_interval(strata, resamples: int = 2_000) -> dict:
    """`weighted_share` with a bootstrap over the pairs of each stratum."""
    value = weighted_share(strata)
    if value is None:
        return {"pct": None, "ci": None}
    rng, draws = random.Random(SEED), []
    for _ in range(resamples):
        drawn = [(w, rng.choices(pairs, k=len(pairs))) for w, pairs in strata if pairs]
        share = weighted_share(drawn)
        if share is not None:
            draws.append(100 * share)
    return {"pct": 100 * value, "ci": list(central_interval(draws))}


def edited_duplicates(header: dict, key: Mapping[str, dict], final: Mapping[str, str]) -> dict:
    populations = {s: v["population"] for s, v in header["duplicates"]["strata"].items()}
    members: dict[str, list[str]] = {s: [] for s in populations}
    for name in final:
        if key[name]["set"] == "duplicate":
            members[key[name]["stratum"]].append(name)
    everything = [n for names in members.values() for n in names]

    def weighted(label: str, name: str | None, leave_out: Sequence[str] = ()) -> dict:
        return weighted_rate_with_interval(
            [
                (
                    populations[s] / len(names),
                    [
                        (True, final[n] == label)
                        if name is None
                        else (final[n] == label, key[n]["flags"][name])
                        for n in names
                    ],
                )
                for s, names in members.items()
                if names and s not in leave_out
            ]
        )

    def share(names: Sequence[str], name: str) -> dict:
        return rate(sum(key[n]["flags"][name] for n in names), len(names))

    chosen = {label: [n for n in everything if final[n] == label] for label in LABELS}
    return {
        "pairs": len(everything),
        "labels": {label: len(names) for label, names in chosen.items()},
        "strata": {
            s: {
                "population": populations[s],
                "labelled": len(names),
                **Counter(final[n] for n in names),
            }
            for s, names in members.items()
        },
        # A stratum with candidates and no labelled pair is missing from the weighted rates.
        "strata_not_covered": [s for s, names in members.items() if populations[s] and not names],
        "share_same_weighted": weighted("same", None),
        "note": (
            f"Pairs with fuzz.ratio of {NEAR_VERBATIM:.0f} or more were left out, so "
            f"{OPENTHOUGHTS_114K.name} cannot flag any of these by construction."
        ),
        "filters": {
            name: {
                "recall": share(chosen["same"], name),
                "recall_weighted": weighted("same", name),
                # One duplicate among the many far candidates would outweigh all the others.
                "recall_weighted_without_far": weighted("same", name, leave_out=("far",)),
                # Pairs a retriever supplies favour the filters that resemble it.
                "recall_by_retriever": {
                    r: share([n for n in chosen["same"] if r in key[n]["proposed_by"]], name)
                    for r in RETRIEVERS
                },
                "recall_not_proposed_by_cosine": share(
                    [n for n in chosen["same"] if "cosine" not in key[n]["proposed_by"]], name
                ),
                "flags_on_altered": share(chosen["altered"], name),
                "flags_on_altered_weighted": weighted("altered", name),
                "flags_on_different": share(chosen["different"], name),
                "flags_on_different_weighted": weighted("different", name),
            }
            for name in header["filters"]
        },
    }


# ---------------------------------------------------- published labels (question C)


def against_published(key: Mapping[str, dict], final: Mapping[str, str]) -> dict:
    theirs = {
        n: PUBLISHED_MEANING[key[n]["published_label"]]
        for n in final
        if key[n]["set"] == "published"
    }
    result = agreement(final, theirs, theirs)
    decided = [n for n in theirs if "unsure" not in (theirs[n], final[n])]
    result["both_decided"] = agreement(final, theirs, decided)
    result["disagreements"] = [
        {"id": n, "ours": final[n], "published": key[n]["published_label"]}
        for n in sorted(theirs)
        if final[n] != theirs[n]
    ]
    return result


# --------------------------------------------------------------------- analysis


def write_disagreements(
    directory: Path, path: Path, first: dict, second: dict, pairs: Sequence[str]
) -> None:
    """The pairs to settle, with an empty label column for the outcome."""
    texts = {row["id"]: row for row in read_jsonl(directory / "pairs.jsonl")}
    with open(path, "w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(
            ["pair_id", "label", "label_1", "label_2", "note_1", "note_2", "benchmark", "training"]
        )
        for name in pairs:
            writer.writerow(
                [name, ""]
                + [who["labels"][name] for who in (first, second)]
                + [who["notes"].get(name, "") for who in (first, second)]
                + [texts[name]["a"], texts[name]["b"]]
            )


def analyse(
    directory: Path,
    first: Path,
    second: Path,
    adjudicated: Path | None = None,
    batches: Sequence[int] | None = None,
) -> dict:
    """Agreement, and once every disagreement is settled, the three results.

    Until then the result holds agreement only, and the disagreements are written
    beside the first CSV. `batches` names the batches both annotators finished.
    """
    header, key = load_key(directory)
    wanted = set(batches or range(1, header["batches"] + 1))
    if not wanted <= set(range(1, header["batches"] + 1)):
        raise AnnotationError(f"there are only batches 1 to {header['batches']}")
    expected = {name for name, row in key.items() if row["batch"] in wanted}
    one, two = (load_annotator(path, header, key, expected) for path in (first, second))
    if one["annotator"] == two["annotator"]:
        raise AnnotationError(f"both files hold the labels of {one['annotator']}")

    by_set = defaultdict(set)
    for name in expected:
        by_set[key[name]["set"]].add(name)
    result: dict[str, Any] = {
        "build": header["build"],
        "batches": sorted(wanted),
        "pairs": len(expected),
        "agreement": {
            "all": agreement(one["labels"], two["labels"], expected),
            **{s: agreement(one["labels"], two["labels"], names) for s, names in by_set.items()},
        },
        "attention_checks_passed": [
            rate(
                sum(who["labels"][n] == "same" for n in by_set["attention"]),
                len(by_set["attention"]),
            )
            for who in (one, two)
        ],
        "median_seconds": [median(who["seconds"][n] for n in expected) for who in (one, two)],
    }
    disputed = sorted(n for n in expected if one["labels"][n] != two["labels"][n])
    result["disagreements"] = len(disputed)
    final = dict(one["labels"])
    if disputed:
        if adjudicated is None:
            path = first.with_name("disagreements.csv")
            if path.exists():
                raise AnnotationError(f"{path} exists and may hold settled labels; move it first")
            write_disagreements(directory, path, one, two, disputed)
            result["waiting_for"] = str(path)
            return result
        rows = _rows(adjudicated, ("pair_id", "label"))
        final |= _labels(adjudicated, rows, disputed, set(disputed))
    elif adjudicated is not None:
        raise AnnotationError("the annotators agree on every pair, so nothing was adjudicated")
    return result | {
        "past": past_against_controls(header, key, final),
        "duplicates": edited_duplicates(header, key, final),
        "published": against_published(key, final),
    }


def describe(result: dict) -> list[str]:
    """The result as a few lines of text, for a terminal."""

    def cell(r: dict) -> str:
        if r["pct"] is None:
            return "no pairs"
        count = f"{r['flagged']}/{r['n']} = " if "n" in r else ""
        return f"{count}{r['pct']:.1f}% [{r['ci'][0]:.1f}, {r['ci'][1]:.1f}]"

    def kappa(value: float | None) -> str:
        return "undefined" if value is None else f"{value:.2f}"

    lines = [f"{result['pairs']} pairs in batches {result['batches']}"]
    for name, row in result["agreement"].items():
        lines.append(f"agreement {name:10s} {cell(row['agree'])}, kappa {kappa(row['kappa'])}")
    if "waiting_for" in result:
        lines.append(f"{result['disagreements']} disagreements to settle in the label column of")
        lines.append(result["waiting_for"])
        return lines
    past, duplicates = result["past"], result["duplicates"]
    lines.append(f"earlier contest problems {past['verdicts']}")
    lines.append(f"2026 problems found in the corpus {past['controls_found_in_corpus']}")
    for name, row in past["filters"].items():
        lines.append(f"  {name:26s} clean {cell(row['clean_past'])}")
        lines.append(f"  {'':26s} 2026  {cell(row['controls'])}")
    lines.append(f"duplicate candidates {duplicates['labels']}")
    for name, row in duplicates["filters"].items():
        lines.append(f"  {name:26s} recall {cell(row['recall'])}")
        lines.append(f"  {'':26s} weighted {cell(row['recall_weighted'])}")
        lines.append(f"  {'':26s} altered {cell(row['flags_on_altered'])}")
    lines.append(duplicates["note"])
    published = result["published"]
    lines.append(f"published labels {cell(published['agree'])}, kappa {kappa(published['kappa'])}")
    return lines


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m contamination_audit.annotation")
    parser.add_argument("--root", type=Path, default=Path("."))
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("build", help="make the pairs, the page and the key")
    make.add_argument("--saved", type=Path, help="where slow steps are kept, work/annotation")
    make.add_argument("--replace", action="store_true", help="overwrite an existing set")
    read = commands.add_parser("analyse", help="agreement, then results")
    read.add_argument("first", type=Path)
    read.add_argument("second", type=Path)
    read.add_argument("--adjudicated", type=Path)
    read.add_argument("--batches", type=int, nargs="+", help="finished by both, if not all")
    options = parser.parse_args(arguments)
    directory = options.root / "annotation"
    try:
        if options.command == "build":
            # Rebuilding renames every pair, which would orphan labels already given.
            if (directory / "key.jsonl").exists() and not options.replace:
                raise AnnotationError(f"{directory} already holds a set; pass --replace to remake")
            header = build(options.root, options.saved)
            print(json.dumps(header["duplicates"], indent=1))
            return 0
        result = analyse(
            directory, options.first, options.second, options.adjudicated, options.batches
        )
    except (AnnotationError, MissingDataError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print("\n".join(describe(result)))
    if "waiting_for" not in result:
        write_json(result, options.root / "results" / "paper" / "annotation.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
