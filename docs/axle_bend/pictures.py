"""AXLE-BEND: the length sketch (docs/axle_bend/lengths.png) and Gabriel's card (docs/cards/AXLE-BEND.png)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
INK, GREY = "#222222", "#8a8f98"


def lengths():
    fig, ax = plt.subplots(figsize=(12, 6), dpi=100)
    for s in (-1, 1):
        ax.add_patch(Rectangle((min(s * 4.6, s * 14.6), -6), 10, 12, fc="#cfd8e6", ec=INK))
        ax.add_patch(Rectangle((min(s * 6.6, s * 36.6), -13.5), 30, 5, fc="#d9c7a3", ec=INK))
        ax.annotate("", (s * 21.6, -8.5), (s * 21.6, -1.5), arrowprops=dict(arrowstyle="<-", lw=3, color="#2a78d6"))
        ax.text(s * 21.6, -16, "limb, 30 wide", ha="center", va="top", fontsize=12)
        ax.text(s * 23, -4, "half the pull", color="#2a78d6", fontsize=12, ha="left" if s > 0 else "right")
        ax.text(s * 10.5, 7, "clamp", ha="center", fontsize=12)
    ax.add_patch(Rectangle((-4.2, -9), 8.4, 18, fc="#f0d6c8", ec=INK))
    ax.add_patch(Rectangle((-13.1, -3.05), 26.2, 6.1, fc="white", ec=INK, zorder=2))
    ax.add_patch(Rectangle((-13.05, -3), 26.1, 6, fc="#e4e8ee", ec=INK, zorder=3))
    ax.text(0, 0, "axle 6 x 26.1 (25 in his CAD today)", ha="center", va="center", fontsize=11, zorder=4)
    ax.text(0, 9.6, "cam 8.4 wide", ha="center", fontsize=12)
    for y, a, b, t in ((-21, -21.6, 21.6, "43.2 between the limbs' middles (what bends the axle)"), (14, -8.6, 8.6, "17.2, the span the old table used"), (18, -13.1, 13.1, "26.2 between the bores' floors (8.5 deep, saved 12-23): 0.05 past each end; 0.6 with the 25 axle"),
                       (22, 4.2, 4.6, "0.4 between cam and clamp, each side")):
        ax.annotate("", (a, y), (b, y), arrowprops=dict(arrowstyle="<->", color=INK))
        ax.text((a + b) / 2, y + 0.6, t, ha="center", fontsize=12)
    ax.set_xlim(-40, 40)
    ax.set_ylim(-24, 25)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(HERE / "lengths.png")
    plt.close(fig)


def card():
    fig, ax = plt.subplots(figsize=(12, 6), dpi=100)
    for y, name, lo, hi, col, big in ((1, "Today's pin", 83, 120, "#c4472f", "83 to 120 %"), (0, "Harder steel,\nsame size", 54, 54, "#2a7d4f", "54 %")):
        ax.barh(y, lo, height=0.42, color=col)
        ax.barh(y, hi - lo, left=lo, height=0.42, color=col, alpha=0.35, hatch="//", ec=col, lw=0)
        ax.text(3, y, big, va="center", fontsize=32, weight="bold", color="white")
        ax.text(-3, y, name, va="center", ha="right", fontsize=18, color=INK)
    ax.plot([100, 100], [-0.4, 1.4], color=INK, lw=3)
    ax.text(100, 1.45, "past this line it bends for good", ha="center", va="bottom", fontsize=16, color=INK)
    ax.text(0, -0.62, "Share of the pin's strength used by one dry fire (calculated). Hatched: sources disagree on today's steel.", fontsize=12.5, color="#5b6068")
    fig.text(0.5, 0.92, "A dry fire may be too much for the pin the cam turns on", ha="center", fontsize=23, weight="bold", color=INK)
    ax.set_xlim(-32, 128)
    ax.set_ylim(-0.75, 1.75)
    ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.02)
    fig.savefig(HERE.parents[1] / "docs/cards/AXLE-BEND.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    lengths()
    card()
