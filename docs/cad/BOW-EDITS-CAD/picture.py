"""Two old-against-new pictures that no study had: the cam axle and the outer plate's hole edge, to scale from the saved sizes.   python docs/cad/BOW-EDITS-CAD/picture.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

HERE = Path(__file__).resolve().parent
ALU, PIN, CAM, NEW, EDGE = "#c9ced6", "#6f7f95", "#f0d58a", "#d9480f", "#39424e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15})


def rect(a, x, y, w, h, c, z=2):
    a.add_patch(Rectangle((x, y), w, h, fc=c, ec=EDGE, lw=1.1, zorder=z))


def tell(a, text, at, to):
    a.annotate(text, at, to, color=NEW, fontsize=16, ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color=NEW, lw=2), zorder=9)


def pair(title, name, h, draw):
    f, ax = plt.subplots(1, 2, figsize=(12, h), dpi=100)
    f.suptitle(title, fontsize=23, fontweight="bold", x=.03, ha="left")
    for new, a in enumerate(ax):
        a.set_aspect("equal")
        a.axis("off")
        a.set_title(("Before", "After")[new], fontsize=19, fontweight="bold")
        draw(a, new)
    f.subplots_adjust(left=.03, right=.97, top=.82, bottom=.03, wspace=.06)
    f.savefig(HERE / name, facecolor="white")
    plt.close(f)


def axle(a, new):
    a.set_xlim(-19, 19)
    a.set_ylim(-12, 12)
    L = (26.1, 26.2)[new] / 2
    rect(a, -4.2, -7.8, 8.4, 15.6, CAM)
    for s in (1, -1):                                                   # clamp foot: from 4.6 out, hole 8.5 deep, floor behind it once closed
        x0, x1, end = 4.6, 13.1, 15.1
        if new:
            p = [(x0, 7), (end, 7), (end, -7), (x0, -7), (x0, -3.025), (x1, -3.025), (x1, 3.025), (x0, 3.025)]
            a.add_patch(Polygon([(s * x, y) for x, y in p], fc=ALU, ec=EDGE, lw=1.1))
        else:
            for y in (3.025, -7):
                rect(a, min(s * x0, s * end), y, end - x0, 3.975, ALU)
    rect(a, -L, -3, 2 * L, 6, PIN, 3)
    a.text(0, 5, "cam", ha="center", fontsize=15)
    a.text(10, 4.4, "clamp", ha="center", fontsize=15)
    a.text(0, 0, "axle", ha="center", va="center", color="white", fontsize=16, zorder=5)
    if new:
        tell(a, "closed end", (14.2, -1), (12.5, -10.4))
    a.text(-5, -10.6, ("cut to 26.1", "cut to 26.3 to 26.4")[new], ha="center", fontsize=17, fontweight="bold")


def edge(a, new):
    r = (0, .3)[new]
    a.set_xlim(-4.2, 4.2)
    a.set_ylim(-3.4, 2.4)
    import numpy as np
    t = np.linspace(0, np.pi / 2, 20)
    for s in (1, -1):                                                   # plate cut through the hole; its outer face on top
        p = [(1.5, -2)] + ([(1.5 + r - r * np.cos(u), -r + r * np.sin(u)) for u in t] if new else [(1.5, 0)]) + [(4, 0), (4, -2)]
        a.add_patch(Polygon([(s * x, y) for x, y in p], fc=ALU, ec=EDGE, lw=1.4))
    a.text(0, -1.2, "hole", ha="center", fontsize=16)
    a.text(2.8, -1.2, "plate", ha="center", fontsize=16)
    tell(a, ("sharp edge", "small round, 0.3")[new], (1.55 + r / 3, -.02), (0, 1.5))


pair("The cam axle sits in closed holes and is a little longer", "axle_old_new.png", 5.2, axle)
pair("Outer body plate: the lever pin's hole loses its sharp edge", "plate_edge_old_new.png", 5.2, edge)
