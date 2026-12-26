"""Draws timeline_figure.pdf, when each question set was published. Run from the repo root."""

import json
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).parent
RESULTS = HERE.parents[1] / "results/paper"
DOLCI = json.loads((RESULTS / "control_dates.json").read_text("utf-8"))["Dolci-Think-SFT-32B"]
CODE = json.loads((RESULTS / "code_domain.json").read_text("utf-8"))["groups"]
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
EARLIER, NEWER = "#f47230", "#257de0"

day = date.fromisoformat
released, start, end = day(DOLCI["released"]), date(2024, 1, 1), date(2026, 12, 31)


def contests(group):
    return day(CODE[group]["first_contest"]), day(CODE[group]["last_contest"])


# The earlier mathematics set reaches further back than the axis. Its latest contest is
# from September 2025, and the last research control set is from June 2026.
ROWS = [
    ("Mathematics (502)", start, date(2025, 9, 30), EARLIER),
    (f"LeetCode ({CODE['leetcode_2025']['n']})", *contests("leetcode_2025"), EARLIER),
    ("Mathematics (280)", day(DOLCI["earliest"]), date(2026, 6, 30), NEWER),
    (f"LeetCode ({CODE['leetcode_2026']['n']})", *contests("leetcode_2026"), NEWER),
    (f"ICPC-style ({CODE['icpc_2026']['n']})", *contests("icpc_2026"), NEWER),
]

plt.rcParams |= {
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 9,
    "pdf.fonttype": 42,
    "text.color": INK,
    "axes.edgecolor": MUTED,
    "axes.linewidth": 0.6,
    "xtick.color": MUTED,
}

figure, axis = plt.subplots(figsize=(6.3, 1.95))
for y, (label, first, last, colour) in zip((0, 1, 2, 3, 4), ROWS, strict=True):
    axis.barh(y, (last - first).days, left=first, height=0.62, color=colour)
    if colour == EARLIER and first == start:
        axis.text(date(2024, 1, 20), y, label, va="center", color=INK)
    else:
        edge = released if released < first < date(2026, 2, 1) else first  # clear of the line
        axis.annotate(
            label, (edge, y), (-5, 0), textcoords="offset points", ha="right", va="center"
        )
axis.axvline(released, color=INK, lw=1.6)
axis.text(released, -1.55, "Dolci released, November 20, 2025", ha="center", va="center")
axis.text(
    date(2024, 1, 20), -0.75, "Earlier questions, may be in the corpus", va="center", color=MUTED
)
axis.text(
    end, 0.4, "Newer questions, should not be\nin the corpus", va="center", ha="right", color=MUTED
)
axis.set(xlim=(start, end), ylim=(4.6, -1.15))
years = [date(y, m, 1) for y in (2024, 2025, 2026) for m in (1, 7)]
axis.set_xticks(years, [f"{'Jan' if d.month == 1 else 'Jul'} {d.year}" for d in years])
axis.set_yticks([])
axis.tick_params(length=2, pad=2)
axis.grid(axis="x", color=GRID, lw=0.5)
axis.set_axisbelow(True)
axis.spines[["top", "right", "left"]].set_visible(False)
figure.tight_layout(pad=0.3)
figure.savefig(HERE / "timeline_figure.pdf", metadata={"CreationDate": None})
