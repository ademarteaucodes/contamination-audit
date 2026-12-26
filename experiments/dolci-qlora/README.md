# Local Dolci comparison

## Project context

We are studying how a text-overlap decontamination filter affects math
learning. An eight-word overlap can flag a Dolci training problem even when
it asks a different mathematical question from the benchmark. We want to
measure whether retaining these candidate false positives changes benchmark
accuracy compared with retaining similar unflagged training examples.

The experiment compares two Qwen3-4B fine-tunes on the same 9,900 background
records. One receives 50 flagged candidates and the other receives 50
source- and length-matched unflagged records. We evaluate both on the linked
competition questions. The candidates still need semantic review, and the
comparison measures performance on these selected questions.

## Bring the model into the system

The ZIP contains the data and script. The model weights are loaded separately.
By default, `MODEL = "Qwen/Qwen3-4B"` in `dolci_post_train.py` downloads the
model and tokenizer from Hugging Face on first use. The machine needs internet
access and sufficient disk space for the model cache.

If the system already has the model, or you copy it over beforehand, set
`MODEL` to the local directory containing the model weights, configuration
and tokenizer files. The same path is used for calibration and training.
For example

```python
MODEL = "/path/to/Qwen3-4B"
```

To download a local copy on a machine with internet access, use
`hf download Qwen/Qwen3-4B --local-dir /path/to/Qwen3-4B` after installing
the Hugging Face CLI. Copy the resulting directory to the training system
and update `MODEL` to its location.

Train Qwen3-4B twice with QLoRA. Both runs use the same 9,900 common examples. One adds the 50 flagged examples and the other adds 50 unflagged comparisons. Each run has 9,950 examples.

## Training workflow and evaluation

### How the samples were created

The source was the saved 100,000-record Dolci archive. The audit inventory
(`contamination-audit/experiments/training_utility/output/candidate_records.jsonl`
in the original workspace) recorded 445 rows flagged by an eight-word overlap
with a control question. The preparation scripts live in that workspace.

1. `prepare_dolci_bundle.py` selected 50 distinct normalized prompts from
   competition-linked candidates without older measurement overlaps. It used
   a fixed hash order, cycling through benchmark questions and retaining
   complete two-message chats within 32,768 tokens. The selected benchmark
   IDs cover 18 questions. It chose 50 unflagged comparisons from the same
   source, minimizing response-character-length differences among available
   rows. `data/pairs.jsonl` records the pairing.
2. The script sampled 9,900 common rows proportionally by source and
   response-character-length band using a fixed hash order. It initially
   excluded flagged IDs and their prompt copies.
3. `replace_long_common.py` replaced 43 over-limit common rows with
   complete examples from the same source and length band.
4. `stratify_common_status.py` replaced 44 common rows with flagged rows
   from matching source and length bands. This approximates the original
   445/100,000 flag rate in the shared background. Both runs receive these
   44 rows. The 50 selected candidates are an additional, deliberately
   oversampled group.

`common_status_summary.json` records the background flags and
`sampling_summary.json` records source/length counts and selected question
coverage. Flagging measures text overlap. The 50 pairs still need semantic,
topic and difficulty review to establish which flags are false positives.
The matching code used source and approximate response length.

### What the script does

Run `python dolci_post_train.py` from this directory after installing the
dependencies described below. The script loads Qwen3-4B in 4-bit NF4 and
trains rank-16 LoRA adapters. It first attempts a backward pass and optimizer
update on the longest rendered training example, then discards that probe
model. Each run starts from the base model with seed 17 and uses one shuffled
pass, assistant-token loss, AdamW, a 0.0001 learning rate and accumulation
over 16 examples. Complete chats exceeding `TRAIN_LIMIT` stop the run.

The matched run executes first, followed by the flagged run. Checkpoints
contain adapter, optimizer, position and random state. They are written every
20 optimizer updates and at the end of training. Evaluation saves each
response in the run folder. Keep the input files and settings fixed when
resuming. After E02, inspect saved responses before continuing because the
same failure threshold can pause the run again.

### What to do and evaluate

- Before training, review the 50 pairs for equivalent problems, solution
  correctness, mathematical topic and difficulty. Confirm the benchmark
  answers and inspect the 19 linked benchmark questions. The code checks
  counts and IDs, and relies on the supplied labels for semantic review.
- Check the hardware probe and training loss. E01 indicates CUDA is
  unavailable, E03 indicates insufficient GPU memory. The 32K training
  setting may exceed 8 GB VRAM.
- At the end, compare `runs/dolci/flagged/answers.jsonl` with
  `runs/dolci/matched/answers.jsonl` by question ID. Report correct answers
  divided by all questions, the difference in accuracy, and counts of
  `length`, `timeout` and `no_answer` statuses for each run. Incomplete
  responses count as incorrect. The script prints individual run totals and
  saves texts and token counts for inspection.
- Evaluation uses the linked original questions, which also informed
  candidate selection. These scores describe performance on those questions.
  The single training seed and small benchmark limit conclusions about
  broader mathematical ability. Report any E02 pauses or missing results
  alongside the scores.

## Files

- `dolci_post_train.py` contains the training and benchmark evaluation code. Edit the paths and settings at the top.
- `data/common.jsonl.gz` contains the gzip-compressed shared background. It was sampled by source and response-character-length band. It includes 44 filter-flagged and 9,856 unflagged records, approximating the original 445/100,000 flag rate.
- `data/flagged.jsonl` contains 50 original Dolci records selected across competition questions. The eight-word filter flagged these records. Their semantic status requires review.
- `data/matched.jsonl` contains 50 unflagged records selected from the same sources with similar response lengths. Topic and difficulty still require review.
- `data/pairs.jsonl` maps the selected training IDs to their comparison IDs and selected benchmark IDs.
- `data/benchmark.jsonl` contains the original questions linked to the selected records and their answer keys.

The common set excludes the 50 selected flagged records, the 50 comparison records and their normalized prompt copies. Sampling requires a single user/assistant pair and a nonempty response. The 44 background flags are present in both runs. The two intervention groups were matched on source and approximate response length. Flag status denotes the eight-word filter result. The additional 50 candidates are deliberately enriched for the experiment. See `common_status_summary.json` and `sampling_summary.json` for the sampling records.

## Run

Run `python dolci_post_train.py`. The first stage evaluates the untouched
4-bit Qwen3-4B on eight benchmark questions selected with seed 17.
Responses and a summary are saved under `runs/dolci/calibration/`. Change
`CALIBRATION_QUESTIONS` to expand the sample. If more than 25% of calibration
answers are incomplete, the script stops with E04 before training. Inspect
accuracy, completion, length stops, timeouts and seconds per answer in the
summary. Use a new output directory when changing calibration or generation
settings. Calibration results are reused on restart.

After calibration passes the completion threshold, the script probes training
memory, then trains and evaluates the two arms. There is
one run per arm with seed 17. For replication, change `SEED` and use a
new `OUTPUT_DIR` for each paired seed, such as 29 and 43. Two runs provide
one comparison. Three paired seeds provide an initial check of variability.
Choose the replication count before examining the results.

Use a CUDA-enabled PyTorch installation, then install `transformers`, `peft`, `bitsandbytes`, `accelerate` and `math-verify`. Run from this directory with `python dolci_post_train.py`. The model downloads from Hugging Face on first use.

The memory probe runs a training update on the longest rendered example.
An 8 GB GPU may run out of memory at the configured 32K training limit.
The script saves adapter and optimizer state periodically in `runs/dolci`
and saves each evaluation response as it finishes. Rerun with the same files
and settings to resume.

## Settings

- `LEARNING_RATE = 0.0001` controls the size of each optimizer update. It is a starting value carried over from the earlier LoRA pilot.
- `QUESTION_TIMEOUT = 1800` allows 30 minutes per generated answer. The timer is checked between generation steps.
- `MIN_EVAL_BEFORE_PAUSE = 8` waits for eight saved answers before applying the failure-rate threshold.
- `FAILURE_THRESHOLD = 0.25` pauses evaluation when more than 25% of answers are incomplete. E02 identifies this pause. E01 indicates CUDA is unavailable and E03 indicates GPU memory exhaustion.

Review the saved answers and failure causes before resuming after E02. Evaluation uses a 32,768-new-token ceiling and counts incomplete answers as incorrect.
