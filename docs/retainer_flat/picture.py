"""One picture, old against new, for Gabriel. python -m docs.retainer_flat.picture [back mm]"""
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle

from docs.retainer_flat.post import corners

DB = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
AL, POST, RED, EDGE = "#dfe5ea", "#a9b8c5", "#c0392b", "#222222"


def arc(c, p, q, n=30):
    a, b = math.atan2(p[1] - c[1], p[0] - c[0]), math.atan2(q[1] - c[1], q[0] - c[0])
    b += 2 * math.pi * round((a - b) / (2 * math.pi))
    r = math.hypot(p[0] - c[0], p[1] - c[1])
    return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(a, b, n)]


def post_outline(db):
    q = corners(db, 4.85)
    half = arc((0, -5.15), (0, 4.85), q["a"]) + arc(q["c3"], q["a"], q["b"]) + arc(q["c15"], q["b"], q["e"]) + arc(q["c06"], q["e"], q["f"]) + arc((0, -db), q["g"], (1e-9, -db - 4.85))
    return np.array(half + [(-x, y) for x, y in half[::-1]])


def top(ax, new):
    t = np.linspace(0, 2 * np.pi, 600)
    x, y = 12.35 * np.cos(t), 12.35 * np.sin(t)
    ax.fill(x, np.minimum(y, 9.5) if new else y, fc=AL, ec=EDGE, lw=1.2)
    if new:
        ax.plot(*post_outline(0).T, color=EDGE, lw=1, ls=(0, (4, 3)), zorder=5)
    ax.fill(*post_outline(DB if new else 0).T, fc=POST, ec=EDGE, lw=1.4)
    ax.add_patch(Circle((0, 0), 2.55, fc="white", ec=EDGE))
    if new:
        for s in (-7.5, 7.5):
            ax.add_patch(Circle((s, 2.0), 2.5, fc=RED, ec=EDGE, zorder=6, alpha=.85))
        ax.annotate("two steel pins,\nhidden under the post", xy=(-7.9, -0.2), xytext=(-16.8, -16.2), fontsize=13, color=RED, arrowprops=dict(arrowstyle="->", color=RED))
        ax.annotate(f"back {DB:g} mm thicker", xy=(0.8, -4.85 - DB + 0.4), xytext=(1.5, -15.0), fontsize=13, arrowprops=dict(arrowstyle="->"))
        ax.annotate("flat edge", xy=(-5.5, 9.5), xytext=(-15, 12.4), fontsize=13, arrowprops=dict(arrowstyle="->"))
    else:
        for q in ((-8.5, 0), (8.5, 0), (0, -8.5)):
            ax.add_patch(Circle(q, 3.5, fc=AL, ec=EDGE, lw=1, zorder=6))
            ax.add_patch(Circle(q, 2.75, fc="#5b6670", ec=EDGE, zorder=7))
        ax.annotate("three small screws,\npost notched for them", xy=(-1.8, -9.6), xytext=(-15.5, -16.2), fontsize=13, arrowprops=dict(arrowstyle="->"))
    ax.annotate("", xy=(7.3, 4.7), xytext=(7.3, 13), arrowprops=dict(arrowstyle="-|>", color="#1f5fa8", lw=3), zorder=9)
    ax.text(8.2, 11.8, "limb pushes", fontsize=13, color="#1f5fa8")
    ax.set_xlim(-17, 17)
    ax.set_ylim(-17, 14.5)


def side(ax, new):
    k = dict(ec=EDGE, lw=1)
    bore = 3 if new else 5
    ax.add_patch(Rectangle((-16, -2.5), 16 - bore, 5, fc="#e8dcc4", **k))
    ax.add_patch(Rectangle((bore, -2.5), 16 - bore, 5, fc="#e8dcc4", **k))
    b = 4.85 + (DB if new else 0)
    n1 = 9.5 if new else 12.35
    f = [(-b - 2.6 + 2.6 * math.sin(a), 9.1 - 2.6 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 12)]
    g = [(4.85 + 2.6 - 2.6 * math.sin(a), 9.1 - 2.6 * math.cos(a)) for a in np.linspace(math.pi / 2, 0, 12)]
    P = [(-12.35, 2.5), (-12.35, 6.5), *f, (-b, 24), (4.85, 24), *g, (n1, 6.5), (n1, 2.5)] + ([] if new else [(4.85, 2.5), (4.85, 1.25), (-4.85, 1.25), (-4.85, 2.5)])
    for s in (1, -1):
        ax.fill([p[0] for p in P], [s * p[1] for p in P], fc=POST, ec=EDGE, lw=1.2)
    ax.add_patch(Rectangle((-2.5, -24), 5, 48, fc="#5b6670", ec=EDGE, lw=.8))
    if new:
        ax.add_patch(Rectangle((-0.5, -6.5), 5, 13, fc=RED, ls="--", **k))
        ax.text(7.2, 13, "pin sits beside\nthe main screw", fontsize=13, color=RED)
    else:
        ax.add_patch(Rectangle((-10, -9.5), 3, 19, fc="#5b6670", **k))
        ax.annotate("step", xy=(4.6, 1.9), xytext=(9, -11), fontsize=13, arrowprops=dict(arrowstyle="->"))
    ax.text(12.4, 0, "riser", fontsize=13, ha="center", va="center")
    ax.set_xlim(-17, 17)
    ax.set_ylim(-24.5, 24.5)


fig, ax = plt.subplots(2, 2, figsize=(10, 11.6), dpi=120, gridspec_kw=dict(height_ratios=[1, 1.25]))
for i, new in enumerate((False, True)):
    top(ax[0, i], new)
    side(ax[1, i], new)
    ax[0, i].set_title("New" if new else "Today", fontsize=20, weight="bold")
for a in ax.ravel():
    a.set_aspect("equal")
    a.axis("off")
fig.suptitle("Limb posts: two pins instead of three screws, and a thicker back", fontsize=16)
fig.tight_layout()
fig.savefig(Path(__file__).with_name("old_new.png"))
