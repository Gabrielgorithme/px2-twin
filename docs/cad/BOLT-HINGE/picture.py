"""BOLT-HINGE: the hinge cut along the screw, today against new, drawn from the part sizes (bracket part y, x).
    python docs/cad/BOLT-HINGE/picture.py      -> hinge.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

f, ax = plt.subplots(1, 2, figsize=(12, 5.6))
f.suptitle("Bolt hold arm: a thicker hinge screw, so it does not bend if you fire with no bolt", fontsize=17, y=0.97)
for a, d, head, hh, t, c, word in ((ax[0], 2.0, 3.8, 2.0, "TODAY: 2 mm screw", "#d03b3b", "can bend"), (ax[1], 3.0, 5.5, 3.0, "NEW: 3 mm screw", "#2e8b57", "holds")):
    box = lambda x, y, w, h, col, z=2: a.add_patch(Rectangle((x, y), w, h, fc=col, ec="k", lw=1.0, zorder=z))  # noqa: E731
    box(-7.5, -4.9, 2.5, 7.9, "#9fb4cc")
    box(-1.5, -3.0, 3.0, 12, "#d9a06b")
    for s in (-1, 1):
        for y in (-4.5, -3.4):
            a.add_patch(plt.Circle((y, s * 2.25), 0.5, fc="#dddddd", ec="k", zorder=3))
    box(-8.3, -d / 2, 10, d, c, 5)
    box(1.7, -head / 2, hh, head, c, 5)
    a.set_title(t, fontsize=17)
    a.text(-6.25, -5.8, "bracket", ha="center", fontsize=13)
    a.text(0, 9.4, "arm", ha="center", fontsize=13)
    a.text(-3.9, 3.5, "spring", ha="center", fontsize=13)
    a.text(5.3, 0, word, fontsize=15, color=c, va="center", weight="bold") if word == "can bend" else a.text(5.3, 0, "holds, with\nroom to spare", fontsize=15, color=c, va="center", weight="bold")
    a.set_xlim(-9.5, 12)
    a.set_ylim(-6.6, 10.6)
    a.set_aspect("equal")
    a.axis("off")
f.tight_layout(rect=(0, 0, 1, 0.95))
f.savefig(Path(__file__).with_name("hinge.png"), dpi=100, facecolor="white")
