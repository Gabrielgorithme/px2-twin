"""GUIDE-LUG: the guide's front lug from above, old against new, cut out of the two solids in scratch/pc. -> old_new.png

    python docs/cad/GUIDE-LUG/picture.py <old.brep> <new.brep>"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def outline(brep: str) -> list:
    """Edges of the guide's cut at z 21, x -48 to -18, each as points (x, y)."""
    import gmsh

    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    v = o.importShapes(brep)
    s, _ = o.intersect([(2, o.addRectangle(-48, -6, 21, 30, 12))], v)
    o.synchronize()
    r = []
    for _, e in gmsh.model.getBoundary(s, oriented=False):
        a, b = gmsh.model.getParametrizationBounds(1, e)
        r.append(np.array(gmsh.model.getValue(1, e, np.linspace(a[0], b[0], 60))).reshape(-1, 3)[:, :2])
    gmsh.finalize()
    return r


def main() -> None:
    f, ax = plt.subplots(2, 1, figsize=(12, 9), dpi=100, facecolor="white")
    for a, brep, t, s, x in zip(ax, sys.argv[1:3], ("Before", "Now"), ("tight round, 2 mm", "wider round, 4 mm"), (-38.3, -38.2)):
        for p in outline(brep):
            p = p[(p[:, 0] > -47.99) & (p[:, 0] < -18.01)]
            a.plot(p[:, 0], p[:, 1], color="#24508a", lw=3)
        a.axhspan(-3.4, 3.4, color="#dbe6f4", zorder=0)
        a.annotate(s, (x, 3.5), (-43.5, 5.6), fontsize=17, color="#c22020", weight="bold", ha="center", arrowprops=dict(arrowstyle="-|>", color="#c22020", lw=2.5))
        a.set_title(t, fontsize=20, weight="bold", loc="left")
        a.set(xlim=(-48, -18), ylim=(-5.2, 6.6), aspect="equal")
        a.axis("off")
    f.suptitle("Bolt guide: its front lug blends in more gently", fontsize=23, weight="bold", y=0.975)
    f.text(0.5, 0.02, "The guide seen from above at its front lug, front of the bow at the right.", fontsize=13, ha="center", color="#666666")
    f.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.06, hspace=0.12)
    f.savefig(Path(__file__).with_name("old_new.png"))


if __name__ == "__main__":
    main()
