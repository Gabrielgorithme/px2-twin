"""STOP-BLOCK-KEEP: the one picture, old against new (outlines from shape.py and the CAD numbers)."""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shape as s  # noqa: E402

c = s.corners()


def arc(q, a0, a1):
    return [s.off(q, s.T * math.cos(math.radians(a)), s.T * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 40)]


bar = [s.S, s.F, s.off(s.F, -4, 0), s.off(s.S, -4, 0)]
new = [(6, 0), (9.75, 0), c["A"], *arc(s.F, -90, 0), *arc(s.S, 0, 90), c["G"], c["H"], s.S, s.F, s.F0]
fig, axes = plt.subplots(1, 2, figsize=(12, 7.4), dpi=100, facecolor="white")
fig.suptitle("The sear's printed stop block now clips onto its steel bar", fontsize=22, y=0.97)
for ax, shape, name in ((axes[0], s.BLOCK, "Old: held by glue only"), (axes[1], new, "New: hooks round the bar")):
    ax.fill(*zip(*bar), fc="#9aa3ad", ec="#444", lw=1.5)
    ax.fill(*zip(*shape), fc="#f2a65a", ec="#8a4b10", lw=2)
    ax.text(7.87, 1.6, "printed\nblock", ha="center", va="center", fontsize=16)
    ax.annotate("steel bar", (6.6, 4.6), (3.3, 6.6), fontsize=16, arrowprops=dict(arrowstyle="-", color="#444"))
    ax.annotate("", (7.87, -0.05), (7.87, -1.4), arrowprops=dict(arrowstyle="-|>", color="#b22", lw=3))
    ax.text(7.87, -1.95, "the sear lands here (unchanged)", ha="center", fontsize=15, color="#b22")
    ax.set_title(name, fontsize=19)
    ax.set_xlim(2.6, 13.2)
    ax.set_ylim(-2.6, 9.4)
    ax.set_aspect("equal")
    ax.axis("off")
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(HERE.parents[1] / "cards/STOP-BLOCK-KEEP_done.png")
