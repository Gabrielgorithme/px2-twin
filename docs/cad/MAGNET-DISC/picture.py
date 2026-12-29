"""MAGNET-DISC: old against new, a cut across the bow through the magnets, lever folded.  -> old_new.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), facecolor="white")
AL, STEEL, MAG = "#c9d3dc", "#5b6570", "#d1495b"


def box(a, x0, x1, z0, z1, c):
    a.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, facecolor=c, edgecolor="#333", lw=1.2))


for new, a in enumerate(axs):
    d, top, half = (1.7, 4.6, 5.0) if new else (1.1, 4.5, 4.5)
    for s in (-1, 1):
        box(a, *sorted((s * 3.5, s * 7.5)), 0, 6.2, AL)
        box(a, *sorted((s * 3.5, s * (3.5 + d))), 2.4, top, "white")
    box(a, -half, half, 2.4, 4.4, MAG if new else STEEL)
    box(a, -3, 3, 0.4, 2.4, MAG)
    box(a, -4.5, 4.5, -7.6, -1.744, AL)
    box(a, -3.1, 3.1, -3.944, -1.744, "white")
    box(a, -3, 3, -3.944, -1.944, MAG)
    a.text(0, 3.4, "bought magnet 10 x 3 x 2" if new else "steel strip, cut and filed", ha="center", va="center", color="white", fontsize=12)
    for z in (1.4, -2.94):
        a.text(0, z, "magnet 6 x 2", ha="center", va="center", color="white", fontsize=12)
    a.text(0, -6.2, "hand bar of the cocking lever", ha="center", fontsize=12)
    for s in (-1, 1):
        a.text(s * 6.4, 0.9, "body\nplate", ha="center", fontsize=11)
    a.set_xlim(-8.5, 8.5)
    a.set_ylim(-7.8, 6.6)
    a.set_aspect("equal")
    a.axis("off")
    a.set_title("New: a magnet as bought" if new else "Old: a steel piece to make", fontsize=17)
fig.tight_layout()
fig.savefig(Path(__file__).with_name("old_new.png"), dpi=100)
