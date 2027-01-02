"""BAR-TOP-LOAD's picture for a question: the worst case at the knob's hole now and with the longer hidden round, against yield.

    python -m docs.tens_topo.topload_card <told %> <now %> <cured %>      -> docs/cards/BAR-TOP-LOAD_hole.png"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from docs.tens_topo.topload import REPO

INK, BAD, OK = "#22303c", "#c0392b", "#2e7d4f"


def main(told, now, cured):
    fig = plt.figure(figsize=(12, 6.2), facecolor="white")
    ax = fig.add_axes([0.04, 0.17, 0.92, 0.56])
    for y, (name, v, c) in enumerate((("With longer hidden round", cured, OK), ("Now, worst case", now, BAD))):
        ax.barh(y, 100, color="#edf0f2", height=0.52)
        ax.barh(y, v, color=c, height=0.52)
        ax.text(2, y, name, va="center", fontsize=22, color="white", weight="bold")
        ax.text(min(v, told) - 1.5, y, f"{v} %", va="center", ha="right", fontsize=32, color="white", weight="bold")
    ax.axvline(100, color=INK, lw=4)
    ax.plot([told, told], [-0.7, 1.3], color=INK, lw=2, ls="--")
    ax.text(99.3, 1.42, "bends for good", ha="right", va="bottom", fontsize=17, color=INK, weight="bold")
    ax.text(told - 0.6, -0.42, "what you said yes to", ha="right", va="top", fontsize=17, color=INK)
    ax.set_xlim(0, 101)
    ax.set_ylim(-0.75, 1.75)
    ax.axis("off")
    fig.text(0.5, 0.91, "Knob hole in the new bar: nearly at its limit", ha="center", va="center", fontsize=29, weight="bold", color=INK)
    fig.text(0.5, 0.82, "Strongest accidental shot with no bolt. The round stays hidden under the knob.", ha="center", va="center", fontsize=17, color=INK)
    fig.text(0.5, 0.07, "By calculation, nothing tested.", ha="center", va="center", fontsize=14, color=INK)
    fig.savefig(REPO / "docs/cards/BAR-TOP-LOAD_hole.png", dpi=100, facecolor="white")


if __name__ == "__main__":
    main(*(int(q) for q in sys.argv[1:]))
