"""DRYFIRE-PARTS-CAD's picture: the mount before, and as drawn in his CAD (Tensioner_drawn.step). Same views as picture_slim.py.

    python -m docs.dryfire.parts.picture_drawn     -> docs/cad/DRYFIRE-PARTS-CAD/old_new.png"""
import matplotlib.pyplot as plt

from docs.dryfire.parts import geom as G
from docs.dryfire.parts import picture_slim as P

CAD = G.REPO / "docs/cad/DRYFIRE-PARTS-CAD"


def main():
    M = P.twin()
    old, new = M["Tensioner#1"], P.surface(CAD / "Tensioner_drawn.step")
    base = [(m, P.tint(n)) for n, m in M.items() if not n.startswith(P.OWN)]
    sets = [("Before", [(m, "#8d96a1" if n.startswith("Tensioner") else P.tint(n)) for n, m in M.items() if n.startswith(P.OWN)], old),
            ("Now in the CAD", [(new, P.NEW)] + [q for s in (1, -1) for q in P.joint(P.CASES["w13"], s)], new)]
    fig = plt.figure(figsize=(13.4, 8.6), facecolor=P.BG)
    fig.text(0.5, 0.95, "The stronger cable mount is drawn in the CAD", ha="center", va="center", fontsize=27, weight="bold", color=P.INK)
    for i, (title, extra, m) in enumerate(sets):
        x = 0.01 + 0.495 * i
        fig.text(x + 0.24, 0.875, f"{title}: {m.bounds[1][2] - m.bounds[0][2]:.1f} mm high", ha="center", va="center", fontsize=21, weight="bold", color=P.WARM if i else P.INK)
        ax = fig.add_axes([x, 0.01, 0.485, 0.83])
        ax.imshow(P.shot(base, extra, [(-95.0, 175.0, 260.0), (-196.0, 13.0, 14.0), (0, 0, 1)], (1150, 1250), 1.75))
        ax.set_axis_off()
    fig.savefig(CAD / "old_new.png", dpi=90, facecolor=P.BG)


if __name__ == "__main__":
    main()
