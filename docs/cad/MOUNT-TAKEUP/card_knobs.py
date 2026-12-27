"""For Gabriel: the slot of today against a plain hole with knobs of several sizes. Outlines from his CAD's STEP and the copy's.

    python docs/cad/MOUNT-TAKEUP/card_knobs.py        -> docs/cards/MOUNT-TAKEUP_knobs.png"""
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "DRYFIRE-PARTS-CAD"))
from compare import surface  # noqa: E402

E = np.array([np.cos(np.radians(42)), np.sin(np.radians(42))])
K = np.array([57.0, 38.55])
fig, axes = plt.subplots(1, 2, figsize=(12, 7), dpi=100)
for ax, path, title in ((axes[0], HERE.parent / "DRYFIRE-PARTS-CAD/Tensioner_drawn.step", "Today: slide the knob"), (axes[1], HERE / "Tensioner_hole.step", "New: swap the knob")):
    cut = surface(path).section(plane_origin=[0, -9.0, 0], plane_normal=[0, 1, 0])
    loops = [q[:, [0, 2]] for q in cut.discrete if q[:, 2].max() > 25]
    big = max(loops, key=lambda q: np.ptp(q[:, 0]) * np.ptp(q[:, 1]))
    ax.fill(big[:, 0], big[:, 1], fc="#d9dee2", ec="#333", lw=1.6)
    for q in loops:
        if q is not big:
            ax.fill(q[:, 0], q[:, 1], fc="white", ec="#333", lw=1.6)
    ax.annotate("", K + 25 * E, K + 16 * E, arrowprops=dict(arrowstyle="-|>", lw=4, color="#444"))
    ax.text(*(K + 21 * E + [1.5, -3.5]), "cable", fontsize=16, color="#444", ha="left")
    ax.set_title(title, fontsize=21, pad=8)
    ax.set_aspect("equal")
    ax.set_xlim(30, 82)
    ax.set_ylim(20, 58)
    ax.axis("off")
axes[0].annotate("", (46.5, 37.9), (56.5, 39.0), arrowprops=dict(arrowstyle="<|-|>", lw=3, color="#b03a2e"))
axes[0].text(49, 24.5, "long slot", fontsize=18, color="#b03a2e", ha="center")
for r, c in ((10.0, "#1b5e36"), (9.0, "#2f9e5b")):
    axes[1].add_patch(plt.Circle(K, r, fill=False, ec=c, lw=3, ls="-" if r == 9 else "--"))
axes[1].text(49, 24.5, "round hole,\nsmaller or larger knob", fontsize=18, color="#1b5e36", ha="center", va="center")
fig.suptitle("Two ways to take up a long cable", fontsize=25, y=0.98)
fig.text(0.5, 0.03, "Same outside shape of the arm. The largest knob is 2 mm wider than today's.", ha="center", fontsize=16, color="#444")
fig.savefig(HERE.parents[1] / "cards/MOUNT-TAKEUP_knobs.png", facecolor="white")
