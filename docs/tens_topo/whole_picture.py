"""One picture: Fusion's whole bars as they came beside the clean solids made from them, in Gabriel's two views and on the bow.

    python -m docs.tens_topo.whole_picture <out.png> "<title>" <file> ["<title>" <file> ...]      STL or STEP, frame B"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv
import trimesh

from docs.dryfire.knob_look import picture as Q
from docs.tens_topo import fit as F
from docs.tens_topo import stripes as Z
from tools.fe.twin import part_mesh

SETS = "px2_2027-01-01"
VIEWS = [("From above", (-212.0, -0.05, 260.0), (-212.0, -0.05, 15.0), 1.25, (1, 0, 0), False), ("From below", (-212.0, -0.05, -230.0), (-212.0, -0.05, 15.0), 1.25, (1, 0, 0), False),
         ("Close, below", (-150.0, 75.0, -60.0), (-203.0, 24.0, 15.0), 2.3, (0, 0, 1), False), ("On the bow", (-20.0, 190.0, 250.0), (-188.0, 8.0, 12.0), 1.5, (0, 0, 1), True)]


def shape(f):
    """As it is, with its own normals; a raw mesh is only joined at its corners."""
    P, T, N = Z.load(f)
    m = pv.PolyData.from_regular_faces(P, T)
    m.point_data["Normals"] = N.astype(np.float32)
    m.point_data.active_normals_name = "Normals"
    return m


def main(out, *a):
    S = [(t, shape(f)) for t, f in zip(a[::2], a[1::2])]
    names = [p["node"] for p in json.load(open(F.J.REPO / f"data/meshes/{SETS}/parts.json", encoding="utf-8"))["parts"]]
    bow = [(part_mesh(n, SETS), Q.ALU if n.startswith("CableKnob") else Q.tint(n)) for n in names if not n.startswith(("Tensioner#", "LoadCable"))]
    bow += [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)]
    w, h = 1 / len(VIEWS), 0.9 / len(S)
    fig = plt.figure(figsize=(22, 5.6 * len(S)), facecolor=Q.BG)
    for j, v in enumerate(VIEWS):
        fig.text(w * (j + 0.5), 0.975, v[0], ha="center", va="center", fontsize=24, weight="bold", color=Q.INK)
    for i, (t, m) in enumerate(S):
        for j, (_, cam, at, zoom, up, on) in enumerate(VIEWS):
            ax = fig.add_axes([w * j + 0.003, 0.95 - h * (i + 1) - 0.02 * i, w - 0.006, h])
            ax.axis("off")
            ax.imshow(Q.shot((bow if on else []) + [(m, Q.BAR)], [cam, at, up], (1000, 1000), zoom), aspect="auto")
            if j == 0:
                ax.text(0.02, 0.97, t, transform=ax.transAxes, va="top", fontsize=20, weight="bold", color=Q.INK)
    fig.savefig(out, dpi=80, facecolor=Q.BG)


if __name__ == "__main__":
    main(*sys.argv[1:])
