"""TENS-TOPO: the picture for Gabriel: today's bar, what the optimiser left, the one he can mill, from the same two angles, and that one on the bow. Colours and lights of KNOB-LOOK's picture.

    python -m docs.tens_topo.picture [draft]    -> docs/cards/TENS-TOPO_shapes.png (draft: scratch/tens_topo/draft.png, today's bar in every place still empty)"""
from __future__ import annotations

import json
import sys

import matplotlib
import numpy as np
import pyvista as pv

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from docs.dryfire.knob_look import picture as Q  # noqa: E402
from docs.tens_topo import fit as F  # noqa: E402
from docs.tens_topo import judge as J  # noqa: E402

SET = "px2_2027-01-01"
TEXT = J.B.HERE / "picture.json"                                 # title, one dict a column: name, mesh, lines; foot
SIZE = (760, 560)


def solid(src):
    """A shape's name, or a mesh file (STL or OBJ, frame B)."""
    if src in J.SHAPES:
        return pv.wrap(F.surface(src)[0])
    return pv.read(J.REPO / src).clean().compute_normals(auto_orient_normals=True, split_vertices=False)


def main():
    draft = "draft" in sys.argv
    T = json.loads(TEXT.read_text(encoding="utf-8"))
    at = np.array([-212.0, 0.0, 15.0])
    top, low = [tuple(at + 400 * np.array(v)) for v in ((0.75, 0.55, 1.0), (0.55, 0.75, -1.0))]
    col = T["columns"]
    fig = plt.figure(figsize=(12, 12.4), facecolor=Q.BG)
    n = len(col)
    fig.text(0.5, 0.972, T["title"], ha="center", va="center", fontsize=25, weight="bold", color=Q.INK)
    for i, c in enumerate(col):
        m, x = solid(c["mesh"]), (i + 0.5) / n
        fig.text(x, 0.932, c["name"], ha="center", fontsize=17, weight="bold", color=Q.INK)
        for cam, y in ((top, 0.735), (low, 0.545)):
            ax = fig.add_axes([i / n + 0.005, y, 1 / n - 0.01, 0.185])
            ax.imshow(Q.shot([(m, Q.BAR)], [cam, tuple(at), (0, 0, 1)], SIZE, 43, flat=True))
            ax.axis("off")
        for k, (s, tone) in enumerate(c["lines"]):
            fig.text(x, 0.515 - 0.027 * k, s, ha="center", fontsize=15 if k < 2 else 12.5, weight="bold" if k < 2 else "normal", color={"good": Q.GOOD, "bad": Q.BAD}.get(tone, Q.INK))
    parts = json.loads((J.REPO / f"data/meshes/{SET}/parts.json").read_text(encoding="utf-8"))["parts"]
    bow = [(Q.part_mesh(p["node"], SET), Q.ALU if p["node"].startswith("CableKnob") else Q.tint(p["node"])) for p in parts if not p["node"].startswith(("Tensioner#", "LoadCable"))]
    bow += [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)] + [(solid(T["on_the_bow"]), Q.BAR)]
    for i, (pos, to) in enumerate((((-85, 190, 190), (-208, 14, 14)), ((-95, 190, -150), (-206, 18, 12)))):
        ax = fig.add_axes([0.02 + 0.49 * i, 0.065, 0.47, 0.29])
        ax.imshow(Q.shot(bow, [pos, to, (0, 0, 1)], (1100, 820), 1.55))
        ax.axis("off")
    fig.text(0.5, 0.362, T["bow"], ha="center", fontsize=14, weight="bold", color=Q.INK)
    fig.text(0.5, 0.025, T["foot"], ha="center", va="center", fontsize=11.5, color=Q.INK, linespacing=1.4)
    out = J.REPO / ("scratch/tens_topo/draft.png" if draft else "docs/cards/TENS-TOPO_shapes.png")
    fig.savefig(out, dpi=100, facecolor=Q.BG)
    print(out)


if __name__ == "__main__":
    main()
