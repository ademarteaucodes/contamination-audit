# Labelling guide

You will label real question pairs by hand, each of you alone. The labels test the two error estimates in the paper on real data.

## Before you start

- Read [CODEBOOK.md](CODEBOOK.md). Settle questions about the rules together now, not once you have started.
- Do not open `key.jsonl`. It says where each pair comes from and what every filter decides.
- Do not discuss pairs until both of you have exported.

## Label

1. The page is not kept in the repository. Restore it with `git show a45237c:annotation/annotate.html > annotation/annotate.html`, then double-click it. It opens in Chrome or Edge and works offline.
2. Type your name and use the same name every time.
3. Press 1 to 4 for each pair. Right arrow skips, left arrow goes back, N adds a note.
4. R shows the raw text. D marks the differences. Try to judge a pair before turning D on.
5. At the end of each batch press **Export CSV** and keep the file. Labels are also saved in the browser as you go, but clearing its data deletes them.

To move to another computer or browser, start there under the same name and import your latest CSV.

Do the batches in order. Each one is a random sample of the whole set, so you can stop after any finished batch, as long as you both finish the same ones.

## Analyse

Run from the repository root, with `src` on `PYTHONPATH` or the package installed.

```
python -m contamination_audit.annotation analyse labels_a.csv labels_b.csv
```

This reports agreement and writes `disagreements.csv` beside the first file. Go through it together and fill in the `label` column, then run

```
python -m contamination_audit.annotation analyse labels_a.csv labels_b.csv --adjudicated disagreements.csv
```

The results go to `results/paper/annotation.json`. If you stopped early, add for example `--batches 1 2 3` to both commands.

## Files

| File | Contents |
|---|---|
| `annotate.html` | The labelling page, ignored by git and restored as above |
| `pairs.jsonl` | The same pairs as data, without their origin |
| `key.jsonl` | Hidden until labelling is over |
| `tool/` | The page's template and KaTeX, which is under the MIT licence |
