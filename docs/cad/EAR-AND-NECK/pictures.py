"""EAR-AND-NECK: old against new, one picture each.   python docs/cad/EAR-AND-NECK/pictures.py   -> bracket_ear.png, lever_neck.png
Bracket: from the numbers of docs/fe/fewer_screws/ear.py, seen from the ear's side. Neck: TRIGGER-TOUCH's arm (three heights together), and the new back edge (midarm.py, back)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2]))
import neck_room as N  # noqa: E402
from docs.fe.fewer_screws import midarm as M  # noqa: E402
from tools import trigger_room  # noqa: E402

OLD, ADD, RED, GREEN = "#b9c6d6", "#f0a04b", "#b22222", "#287a3c"


def put(ax, g, c, z=1):
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon" and not q.is_empty:
            ax.fill(*q.exterior.xy, fc=c, ec="#333", lw=1.1, zorder=z)
            for r in q.interiors:
                ax.fill(*r.xy, fc="white", ec="#333", lw=0.9, zorder=z)


def page(title, x, y, size):
    f, ax = plt.subplots(1, 2, figsize=size, facecolor="white")
    f.suptitle(title, fontsize=19, y=0.97)
    for a, t, c in zip(ax, ("TODAY", "NEW"), (RED, GREEN)):
        a.set(aspect="equal", xlim=x, ylim=y)
        a.axis("off")
        a.set_title(t, fontsize=17, color=c)
    return f, ax


def save(f, name):
    f.subplots_adjust(left=0.01, right=0.99, top=0.83, bottom=0.01, wspace=0.03)
    f.savefig(HERE / name, dpi=95, facecolor="w")
    plt.close(f)


def ear():
    holes = unary_union([Point(15.147, 12.5).buffer(0.8), Point(15.147, 8.5).buffer(0.6)])
    base = box(-5, 0, 24.15, 2.5)
    old = unary_union([box(12.5, 0, 18.15, 17.5), box(10.25, 9, 18.15, 17.5)]).difference(holes)
    step = box(7.25, 9, 10.25, 12).difference(Point(7.25, 12).buffer(3.0, 64))
    new = unary_union([box(-5, 0, 18.15, 9), box(10.25, 9, 18.15, 17.5), step]).difference(holes)
    f, ax = page("Small bracket that holds the bolt arm: bend it up along the whole side", (-8, 27), (-4.5, 21), (13, 5.6))
    for a, g in zip(ax, (old, new)):
        put(a, base, "#dfe5ec")
        put(a, new if g is new else old, ADD if g is new else OLD, 2)
        if g is new:
            put(a, old, OLD, 3)
        a.text(16.3, 19, "bolt arm hinges here", fontsize=13, ha="center")
    ax[0].annotate("only this bit is\nbent: too weak", (12.5, 3), (2.5, 12), fontsize=15, ha="center", va="center", arrowprops=dict(arrowstyle="->", lw=1.6), zorder=9)
    ax[1].text(2.4, 5.4, "added metal", fontsize=15, ha="center", va="center", zorder=9)
    ax[1].text(1.0, 14, "same sheet,\nno extra part", fontsize=15, ha="center", va="center")
    save(f, "bracket_ear.png")


def neck():
    t = np.load(HERE.parents[2] / "docs/cad/TRIGGER-TOUCH/new_parts.npz")["A. Arm-1~PlateMidarmV2-2"]
    arm = trigger_room.layer(t, 2.45).union(trigger_room.layer(t, 1.0)).union(trigger_room.layer(t, 5.5))
    flat = lambda p: N.to_b(np.c_[p, np.zeros(len(p))])[:, [0, 2]]  # noqa: E731
    e0, e1 = (flat(N.edge(*q)) for q in ((0.0, M.R40), N.NEW))
    strip = Polygon(np.vstack([e1, e0[::-1]])).buffer(0.02).difference(arm)
    f, ax = page("Middle arm of the cocking lever: 0.5 mm more metal on the thin neck", (-34, 34), (-26, 9), (13, 5.2))
    c = flat(np.array([[-38.8, 11.0]]))[0]
    for a, new in zip(ax, (0, 1)):
        put(a, arm, OLD)
        if new:
            put(a, strip, ADD, 2)
        a.set(xlim=(c[0] - 26, c[0] + 26), ylim=(c[1] - 17, c[1] + 17))
    p = flat(np.array([M.EYE]))[0]
    for a in ax:
        a.annotate("rear pin", p, (p[0] + 1, p[1] + 9.5), fontsize=13, ha="center", arrowprops=dict(arrowstyle="->", lw=1.2), zorder=9)
    q = flat(np.array([[-38.8, 8.0]]))[0]
    ax[0].plot(*q, "o", ms=9, color=RED, zorder=9)
    ax[0].annotate("weak spot", q, (q[0] - 6, q[1] + 11), fontsize=15, ha="center", color=RED, arrowprops=dict(arrowstyle="->", lw=1.6, color=RED), zorder=9)
    s = strip.intersection(box(c[0] - 12, -99, c[0] - 8, 99)).representative_point()
    ax[1].annotate("added metal,\n1.6 mm at most", (s.x, s.y), (s.x + 14, s.y - 6), fontsize=15, ha="center", arrowprops=dict(arrowstyle="->", lw=1.6), zorder=9)
    save(f, "lever_neck.png")


if __name__ == "__main__":
    ear()
    neck()
