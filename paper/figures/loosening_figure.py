"""Draws loosening_figure.pdf from results/paper/loosening.json. Run from the repo root."""

import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).parent
FAMILIES = json.loads((HERE.parents[1] / "results/paper/loosening.json").read_text("utf-8"))[
    "families"
]
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
STYLE = {
    "cosine": ("Cosine similarity", "#00b894", "^", (29, 78), "center"),
    "fuzz": ("Fuzzy matching", "#7a4fc9", "D", (33, 34), "center"),
    "qwen": ("Qwen n-grams", "#f47230", "s", (82, 2.5), "center"),
    "word": ("Word n-grams", "#257de0", "o", (87, 52), "center"),
}
NAMED = {
    ("cosine", 0.85): ("0.85", (5, -1)),
    ("cosine", 0.7): ("0.70", (0, 5)),
    ("fuzz", 60): ("60", (5, -7)),
    ("qwen", 13): ("s1, OT3", (-19, 5)),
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

figure, axis = plt.subplots(figsize=(3.03, 2.3))
for family, (label, colour, marker, place, align) in STYLE.items():
    rows = FAMILIES[family]
    x = [row["controls"]["contest"] for row in rows]
    y = [row["heaviest"]["pct"] for row in rows]
    axis.plot(
        x, y, color=colour, marker=marker, ms=4.2, lw=1.5, mec="white", mew=0.5, clip_on=False
    )
    axis.text(*place, label, ha=align, fontsize=7.8)
    for row, px, py in zip(rows, x, y, strict=True):
        if (family, row["setting"]) in NAMED:
            text, offset = NAMED[family, row["setting"]]
            axis.annotate(
                text, (px, py), offset, textcoords="offset points", fontsize=6.8, color=MUTED
            )
axis.set(
    xlim=(0, 100),
    ylim=(0, 100),
    xticks=range(0, 101, 25),
    yticks=range(0, 101, 25),
    xlabel="New contest problems flagged (%)",
    ylabel="Heaviest edits found (%)",
)
axis.tick_params(length=2, pad=2)
axis.grid(color=GRID, lw=0.5)
axis.set_axisbelow(True)
axis.spines[["top", "right"]].set_visible(False)
figure.tight_layout(pad=0.3)
figure.savefig(HERE / "loosening_figure.pdf", metadata={"CreationDate": None})
