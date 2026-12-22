"""PLATE-ROUNDS-CAD: the one picture for Gabriel, old against new: real cuts of the right plate through the screw recess (frame B, x 3.95).

    python docs/cad/PLATE-ROUNDS-CAD/card.py   -> docs/cards/PLATE-ROUNDS-CAD_done.png   (needs scratch/plate_rounds/saved_B.step: recess_fe.saved_step())
"""
import json, sys
from pathlib import Path
import numpy as np, shapely, shapely.ops
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P, Circle

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
X = 3.95; METAL, NEW, INK, RED = "#c9ced6", "#e07b1a", "#222222", "#b3261e"


def cut(step):
    import gmsh
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); occ = gmsh.model.occ
    V = [v for v in occ.importShapes(str(step)) if v[0] == 3]
    r = occ.addRectangle(-40, -40, 0, 80, 80); occ.rotate([(2, r)], 0, 0, 0, 0, 1, 0, np.pi / 2); occ.translate([(2, r)], X, 0, 0)
    S, _ = occ.intersect([(2, r)], V); occ.synchronize(); L = []
    for _, f in S:
        for _, c in gmsh.model.getBoundary([(2, f)], oriented=False):
            lo, hi = [float(q[0]) for q in gmsh.model.getParametrizationBounds(1, abs(c))]
            Q = np.array(gmsh.model.getValue(1, abs(c), list(np.linspace(lo, hi, 60)))).reshape(-1, 3)
            L.append(shapely.LineString(np.round(np.c_[-Q[:, 1], Q[:, 2]], 4)))
    gmsh.finalize()
    return shapely.unary_union(list(shapely.ops.polygonize(shapely.unary_union(shapely.set_precision(L, 1e-3)))))


def main():
    old, new = cut(REPO / "docs/fe/inputs/PlateSliderV3_M_CARW.step"), cut(REPO / "scratch/plate_rounds/saved_B.step")
    u = json.loads((HERE / "fe_rounds.json").read_text())["rows"]["saved"]; after = max(u["lane"]["u"], u["recess"]["u"])
    fig, axs = plt.subplots(1, 2, figsize=(12, 8.4), facecolor="white")
    add = [g for g in getattr(new.difference(old.buffer(1e-3)), "geoms", [new.difference(old)]) if g.area > 0.005]
    print("added in this cut, mm2:", [round(g.area, 4) for g in add])
    for ax, s, t, n, c in ((axs[0], old, "Before", "98 %", RED), (axs[1], new, "After", f"{100 * after:.0f} %", "#2e7d32")):
        for g in getattr(s, "geoms", [s]):
            ax.add_patch(P(np.asarray(g.exterior.coords), fc=METAL, ec=INK, lw=1.3))
        if s is new:
            for g in add: ax.add_patch(P(np.asarray(g.exterior.coords), fc=NEW, ec=NEW, lw=1.5))
        ax.set_xlim(3.2, 10.8); ax.set_ylim(8.2, 18.6); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(t, fontsize=20, loc="left"); ax.set_title(n, fontsize=36, color=c, loc="right", weight="bold")
        ax.text(8.75, 14.8, "screw\nrecess", ha="center", va="center", fontsize=12)
        ring = dict(fill=False, ec=c if s is old else NEW, lw=2.2)
        ax.add_patch(Circle((7.65, 12.55), 0.62, **ring)); ax.add_patch(Circle((7.7, 10.35), 0.95, **ring))
    ar = dict(arrowstyle="->", color=INK, lw=1.4)
    axs[0].annotate("sharp corners", (7.05, 12.4), (3.3, 8.5), arrowprops=ar, fontsize=14); axs[0].annotate("", (6.85, 9.9), (5.3, 8.85), arrowprops=ar)
    axs[1].annotate("rounded corners", (7.05, 12.4), (3.3, 8.5), arrowprops=ar, fontsize=14); axs[1].annotate("", (6.85, 9.9), (5.6, 8.85), arrowprops=ar)
    fig.suptitle("Right carriage plate: the two weak corners are now rounded", fontsize=20, x=0.04, ha="left", y=0.98)
    fig.text(0.04, 0.03, "Big number: how much of its fatigue limit the weakest corner uses at each cocking (simulated, goal 85 % or less).", fontsize=13)
    fig.subplots_adjust(left=0.03, right=0.98, top=0.84, bottom=0.07, wspace=0.05)
    fig.savefig(REPO / "docs/cards/PLATE-ROUNDS-CAD_done.png", dpi=100)


if __name__ == "__main__":
    main()
