"""Training and benchmark questions labelled as the same problem or not.

The labels come from Xin (arXiv 2610.21229), who drew pairs from sixteen
reinforcement-learning corpora and six benchmarks and reports two blind reviewers
per pair with a third pass over disagreements. It does not describe the
reviewers, so the paper here calls them reviewers and nothing more. The release is under the MIT
licence at github.com/ethxin0011/rlvr_data_contamination.

Up to two pairs were drawn from each cell of split, corpus, benchmark and score
stratum. The release does not list sampling weights, but it does include every
candidate pair, so the weight of a pair is the size of its cell over the number
drawn from it.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from ..errors import MissingDataError
from ..jsonio import read_jsonl, write_jsonl

UPSTREAM_COMMIT = "1136a49ac2b6214a977be1ce1b5095d83c87bda8"
FILENAME = "xin_labelled_pairs.jsonl"

SAME = "equivalent"
ALTERED = "changed_instance"
# Labels that say the training question is another problem. `uncertain` and
# `solution_exposure` say neither that nor that it is the same one.
DISTINCT = (ALTERED, "related_distinct", "unrelated")


@dataclass(frozen=True)
class LabelledPair:
    id: str
    corpus: str
    benchmark: str
    benchmark_id: str
    document: str
    question: str
    answer: str
    label: str
    first_label: str
    second_label: str
    weight: float


def build(upstream: Path, directory: Path) -> int:
    """Join the released labels to their texts and weights, from a checkout of the release."""
    import pandas as pd

    released = upstream / "Result"
    cell = ["split", "corpus", "benchmark", "stratum"]
    population = pd.read_parquet(released / "population_private.parquet")
    labels = pd.read_csv(released / "final_reference_labels.csv")
    sample = labels.merge(population, on="pair_id", how="left", validate="1:1")
    if sample.training_problem.isna().any():
        raise MissingDataError("some labelled pairs have no text in the release")
    size, drawn = population.groupby(cell).size(), sample.groupby(cell).size()
    if not (drawn == size.reindex(drawn.index).clip(upper=2)).all():
        raise MissingDataError("the sample does not follow the published two-per-cell design")
    return write_jsonl(
        (
            {
                "id": row.pair_id,
                "corpus": row.corpus,
                "benchmark": row.benchmark,
                "benchmark_id": row.bench_id,
                "document": row.training_problem,
                "question": row.benchmark_problem,
                "answer": "" if pd.isna(row.benchmark_answer) else str(row.benchmark_answer),
                "label": row.final_label,
                "first_label": row.label_r1,
                "second_label": row.label_r2,
                "weight": float(size[tuple(getattr(row, k) for k in cell)])
                / float(drawn[tuple(getattr(row, k) for k in cell)]),
            }
            for row in sample.sort_values("pair_id").itertuples()
        ),
        directory / FILENAME,
    )


def load(directory: Path) -> list[LabelledPair]:
    path = directory / FILENAME
    if not path.exists():
        raise MissingDataError(f"{path} is missing; see data/labelled_pairs.py for its source")
    pairs = [LabelledPair(**row) for row in read_jsonl(path)]
    repeated = [key for key, n in Counter(pair.id for pair in pairs).items() if n > 1]
    if repeated:
        raise MissingDataError(f"{path} repeats pairs {repeated[:3]}")
    if any(not math.isfinite(pair.weight) or pair.weight < 1 for pair in pairs):
        raise MissingDataError(f"{path} has a pair with an impossible weight")
    return pairs
