"""The annotation set's bookkeeping and analysis, on invented pairs and labels."""

import csv
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from contamination_audit import annotation
from contamination_audit.annotation import (
    FILTERS,
    AnnotationError,
    agreement,
    analyse,
    cohen_kappa,
    deal,
    load_key,
    main,
    pair_decisions,
    publish,
    stratum_of,
    weighted_rate_with_interval,
    weighted_share,
)
from contamination_audit.annotation_retrieval import (
    Best,
    CorpusFile,
    best_of_block,
    cosine_candidates,
    coverage,
)
from contamination_audit.jsonio import read_jsonl

TOOL = Path(__file__).resolve().parents[1] / "annotation" / "tool"
SERIES = ("aime", "hmmt_feb", "usamo")

# The label every invented pair deserves, by the text of its training side.
TRUTH = {"copy": "same", "edit": "altered", "other": "different"}


def flags(*names):
    return {name: name in names for name in FILTERS}


def pair(group, item, stratum, kind, fired=(), **more):
    return {
        "set": group,
        "item": item,
        "document": 0,
        "stratum": stratum,
        "inclusion": 1.0,
        "proposed_by": ["cosine"],
        "a": f"question {item} </script><b>",
        "b": f"{kind} {item}",
        "flags": flags(*fired),
        **more,
    }


def invented_set():
    """24 earlier problems, 12 controls, 48 duplicate candidates, 6 checks, 12 published."""
    pairs, contests = [], {}
    for n in range(24):
        item = f"past_{n}"
        # Problems 0 to 5 are in the corpus; s1 flags those and half of the others.
        fired = ["s1-8gram-word"] if n < 6 or n % 2 else []
        contests[item] = {
            "group": "past",
            "series": SERIES[n % 3],
            "shown": True,
            "flags": flags(*fired),
        }
        pairs.append(pair("past", item, "past", "other"))
        pairs.append(pair("past", item, "past", "copy" if n < 6 else "other"))
    for n in range(12):
        item = f"control_{n}"
        contests[item] = {
            "group": "control",
            "series": SERIES[n % 3],
            "shown": n < 6,
            "flags": flags(*["s1-8gram-word"] if n < 3 else []),
        }
        if n < 6:
            pairs.append(pair("control", item, "control", "other"))
    for n in range(24):  # near: all the same problem, cosine finds every second one
        fired = ["cosine-0.85", "pair"] if n % 2 else []
        pairs.append(pair("duplicate", f"near_{n}", "near", "copy", fired))
    for n in range(24):  # far: a quarter the same, never found, and a quarter altered
        kind = ("copy", "edit", "other", "other")[n % 4]
        fired = ["s1-8gram-word"] if kind == "edit" else []
        pairs.append(pair("duplicate", f"far_{n}", "far", kind, fired, proposed_by=["coverage"]))
    for n in range(6):
        pairs.append(pair("attention", f"check_{n}", "attention", "copy", inclusion=None))
    for n in range(12):
        label, kind = (("equivalent", "copy"), ("changed_instance", "edit"))[n % 2]
        pairs.append(pair("published", f"pub_{n}", label, kind, published_label=label))
    strata = {"near": {"population": 24, "drawn": 24}, "far": {"population": 240, "drawn": 24}}
    header = {
        "filters": list(FILTERS),
        "contest_items": contests,
        "duplicates": {"strata": strata},
    }
    return pairs, header


@pytest.fixture
def labelled(tmp_path):
    """A published set, and a function that writes one annotator's CSV."""
    directory = tmp_path / "annotation"
    shutil.copytree(TOOL, directory / "tool")
    header = publish(*invented_set(), directory)
    blind = read_jsonl(directory / "pairs.jsonl")

    def write(name, change=None, keep=lambda p: True, **columns):
        path = tmp_path / f"labels_{name}.csv"
        with open(path, "w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["pair_id", "label", "note", "seconds", "annotator", "build"])
            for p in filter(keep, blind):
                label = (change or {}).get(p["id"], TRUTH[p["b"].split()[0]])
                build = columns.get("build", header["build"])
                writer.writerow([p["id"], label, 'a "note", here', "4.5", name, build])
        return path

    return directory, blind, write


def test_kappa_matches_a_worked_example():
    # 20 and 15 agreements out of 50, with 25 and 30 yes votes: (0.7 - 0.5) / 0.5.
    first = ["yes"] * 25 + ["no"] * 25
    second = ["yes"] * 20 + ["no"] * 5 + ["yes"] * 10 + ["no"] * 15
    assert cohen_kappa(first, second) == pytest.approx(0.4)
    assert cohen_kappa(["yes"] * 3, ["yes"] * 3) is None


def test_agreement_tabulates_who_said_what():
    result = agreement({"p": "same", "q": "same"}, {"p": "same", "q": "altered"}, ["p", "q"])
    assert (result["agree"]["flagged"], result["agree"]["n"]) == (1, 2)
    assert result["table"]["same"] == {"same": 1, "altered": 1, "different": 0, "unsure": 0}


def test_every_batch_holds_each_stratum_and_whole_contest_items():
    import random

    pairs, _ = invented_set()
    batches = deal(pairs, 6, random.Random(0))
    assert sorted(p["b"] for b in batches for p in b) == sorted(p["b"] for p in pairs)
    assert max(map(len, batches)) - min(map(len, batches)) <= 6
    for batch in batches:
        assert sum(p["stratum"] == "near" for p in batch) == 4
        assert sum(p["stratum"] == "far" for p in batch) == 4
        assert sum(p["set"] == "attention" for p in batch) == 1
        past = [p["item"] for p in batch if p["set"] == "past"]
        assert len(past) == 8 and all(past.count(item) == 2 for item in past)


def test_the_blind_files_carry_nothing_but_text(labelled):
    directory, blind, _ = labelled
    assert all(set(p) == {"id", "batch", "a", "b"} for p in blind)
    html = (directory / "annotate.html").read_text(encoding="utf-8")
    for hidden in ("proposed_by", "contest_items", "published_label", "s1-8gram-word", "stratum"):
        assert hidden not in html
    # The questions hold a closing tag, which must not end the data early.
    assert "</script><b>" not in html
    assert "__DATA__" not in html and "https://" not in html.split('id="data">')[1][:2000]
    header, _ = load_key(directory)
    assert "DO NOT OPEN" in header["notice"]


def test_publishing_twice_gives_the_same_set(labelled, tmp_path):
    directory, _, _ = labelled
    again = tmp_path / "again"
    shutil.copytree(TOOL, again / "tool")
    publish(*invented_set(), again)
    for name in ("pairs.jsonl", "key.jsonl", "annotate.html"):
        assert (directory / name).read_bytes() == (again / name).read_bytes()


def test_results_from_full_agreement(labelled):
    directory, _, write = labelled
    result = analyse(directory, write("ann"), write("bo"))
    assert result["agreement"]["all"]["agree"]["pct"] == 100
    assert result["agreement"]["all"]["kappa"] == 1
    assert [r["pct"] for r in result["attention_checks_passed"]] == [100, 100]

    past = result["past"]
    assert past["verdicts"] == {"clean": 18, "contaminated": 6, "unresolved": 0}
    s1 = past["filters"]["s1-8gram-word"]
    assert (s1["clean_past"]["flagged"], s1["clean_past"]["n"]) == (9, 18)
    assert (s1["controls"]["flagged"], s1["controls"]["n"]) == (3, 12)
    assert s1["flagged_past"] == {"n": 15, "contaminated": 6, "clean": 9}
    assert s1["matched"]["excess_pp"]["value"] == pytest.approx(25)
    assert past["controls_found_in_corpus"] == []

    duplicates = result["duplicates"]
    assert duplicates["labels"] == {"same": 30, "altered": 6, "different": 12, "unsure": 0}
    cosine = duplicates["filters"]["cosine-0.85"]
    # 12 of 30 as labelled; each far pair stands for ten, so 12 of 24 + 60.
    assert cosine["recall"]["pct"] == pytest.approx(40)
    assert cosine["recall_weighted"]["pct"] == pytest.approx(100 * 12 / 84)
    assert cosine["recall_weighted_without_far"]["pct"] == pytest.approx(50)
    assert cosine["recall_not_proposed_by_cosine"]["n"] == 6
    assert duplicates["filters"]["s1-8gram-word"]["flags_on_altered"]["pct"] == 100
    assert duplicates["share_same_weighted"]["pct"] == pytest.approx(100 * 84 / 264)

    assert result["published"]["agree"]["pct"] == 100


def test_disagreements_wait_for_a_third_file(labelled):
    directory, blind, write = labelled
    disputed = next(p["id"] for p in blind if p["b"] == "copy past_0")
    first, second = write("ann"), write("bo", {disputed: "different"})
    waiting = analyse(directory, first, second)
    assert waiting["disagreements"] == 1
    assert "past" not in waiting and "duplicates" not in waiting

    path = Path(waiting["waiting_for"])
    with open(path, encoding="utf-8-sig", newline="") as lines:
        rows = list(csv.DictReader(lines))
    assert [(r["pair_id"], r["label_1"], r["label_2"]) for r in rows] == [
        (disputed, "same", "different")
    ]
    # The label column starts empty, and an unsettled file is not accepted.
    with pytest.raises(AnnotationError, match="label ''"):
        analyse(directory, first, second, path)
    # Running again must not wipe labels somebody may have filled in.
    with pytest.raises(AnnotationError, match="exists"):
        analyse(directory, first, second)

    # As Excel writes it in some locales.
    path.write_text(f"pair_id;label\n{disputed};different\n", encoding="utf-8-sig")
    settled = analyse(directory, first, second, path)
    assert settled["past"]["verdicts"]["contaminated"] == 5


def test_an_unsure_candidate_leaves_a_problem_unresolved(labelled):
    directory, blind, write = labelled
    change = {next(p["id"] for p in blind if p["b"] == "other past_9"): "unsure"}
    past = analyse(directory, write("ann", change), write("bo", change))["past"]
    assert past["verdicts"] == {"clean": 17, "contaminated": 6, "unresolved": 1}
    assert past["filters"]["s1-8gram-word"]["clean_or_unresolved_past"]["n"] == 18


def test_missing_repeated_and_foreign_labels_are_refused(labelled):
    directory, blind, write = labelled
    good = write("ann")
    with pytest.raises(AnnotationError, match="no label for 1 pairs"):
        analyse(directory, good, write("bo", keep=lambda p: p["id"] != blind[3]["id"]))

    twice = write("bo")
    with open(twice, "a", encoding="utf-8") as out:
        out.write(twice.read_text(encoding="utf-8").splitlines()[1] + "\n")
    with pytest.raises(AnnotationError, match="twice"):
        analyse(directory, good, twice)

    with pytest.raises(AnnotationError, match="'maybe'"):
        analyse(directory, good, write("bo", {blind[0]["id"]: "maybe"}))
    with pytest.raises(AnnotationError, match="this version"):
        analyse(directory, good, write("bo", build="older"))
    with pytest.raises(AnnotationError, match="both files hold the labels of ann"):
        analyse(directory, good, good)


def test_stopping_after_whole_batches(labelled):
    directory, blind, write = labelled
    early = write("bo", keep=lambda p: p["batch"] <= 2)
    with pytest.raises(AnnotationError, match="--batches"):
        analyse(directory, write("ann"), early)
    result = analyse(directory, write("ann"), early, batches=[1, 2])
    assert result["pairs"] == sum(p["batch"] <= 2 for p in blind)
    assert result["past"]["past_items"] == 8
    # Weights follow what was labelled: 8 of 24 near pairs and 8 of 240 far ones.
    duplicates = result["duplicates"]
    assert duplicates["strata"]["far"]["labelled"] == 8
    assert duplicates["strata_not_covered"] == []


def test_the_command_writes_results_only_from_complete_labels(labelled, tmp_path, capsys):
    directory, blind, write = labelled
    output = tmp_path / "results" / "paper" / "annotation.json"
    disputed = write("bo", {blind[0]["id"]: "unsure"})
    run = ["--root", str(tmp_path), "analyse", str(write("ann"))]
    assert main([*run, str(tmp_path / "labels_ann.csv")]) == 1
    assert main([*run, str(disputed)]) == 0
    assert "disagreements to settle" in capsys.readouterr().out
    assert not output.exists()
    assert main([*run, str(write("bo"))]) == 0
    assert "recall" in capsys.readouterr().out
    assert json.loads(output.read_text(encoding="utf-8"))["pairs"] == len(blind)
    # Making a new set would orphan these labels.
    assert main(["--root", str(tmp_path), "build"]) == 1


def test_weights_scale_a_stratum_to_its_population():
    strata = [(1.0, [(True, True)] * 4), (10.0, [(True, False), (False, True)])]
    assert weighted_share(strata) == pytest.approx(4 / 14)
    assert weighted_share([(1.0, [(False, True)])]) is None
    result = weighted_rate_with_interval(strata, resamples=200)
    assert result["ci"][0] <= result["pct"] <= result["ci"][1]


@pytest.mark.parametrize(
    ("scores", "stratum"),
    [
        ({"cosine": 0.95, "coverage": 0.9, "fuzz": 10}, "near_both"),
        ({"cosine": 0.95, "coverage": 0.4, "fuzz": 75}, "near_cosine"),
        ({"cosine": 0.40, "coverage": 1.0, "fuzz": 10}, "contained"),
        ({"cosine": 0.85, "coverage": 0.4, "fuzz": 85}, "near_fuzz"),
        ({"cosine": 0.85, "coverage": 0.0, "fuzz": 10}, "middle"),
        ({"cosine": 0.10, "coverage": 0.0, "fuzz": 10}, "far"),
    ],
)
def test_strata(scores, stratum):
    assert stratum_of(scores) == stratum


def test_pair_decisions_look_at_one_document(monkeypatch):
    from contamination_audit.filters import S1

    monkeypatch.setattr(annotation, "PUBLISHED", (S1,))
    question = "one two three four five six seven eight nine ten"
    decided = pair_decisions(question, f"please solve {question}", 0.5)
    assert decided == {"s1-8gram-word": True, "phrase-0.20": True, "cosine-0.85": False} | {
        "pair": True
    }
    assert not any(pair_decisions(question, "nothing alike", 0.5).values())
    assert pair_decisions(question, "nothing alike", 0.85)["pair"]


def test_coverage_ignores_typesetting():
    question = r"Compute $\dfrac{1}{2}$ of the sum of all integers."
    assert coverage(question, r"3. Compute \(\frac{1}{2}\) of the sum of all integers.") == 1
    assert coverage(question, "A different question about circles and lines entirely.") == 0


def test_the_corpus_is_read_by_document_number(tmp_path):
    path = tmp_path / "corpus.jsonl"
    lines = [json.dumps({"problem": f"é {n}"}, ensure_ascii=False) for n in range(5)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    corpus = CorpusFile.index(path)
    assert len(corpus) == 5
    assert corpus.questions([4, 1, 4]) == {1: "é 1", 4: "é 4"}
    assert [r["problem"] for r in corpus.records(3, 10)] == ["é 3", "é 4"]


def test_the_best_documents_survive_being_searched_in_blocks(tmp_path):
    rng = np.random.default_rng(0)
    documents = rng.normal(size=(50, 8)).astype(np.float32)
    questions = rng.normal(size=(3, 8)).astype(np.float32)
    np.save(tmp_path / "00000.npy", documents[:30])
    np.save(tmp_path / "00001.npy", documents[30:])
    best = cosine_candidates(tmp_path, questions, block=7)
    expected = np.argsort(-(questions @ documents.T), axis=1)[:, :40]
    assert (best.documents == expected).all()

    ties = Best(1, kept=2)
    ties.add(*best_of_block(np.array([[1.0]], dtype=np.float32), 9))
    ties.add(*best_of_block(np.array([[1.0]], dtype=np.float32), 4))
    assert ties.documents.tolist() == [[4, 9]]
