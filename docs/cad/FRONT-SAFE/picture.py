"""FRONT-SAFE: the two pictures, old against new, cut and drawn from the CAD solids.   python docs/cad/FRONT-SAFE/picture.py"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cam_dot import mesh  # noqa: E402

INK, RED, GREEN = "#222222", "#c62828", "#2e7d32"


def arrow(a, text, xy, at, color=INK):
    a.annotate(text, xy=xy, xytext=at, fontsize=13, color=color, ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6))


def cushion():
    """section through the screw, along the limb; up = towards the limb. Limb face at full draw: 1.41 to 1.44 above an M3x8's tip (cushion_gap.json)"""
    fig, ax = plt.subplots(1, 2, figsize=(12, 6.4))
    for a, new in zip(ax, (False, True)):
        limb = 6.44                                             # seen from the holder's seat z 0: tip of the 8 mm screw 5.0, gap 1.44
        a.add_patch(Rectangle((-13, limb), 26, 5, fc="#c9b27c", ec=INK))
        a.text(9.6, limb + 2.5, "limb", ha="center", va="center", fontsize=14)
        s = [(-7.5, 0), (-7.5, 1.5), (-6.3, 4.2), (-4.6, limb), (3.6, limb), (6.2, 3.8), (7.5, 1.5), (7.5, 0)]
        a.add_patch(Polygon(s, fc="#5b6470", ec=INK))
        for x0, x1 in ((-13, -0.5 - 1.55), (-0.5 + 1.55, 13)):
            a.add_patch(Rectangle((x0, -3), x1 - x0, 3, fc="#cfd8dc", ec=INK))
        a.text(9.6, -1.5, "holder", ha="center", va="center", fontsize=14)
        a.text(-5.0, 1.6, "rubber", ha="center", va="center", fontsize=13, color="white")
        if new:
            a.add_patch(Polygon([(-2, 0.4), (-2, -3.1), (-2.7, -3.1), (-1.8, -6.6), (0.8, -6.6), (1.7, -3.1), (1, -3.1), (1, 0.4)], fc="#5b6470", ec="#5b6470"))
            arrow(a, "printed in one piece,\npulled through the same hole", (1.1, -5.0), (7.6, -5.6), GREEN)
        else:
            a.add_patch(Rectangle((-1.75, 0), 2.5, limb, fc="white", ec=INK))
            a.add_patch(Rectangle((-2.0, -3), 3.0, 8, fc="#8d99a6", ec=INK))
            a.add_patch(Rectangle((-3.25, -6), 5.5, 3, fc="#8d99a6", ec=INK))
            a.add_patch(Rectangle((-2.0, 5.0), 3.0, 2.0, fc="none", ec=RED, lw=2, ls="--"))
            arrow(a, "a screw 2 mm longer\npresses into the limb", (1.1, 6.6), (8.2, 13.0), RED)
        a.set_title("New: no screw, nothing to get wrong" if new else "Today: a steel screw points at the limb", fontsize=17, color=GREEN if new else RED)
        a.set_xlim(-13, 13)
        a.set_ylim(-8, 15)
        a.set_aspect("equal")
        a.axis("off")
    fig.tight_layout()
    fig.savefig(HERE / "cushion_old_new.png", dpi=100, facecolor="white")


def outline(a, m, flip):
    n = m.face_normals[:, 2]
    f = m.triangles[n > 0.02][:, :, :2] * [1, -1 if flip else 1]
    shade = np.clip(0.55 + 0.35 * n[n > 0.02], 0, 1)
    z = m.triangles[n > 0.02][:, :, 2].mean(1)
    o = np.argsort(z)
    from matplotlib.collections import PolyCollection
    c = np.c_[shade[o] * 0.86, shade[o] * 0.90, shade[o] * 0.94]
    a.add_collection(PolyCollection(f[o], facecolors=c, edgecolors=c, linewidths=0.3))


def cam():
    m = mesh("LeftCam")
    over = m.copy()
    over.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))      # turned over: the cable side faces up
    fig, ax = plt.subplots(1, 2, figsize=(12, 6.6))
    for a, part, good in ((ax[0], m, True), (ax[1], over, False)):
        outline(a, part, not good)
        if good:
            a.add_patch(Circle((-16.5, 17.5), 2.0, fc="#263238", ec="black"))
            arrow(a, "dot", (-18.4, 17.3), (-29, 14), GREEN)
        a.set_title("Dot up: right" if good else "No dot in sight: cam on the wrong side", fontsize=17, color=GREEN if good else RED)
        a.set_xlim(-35, 20)
        a.set_ylim(-35, 32)
        a.set_aspect("equal")
        a.axis("off")
    fig.suptitle("Today both look right: the wrong cam fits, and the string runs 4 mm too low", fontsize=15)
    fig.tight_layout()
    fig.savefig(HERE / "cam_dot_old_new.png", dpi=100, facecolor="white")


cushion()
cam()
