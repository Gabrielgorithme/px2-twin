"""Old against new wall, from the two CAD exports' meshes (scratch, written by margins.py) -> docs/cards/BOLT-GUIDE-WALL-CAD_done.png"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.sims.bolt import guide_real as gr

old, new = (gr.load(f"../../scratch/{k}") for k in ("guide_old", "guide_new"))
x = np.arange(-25.4, -12.83, 0.01)
a, b = old.wall(x), new.wall(x)
fig, ax = plt.subplots(figsize=(12, 6), dpi=100)
ax.fill_between(x, -1.2, a, color="#aab4be", ec="#44505c", lw=1.5)
ax.fill_between(x, a, np.maximum(a, b), where=b - a > 0.01, color="#e67e22")
ax.text(-19.1, 0.4, "bolt guide, front end (side view)", ha="center", fontsize=18)
ax.annotate("new: 0.2 mm higher", (-19.1, 2.02), (-19.1, 2.65), ha="center", fontsize=26, weight="bold", color="#b34f08",
            arrowprops=dict(arrowstyle="-|>", color="#b34f08", lw=2))
ax.text(-23.6, 1.55, "old (grey)", ha="center", fontsize=18, color="#44505c")
ax.set(xlim=(-25.6, -12.6), ylim=(-1.25, 3.1), aspect="equal")
ax.axis("off")
fig.suptitle("Done: the wall that keeps the bolt in its guide is a little higher.\nA dry fire's string still slides over it, on the same gentle slopes.", fontsize=21)
fig.tight_layout()
fig.savefig(REPO / "docs/cards/BOLT-GUIDE-WALL-CAD_done.png", facecolor="white")
