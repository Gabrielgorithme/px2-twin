"""The one picture of route 1: Fusion's tip B as it is in his CAD beside the blended bar, in his own two views and on the bow.

    python -m docs.tens_topo.blend_picture <fusion_full.step>      -> docs/cards/TENS-TOPO_blend.png
fusion_full.step: docs/cad/TENS-TIP-CONFIG/ on main (the new metal of his configuration "Tip B Fusion"; the mount is today's)."""
import json
import sys

import gmsh
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv
import trimesh

from docs.dryfire.knob_look import picture as Q
from docs.tens_topo import build as B
from docs.tens_topo import fit as F
from tools.fe.twin import part_mesh

SETS = "px2_2027-01-01"
V = [("Behind the knob", (-140.0, 82.0, 135.0), (-197.0, 32.0, 19.0), 2.3, (0, 0, 1)), ("From below", (-198.0, 31.0, -200.0), (-198.0, 31.0, 14.0), 2.5, (-0.753, -0.658, 0)), ("On the bow", (-20.0, 190.0, 250.0), (-188.0, 8.0, 12.0), 1.5, (0, 0, 1))]


def stepped(path, h=0.6):
    gmsh.initialize()
    try:
        o = gmsh.option.setNumber
        o("General.Terminal", 0)
        w = [e for e in gmsh.model.occ.importShapes(path) if e[0] == 3]
        gmsh.model.occ.affineTransform(w, B.AFFINE)
        gmsh.model.occ.synchronize()
        for k, v in (("MeshSizeMax", h), ("MeshSizeMin", 0.1), ("MeshSizeFromCurvature", 24), ("Algorithm", 5)):
            o("Mesh." + k, v)
        gmsh.model.mesh.generate(2)
        t, x, _ = gmsh.model.mesh.getNodes()
        ix = np.zeros(int(t.max()) + 1, int)
        ix[t] = np.arange(len(t))
        m = trimesh.Trimesh(x.reshape(-1, 3), ix[gmsh.model.mesh.getElementsByType(2)[1]].reshape(-1, 3))
    finally:
        gmsh.finalize()
    m.merge_vertices(digits_vertex=5)
    if m.volume < 0:
        m.invert()
    return m


def raw(path):
    """His configuration: today's mount and a sleeve at each knob, the imported metal joined to them."""
    x = lambda q: q - 247.4868  # noqa: E731
    boxes = [trimesh.creation.box(bounds=[[x(-8), -40, 0], [x(24.5), 40, 40]]), trimesh.creation.box(bounds=[[x(20), -8.85, 0], [x(33), 8.75, 40]]), trimesh.creation.box(bounds=[[x(20), -1.95, 0], [x(36.6), 1.85, 40]])]
    for y in (B.S[1], 2 * B.YM - B.S[1]):
        c = trimesh.creation.cylinder(7.6, 60, sections=160)
        c.apply_translation([B.S[0], y, 15])
        boxes.append(c)
    old = trimesh.boolean.intersection([F.surface("today")[0], trimesh.boolean.union(boxes, engine="manifold")], engine="manifold")
    return trimesh.boolean.union([old, stepped(path)], engine="manifold")


def main(path, shape="blend"):
    F.J.SHAPES.setdefault(shape, f"docs/tens_topo/result/Tensioner_{shape}.step")
    S = [("Fusion's tip", "as it is now\nin your CAD", raw(path)), ("Blended", "one body,\nsoft edges", stepped(str(F.J.REPO / F.J.SHAPES[shape])))]
    names = [p["node"] for p in json.load(open(F.J.REPO / f"data/meshes/{SETS}/parts.json", encoding="utf-8"))["parts"]]
    base = [(part_mesh(n, SETS), Q.ALU if n.startswith("CableKnob") else Q.tint(n)) for n in names if not n.startswith(("Tensioner#", "LoadCable"))]
    base += [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)]
    fig = plt.figure(figsize=(18, 11.6), facecolor=Q.BG)
    for j, v in enumerate(V):
        fig.text(0.14 + 0.285 * (j + 0.5), 0.965, v[0], ha="center", va="center", fontsize=28, weight="bold", color=Q.INK)
    for i, (name, sub, m) in enumerate(S):
        y = 0.49 - 0.455 * i
        fig.text(0.07, y + 0.26, name, ha="center", va="center", fontsize=25, weight="bold", color=Q.INK)
        fig.text(0.07, y + 0.215, sub, ha="center", va="top", fontsize=17, color=Q.INK)
        for j, (_, cam, at, zoom, up) in enumerate(V):
            ax = fig.add_axes([0.14 + 0.285 * j, y, 0.281, 0.445])
            ax.axis("off")
            ax.imshow(Q.shot(base + [(pv.wrap(m), Q.BAR)], [cam, at, up], (1000, 1020), zoom), aspect="auto")
    fig.text(0.5, 0.016, "Shape to look at. Blended is 1.4 mm wider on each side of the knob: slimmer came out too weak. By calculation, nothing tested.", ha="center", fontsize=17, color=Q.INK)
    fig.savefig(F.J.REPO / "docs/cards/TENS-TOPO_blend.png", dpi=80, facecolor=Q.BG)


if __name__ == "__main__":
    main(*sys.argv[1:])
