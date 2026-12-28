"""FEWER-SCREWS: one picture per joint, today against proposed, cut from the meshes of his CAD (export of 25 December), proposals drawn over it.
    python docs/cad/FEWER-SCREWS/pictures.py      -> front_holder.png, bracket.png, body_front.png, middle_arm.png beside this file"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, "C:/PX2work/scratch/ahead/BENCH-FRONT")
import asm  # noqa: E402

HERE = Path(__file__).resolve().parent
I = asm.inst()
RIS, HOL, RUB, LIMB, SCR, PL, PL2 = "#c9ced6", "#5b8fd0", "#5fb37a", "#d9a06b", "#8a3ffc", "#c9ced6", "#9fb4cc"
X, Y, Z = np.eye(3)


def area(name, o, n, e1, e2):
    s = asm.placed(name, I).section(plane_origin=o, plane_normal=n)
    r = Polygon()
    if s is None:
        return r
    for p in sorted((Polygon(np.c_[(e - o) @ e1, (e - o) @ e2]).buffer(0) for e in s.discrete if len(e) > 3), key=lambda p: -p.area):
        r = r.symmetric_difference(p)
    return r


def fill(ax, p, c, zo=2, ec="k", ls="-"):
    for q in getattr(p, "geoms", [p]):
        if q.is_empty or q.geom_type != "Polygon":
            continue
        v, k = [], []
        for r in [q.exterior, *q.interiors]:
            a = np.array(r.coords)
            v.append(a)
            k += [MPath.MOVETO] + [MPath.LINETO] * (len(a) - 2) + [MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(np.vstack(v), k), fc=c, ec=ec, lw=1.0, zorder=zo, ls=ls))


def page(title, left, right, size=(13, 5.2)):
    f, ax = plt.subplots(1, 2, figsize=size)
    f.suptitle(title, fontsize=19, y=0.97)
    for a, t in zip(ax, (left, right)):
        a.set_title(t, fontsize=15)
        a.set_aspect("equal")
        a.axis("off")
    return f, ax


def save(f, ax, name, x, y):
    for a in ax:
        a.set_xlim(*x)
        a.set_ylim(*y)
    f.subplots_adjust(left=0.01, right=0.99, top=0.82, bottom=0.01, wspace=0.03)
    f.savefig(HERE / name, dpi=95, facecolor="w")
    plt.close(f)


def note(a, text, xy, at, ha="center"):
    a.annotate(text, xy, at, fontsize=14, ha=ha, va="center", arrowprops=dict(arrowstyle="->", lw=1.6), zorder=9)


def holder():
    o, u, n = np.array([-278.142, 87.903, 23.4]), np.array([.9659, .2588, 0]), np.array([-.2588, .9659, 0])
    g = {k: area("A. Riser-1/" + k, o + u * 4.0, u, Z, n) for k in ("FrontLimbHolder-1", "RiserLeft-1", "25mm Limb-1", "25mm Limb-2")}
    solid = unary_union([box(-25, -3, 25, 0), box(-9.8, -4, 9.8, 0)]).difference(box(-6.65, -5, 6.65, -2.5))
    f, ax = page("Front limb holder: both screws stay, the middle gets 2 mm thicker", "TODAY", "PROPOSED")
    for j, a in enumerate(ax):
        t, up = 2.0 * j, 2.3 * j
        fill(a, g["RiserLeft-1"].union(box(-2, -9, 2, -2.5)), RIS, 1)
        for k in ("25mm Limb-1", "25mm Limb-2"):
            fill(a, g[k], LIMB)
        fill(a, solid.union(box(-25, -0.01, 25, t)).difference(unary_union([box(9.8, -5, 26, up - 3), box(-26, -5, -9.8, up - 3)])), HOL, 3)
        for s in (1, -1):
            fill(a, box(s * 17.5 - 7.5, -10.4, s * 17.5 + 7.5, up - 3), RUB, 2)
        fill(a, unary_union([box(-2, t - 8 - t, 2, t), box(-3.5, t, 3.5, t + 4)]), SCR, 5)
        a.text(0, -14, "riser", fontsize=14, ha="center", zorder=9)
        for s in (1, -1):
            a.text(s * 17.5, -7.2, "rubber", fontsize=13, ha="center", zorder=9)
            a.text(s * 17.5, -13.3, "limb", fontsize=13, ha="center", zorder=9)
    for a in ax:
        a.text(5, 7.5, "2 screws, one\nbehind the other", fontsize=13, va="center")
    note(ax[0], "2.5 mm here:\nbends too much", (-5.2, -1.2), (-17, 8))
    note(ax[1], "4.5 mm here,\nstronger metal", (-5.2, 0.6), (-17, 9))
    save(f, ax, "front_holder.png", (-29, 29), (-17, 12))


def bracket():
    g = area("A. Handles-1/BoltHoldBracket-1", np.array([-221.147, -.05, 23.6]), Z, X, Y)
    whole = unary_union([Polygon(q.exterior) for q in getattr(g, "geoms", [g])]).union(box(18.1, -2, 24.15, 4))
    ear = box(12.5, -7.5, 18.15, -5)
    f, ax = page("Bolt hold bracket, seen from above: two screws in line instead of three", "TODAY: 3 screws", "PROPOSED: 2 screws", (13, 6))
    for j, a in enumerate(ax):
        fill(a, whole, PL)
        fill(a, ear, PL2, 3)
        fill(a, Point(21.65, 1).buffer(1.5), "w", 3)
        for p in (((0, 0), (8.66, -5), (8.66, 5)) if not j else ((0, 0), (8.66, 0))):
            fill(a, Point(p).buffer(2.75), SCR, 5)
            fill(a, Point(p).buffer(1.0, 2), "w", 6)
        a.text(15.3, -9.4, "holds the bolt arm", fontsize=13, ha="center")
    save(f, ax, "bracket.png", (-7, 27), (-12, 12))


def body():
    o = np.array([0, 11.5, 0.])
    pl = area("A. Slider-1/SliderBody_OutPlateV2-1", o, Y, X, Z)
    pl = Polygon(max(getattr(pl, "geoms", [pl]), key=lambda q: q.area).exterior.coords, [r.coords for r in max(getattr(pl, "geoms", [pl]), key=lambda q: q.area).interiors])
    lo, up = (9.5, 1.0), (10.3, 18.0)
    f, ax = page("Front of the body, from the side: one screw and one pin instead of two screws", "TODAY: 2 screws, 2 nuts", "PROPOSED: 1 screw, 1 nut, 1 steel pin", (13, 5))
    for j, a in enumerate(ax):
        fill(a, pl, PL)
        for p in ((lo, up) if not j else (up,)):
            fill(a, Point(p).buffer(2.75), SCR, 5)
            fill(a, Point(p).buffer(1.25, 2), "w", 6)
        if j:
            fill(a, Point(lo).buffer(1.6), "#333333", 5)
            note(a, "3 mm pin, fitted:\nlines the plates up", (7.6, 1.0), (-22, -5.5))
    save(f, ax, "body_front.png", (-45, 17), (-11, 26))


def midarm():
    pl = area("A. Arm-1/PlateMidarmV2-2", np.array([0, 3.0, 0.]), Y, X, Z)
    pl = unary_union([pl, area("A. Arm-1/PlateMidarmV2-2", np.array([0, 1.0, 0.]), Y, X, Z), Point(-110.49, -5.15).buffer(1.6), Point(-58.8, -17.2).buffer(1.6)])
    f, ax = page("Middle arm of the lever: one screw instead of two", "TODAY: 2 screws", "PROPOSED: 1 screw", (13, 3.9))
    rear = (-54.73, -12.53)                                            # after TRIGGER-TOUCH
    for j, a in enumerate(ax):
        fill(a, pl, PL)
        for p in ((rear, (-110.49, -5.15)) if not j else (rear,)):
            fill(a, Point(p).buffer(2.75), SCR, 5)
            fill(a, Point(p).buffer(1.25, 2), "w", 6)
        for p in ((-144.1, -4.5), (-19.2, 6)):
            a.text(p[0], p[1] + 8, "pin", fontsize=14, ha="center")
            fill(a, Point(p).buffer(1.6), "#333333", 5)
    save(f, ax, "middle_arm.png", (-154, -8), (-38, 20))


if __name__ == "__main__":
    t = np.array(json.loads((HERE.parents[2] / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]["PlateMidarmV2"]["instances"][0]["transform"])
    for nm, p in (("rear, after TRIGGER-TOUCH", (-17.5, 17.85, 0)), ("front", (37.0705, 4.2221, 0))):
        print(nm, (np.array(p) @ t[:9].reshape(3, 3) + t[9:12]).round(2))
    for fn in (holder, bracket, body, midarm):
        fn()
        print(fn.__name__)
