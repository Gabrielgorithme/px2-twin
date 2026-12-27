"""RISER-FLAT: cut through the rear holder at the riser's mid thickness, today against the shoulder. Uses the same solids as rear.py."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from docs.riser_flat import rear as Q

COL = {"riser": "#c9cdd2", "holder": "#7fb0dc", "steel": "#5b6168", "limb": "#e9dcc3"}


def cut(vols, gmsh, z=0.01, y0=-13.0):
    """Outline loops of a solid at height z, as point arrays."""
    o = gmsh.model.occ
    f = o.addRectangle(-66, y0, z, 60, 30)
    got, _ = o.intersect([(2, f)], vols, removeTool=False)
    o.synchronize()
    out = []
    for _, s in got:
        for loop in o.getCurveLoops(s)[1]:
            pts = []
            for c in loop:
                a, b = gmsh.model.getParametrizationBounds(1, c)
                p = gmsh.model.getValue(1, c, np.linspace(a[0], b[0], 25)).reshape(-1, 3)[:, :2]
                pts.append(p)
            seq = [pts.pop(0)]
            while pts:
                e = seq[-1][-1]
                if len(seq) == 1 and min(min(np.hypot(*(q[0] - e)), np.hypot(*(q[-1] - e))) for q in pts) > 1e-3:
                    seq[0] = seq[0][::-1]
                    e = seq[0][-1]
                k = min(range(len(pts)), key=lambda i: min(np.hypot(*(pts[i][0] - e)), np.hypot(*(pts[i][-1] - e))))
                q = pts.pop(k)
                seq.append(q if np.hypot(*(q[0] - e)) <= np.hypot(*(q[-1] - e)) else q[::-1])
            out.append(np.vstack(seq))
    return out


def solids(kind):
    import gmsh

    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add(kind)
        o = gmsh.model.occ
        r, h = Q.riser(o, kind), Q.holder(o, kind)
        if not Q.KIND[kind]["nut"]:
            r, _ = o.cut(r, [Q.ycyl(o, x, -0.5, 5, 2.0) for x in Q.KIND[kind]["screws"]])
        o.synchronize()
        return cut(r, gmsh), cut(h, gmsh)
    finally:
        gmsh.finalize()


def draw(ax, kind, title, notes):
    k = Q.KIND[kind]
    for loops, c in zip(solids(kind), ("riser", "holder")):
        from matplotlib.path import Path as P

        v = np.vstack([np.r_[q, q[:1]] for q in loops])
        code = np.concatenate([[P.MOVETO] + [P.LINETO] * (len(q) - 1) + [P.CLOSEPOLY] for q in loops])
        ax.add_patch(matplotlib.patches.PathPatch(P(v, code), fc=COL[c], ec="#333", lw=1.0))
    for x in k["screws"]:
        lo = Q.WIN - 4.6 if k["nut"] else -0.5
        ax.add_patch(plt.Rectangle((x - 2, lo), 4, 7.5 - lo, fc=COL["steel"], ec="#333", lw=0.8))
        ax.add_patch(plt.Rectangle((x - 3.5, 7.5), 7, 4, fc=COL["steel"], ec="#333", lw=0.8))
        if k["nut"]:
            ax.add_patch(plt.Rectangle((x - 4, Q.WIN - 0.8), 8, 0.8, fc="#8b9198", ec="#333", lw=0.8))
            ax.add_patch(plt.Rectangle((x - 3.5, Q.WIN - 4.0), 7, 3.2, fc=COL["steel"], ec="#333", lw=0.8))
    if kind == "pin":
        ax.add_patch(plt.Rectangle((Q.PIN_S - 5, Q.WIN), 10, 12, fc="#3f454c", ec="#111", lw=0.8))
    ax.set_title(title, fontsize=22, pad=14, loc="left")
    for txt, xy, at in notes:
        ax.annotate(txt, xy, at, fontsize=15, ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color="#b3261e", lw=1.8), color="#222")
    ax.set_xlim(-66, -14)
    ax.set_ylim(-13, 21)
    ax.set_aspect("equal")
    ax.axis("off")


if __name__ == "__main__":
    f, a = plt.subplots(1, 2, figsize=(15, 6))
    draw(a[0], "pin", "today", [])
    draw(a[1], sys.argv[1], sys.argv[1], [])
    f.savefig(Path("scratch/rf/pic.png"), dpi=80)
