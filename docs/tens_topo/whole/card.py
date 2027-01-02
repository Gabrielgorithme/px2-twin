"""TENS-TOPO: the one picture for Gabriel: today's bar above, the new one below, from above, from below and on the bow.

    python -m docs.tens_topo.whole.card <out.png> <new STEP, frame B> "<title>" "<under today>" "<under new>" """
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from docs.dryfire.knob_look import picture as Q
from docs.tens_topo import fit as F
from docs.tens_topo import whole_picture as W
from tools.fe.twin import part_mesh

VIEWS = [("From above", (-212.0, -0.05, 260.0), (-212.0, -0.05, 15.0), 1.02, (1, 0, 0), False), ("From below", (-212.0, -0.05, -230.0), (-212.0, -0.05, 15.0), 1.02, (1, 0, 0), False),
         ("On the bow", (-20.0, 190.0, 250.0), (-190.0, 12.0, 12.0), 1.7, (0, 0, 1), True)]


def main(out, new, title, a, b):
    import pyvista as pv
    t = F.surface("today", 0.6)[0]
    today = pv.wrap(t).compute_normals(feature_angle=35, split_vertices=True)
    names = [p["node"] for p in json.load(open(F.J.REPO / f"data/meshes/{W.SETS}/parts.json", encoding="utf-8"))["parts"]]
    bow = [(part_mesh(n, W.SETS), Q.ALU if n.startswith("CableKnob") else Q.tint(n)) for n in names if not n.startswith(("Tensioner#", "LoadCable"))]
    bow += [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)]
    fig = plt.figure(figsize=(15, 10.6), facecolor=Q.BG)
    fig.text(0.5, 0.965, title, ha="center", va="center", fontsize=25, weight="bold", color=Q.INK)
    for j, v in enumerate(VIEWS):
        fig.text((j + 0.5) / 3, 0.915, v[0], ha="center", va="center", fontsize=17, color=Q.INK)
    for i, (m, s) in enumerate(((today, a), (W.shape(new), b))):
        for j, (_, cam, at, zoom, up, on) in enumerate(VIEWS):
            ax = fig.add_axes([j / 3 + 0.004, 0.475 - 0.45 * i, 1 / 3 - 0.008, 0.42])
            ax.axis("off")
            ax.imshow(Q.shot((bow if on else []) + [(m, Q.BAR)], [cam, at, up], (1000, 900), zoom), aspect="auto")
        fig.text(0.012, 0.865 - 0.45 * i, s, va="center", fontsize=19, weight="bold", color=Q.INK)
    fig.savefig(out, dpi=100, facecolor=Q.BG)


if __name__ == "__main__":
    main(*sys.argv[1:])
