# Status and handoff

Written for: a coding agent (Codex) or person picking this work up cold.
Last updated: 2026-12-25, evening.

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

- Branch is `real-validation`, cut from `full-corpus` at `2e30c8f` and pushed to `origin` by the user. Paper build files stay untracked on purpose.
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
| Blind labelling set and tool | `annotation/`, `src/contamination_audit/annotation.py`, `annotation_retrieval.py`, `tests/test_annotation.py` | built and tested, 637 pairs in 6 batches. **Waiting for the two authors to label.** Do not rebuild it once labelling starts |
| Mixture bound | `experiments/identification.py`, `tests/test_identification.py` | done, `identification.json`, in the paper (matched section and appendix) |
| Certification | `experiments/certification.py` | done, `certification.json`, in the paper (sections on combining and on the fixed rule, and appendix) |
| Fixed pair on Nemotron | `experiments/transfer.py`, `tests/test_transfer.py` | done, `transfer.json`, in the paper. 0 of 149 unseen controls, against 11 for s1 and 31 for OT3. The questions are a subset of the 159 tested on Dolci |
| Paper edits | `results/paper/acl_latex_arr.tex` | all results so far are in, revised after a simulated review and an audit of about 850 numbers. Runs over 8 pages on purpose. The user will decide the cuts, so do not trim. |
| Register new experiments | `experiments/__init__.py`, `README.md` | done |

## Facts established so far

- **External labels.** Xin, arXiv 2610.21229, repo `ethxin0011/rlvr_data_contamination` at commit `1136a49ac2b6214a977be1ce1b5095d83c87bda8`, MIT licence. 594 pairs, 126 `equivalent`. The study does not describe its reviewers. Call them reviewers, never people or human, until the author confirms how the labels were made.
- **Its sampling design is recovered.** Strata are split x corpus x benchmark x stratum with up to two pairs each. Weight is stratum size over pairs drawn.
- **Its limits.** Recall is only over pairs its own retrieval proposed. That retrieval used Qwen3-Embedding-0.6B, which favours embedding filters. Benchmarks are mostly MATH-500 and AMC23.
- **Main new finding.** On the same questions, planted mechanical copies overstate recall on real edited duplicates (89 pairs, 46 questions, unweighted). s1 94% to 39%, OT3 98% to 49%, Tulu 3 77% to 19%, phrase 0.20 90% to 17%, fuzzy 65 74% to 56%, cosine 0.85 64% to 58%, the fixed pair 97% to 62%. The ranking of the string rules reverses, phrase 0.20 beats fuzzy 65 on planted copies and loses on real ones.
- **Planted forms as a range.** Labelled recall lies between the mechanical average and the rewritten-paraphrase rate for every rule in the paper's table, but this depends on the forms averaged and fails for cosine when weighted. Do not present it as a general result.
- **The phrase rule adds little on real duplicates.** The pair finds 3 more of the 89 than cosine alone and flags 50 more of the 435 different pairs. Its case rests on truncated copies and long prompts.
- **The pair on Dolci competitions** flags 3 of 69 controls (4.3%, upper bound 10.9%), worse than the 2 of 242 on Tulu 3.
- **Altered problems.** The pair also flags 72 of 141 pairs whose numbers or conditions changed (51% of the sample, 14% weighted).
- **Contamination allowed by the matched comparison.** With recall taken from the labelled edited duplicates (72% for s1, 77% for OT3, counting background flags), up to 56% and 57% of flags could fall on contaminated questions. At an assumed 80% it is 41% and 49%. The older "at most a fifth" claim is wrong.
- **The fixed pair does not certify 2% on competitions.** 2 of 242 gives a one-sided 95% upper bound of 2.6%. 0 of 159 research controls gives 1.9%. With 69 clean tuning items even zero flags only certify 4.2%, so the 2% tuning budget could never be certified. Requiring the bound to stay within 10% works for cosine (2.6% test FP).

## Needs a human

- Label the blind set, both authors separately, without looking at the key. Then run `python -m contamination_audit.annotation analyse` as `annotation/README.md` says and put the results in the paper.
- Ask Esther Xin how the 594 labels were made.
- Decide whether to paraphrase the 46 labelled questions with `gpt-6-astra` (about 92 paid calls), which would put both ends of planted recall on the same questions.
- Fix Figure 1 (`Abbildung_Corpus_Cutoff.jpg`). It draws the cutoff around September 2025 and says every flag is a false positive, while the text uses November 2025 and calls that an assumption.
- Check whether the October 2026 ARR submission counts as a previous submission that must be linked.
- Check whether either author is a "qualified service contributor", since ARR caps reviews.
- Complete OpenReview profiles, including ORCID.

## How to run things

A CPU-only environment was built in the session scratchpad and may be gone. To rebuild it, use Python 3.12, `torch` from the CPU index, `sentence-transformers` 5.x, `huggingface-hub<2`, `spacy` 3.8 with `en_core_web_lg` 3.8.0, `rapidfuzz` 3.14, `pandas`, `pyarrow`, `tiktoken`, `pytest`, `ruff`. The repo's own `.venv` has no torch and no spaCy model.
Run from the repo root with `PYTHONPATH=src`. The decon binary is expected at `../decon/target/release/decon.exe`.

## Code domain (branch `code-domain`, from `real-validation` at a45237c)

If this makes the paper better, this branch goes to main by pull request. Otherwise `real-validation` does. The user decides.

### Plan, written 2026-12-25 before any filter except s1 was run on these items

- **Corpus.** All of Dolci, unchanged. About 670,000 of its prompts are code.
- **Controls.** 288 free LeetCode Algorithms problems from contests held in 2026 (`whiskwhite/leetcode-complete` at `54892fb1`), and 47 ICPC-style problems from four contests held from September to November 2026 (`xiaoyuanwang/fresh-contest-problems-2026` at `c1fc77b9`, CC BY-SA). The two sites are reported separately. LeetCode dates were checked against contest numbers in `doocs/leetcode` at `3b20ff82`.
- **Earlier problems.** LeetCode problems from contests held January to September 2025, the same margin before Dolci's release as the maths items.
- **Text.** The description without examples, constraints or input and output sections is primary. The full statement is secondary.
- **Filters.** s1, OT3, OT-114K, Tulu 3, decon with and without indexed answers, and the fixed pair at phrase 0.20 or cosine 0.85. No threshold is tuned on these items.
- **Primary question.** How many of the 288 LeetCode controls does the fixed pair flag? Reported whatever the answer is.
- **Secondary questions.** Do s1 and OT3 flag 2026 problems about as often as 2025 ones? How much do the filters recover of planted copies (verbatim, markdown, full page, first half, inside a longer prompt)?
- **Check by reading.** Every control the fixed pair flags is read against its match, since a new contest can reuse an old problem. Such cases are described, never dropped from the count.
- **Already seen.** The s1 pilot below. It is why this experiment exists, so s1 on LeetCode is not a blind test.
- **No labelled real duplicates exist for code**, so the gap between planted and real recall stays a maths result.

### Results (`results/paper/code_domain.json`)

Flags on descriptions, over all of Dolci. The paper text does not use any of this yet.

| Filter | LeetCode 2026 (288) | ICPC 2026 (47) | LeetCode Jan to Sep 2025 (236) |
|---|---|---|---|
| s1 | 217 (75.3%) | 10 (21.3%) | 180 (76.3%) |
| OT3 | 58 (20.1%) | 4 (8.5%) | 44 (18.6%) |
| OT-114K | 0 | 0 | 0 |
| Tulu 3 | 1 | 0 | 0 |
| Cosine 0.85 alone | 3 | 0 | 4 |
| decon | 0 | 0 | 0 |
| Fixed pair | 7 (2.4%, exact 95% interval 1.0 to 4.9) | 0 | 5 (2.1%) |

- 2025 minus 2026: s1 +0.9 points [-6.5, 8.2], OT3 -1.5 [-8.2, 5.4].
- With the full statement, s1 flags 256 of 288 and 46 of 47, OT3 164 and 46, the pair 4 and 0.
- The pair finds every planted copy in all five forms. Cosine alone finds none inside a longer LeetCode prompt and 69% of first halves, so the phrase rule is what covers those.
- All 7 LeetCode flags were read. Each is a different problem with a shared theme or opening, such as House Robber V against House Robber.
- 10 of the 288 LeetCode controls repeat another control's description, which leaves 278 distinct texts.
- LeetCode contest dates agree with the mirror's approximate dates to the day for 1,220 of 1,240 problems, and all 288 controls are from 2026 contests.
- The full-statement fuzzy pass ran on a GPU with a kernel kept outside the repo. It matched rapidfuzz on 3,858 altered copies, and its pass over the descriptions gave the same answer as the CPU code (no match at 75 or above).
- decon (`contamination-audit decon --corpus code`, `decon_code.json`) recovers these shares of planted copies: leetcode_2026 verbatim 100%, markdown 100%, full_page 100%, first_half 0%, in_prompt 100%; icpc_2026 verbatim 100%, markdown 100%, full_page 100%, first_half 0%, in_prompt 100%.

LeetCode's text has no stated licence, so it is fetched with `contamination-audit fetch code`, ignored by git, and results hold ids only.
