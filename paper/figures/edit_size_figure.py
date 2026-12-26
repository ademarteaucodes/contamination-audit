"""Draws edit_size_figure.pdf from results/paper/edit_size.json. Run from the repo root."""

import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).parent
RESULT = json.loads((HERE.parents[1] / "results/paper/edit_size.json").read_text("utf-8"))
ROW = RESULT["measures"]["characters"]
LABELLED, PLANTED, PARAPHRASED = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
MIN_SHOWN = 20  # planted copies or paraphrases a point needs
RULES = {
    "s1-8gram-word": "s1",
    "ot3-13gram-qwen-or-fuzz75": "OT3",
    "fuzz 65": "Fuzzy 65",
    "cosine 0.85": "Cosine 0.85",
}

plt.rcParams |= {
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8,
    "pdf.fonttype": 42,
    "axes.edgecolor": MUTED,
    "axes.linewidth": 0.6,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}

bins = ROW["all"]["by_bin"]
at = range(len(bins))
figure, axes = plt.subplots(1, 5, figsize=(7.1, 2.05), width_ratios=[1.25, 1, 1, 1, 1])

counts = axes[0]
for key, colour, shift in (("labelled", LABELLED, -0.2), ("planted", PLANTED, 0.2)):
    total = sum(b[key] for b in bins)
    shares = [100 * b[key] / total for b in bins]
    counts.bar([i + shift for i in at], shares, 0.36, color=colour)
    for i, share in enumerate(shares):
        text = f"{share:.0f}" if share == 0 or share >= 1 else "<1"
        counts.text(i + shift, share + 1.5, text, ha="center", fontsize=6.5, color=INK)
counts.set_title("(a) Share of copies", fontsize=8.5)
counts.set_ylabel("Percent")

for axis, (rule, title), letter in zip(axes[1:], RULES.items(), "bcde", strict=True):
    rates = [b["recall_labelled"][rule] for b in bins]
    centre = [r["pct"] for r in rates]
    axis.vlines(
        at, [r["ci"][0] for r in rates], [r["ci"][1] for r in rates], LABELLED, lw=1, alpha=0.55
    )
    axis.plot(at, centre, color=LABELLED, marker="o", ms=4.5, lw=1.8, zorder=3)
    shown = [i for i in at if bins[i]["planted"] >= MIN_SHOWN]
    axis.plot(
        shown,
        [bins[i]["recall_planted"][rule] for i in shown],
        color=PLANTED,
        marker="s",
        ms=4.5,
        lw=1.4,
        ls="--",
        mfc="white",
        zorder=4,
    )
    pooled = []
    for i in at:
        parts = [p["by_bin"][i] for p in ROW["paraphrases"].values()]
        n = sum(p["n"] for p in parts)
        if n >= MIN_SHOWN:
            pooled.append((i, sum(p["n"] * p["recall"][rule] for p in parts if p["n"]) / n))
    axis.plot(
        *zip(*pooled, strict=True),
        color=PARAPHRASED,
        marker="^",
        ms=4.8,
        lw=1.2,
        ls=":",
        mfc="white",
        zorder=2,
    )
    axis.set_title(f"({letter}) Recall, {title}", fontsize=8.5)

for axis in axes:
    axis.set_ylim(-4, 108)
    axis.set_yticks([0, 25, 50, 75, 100])
    # The ticks mark the edges of the five ranges, so each range sits between two.
    axis.set_xticks([i - 0.5 for i in range(6)], ["0", ".05", ".15", ".3", ".5", "1"], fontsize=7.2)
    axis.set_xlim(-0.55, len(bins) - 0.45)
    axis.tick_params(length=2, pad=1.5)
    axis.grid(axis="y", color=GRID, lw=0.5)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
for axis in axes[2:]:
    axis.set_yticklabels([])

handles = [
    plt.Line2D([], [], color=LABELLED, marker="o", ms=4.5, lw=1.8, label="Labeled duplicates"),
    plt.Line2D(
        [],
        [],
        color=PLANTED,
        marker="s",
        ms=4.5,
        lw=1.4,
        ls="--",
        mfc="white",
        label="Mechanical copies",
    ),
    plt.Line2D(
        [],
        [],
        color=PARAPHRASED,
        marker="^",
        ms=4.8,
        lw=1.2,
        ls=":",
        mfc="white",
        label="LLM paraphrases of the controls",
    ),
]
figure.legend(
    handles=handles,
    loc="lower center",
    ncols=3,
    frameon=False,
    fontsize=7.8,
    bbox_to_anchor=(0.5, -0.02),
)
figure.supxlabel("Edit size (character edit distance over the longer text)", fontsize=8, y=0.105)
figure.tight_layout(rect=(0, 0.1, 1, 1), w_pad=0.5)
figure.savefig(HERE / "edit_size_figure.pdf", metadata={"CreationDate": None})
