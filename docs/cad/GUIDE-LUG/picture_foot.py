"""GUIDE-LUG: the foot of the guide's slope from the side, old against new, cut out of the two solids in scratch/pc at y 3.2. -> old_new_foot.png"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import gmsh
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
feet = json.loads((HERE / "solids.json").read_text(encoding="utf-8"))["feet"]


def outline(name: str) -> list:
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    v = o.importShapes(str(HERE.parents[2] / "scratch/pc" / feet[name]["brep"]))
    r = o.addRectangle(-34, 18, 0, 16, 10)
    o.rotate([(2, r)], 0, 0, 0, 1, 0, 0, np.pi / 2)
    o.translate([(2, r)], 0, 3.2, 0)
    s, _ = o.intersect([(2, r)], v)
    o.synchronize()
    q = []
    for _, e in gmsh.model.getBoundary(s, oriented=False):
        a, b = gmsh.model.getParametrizationBounds(1, e)
        q.append(np.array(gmsh.model.getValue(1, e, np.linspace(a[0], b[0], 80))).reshape(-1, 3)[:, [0, 2]])
    gmsh.finalize()
    return q


f, ax = plt.subplots(2, 1, figsize=(12, 9), dpi=100, facecolor="white")
for a, n, t, s in zip(ax, ("foot2", "saved"), ("Before", "Now"), ("tight round, 2 mm", "long round, 20 mm")):
    for p in outline(n):
        a.plot(p[:, 0], p[:, 1], color="#24508a", lw=3)
    a.annotate(s, (-25.9, 23.75), (-29, 25.6), fontsize=18, color="#c22020", weight="bold", ha="center", arrowprops=dict(arrowstyle="-|>", color="#c22020", lw=2.5))
    a.set_title(t, fontsize=20, weight="bold", loc="left")
    a.set(xlim=(-33.9, -18.1), ylim=(19.8, 26.3), aspect="equal")
    a.axis("off")
f.suptitle("Bolt guide: the slope now starts gently", fontsize=23, weight="bold", y=0.975)
f.text(0.5, 0.02, "The guide seen from the side near its front end, front of the bow at the right.", fontsize=13, ha="center", color="#666666")
f.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.06, hspace=0.12)
f.savefig(HERE / "old_new_foot.png")
