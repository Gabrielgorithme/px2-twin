"""DRYFIRE-GAINS: the two pictures, cut from the CAD exports.
    python -m docs.dryfire.gains.cards    -> docs/cards/DRYFIRE-GAINS_done.png (knob lip, old against new), DRYFIRE-GAINS_clamp.png (limb clamp, old against new)"""
from pathlib import Path

import gmsh
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path as P

REPO = Path(__file__).resolve().parents[3]
CAD = REPO / "docs/cad/DRYFIRE-GAINS"


def cut(step, axis, at):
    """The part's section with the plane axis = at: triangles (n, 3, 3)."""
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        o = gmsh.model.occ
        v = [e for e in o.importShapes(str(step)) if e[0] == 3]
        r = o.addRectangle(-100, -100, 0, 200, 200)
        if axis == "x":
            o.rotate([(2, r)], 0, 0, 0, 0, 1, 0, np.pi / 2)
            o.translate([(2, r)], at, 0, 0)
        else:
            o.rotate([(2, r)], 0, 0, 0, 1, 0, 0, np.pi / 2)
            o.translate([(2, r)], 0, at, 0)
        out, _ = o.intersect([(2, r)], v)
        o.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", 0.25)
        gmsh.model.mesh.generate(2)
        t, x, _ = gmsh.model.mesh.getNodes()
        ix = np.zeros(int(t.max()) + 1, int)
        ix[t.astype(int)] = np.arange(len(t))
        tri = np.concatenate([gmsh.model.mesh.getElementsByType(2, s)[1] for d, s in out if d == 2]).reshape(-1, 3)
        return x.reshape(-1, 3)[ix[tri.astype(int)]]
    finally:
        gmsh.finalize()


def draw(ax, tri, i, j, **k):
    p = P.make_compound_path(*[P(np.r_[t[:, [i, j]], t[:1, [i, j]]], closed=True) for t in tri])
    ax.add_patch(PathPatch(p, lw=0.6, ec=k["fc"], **k))


def done():
    old, new = (cut(CAD / f"CableKnob_{k}.step", "y", 0.0) for k in ("old", "k40"))
    fig, ax = plt.subplots(figsize=(12, 7), dpi=100)
    draw(ax, new, 0, 2, fc="#e67e22")
    draw(ax, old, 0, 2, fc="#aab4be")
    ax.set(xlim=(2.2, 9.6), ylim=(-0.35, 4.6), aspect="equal")
    ax.axis("off")
    ax.annotate("new metal", (5.35, 3.15), (3.0, 4.25), fontsize=26, weight="bold", color="#b34f08", ha="center", arrowprops=dict(arrowstyle="-|>", color="#b34f08", lw=2))
    ax.text(4.75, 1.0, "old (grey)", fontsize=18, color="#20262c", ha="center")
    ax.text(8.0, 2.0, "cable sits\nhere", fontsize=18, ha="center", va="center", color="#44505c")
    fig.suptitle("Done: the thin lip on the cable knob is thicker, 1.0 mm instead of 0.8.\nBy calculation, a dry fire no longer bends it for good.", fontsize=21)
    fig.savefig(REPO / "docs/cards/DRYFIRE-GAINS_done.png", facecolor="white")


def clamp():
    old, new = (cut(CAD / f"LimbClamp_{k}.step", "x", 10.66) for k in ("g1", "s31"))
    fig, ax = plt.subplots(figsize=(12, 7), dpi=100)
    draw(ax, new, 2, 1, fc="#e67e22")
    draw(ax, old, 2, 1, fc="#aab4be")
    ax.text(-13.6, -5.7, "cam axle goes here", fontsize=18, ha="center", va="center", color="#44505c")
    ax.text(-10.0, -1.3, "limb goes in this slot", fontsize=18, ha="center", va="center", color="#44505c")
    ax.text(-12.6, -3.4, "old (grey)", fontsize=18, ha="center", va="center", color="#20262c")
    ax.annotate("new metal\n0.1 mm", (-10.6, -4.77), (-12.2, -6.95), fontsize=26, weight="bold", color="#b34f08", ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color="#b34f08", lw=2))
    ax.set(xlim=(-16.6, -3.4), ylim=(-7.75, -0.6), aspect="equal")
    ax.axis("off")
    fig.suptitle("Done: 0.1 mm more metal between the limb and the cam axle.\nBy calculation, a dry fire no longer stretches the clamp there.", fontsize=21)
    fig.savefig(REPO / "docs/cards/DRYFIRE-GAINS_clamp.png", facecolor="white")


if __name__ == "__main__":
    done()
    clamp()
