"""Candidate training questions for the human annotation set.

`annotation` asks two people whether real pairs of questions are the same problem.
This module finds the pairs. Three retrievers search all of Dolci for each question:
cosine similarity of the paper's encoder, coverage of the question's word 5-grams, and
TF-IDF over character 4-grams. A fourth ranks everything those three found by
`fuzz.ratio`, which is too slow to run against the whole corpus. They are deliberately
different, since pairs supplied by one retriever favour the filters that resemble it.

The corpus is streamed rather than loaded, and every slow step is saved as it ends.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np

RETRIEVERS = ("cosine", "coverage", "tfidf", "fuzz")
SEARCHES = ("cosine", "coverage", "tfidf")  # the ones that read the whole corpus
# Per question and search. Deep enough to skip near-verbatim candidates and to give
# fuzz.ratio a pool to rank.
KEPT = 40
COVERAGE_N = 5
TASK_DOCUMENTS = 10_000
PROCESSES = 5
LONGEST_READ = 20_000  # characters of a document the character n-grams look at

_SPACING = re.compile(
    r"\\(?:left|right|displaystyle|quad|qquad|,|;|!|:|\(|\)|\[|\])(?![a-z])|\$|~|\\ "
)
_TOKEN = re.compile(r"\\[a-z]+|[^\W\d_]+|\d+|[^\s\w]")


def normalised_tokens(text: str) -> list[str]:
    """Words, numbers, commands and symbols, without LaTeX delimiters and spacing.

    Two typesettings of one problem should read alike here, unlike in the filters.
    """
    text = _SPACING.sub(" ", text.lower())
    return _TOKEN.findall(re.sub(r"\\[dt]frac", r"\\frac", text))


def word_ngrams(text: str, n: int = COVERAGE_N) -> set[tuple[str, ...]]:
    tokens = normalised_tokens(text)
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def coverage(item: str, document: str) -> float:
    """The share of the item's normalised word 5-grams that the document contains."""
    grams = word_ngrams(item)
    return len(grams & word_ngrams(document)) / len(grams) if grams else 0.0


@dataclass(frozen=True)
class CorpusFile:
    """Random access to the questions of a corpus file, by document number."""

    path: Path
    offsets: np.ndarray  # byte offset of each line

    @classmethod
    def index(cls, path: Path) -> CorpusFile:
        offsets, position = [], 0
        with open(path, "rb") as lines:
            for line in lines:
                if line.strip():
                    offsets.append(position)
                position += len(line)
        return cls(path, np.array(offsets, dtype=np.int64))

    def __len__(self) -> int:
        return len(self.offsets)

    def records(self, start: int, count: int) -> Iterator[dict]:
        with open(self.path, "rb") as lines:
            lines.seek(int(self.offsets[start]))
            for _ in range(min(count, len(self) - start)):
                yield json.loads(lines.readline())

    def questions(self, documents: Sequence[int]) -> dict[int, str]:
        found = {}
        with open(self.path, "rb") as lines:
            for document in sorted(set(documents)):
                lines.seek(int(self.offsets[document]))
                found[document] = json.loads(lines.readline())["problem"]
        return found


class Best:
    """The best `KEPT` documents of each question, merged block by block."""

    def __init__(self, questions: int, kept: int = KEPT) -> None:
        self.scores = np.full((questions, kept), -np.inf, dtype=np.float32)
        self.documents = np.full((questions, kept), -1, dtype=np.int64)

    def add(self, scores: np.ndarray, documents: np.ndarray) -> None:
        """Merge rows of candidates, one row per question."""
        kept = self.scores.shape[1]
        scores = np.concatenate([self.scores, scores], axis=1)
        documents = np.concatenate([self.documents, documents], axis=1)
        # Ties go to the earlier document, so the result ignores how work was split.
        order = np.lexsort((documents, -scores), axis=1)[:, :kept]
        self.scores = np.take_along_axis(scores, order, axis=1)
        self.documents = np.take_along_axis(documents, order, axis=1)


def best_of_block(similarity: np.ndarray, start: int, kept: int = KEPT):
    """Each question's best documents in a (questions, documents) block."""
    kept = min(kept, similarity.shape[1])
    top = np.argpartition(-similarity, kept - 1, axis=1)[:, :kept]
    scores = np.take_along_axis(similarity, top, axis=1)
    return scores.astype(np.float32), start + top


def cosine_candidates(shards: Path, vectors: np.ndarray, block: int = 20_000) -> Best:
    """Top documents by cosine, reading the half-precision cache a block at a time."""
    best, start = Best(len(vectors)), 0
    for path in sorted(shards.glob("[0-9]*.npy")):
        shard = np.load(path, mmap_mode="r")
        for low in range(0, len(shard), block):
            similarity = vectors @ np.asarray(shard[low : low + block], dtype=np.float32).T
            best.add(*best_of_block(similarity, start + low))
        start += len(shard)
    return best


def _vectorizer():
    from sklearn.feature_extraction.text import HashingVectorizer

    return HashingVectorizer(
        analyzer="char_wb",
        ngram_range=(4, 4),
        n_features=2**20,
        alternate_sign=False,
        norm=None,
        lowercase=False,
        dtype=np.float32,
    )


def _characters(texts: Sequence[str]):
    return _vectorizer().transform([" ".join(normalised_tokens(t[:LONGEST_READ])) for t in texts])


@dataclass(frozen=True)
class CharacterTfidf:
    """Character 4-gram TF-IDF, its document frequencies taken from a corpus sample."""

    idf: np.ndarray

    @classmethod
    def fit(cls, sample: Sequence[str]) -> CharacterTfidf:
        frequency = np.asarray((_characters(sample) > 0).sum(axis=0)).ravel()
        return cls((np.log((1 + len(sample)) / (1 + frequency)) + 1).astype(np.float32))

    def __call__(self, texts: Sequence[str]):
        from scipy.sparse import diags
        from sklearn.preprocessing import normalize

        counts = _characters(texts)
        counts.data = 1 + np.log(counts.data)
        return normalize(counts @ diags(self.idf)).astype(np.float32).tocsr()


_worker: dict = {}


def _prepare(corpus: CorpusFile, questions: list[str], tfidf: CharacterTfidf) -> None:
    from scipy.sparse import csr_matrix

    grams: dict[tuple[str, ...], int] = {}
    rows, columns, values = [], [], []
    for row, question in enumerate(questions):
        own = word_ngrams(question)
        for gram in own:
            rows.append(row)
            columns.append(grams.setdefault(gram, len(grams)))
            values.append(1 / len(own))
    shape = (len(questions), len(grams))
    _worker.update(
        corpus=corpus,
        tfidf=tfidf,
        grams=grams,
        weights=csr_matrix((np.array(values, np.float32), (rows, columns)), shape=shape),
        vectors=tfidf(questions),
    )


def _search_block(start: int) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    from scipy.sparse import csr_matrix

    texts = [r["problem"] for r in _worker["corpus"].records(start, TASK_DOCUMENTS)]
    grams = _worker["grams"]
    columns, ends = [], [0]
    for text in texts:
        columns.extend(grams[g] for g in word_ngrams(text) if g in grams)
        ends.append(len(columns))
    present = csr_matrix(
        (np.ones(len(columns), np.float32), columns, ends), shape=(len(texts), len(grams))
    )
    return {
        "coverage": best_of_block((_worker["weights"] @ present.T).toarray(), start),
        "tfidf": best_of_block((_worker["vectors"] @ _worker["tfidf"](texts).T).toarray(), start),
    }


def lexical_candidates(
    corpus: CorpusFile, questions: list[str], tfidf: CharacterTfidf
) -> dict[str, Best]:
    """One pass over the corpus for the two string searches."""
    best = {name: Best(len(questions)) for name in SEARCHES if name != "cosine"}
    starts = range(0, len(corpus), TASK_DOCUMENTS)
    with ProcessPoolExecutor(
        PROCESSES, initializer=_prepare, initargs=(corpus, questions, tfidf)
    ) as pool:
        for done, found in enumerate(pool.map(_search_block, starts), start=1):
            for name, block in found.items():
                best[name].add(*block)
            if done % 20 == 0:
                print(f"  searched {done} of {len(starts)} blocks", flush=True)
    return best


def save_best(best: Best, path: Path) -> None:
    np.savez(path, scores=best.scores, documents=best.documents)


def load_best(path: Path) -> Best:
    saved = np.load(path)
    best = Best(*saved["scores"].shape)
    best.scores, best.documents = saved["scores"], saved["documents"]
    return best
