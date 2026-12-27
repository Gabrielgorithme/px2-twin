"""LEVER-MAGNET: old against new, a cut across the bow through the two magnets, lever folded.  -> old_new.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

fig, axs = plt.subplots(1, 2, figsize=(12, 6.2), facecolor="white")
AL, STEEL, MAG = "#c9d3dc", "#5b6570", "#d1495b"


def box(a, x0, x1, z0, z1, c, **k):
    a.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, facecolor=c, edgecolor="#333", lw=1.2, **k))


for new, a in enumerate(axs):
    for s in (-1, 1):
        box(a, *sorted((s * 3.5, s * 7.5)), 0, 4.55, AL)                   # below the carriage's slot
    if new:
        for s in (-1, 1):
            box(a, *sorted((s * 3.5, s * 4.6)), 2.4, 4.5, "white")
        box(a, -4.5, 4.5, 2.45, 4.45, STEEL)
        box(a, -3, 3, 0.45, 2.45, MAG)
    d = 2.2 if new else 2.8
    box(a, -4.5, 4.5, -10.4, -1.744, AL)
    box(a, -3.1, 3.1, -1.744 - d, -1.744, "white")
    if new:
        box(a, -3, 3, -1.744 - d, -1.744 - d + 2, MAG)
    a.set_xlim(-10, 10)
    a.set_ylim(-9.2, 6)
    a.set_aspect("equal")
    a.axis("off")
    a.set_title("New: magnet pulls magnet" if new else "Today: the pocket faces an empty gap", fontsize=17)
    a.text(0, -7.6, "hand bar of the cocking lever", ha="center", fontsize=12)
    a.text(8, 5, "body plate", ha="center", fontsize=12)
    a.text(-8, 5, "body plate", ha="center", fontsize=12)
axs[1].annotate("steel strip", (0, 3.6), ha="center", va="center", color="white", fontsize=12)
for z in (1.45, -2.94):
    axs[1].text(0, z, "magnet 6 x 2", ha="center", va="center", color="white", fontsize=12)
fig.tight_layout()
fig.savefig(Path(__file__).with_name("old_new.png"), dpi=100)
