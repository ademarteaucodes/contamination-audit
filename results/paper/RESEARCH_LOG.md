# Research log: Decontaminated by Whose Standard?

Everything done in the reviewer-response work on branch `full-corpus`, the results, the arguments in the current paper, and the arguments and results the rewrite left out. Kept for context, not for publication.

Last updated 2026-11-05. Branch head `2e30c8f`, pushed to `origin/full-corpus`, 13 commits ahead of `origin/main`. Not merged yet.

The source of truth for every number is `results/paper/*.json`. If this log and a JSON file disagree, trust the JSON.

## 1. Status

Done: full-corpus experiments, planted recall, two paraphrase styles, decon recall, embedding filter, combined filter, paper rewrite around the new argument, scaling and trade-off figures, repeated splits, realistic copies and the leak comparison.

Still open:

1. **Read the pairs yourself.** The paper says "we read" for the leak pairs and rewritten paraphrases. See section 8.
2. **Compile in Overleaf.** Nothing has been compiled since the rewrites. Switch `[review]` to `[preprint]`, add real authors, and upload `scaling_figure.png` and `tradeoff_figure.png`.
3. **Check the page count.** Probably over the 8-page ARR limit. arXiv has no limit.
4. **Fix Figure 1.** The image `Abbildung_Corpus_Cutoff.jpg` still says "100,000-document sample". It should say 2,253,676 documents.
5. **Merge `full-corpus` into `main`,** post to arXiv, and fill in the `XXXX.XXXXX` placeholders in the README.
6. **Revoke the OpenAI key.** It is visible in this session's transcript.

## 2. The argument now

Central claim: a decontamination claim cannot be interpreted without measuring the filter's error in both directions, how often it flags unrelated text and how much contamination it misses. Temporal controls and planted copies measure both without annotating real matches.

Three findings:

| Finding | Evidence | Paper section |
|---|---|---|
| Existing filters give very different assurances | 0 to 231 of 502 flagged; 20.0% and 22.9% of controls flagged; no excess on older editions | Disagreement and False Positives; Robustness |
| Avoiding false positives can mean missing contamination | Real leaks no filter finds in full; decon's answer ceiling; paraphrases escape nearly everything | What the Filters Miss |
| Measuring error makes filters better | Rare n-grams halve false positives; embedding finds paraphrases; the combination covers more forms | Measuring Error to Improve Filters |

Scope limit kept on purpose: mathematics benchmarks and three corpora. The word "guarantee" was rejected, because one setting recovers nearly all planted copies but only 1 of 12 real leaks.

## 3. Final results

All on all of Dolci (2,253,676 documents, of 2,253,684 examples; 8 have an empty first user turn) unless stated. 502 measurement items, 280 controls.

### Published filters

| Filter | Measurement | Control |
|---|---|---|
| decon | 0 (0.0%) | 0 (0.0%) |
| OT-114K (fuzzy 95) | 2 (0.4%) | 0 (0.0%) |
| Tülu 3 (coverage) | 9 (1.8%) | 1 (0.4%) |
| s1 (word 8-gram) | 214 (42.6%), CI [38.2, 47.0] | 56 (20.0%), CI [15.4, 25.0] |
| OT3 (Qwen 13-gram or fuzzy 75) | 231 (46.0%), CI [41.6, 50.4] | 64 (22.9%), CI [18.2, 27.9] |

Agreement: 314 items flagged by at least one filter; 180 (57.3%, CI [51.7, 62.7]) by exactly one; 128 by two, 4 by three, 2 by four, none by all five. Highest pairwise Jaccard 0.422.

Deduplicated (494 distinct of 502): s1 42.3%, OT3 46.2%.

### By kind of question

| Set | Kind | s1 | OT3 |
|---|---|---|---|
| Measurement | Competition (302) | 42.7% | 38.1% |
| Measurement | OlymMATH (200) | 42.5% | 58.0% |
| Control | Competition (69) | 53.6% | 55.1% |
| Control | Research (211) | 9.0% | 12.3% |

Pooled ratio of control rate to measurement rate: s1 0.47, OT3 0.50.

### Same competition, different year

AIME, HMMT February and USAMO. 189 problems from 2023 to 2025 against 69 from 2026, weighted by 2026 problems.

| Filter | Earlier | 2026 | Excess (pp), 95% CI |
|---|---|---|---|
| s1 | 50.7% | 53.6% | -2.9 [-15.9, 9.9] |
| OT3 | 53.4% | 55.1% | -1.6 [-15.1, 12.1] |
| OT-114K | 3.0% | 0.0% | 3.0 [0.5, 6.0] |
| Tülu 3 | 4.0% | 1.4% | 2.6 [-1.8, 6.5] |
| Embedding, cosine 0.85 | 7.2% | 1.4% | 5.7 [0.9, 10.4] |
| Embedding, cosine 0.90 | 3.5% | 0.0% | 3.5 [1.0, 6.6] |

Bound used in the paper: at most about a fifth of s1's flags on these competitions and under a quarter of OT3's reflect contamination, if the 2026 editions are a fair baseline.

### decon

| Setting | Measurement | Control |
|---|---|---|
| Default 0.8, at every corpus size | 0 | 0 |
| Without indexed answers | 1 | 0 |
| Threshold 0.6 | 1 | 0 |
| Threshold 0.4 | 6 (24 documents) | 0 |
| Threshold 0.2 | 110, 21.9% (14,051 documents) | 44, 15.7% (22,372 documents) |

Why the default finds nothing: our eval items carry answers and training questions do not, so a question matched alone scores at most 0.75 under the question-and-answer weights, below the 0.8 threshold.

Confirmed on planted copies: at the default it catches 58 of 59 items with no reference answer (the miss is a ten-word statement) and 0 of 80 with one, and 99% once the answer is appended.

The `\quad` example: HMMT Feb 2024 item 476 appears in four documents, identical except two `\quad` commands and line breaks. That alone drops question overlap to 0.79, so even without answers decon misses it.

At 0.4, five of the six flags are real near-copies. The sixth (#82) shares a premise with a different question.

### Scaling

| Documents | s1 meas. | s1 control | OT3 meas. | OT3 control |
|---|---|---|---|---|
| 12,500 | 13.7 | 6.8 | 12.9 | 5.4 |
| 25,000 | 15.7 | 8.2 | 17.1 | 6.1 |
| 50,000 | 18.1 | 11.1 | 22.5 | 8.2 |
| 100,000 | 25.3 | 12.9 | 28.1 | 11.1 |
| 150,000 | 27.1 | 14.3 | 33.7 | 13.2 |
| 250,000 | 30.3 | 16.1 | 36.5 | 15.4 |
| 390,000 | 32.9 | 17.9 | 38.4 | 17.1 |
| 1,000,000 | 38.0 | 19.3 | 42.4 | 20.7 |
| 2,253,676 | 42.6 | 20.0 | 46.0 | 22.9 |

Ratio stays between 0.35 and 0.61.

### Replication

| Corpus | Filter | Measurement, first 100k | Measurement, all | Control, first 100k | Control, all |
|---|---|---|---|---|---|
| Tülu 3 math, 334,252 docs | s1 | 3.3% | 28.3% | 6.2% | 19.2% |
| | OT3 | 1.7% | 30.0% | 6.9% | 17.6% |
| | fuzzy 95 | 0.0% | 1.7% | 0.0% | 0.2% |
| | coverage | 0.0% | 1.7% | 0.0% | 0.6% |
| | decon | 0.0% | 0.0% | 0.0% | 0.0% |
| Nemotron, 545,431 docs | s1 | 15.4% | 16.5% | 5.8% | 7.1% |
| | OT3 | 24.1% | 25.9% | 15.8% | 19.9% |
| | fuzzy 95 | 0.0% | 0.0% | 0.0% | 0.0% |
| | coverage | 0.1% | 0.1% | 0.0% | 0.0% |
| | decon | 0.0% | 0.0% | 0.0% | 0.0% |

Tülu 3's columns are not like for like on the control side: first 100k used 722 controls, full uses 522 (OlymMATH removed). Measurement items: Tülu 3 60, Nemotron 680. Nemotron controls 241 (20 dropped by the arXiv check).

Tülu 3 sources: PersonaHub 149,960; NuminaMath TIR 64,312; open math GSM8K 50,000; personas math grade 49,980; PersonaHub algebra 20,000. These five add up to exactly 334,252, and the other 14 sources in the mixture are not math sets by name. Nemotron: Math StackExchange 448,992; AoPS 96,439.

### Planted recall (139 planted, 141 held out)

Recall counts only flags raised by the planted copies.

| Form | s1 | OT3 | OT-114K | Tülu 3 | decon | decon, no answers |
|---|---|---|---|---|---|---|
| Verbatim | 100 | 100 | 100 | 100 | 42 | 99 |
| With answer | 100 | 100 | 96 | 100 | 99 | 99 |
| Retypeset | 88 | 100 | 26 | 37 | 42 | 97 |
| First half | 99 | 97 | 0 | 23 | 0 | 0 |
| In longer prompt | 100 | 99 | 0 | 100 | 42 | 99 |
| Paraphrase, notation kept | 4 | 30 | 0 | 0 | 0 | 0 |
| Paraphrase, rewritten | 4 | 3 | 0 | 0 | 0 | 0 |

At threshold 0.4, decon recovers 40% of truncated copies.

Paraphrases: 280 per style, from `gpt-6-astra`. Median similarity to the original is 60 (kept) and 48 (rewritten). OT3's Qwen 13-gram alone recovers 32% of research and 15% of competition paraphrases when notation is kept.

### Sweeps

Measurement % / control %, on all of Dolci (100k control rate in brackets).

| n | Word | Ratio | Qwen | Ratio |
|---|---|---|---|---|
| 5 | 95.4 / 86.1 (72.5) | 0.90 | 100.0 / 99.6 (99.6) | 1.00 |
| 8 | 42.6 / 20.0 (12.9) | 0.47 | 91.6 / 79.6 (68.2) | 0.87 |
| 10 | 14.1 / 6.8 (3.9) | 0.48 | 76.9 / 53.2 (36.4) | 0.69 |
| 13 | 5.2 / 2.5 (0.7) | 0.48 | 45.4 / 22.9 (11.1) | 0.50 |
| 15 | 2.8 / 1.4 (0.4) | 0.51 | 29.9 / 12.5 (6.8) | 0.42 |
| 20 | 0.6 / 0.4 (0.0) | 0.60 | 11.4 / 4.3 (2.5) | 0.38 |
| 25 | 0.4 / 0.0 (0.0) | 0.00 | 5.2 / 1.4 (0.4) | 0.28 |
| 30 | 0.4 / 0.0 (0.0) | 0.00 | 2.2 / 1.1 (0.0) | 0.49 |

| Fuzzy threshold | Measurement | Control (100k) | Ratio |
|---|---|---|---|
| 95 | 0.4 | 0.0 (0.0) | 0.00 |
| 90 | 0.8 | 0.0 (0.0) | 0.00 |
| 85 | 1.6 | 0.0 (0.0) | 0.00 |
| 80 | 2.0 | 0.0 (0.0) | 0.00 |
| 75 | 3.8 | 0.4 (0.0) | 0.09 |
| 70 | 8.0 | 0.7 (0.0) | 0.09 |
| 65 | 13.5 | 2.5 (0.7) | 0.18 |
| 60 | 27.5 | 7.5 (4.6) | 0.27 |

| Phrase fraction | Measurement | Control (100k) | Retypeset recall |
|---|---|---|---|
| 0.50 | 2 (0.4%) | 0 (0.0) | 17 |
| 0.30 | 9 (1.8%) | 0 (0.0) | 32 |
| 0.20 | 16 (3.2%) | 2, 0.7% (0.0) | 51 |
| 0.10 | 59 (11.8%) | 14, 5.0% (2.5) | 70 |
| 0.05 | 161 (32.1%) | 38, 13.6% (7.9) | 83 |

The sweep reproduces the published filters exactly: word n=8 equals s1, fuzzy 95 equals OT-114K, and Qwen 13 with fuzzy 75 gives OT3's 231 and 64.

Best string setting under 1% false positives: fuzzy 70, recovering 8% and 1% of paraphrases. The 100k numbers had pointed to fuzzy 65 (24% and 4%), whose false positives are really 2.5%.

### Rare n-grams

Cutoff k=5, chosen on the tuning half. Test half: 11.0% of clean controls against 21.9% for s1 (8 against 16 of 73, exact sign test p ≈ 0.008). Recovers every planted copy in five of six mechanical forms; retypeset 84.1% against 87.0%.

Below k=5 the five-copy form is missed entirely, which decides the choice. k=1 gives 5.5% false positives. k=10 gives 12.3%. Paraphrases are flagged at about the false-positive rate in both styles.

### Embedding filter

Retrieval stage of the LLM Decontaminator with `multi-qa-MiniLM-L6-cos-v1`, revision `b2073673`, top-1, and a cosine threshold instead of its LLM verdict.

| Cosine | Meas. | FP | Verb. | Retype. | Half | Prompt | Kept | Rewritten | Documents, measurement |
|---|---|---|---|---|---|---|---|---|---|
| 0.95 | 1.4 | 0.0 | 100 | 97 | 4 | 1 | 4 | 0 | 12 |
| 0.90 | 3.0 | 0.0 | 100 | 100 | 15 | 1 | 30 | 9 | 46 |
| 0.85 | 5.8 | 0.4 | 100 | 100 | 37 | 7 | 61 | 21 | 229 |
| 0.80 | 13.9 | 2.9 | 100 | 100 | 51 | 18 | 86 | 35 | 1,796 |
| 0.75 | 30.3 | 6.8 | 100 | 100 | 66 | 29 | 94 | 50 | 9,055 |
| 0.70 | 53.6 | 14.6 | 100 | 100 | 81 | 42 | 98 | 66 | 33,277 |
| 0.65 | 76.9 | 21.1 | 100 | 100 | 91 | 57 | 100 | 77 | 93,225 |
| 0.60 | 90.4 | 28.6 | 100 | 100 | 94 | 73 | 100 | 85 | 206,987 |

### Combined filter

Same tuning and test halves as rare n-grams. Budget of 2% false positives on the tuning half, fixed before running. Test half:

| Rule | FP | Verb. | Retype. | Half | Prompt | Kept | Rewritten |
|---|---|---|---|---|---|---|---|
| Phrase 0.20 | 0.0 | 100 | 48 | 99 | 100 | 0 | 0 |
| Cosine 0.80 | 5.5 | 100 | 100 | 45 | 17 | 83 | 32 |
| Both | 5.5 | 100 | 100 | 100 | 100 | 83 | 32 |

The budget held on tuning (0 of 69) but not on test (4 of 73). If the 4 flags fell at random across the two clean halves, all landing in the test half would have probability about 0.067. Over all 280 controls the pair flags 9 (3.2%), all competition problems, so 13.0% of competition controls. It flags 78 measurement items (15.5%), including all 12 real measurement leaks, which the embedding filter selected.

### Real leaks

19 items above cosine 0.90, all retrieved from SYNTHETIC-2-SFT-Verified. 16 read as the same problem:

- **Competition, 6:** `usamo_2024_0000`, `aime_2023_I_0002`, `hmmt_feb_2024_0004`, `aime_2023_II_0003`, `hmmt_feb_2024_0024`, `hmmt_feb_2023_0022`.
- **OlymMATH, 10:** `olym_en_easy_0073`, `olym_en_hard_0077`, `olym_en_easy_0011`, `olym_en_hard_0011`, `olym_en_hard_0063`, `olym_en_easy_0002`, `olym_en_hard_0017`, `olym_en_easy_0033`, `olym_en_easy_0056`, `olym_en_easy_0052`.

Not the same: `olym_en_easy_0049` and `olym_en_easy_0069` (different hyperbola problems), and `olym_en_hard_0002` (`x_i < 1` against `|x_i| < 1`; stored answer 11, the source's answer 20).

Of the 16: OT-114K finds 5, Tülu 3 8, s1 13, OT3 14. decon at default 0, at 0.4 finds 5 of the 12 in its set, without answers 1 of 12. `olym_en_easy_0073` and `olym_en_easy_0052` escape all five at published settings.

Items between 0.85 and 0.90 share a topic but ask something else. The closest to a true match is `olym_en_easy_0039` (2^30 against 2^40). The closest control is `aime_2026_0022` at 0.8543, a different problem.

### Control validity

- **arXiv check.** Earliest source paper for Dolci's research-derived controls is 2025-12-25, after the cutoff, so none dropped. Nemotron loses 20.
- **Reused problem.** 2026 AIME I Problem 1 appears at similarity 99.1 in Tülu 3's NuminaMath data (`tulu_515797`), uploaded November 2024. Origin not found. No Dolci document has the text; its closest cosine there is 0.70. It stays among Tülu 3's controls.
- **OlymMATH is not a Tülu 3 control.** Published 2025, but its abstract says problems were "manually sourced from printed publications to minimize data contamination". `olym_en_easy_0033` appears in NuminaMath with light rewording.
- **Nemotron's date.** All 545,431 documents are in the June 4 revision (`a94e56ae`), same text and same order, nothing added. The August revision only reformatted to Parquet. Commits between June 2 and 4 are named as README and field edits, but row-level changes in that window were not checked.
- **Dolci revision.** The March 2026 revision has the same examples in the same order with the same questions as the November 2025 release.

### Collateral loss

| Filter | For measurement | For control | Control only |
|---|---|---|---|
| s1 | 19,767 (0.9%) | 9,742 (0.4%) | 3,804 (0.2%) |
| OT3 | 21,800 (1.0%) | 11,938 (0.5%) | 3,149 (0.1%) |
| OT-114K | 5 | 0 | 0 |
| Tülu 3 | 366 | 1 | 1 |

### Repeated splits (`stability`, 200 random tuning and test splits)

Run on the paper's own split, the same code reproduces the published 4/73, 8/73 and 16/73 and chooses the same pair and cutoff. All splits reuse the same 280 controls, so they measure the choice and the split, not new questions. Ranges are the central 95% of splits.

| Chosen on each tuning half | Test FP | Within 2% budget | Kept paraphrases | Rewritten paraphrases |
|---|---|---|---|---|
| String rule only | 2.1% [0.0, 8.2] | 131 of 200 | 1.9% | 0.3% |
| Cosine only | 1.4% [0.0, 6.8] | 148 of 200 | 68.8% | 26.2% |
| Pair | 2.4% [0.0, 8.3] | 115 of 200 | 65.2% [29.0, 91.3] | 24.3% [5.8, 42.1] |

- **What gets chosen.** Phrase 0.20 is the string rule in 163 of 200. Cosine is 0.85 in 125, 0.80 in 55, 0.90 in 18, 0.75 in 2. The most common pair is phrase 0.20 + 0.85 (98); the reported pair, phrase 0.20 + 0.80, is chosen in 48.
- **Pair FP on tuning halves** averages 1.1%, against 2.4% on test. One flag on a test half is already 1.4%, so "within budget" means at most one flag.
- **Fixed pairs across splits (descriptive; picked after seeing these results).** Phrase 0.20 + 0.80: FP 3.3% [0.0, 6.8], paraphrases 86.3% and 36.6%. Phrase 0.20 + 0.85: FP 1.0% [0.0, 2.7], paraphrases 60.4% and 20.8%. On all of Dolci, the second flags 3/280 controls (1.1% [0.2, 3.1], all competition) and 38/502 measurement items (7.6%); the first flags 9/280 and 78/502.
- **Rare n-grams.** k=5 chosen in 143, k=10 in 55, k=50 in 2. Test FP 13.5% [8.2, 19.2] against s1 24.4% [17.8, 31.5]; below s1 in all 200. A 45% reduction, so "halves" on the reported split was a little favorable. s1 is above its corpus-only 20.0% because a clean item can match other items' planted copies.

The paper's `combined` single split stays as reported: test FP 4/73 = 5.5% [1.5, 13.4], tuning 0/69 [0.0, 5.2], 4/18 competition, kept 57/69 [71.6, 90.7], rewritten 22/69 [21.2, 44.2].

### Real leaks against planted copies (`realistic`, `decon_planted`, `decon_leaks`)

The expectation going in was that copies edited like real leaks would pull planted recall down toward decon's 1 of 12. They did not.

Recall on 139 planted controls:

| Form | s1 | OT3 | OT-114K | Tülu 3 | decon default | decon, no answers | Cosine 0.85 |
|---|---|---|---|---|---|---|---|
| `spacing` | 99 | 100 | 99 | 99 | 42 | 99 | 100 |
| `contest_paper` | 99 | 100 | 83 | 99 | 42 | 98 | 99 |

Recall on competition controls alone (no answers) is 33/34 and 32/34, so question kind does not explain it. The seven earlier forms in `decon_planted.json` are unchanged by this rerun.

decon without answers on the 12 leak items, threshold 0.8:

| Copy | Found | Median cl100k 5-grams kept |
|---|---|---|
| Real leak document, alone | 1 of 12 [0.2, 38.5] | 27% |
| Verbatim | 11 of 12 | 100% |
| `spacing` | 9 of 12 [42.8, 94.5] | 67% |
| `contest_paper` | 7 of 12 [27.7, 84.8] | 59% |

- **Not a corpus artifact.** The leak documents alone give the same single hit (`hmmt_feb_2024_0024`) as the full-corpus run.
- **Controls are edited less than leak items.** The same forms keep a median 88% and 85% of 5-grams on planted controls.
- **`olym_en_easy_0002`** (nine words) scores 0 even verbatim, so decon can never flag it.
- **`hmmt_feb_2024_0004`:** the `spacing` form reproduces the real document's score exactly (0.184; `idf_overlap` 0.79). Its contamination score is well below its overlap.
- **`hmmt_feb_2024_0024`:** real copy 1.00, `spacing` 0.30. The real copy keeps `A B C D` spaced and our form closes it up, so our edits are not the real ones.
- **5-gram counts are ours, not decon's.** decon scored 1.00 on some `spacing` copies keeping only 37% of raw 5-grams, so its own matching tolerates more than this count suggests. Treat the count as a measure of text change only.
- **Limits.** The forms were written after seeing these leaks, and the embedding filter selected the leaks, so nothing here estimates recall on real contamination. 12 items.

### Frozen pair (`frozen`; rule fixed in section 5 before running)

Phrase 0.20 or cosine 0.85, nothing retuned.

| Test | Result |
|---|---|
| **Primary.** Tülu 3 (334,252 documents), 242 controls outside the Dolci controls, all 2025 competitions, 234 distinct texts | 2/242 = 0.8% [0.1, 3.0] |
| Dolci, late research-derived questions not in the Dolci controls | 0/159 [0.0, 2.3] |
| Context. s1 on the same 242 on Tülu 3 | 59/242 = 24.4% |
| Context. Tülu 3, the 69 competition controls that chose the pair | 3/69 = 4.3% [0.9, 12.2]; 2/68 = 2.9% [0.4, 10.2] without the reused problem |

Recall of planted copies of the 242: verbatim and with answer 100%, retypeset 99.6%, truncated 93.8%, in a longer prompt 98.8%, `spacing` 97.9%, `contest_paper` 97.1%.

- **The two primary flags come from phrase agreement alone.** `cmimc_2025_0005` shares "Real numbers x and y are chosen independently and uniformly at random from the interval". `aime_2025_0016` shares "Find the sum of all positive integers n such that". Neither is a reused problem, so the rate is the same both ways.
- **Among the 69,** `aime_2026_0000` is the known reused problem (`tulu_515797`, cosine 1.0). `hmmt_feb_2026_0002` (phrase) and `hmmt_feb_2026_0026` (cosine 0.851, a different isosceles triangle problem) are false positives.
- **2/242 against 2/68:** exact p ≈ 0.21. Not distinguishable, but the held-out rate may be somewhat low for these contests.
- **Limits.** Tülu 3 is about a seventh the size of Dolci. All competition problems since Dolci's cutoff are among the 69, so no held-out competition test on Dolci is possible with what we have. 2025 competitions are measurement items on Dolci, though they played no part in choosing 0.85. Paraphrase recall has no held-out check, since generating paraphrases of the 242 needs paid API calls.

Adding the context numbers left every primary number unchanged.

### Paraphrase reading (open)

`results/paper/PARAPHRASE_READING.md` holds 60 items, 30 competition and 30 research, seed 20261105, each with both rewrites. Made by `make_reading_sheet.py` in the scratchpad. Waiting on an author's verdicts. Then report pass rates by condition and kind, keep rejected and ambiguous rewrites on record, and recompute recall without rejected items.

## 4. Omitted or changed in the rewrite

Kept here so they can come back if useful.

### Arguments

- **"Do these filters even agree on what counts as contamination?"** The old abstract led with this. Replaced, because a reviewer can answer "of course they differ".
- **"There is growing agreement that existing decontamination methods have limitations."** Old opening. Accurate but generic.
- **"A dataset described as decontaminated under one procedure may not be considered decontaminated under another."** Dropped from the intro. Still a fair one-line version of finding 1.
- **"Common mathematical wording can cause false positives, which become more frequent as the corpus grows."** Out of the abstract, still in §6.
- **"At most half of s1's output and 39% of OT3's is noise."** Removed. The ratio mixes populations, and it is not an upper bound on noise for competition problems.
- **"n-gram length affects sensitivity rather than precision", and "n-gram length changes how much a filter flags without changing what fraction of its output is wrong".** Too broad. True only for word n-grams from 8 to 13.
- **"One in five of their flags falls on a question that cannot be in the corpus."** Wrong. 20% is the share of controls flagged, not of flags.
- **"Most n-gram flags on competition problems are not contamination."** Replaced by the bound in section 3.
- **"These flags are false positives by construction", stated absolutely.** Now has one verified exception.
- **"Tülu 3 measurement below control shows the sets are not exchangeable."** Removed. It came from the prefix and from OlymMATH being a control. On the full corpus measurement is above control.
- **"On Dolci, s1 has the higher false-positive rate."** True at 100k only. On all of Dolci, OT3 does.
- **"decon with answer indexing off comes closest to what a decontamination claim implies."** Removed. It finds 1 of 12 real leaks.
- **"Fuzzy 65 looks best on false positives alone", and the practical advice built on it.** Rested on the 100k rate of 0.7%. The full rate is 2.5%.
- **"An embedding filter recovers 61% of paraphrases", alone.** Depends on the prompt. Rewritten paraphrases give 21%.
- **Olmo 3 filtered "against its own evaluation suite".** Phrase removed because it was never checked. Its use of the Tülu 3 toolkit at 8-grams and 0.5 is still cited.

### Results no longer in the paper

- **LLM judge.** Removed from paper and repo, in history before `8878345`. 565 pairs (451 measurement, 114 control) from `gpt-6-astra` on the first 100,000 documents: 215 related but distinct, 214 generic overlap, 136 unrelated, 0 same problem, 0 uncertain. Among s1's 315 pairs 171 generic, 110 related, 34 unrelated; among Qwen's 325 pairs 89, 128, 108. Repeat agreement 19 of 20 on relationship, 20 of 20 on same-problem. Why removed: reviewers would want human validation, and it saw only 100k, so "0 same problem" missed the leaks found later.
- **Annotation tooling.** `judge-annotate` and `judge-agreement`, blind sheets and kappa for 150 pairs. Removed with the judge, recoverable from history at `deea926`.
- **All-100k headline numbers.** s1 127 (25.3%) and 36 (12.9%), OT3 141 (28.1%) and 31 (11.1%), Tülu 3 2 (0.4%) and 0, OT-114K and decon 0. Jaccard 0.320; 137 of 203 flagged by one filter. Superseded, but the scaling table keeps the 100k row.
- **100k stratified control rates.** Competition s1 28 (40.6%), OT3 18 (26.1%); research s1 8 (3.8%), OT3 13 (6.2%).
- **The old matched table.** First 100k, 2025 against 2026 only, Qwen 13-gram alone: AIME s1 60.0 / 56.7, OT3 53.3 / 36.7; HMMT s1 20.0 / 21.2, OT3 26.7 / 12.1.
- **Old figure.** `Tuning wo Labels.png` (100k, measurement against control), replaced by `tradeoff_figure.png`.
- **Old §7.3 as a main result.** Phrase agreement is now an appendix table and a component of the combined filter.
- **Examples from the judge appendix.** AIME 2026 floor-function pair matched on "the greatest integer less than or equal to". OlymMATH cube-distance question matched to a numbered-balls question through number sequences.
- **Composition table.** OT3 flags by source at 100k. SYNTHETIC-2 is 4.9% of documents but 10.6 times over-represented in item flags. In `composition.json`, not in the paper.

### Results computed but not in the paper

- Series-level matched numbers (AIME, HMMT, USAMO separately), in `matched.json`.
- Embedding's rates by kind of question, in `embedding.json`.
- The probability 0.067 for the combined filter's tuning and test split.
- Which source each leak came from beyond SYNTHETIC-2, and document ids, in `embedding.json` under `nearest`.

## 5. Decisions

| Decision | Choice | Why |
|---|---|---|
| Matched design | Use existing series, no new contests | MathArena has no other 2026 editions |
| AoPS series (AMC 8, USAJMO, IMO) | Skipped | About 37 more problems, intervals only from ±13 to ±10.5, and a second unpinned source |
| LLM judge | Dropped | Core claims rest on controls, and it saw only 100k |
| Downstream training experiment | Not done | Out of scope; named as future work |
| Tülu 3 and Nemotron | Moved to the full corpus | A prefix can be one source |
| OlymMATH on Tülu 3 | Removed from controls | Publication date does not date its problems |
| AIME 2026 #1 on Tülu 3 | Kept as a control and reported | Dropping it after seeing the result would be post hoc |
| Embedding encoding | Full precision | Half precision was only 23% faster and moved some pairs across a threshold |
| Final GPU run | Batch size 64, driver 621.14 | After repeated crashes |
| Abstract | 238 words | Target was 200 |
| Word "guarantee" | Rejected | Contradicted by the 1-of-12 result |
| Three-panel summary figure | Rejected | Mixes denominators; the trade-off plot replaces it |

- **Recommended pair is phrase 0.20 + cosine 0.85 (2026-11-05).** The rule on the reported split chose 0.80, and the paper still says so. We recommend 0.85 because the 200 splits choose it most often and only it stays within the 2% budget on average (1.0% against 3.3%). It was picked after seeing these controls, so it needs testing on new questions. On the reported split it flags 0/69 tuning and 0/73 test [0.0, 4.9], recovers 69/69 of each mechanical form, 41/69 kept [46.9, 71.1] and 11/69 rewritten [8.2, 26.7] paraphrases. Its 3 flagged controls (`aime_2026_0013`, `aime_2026_0022`, `hmmt_feb_2026_0002`) are all planted items on that split, so 0/73 is partly luck and 1.0% is the summary to use.

- **Frozen test, fixed before running (2026-11-05).** Phrase agreement at 0.20 or cosine at 0.85, with nothing retuned afterward, on items that played no part in choosing 0.85. Primary result: false-positive rate with an exact 95% interval, on Tülu 3, on the Tülu controls that are not Dolci controls (2025 competitions, which are measurement items on Dolci). Secondary: the Dolci late controls that are not Dolci controls (research-derived, a weak test), and recall of mechanical planted copies of the Tülu items. Compared against the 2% budget. Flagged pairs get read, and any real copy is reported as a reused problem, with the rate given both ways. The result goes in the paper whatever it shows.

## 6. Reviewer points

| Point | Outcome |
|---|---|
| No recall | Planted controls in all forms the review listed |
| Mismatched control set | Rates by kind in main text; same-competition comparison is the main estimate |
| Tülu 3 measurement below control | Explained, then disappeared on the full corpus |
| Dolci pre-filtered | Discussed in §3. No unfiltered corpus was tested |
| Subsampling | Everything on full corpora except the longest-match table and phrase tracing |
| Fidelity of reimplementations | Stated; decon in replications; ceiling in main text |
| Collateral loss | §9 |
| Downstream experiment | Not done |
| Human validation of judge | Judge removed instead |
| Embedding and LLM filters | Embedding retrieval tested; LLM stage not tested |
| DF-based filter or cut §7.3 | Rare n-grams added, tuned and tested on separate halves |
| Content-level control check | arXiv dates, and the check in §4.1 |
| decon recall | Measured |
| k=5 looks ad hoc | Curve in the appendix |
| "One in five" statistical error | Fixed |
| Math only, one paraphraser | Math-only stated; second paraphrase style tested; still one model |
| Small matched sample | Stated; intervals rule out a large excess, not a small one |

## 7. Mistakes caught along the way

Worth remembering when rechecking the paper.

- Units bug: replication code divided a decon document count by an item count. Fixed by recording item indices.
- A partial download could have been reported as the full corpus. Fixed with completion markers.
- `olym_en_hard_0002` was first counted as a leak, on the assumption of a typo. The stored answer showed otherwise. The count went from 17 to 16.
- OlymMATH was first described as "compiled from older contests" by inference. The abstract says printed publications.
- "Against its own evaluation suite" for Olmo 3 and "the form in which questions usually enter a training set" were unsupported, and were removed.
- Nemotron's revision check originally covered only the first 100,000 rows. Rerun on all rows.
- "Read those that differed" overstated what was read. Only 7 of 55 paraphrases that differ in their numbers were read.
- The first encoding run saved nothing until the end and lost 84% of its progress in a crash. Fixed with shards.

## 8. Claims resting on reading

The paper says "we read" for these, and so far an LLM did the first reading.

- **Leak pairs:** the 19 above cosine 0.90 decide the 16. A pasted table agreed on every row except that it had `olym_en_hard_0002` as a qualified yes. Whether a person made that table is not recorded here. File: `embedding_pairs_for_review.md` in the session scratchpad.
- **Pairs between 0.85 and 0.90:** "every pair we read shares a topic and asks something else".
- **Kept-notation paraphrases:** 7 of the 55 that differ in their numbers.
- **Rewritten paraphrases:** a random 8 of 280. Numbers cannot check this style.
- **Same-problem verdicts** rest on the text, because training answers are not in our files. Only `olym_en_hard_0002` was checked against a stored answer.

## 9. Environment notes

- **GPU crashes.** RTX 4060 Laptop under long CUDA runs: blue screens 0x116 at 13:44 and 17:07 and 0x10E at 18:16 on 2026-11-04, on driver 561.00. On 621.14 there was one recoverable timeout, then a clean finish. Checkpoint any GPU job, and save your work first.
- **CPU-only.** The CUDA torch faults in `nvdxgdmal64.dll` about 90 seconds in with the GPU hidden, so CPU work needs a separate CPU-only torch. There is one in the scratchpad at `venv_cpu`.
- **Global Python** has `huggingface-hub` 2.x, which breaks transformers. Use an environment with `huggingface-hub<2`.
- **Run times on this laptop.** Dolci scans about an hour in total. `tuning` on all of Dolci about four hours. Embedding about 1.5 hours on the GPU, estimated 14 on CPU. decon about 6 to 7 minutes per full-corpus pass.
- **Windows Command Prompt:** commands must be one line with no `\` continuations, and `<` and `>` are redirection.
- **Overleaf:** the live paper may differ from `results/paper/acl_latex.tex`. Check before pasting.

## 10. Where things are

| What | Where |
|---|---|
| Paper | `results/paper/acl_latex.tex`, untracked |
| Figures | `results/paper/scaling_figure.*`, `tradeoff_figure.*`, untracked. Drawing scripts `scaling_figure.py` and `tradeoff_figure.py` are in the scratchpad, not the repo |
| Results | `results/paper/*.json` |
| Paraphrases | `data/benchmarks/planted_paraphrases.jsonl`, `planted_paraphrases_free.jsonl` |
| Experiments | `src/contamination_audit/experiments/` |
| Embedding retrieval | `src/contamination_audit/filters/embedding.py` |
| Cached scans and vectors | `work/scans/`, `work/embeddings/`, gitignored |
| Earlier paper versions | `acl_latex_before_edits.tex`, `acl_latex_before_sweeps.tex`, `acl_latex_before_reframe.tex` in the scratchpad |
| Scratchpad | `C:\Users\arnod\AppData\Local\Temp\claude\c--Users-arnod-Documents-MS-Berkeley-SP2026-CS288-pilot\479a7380-efa5-4206-af95-5eecb6a40814\scratchpad`. Temporary, so copy anything you need |

## 11. Commits on `full-corpus`

| Commit | Change |
|---|---|
| `1d63931` | Pin dataset revisions and download corpora by shard |
| `5c88c64` | Per-document matches and the rare n-gram rule |
| `39d5ba9` | Headline experiments on all of Dolci, planted recall |
| `703344c` | Record which items decon flags, run it on every corpus |
| `8d2d2b7` | Blind annotation sheets and kappa for the judge |
| `deea926` | CLI commands for arXiv dates, paraphrases, decon corpora, annotation |
| `51dbec6` | decon on all three corpora, threshold sweep on controls too |
| `8878345` | Remove the LLM judge |
| `31fd332` | LLM paraphrases as a planted form |
| `9f5146c` | decon planted recall and the embedding filter |
| `ace18ba` | Replicate on all of Tülu 3 and Nemotron |
| `5bd0d02` | Describe OlymMATH's sourcing |
| `2e30c8f` | Parameter sweeps on all of Dolci, combined filter |
