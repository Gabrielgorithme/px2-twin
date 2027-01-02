"""TENS-TOPO: Fusion's own tip B (as in his CAD) above, the redrawn one on its new arm below, same cameras as docs/cards/TENS-TOPO_blend.png.

    python -m docs.tens_topo.whole.tipcard <out.png> <fusion_full.step> <Tensioner_x.step> ["<foot line>"]      fusion_full.step: docs/cad/TENS-TIP-CONFIG/ on main
    python -m docs.tens_topo.whole.tipcard pair <out.png> <Tensioner_a.step> <Tensioner_b.step> "<title>" "<label a>" "<label b>" "<foot>"      two bars in place, from below and on the bow"""
import hashlib
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pyvista as pv
import trimesh

from docs.dryfire.knob_look import picture as Q
from docs.tens_topo import blend_picture as P
from docs.tens_topo import fit as F
from tools.fe.twin import part_mesh


V = [*P.V, ("Above, bolt holder off", (-200.0, 30.0, 330.0), (-206.0, 0.0, 20.0), 1.9, (1, 0, 0))]      # the three of TENS-TOPO_blend.png, and one that shows the bridge: on the bow the bolt holder lies over its middle


def kept(path, f):
    """The surface mesh of a file, made once."""
    c = F.J.REPO / f"scratch/tens_topo/mesh_{hashlib.sha256(open(path, 'rb').read()).hexdigest()[:12]}.ply"
    if not c.exists():
        f(path).export(c)
    return pv.wrap(trimesh.load(str(c))).compute_normals(feature_angle=35, split_vertices=True)


def main(out, old, new, foot="Shape to look at. Strength of the new one is not finished: by calculation, nothing tested."):
    rows = [("Fusion's tip", "the one\nyou liked", kept(old, P.raw)), ("Now", "clean surfaces,\nthin bridge\nis back", kept(new, P.stepped))]
    names = [p["node"] for p in json.load(open(F.J.REPO / f"data/meshes/{P.SETS}/parts.json", encoding="utf-8"))["parts"]]
    bow = [(part_mesh(n, P.SETS), Q.ALU if n.startswith("CableKnob") else Q.tint(n)) for n in names if not n.startswith(("Tensioner#", "LoadCable"))]
    bow += [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)]
    off = [q for q, n in zip(bow, [n for n in names if not n.startswith(("Tensioner#", "LoadCable"))]) if not n.startswith(("BoltHold", "M3x8", "BoltSpring", "M3"))]
    fig = plt.figure(figsize=(23.2, 11.6), facecolor=Q.BG)
    for j, v in enumerate(V):
        fig.text(0.112 + 0.221 * (j + 0.5), 0.965, v[0], ha="center", va="center", fontsize=28, weight="bold", color=Q.INK)
    for i, (name, sub, m) in enumerate(rows):
        y = 0.49 - 0.455 * i
        fig.text(0.056, y + 0.26, name, ha="center", va="center", fontsize=25, weight="bold", color=Q.INK)
        fig.text(0.056, y + 0.215, sub, ha="center", va="top", fontsize=17, color=Q.INK)
        for j, (_, cam, at, zoom, up) in enumerate(V):
            ax = fig.add_axes([0.112 + 0.221 * j, y, 0.218, 0.445])
            ax.axis("off")
            ax.imshow(Q.shot((off if j == 3 else bow) + [(m, Q.BAR)], [cam, at, up], (1000, 1020), zoom), aspect="auto")
    fig.text(0.5, 0.016, foot, ha="center", fontsize=17, color=Q.INK)
    fig.savefig(out, dpi=62, facecolor=Q.BG)


def pair(out, a, b, title, la, lb, foot):
    names = [n for n in (p["node"] for p in json.load(open(F.J.REPO / f"data/meshes/{P.SETS}/parts.json", encoding="utf-8"))["parts"]) if not n.startswith(("Tensioner#", "LoadCable"))]
    bow = [(part_mesh(n, P.SETS), Q.ALU if n.startswith("CableKnob") else Q.tint(n)) for n in names] + [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)]
    fig = plt.figure(figsize=(12, 11.6), facecolor=Q.BG)
    fig.text(0.5, 0.965, title, ha="center", va="center", fontsize=25, weight="bold", color=Q.INK)
    for i, (path, label, tone) in enumerate(((a, la, Q.BAD), (b, lb, Q.GOOD))):
        m, x = kept(path, P.stepped), 0.02 + 0.49 * i
        fig.text(x + 0.235, 0.915, label.split("|")[0], ha="center", va="center", fontsize=20, weight="bold", color=Q.INK)
        fig.text(x + 0.235, 0.875, label.split("|")[1], ha="center", va="center", fontsize=20, weight="bold", color=tone)
        for j, y in ((1, 0.46), (2, 0.06)):
            ax = fig.add_axes([x, y, 0.47, 0.385])
            ax.axis("off")
            ax.imshow(Q.shot(bow + [(m, Q.BAR)], [V[j][1], V[j][2], V[j][4]], (1130, 895), V[j][3]), aspect="auto")
    fig.text(0.5, 0.025, foot, ha="center", va="center", fontsize=14, color=Q.INK)
    fig.savefig(out, dpi=100, facecolor=Q.BG)


if __name__ == "__main__":
    pair(*sys.argv[2:]) if sys.argv[1] == "pair" else main(*sys.argv[1:])
