"""Old against new, for Gabriel: the cable mount's two arms cut at the slot's height, from the two STEP exports.

    python docs/cad/MOUNT-TAKEUP/picture.py        -> docs/cad/MOUNT-TAKEUP/old_new.png"""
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
FRONT = np.array([57.35, 38.9])
fig, axes = plt.subplots(1, 2, figsize=(12, 6.4), dpi=100)
for ax, path, title, line, c in (
        (axes[0], HERE.parent / "DRYFIRE-PARTS-CAD/Tensioner_drawn.step", "Old: long bent slot", [(57.35, 38.9), (50.532, 40.04), (46.094, 37.737)], "#b5532a"),
        (axes[1], HERE / "Tensioner_drawn.step", "New: short slot along the cable", [tuple(FRONT), tuple(FRONT - 3.5 * E)], "#1f6f8b")):
    cut = surface(path).section(plane_origin=[0, -9.0, 0], plane_normal=[0, 1, 0])
    loops = [q[:, [0, 2]] for q in cut.discrete if q[:, 2].max() > 25]
    big = max(loops, key=lambda q: np.ptp(q[:, 0]) * np.ptp(q[:, 1]))
    ax.fill(big[:, 0], big[:, 1], fc="#d9dee2", ec="#333", lw=1.6)
    for q in loops:
        if q is not big:
            ax.fill(q[:, 0], q[:, 1], fc="white", ec="#333", lw=1.6)
    line = np.array(line)
    ax.plot(line[:, 0], line[:, 1], "-", color=c, lw=3)
    k = FRONT - 0.5 * E
    ax.annotate("", k + 19 * E, k, arrowprops=dict(arrowstyle="-|>", lw=3, color="#444"))
    ax.text(*(k + 19 * E + [-2, 1.0]), "cable pulls", ha="center", fontsize=15, color="#444")
    ax.plot(*k, "o", ms=11, color="#222")
    ax.set_title(title, fontsize=20, pad=10)
    ax.set_aspect("equal")
    ax.set_xlim(20, 76)
    ax.set_ylim(17, 58)
    ax.axis("off")
fig.suptitle("Cable mount: the knob now slides in line with the cable", fontsize=22, y=0.98)
fig.text(0.5, 0.03, "Same outside shape. Dot: where the knob sits.", ha="center", fontsize=16, color="#444")
fig.savefig(HERE / "old_new.png", facecolor="white")
