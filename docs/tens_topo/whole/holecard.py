"""TENS-TOPO: the approved bar beside the final one, knob lifted off, so that the rounded edge of its hole shows; below both, the bar on the bow, where they look the same.

    python -m docs.tens_topo.whole.holecard <out.png> <approved's %> <final's %>"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from docs.dryfire.knob_look import picture as Q
from docs.tens_topo import blend_picture as P
from docs.tens_topo import fit as F
from docs.tens_topo.whole.tipcard import V, kept
from tools.fe.twin import part_mesh

RES = F.J.B.HERE / "result"


def main(out, a, b):
    names = [n for n in (p["node"] for p in json.load(open(F.J.REPO / f"data/meshes/{P.SETS}/parts.json", encoding="utf-8"))["parts"]) if not n.startswith(("Tensioner#", "LoadCable"))]
    bow = [(part_mesh(n, P.SETS), Q.ALU if n.startswith("CableKnob") else Q.tint(n)) for n in names] + [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)]
    fig = plt.figure(figsize=(12, 11.2), facecolor=Q.BG)
    fig.text(0.5, 0.965, "Knob hole: edge rounded, hidden under the knob", ha="center", va="center", fontsize=25, weight="bold", color=Q.INK)
    s = (*F.J.S, 18.0)
    for i, (n, label, u, tone) in enumerate((("bridge", "The one you liked", a, Q.BAD), ("bridge_round", "Final", b, Q.GOOD))):
        m, x = kept(str(RES / f"Tensioner_{n}.step"), P.stepped), 0.02 + 0.49 * i
        fig.text(x + 0.235, 0.915, label, ha="center", va="center", fontsize=20, weight="bold", color=Q.INK)
        fig.text(x + 0.235, 0.875, f"{u} % of its limit", ha="center", va="center", fontsize=20, weight="bold", color=tone)
        for what, cam, y, zoom, flat in (([(m, Q.BAR)], [(s[0] + 60, s[1] + 45, s[2] + 75), s, (0, 0, 1)], 0.46, 15, True), (bow + [(m, Q.BAR)], [V[2][1], V[2][2], V[2][4]], 0.06, V[2][3], False)):
            ax = fig.add_axes([x, y, 0.47, 0.385])
            ax.axis("off")
            ax.imshow(Q.shot(what, cam, (1130, 895), zoom, flat=flat), aspect="auto")
    fig.text(0.5, 0.025, "By calculation, nothing tested. Limit: the metal starts to bend for good, in an accidental dry fire. Aim: 85 % or less.", ha="center", va="center", fontsize=13, color=Q.INK)
    fig.savefig(out, dpi=100, facecolor=Q.BG)


if __name__ == "__main__":
    main(*sys.argv[1:])
