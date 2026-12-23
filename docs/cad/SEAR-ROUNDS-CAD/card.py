"""SEAR-ROUNDS-CAD picture: the sear's cheek before and after, from the two CAD exports.
    python docs/cad/SEAR-ROUNDS-CAD/card.py -> docs/cards/SEAR-ROUNDS-CAD_done.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from shapely.geometry import box  # noqa: E402

import room as R  # noqa: E402

old, new = (R.cut(R.sear_mesh(s), 4.6) for s in (R.OLD, R.HERE / "Sear_saved.step"))
print("added mm2:", round(new.difference(old).area, 3), "removed:", round(old.difference(new.buffer(0.003)).area, 4))
print("bounds", new.bounds, [(round(g.area, 3), [round(float(v), 2) for v in g.centroid.coords[0]])
                             for g in R.polys(new.difference(old.buffer(0.003))) if g.area > 1e-3])


def fill(a, g):
    for p in R.polys(g):
        a.fill(*np.asarray(p.exterior.coords).T, color="#d5dae1", ec="#1f6fb2", lw=3)
        for i in p.interiors:
            a.fill(*np.asarray(i.coords).T, color="white", ec="#1f6fb2", lw=3)


def line(a, g):
    for p in R.polys(g):
        for r in (p.exterior, *p.interiors):
            a.plot(*np.asarray(r.coords).T, color="#d9534a", lw=2.2, ls=(0, (4, 2)))


if __name__ == "__main__":
    fig, a = plt.subplots(figsize=(12, 8), dpi=100)
    fill(a, new)
    line(a, old)
    blue, red = "#1f6fb2", "#b3261e"
    for text, at, xy in (("a little more metal in this corner", (-192.7, 18.42), (-187.0, 19.6)),
                         ("0.2 mm more metal\naround this hole", (-199.4, 0.75), (-196.0, -0.4))):
        a.annotate(text, at, xy, fontsize=20, color=blue, va="center", arrowprops={"arrowstyle": "->", "color": blue, "lw": 2.5})
    a.text(-179.3, 9.0, "Worst spot, share of\nits strength limit\n90 % \u2192 79 %", fontsize=25, weight="bold", color="#222", ha="center",
           va="center", bbox={"boxstyle": "round,pad=0.4", "fc": "white", "ec": "#9aa3af"})
    a.text(-215.5, 18.6, "blue: new", fontsize=20, color=blue)
    a.text(-215.5, 17.0, "red dashes: old", fontsize=20, color=red)
    a.set_xlim(-216, -171), a.set_ylim(-3, 21.5), a.set_aspect("equal"), a.axis("off")
    a.set_title("The sear now takes the hit on its stop with more to spare", fontsize=23)
    fig.tight_layout()
    fig.savefig(R.ROOT / "docs/cards/SEAR-ROUNDS-CAD_done.png")
