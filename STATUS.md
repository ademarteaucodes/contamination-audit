# Status and handoff

Written for: a coding agent (Codex) or person picking this work up cold.
Last updated: 2026-12-25, work in progress.

## Goal

Strengthen "Decontaminated by Whose Standard?" for ACL 2027 through ARR. **Submission deadline January 4, 2027.**
Limit is 8 content pages; Limitations, references and appendices do not count.
Base draft: `results/paper/acl_latex_arr.tex`, extracted from `overleaf_arr.zip`, whose main text ends on page 8. `acl_latex.tex` is the longer December version (about 10 pages) and is left untouched. The older Overleaf PDF is not the base.

Three pieces of work were agreed, in this order:

1. **Validation on real contamination.** Score every filter on human-labelled duplicate pairs and compare with planted recall.
2. **Statistics.** Replace any bound on contaminated flags with a mixture-model bound that states its assumptions.
3. **Calibration.** Report one-sided upper bounds on false positives and show what the control set can certify.

Skipped on purpose for this cycle: a coding benchmark, a toolkit release, more filters, a training experiment.

## Rules to follow

- Branch is `real-validation`, cut from `full-corpus` at `2e30c8f`. Two commits were made by the assistant before the user asked it not to, `0e5eded` (their pending work) and one after it. The user may keep or redo them. Paper build files stay untracked on purpose.
- **Never run git commit, push, reset, stash or clean.** At each milestone give the user a paste-ready commit command and let them run it. No AI co-author trailers, no inline git name or email.
- Paper prose has no colons and should read as human-written. Use `\ref{}`, never typed numbers.
- No LLM judge. The authors dropped it, so never present LLM labels as evidence.
- No long GPU jobs. The laptop blue-screens under CUDA. Use a CPU-only torch.
- Check reimplementations against upstream code. A reproducible number is not automatically a correct one.
- Regenerate numbers from code into `results/paper/<name>.json`. Never type a number into the paper that no JSON holds.

## Background reading

- `results/paper/RESEARCH_LOG.md` has all earlier results, decisions and rejected arguments.
- `README.md` maps each experiment to its command.

## Where each piece stands

| Piece | Files | State |
|---|---|---|
| Validation on published labels | `data/labelled_pairs.py`, `experiments/real_pairs.py`, `tests/test_real_pairs.py` | done, `results/paper/real_pairs.json` |
| Blind labelling set and tool | `annotation/`, `src/contamination_audit/annotation.py` | being built |
| Mixture bound | `src/contamination_audit/experiments/identification.py` | being built |
| Certification | `src/contamination_audit/experiments/certification.py` | being built |
| Fixed pair on Nemotron | `experiments/transfer.py` | running, needs CPU embedding, about an hour |
| Paper edits | `results/paper/acl_latex_arr.tex` | starting |
| Register new experiments in `experiments/__init__.py` and README | | not started |

## Facts established so far

- **External labels.** Xin, arXiv 2610.21229, repo `ethxin0011/rlvr_data_contamination` at commit `1136a49ac2b6214a977be1ce1b5095d83c87bda8`, MIT licence. 594 pairs, described in the paper as blind human labels from two reviewers with a third adjudication pass. 126 are `equivalent`.
- **Its sampling design is recovered.** Strata are split x corpus x benchmark x stratum with up to two pairs each. Weight is stratum size over pairs drawn.
- **Its limits.** Recall is only over pairs its own retrieval proposed. That retrieval used Qwen3-Embedding-0.6B, which favours embedding filters. Benchmarks are mostly MATH-500 and AMC23.
- **Main new finding.** On the same questions, planted mechanical copies overstate recall on real edited duplicates (89 pairs, 46 questions, unweighted). s1 94% to 39%, OT3 98% to 49%, Tulu 3 77% to 19%, phrase 0.20 90% to 17%, fuzzy 65 74% to 56%, cosine 0.85 64% to 58%, the fixed pair 97% to 62%. The ranking of the string rules reverses, phrase 0.20 beats fuzzy 65 on planted copies and loses on real ones.
- **Planted forms bracket real recall.** For each rule, real recall falls between its mechanical and its paraphrase recall. Report both ends.
- **Altered problems.** The pair also flags 72 of 141 pairs whose numbers or conditions changed (51% of the sample, 14% weighted).
- **The old "at most a fifth" claim is wrong.** Corrected upper limits on the contaminated share of flags are 33% (s1) and 38% (OT3) at perfect recall, and 41% and 49% at 80% recall.
- **The fixed pair does not certify 2%.** 2 of 242 gives a one-sided 95% upper bound of 2.6%.

## Needs a human

- Label the blind set, both authors separately, without looking at the key.
- Check whether the October 2026 ARR submission counts as a previous submission that must be linked.
- Check whether either author is a "qualified service contributor", since ARR caps reviews.
- Complete OpenReview profiles, including ORCID.

## How to run things

A CPU-only environment was built in the session scratchpad and may be gone. To rebuild it, use Python 3.12, `torch` from the CPU index, `sentence-transformers` 5.x, `huggingface-hub<2`, `spacy` 3.8 with `en_core_web_lg` 3.8.0, `rapidfuzz` 3.14, `pandas`, `pyarrow`, `tiktoken`, `pytest`, `ruff`. The repo's own `.venv` has no torch and no spaCy model.
Run from the repo root with `PYTHONPATH=src`. The decon binary is expected at `../decon/target/release/decon.exe`.
