"""For Gabriel: the slot with the knob screw pulled back, without and with a small piece ahead of it. Outline from the drawn STEP.

    python docs/cad/MOUNT-TAKEUP/card_spacer.py        -> docs/cards/MOUNT-TAKEUP_spacer.png"""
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
N = np.array([-E[1], E[0]])
FRONT = np.array([57.35, 38.9])
BACK = FRONT - 3.5 * E
R = 5.05


def arc(c, half, n=40):
    v = np.linspace(-half, half, n)
    return c + np.outer(np.sqrt(R**2 - v**2), E) + np.outer(v, N)


cut = surface(HERE / "Tensioner_drawn.step").section(plane_origin=[0, -9.0, 0], plane_normal=[0, 1, 0])
loops = [q[:, [0, 2]] for q in cut.discrete if q[:, 2].max() > 25]
big = max(loops, key=lambda q: np.ptp(q[:, 0]) * np.ptp(q[:, 1]))
fig, axes = plt.subplots(1, 2, figsize=(12, 7), dpi=100)
for ax, title, fixed in ((axes[0], "Now: only the nut's grip holds it", False), (axes[1], "Fix: a small loose piece fills the gap", True)):
    ax.fill(big[:, 0], big[:, 1], fc="#d9dee2", ec="#333", lw=1.6)
    for q in loops:
        if q is not big:
            ax.fill(q[:, 0], q[:, 1], fc="white", ec="#333", lw=1.6)
    if fixed:
        p = np.vstack([arc(FRONT, 4.5), arc(BACK, 4.5)[::-1]])
        ax.fill(p[:, 0], p[:, 1], fc="#2f9e5b", ec="#1b5e36", lw=1.6)
        ax.annotate("small piece", p.mean(0) + [0.4, 0.6], (45.5, 53.5), fontsize=18, color="#1b5e36", ha="center", arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#1b5e36"))
    else:
        ax.annotate("empty gap", BACK + 6.9 * E, (45.5, 53.5), fontsize=18, color="#b03a2e", ha="center", arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#b03a2e"))
    ax.add_patch(plt.Circle(BACK, 5.0, fc="#555", ec="#222", lw=1.6))
    ax.text(*BACK, "screw", color="white", fontsize=15, ha="center", va="center")
    ax.annotate("", FRONT + 19 * E, FRONT + 10 * E, arrowprops=dict(arrowstyle="-|>", lw=4, color="#444"))
    ax.text(*(FRONT + 15 * E + [1.2, -3.6]), "cable pulls", fontsize=15, color="#444", ha="left")
    ax.set_title(title, fontsize=19, pad=8)
    ax.set_aspect("equal")
    ax.set_xlim(35, 80)
    ax.set_ylim(23, 57)
    ax.axis("off")
fig.suptitle("Keep the cable knob from sliding forward", fontsize=24, y=0.98)
fig.text(0.5, 0.03, "Seen from above, knob hidden. The piece sits under the knob: you don't see it on the crossbow.", ha="center", fontsize=15, color="#444")
fig.savefig(HERE.parents[1] / "cards/MOUNT-TAKEUP_spacer.png", facecolor="white")
