"""DRYFIRE-PARTS: the picture for Gabriel, today's Tensioner side beside the new one (surface meshes written by geom.py).

    python -m docs.dryfire.parts.picture old.stl new.stl      -> docs/cards/DRYFIRE-PARTS_new.png"""
import sys

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

from docs.dryfire.parts import geom as G  # noqa: E402
from docs.dryfire.parts.tens import CASES, M8, PICK, SCREW  # noqa: E402

KW = CASES[PICK]
RK, ZT = KW["knob_r"], KW["zt"]
_, _, DK, HK = M8.values() if KW.get("m8") else SCREW
GREY, NEW, STEEL = np.array([0.72, 0.75, 0.79]), np.array([0.93, 0.50, 0.13]), np.array([0.45, 0.50, 0.58])


def cyl(r, z0, z1, r1=None):
    m = trimesh.creation.cylinder(r, z1 - z0, sections=64)
    if r1 is not None:
        m.vertices[m.vertices[:, 2] > 0, :2] *= r1 / r
    m.apply_translation([*G.F, 0.5 * (z0 + z1)])
    return m


def main():
    old, new = trimesh.load(sys.argv[1]), trimesh.load(sys.argv[2])
    d = trimesh.proximity.closest_point(old, new.triangles_center)[1]
    fig = plt.figure(figsize=(12, 7.2), facecolor="white")
    look = np.array([0.35, 0.55, 0.75])
    look /= np.linalg.norm(look)
    sets = [("Today", [(old, np.tile(GREY, (len(old.faces), 1))), (cyl(7.5, 18, 22), None), (cyl(5.5, 22, 22.05), STEEL), (cyl(5, 4, 9), STEEL)]),
            ("New", [(new, np.where(d[:, None] > 0.05, NEW, GREY)), (cyl(RK, 18, ZT), NEW), (cyl(DK, ZT, ZT + HK), NEW), (cyl(6.5, -1.7, 4.8), STEEL)])]
    for i, (title, parts) in enumerate(sets):
        ax = fig.add_axes([0.0 + 0.5 * i, 0.10, 0.5, 0.74], projection="3d", computed_zorder=True)
        T, C = [], []
        for m, c in parts:
            c = np.tile(GREY, (len(m.faces), 1)) if c is None else np.broadcast_to(c, (len(m.faces), 3))
            T.append(m.triangles)
            C.append(np.clip(c * (0.45 + 0.6 * np.clip(m.face_normals @ look, 0, 1))[:, None], 0, 1))
        t = np.concatenate(T)
        ax.add_collection3d(Poly3DCollection(t, facecolors=np.concatenate(C), edgecolors="none", linewidths=0, antialiased=False))
        ax.set(xlim=(-228, -175), ylim=(3, 56), zlim=(-10, 43))
        ax.set_box_aspect((1, 1, 1), zoom=1.55)
        ax.view_init(28, 40)
        ax.set_axis_off()
        fig.text(0.25 + 0.5 * i, 0.85, title, ha="center", fontsize=22, weight="bold", color="#222")
    fig.text(0.5, 0.94, "A stronger cable mount for a dry fire (proposal)", ha="center", fontsize=24, weight="bold", color="#111")
    fig.text(0.5, 0.05, "Orange = changed: thicker arm (+4 mm), wider cable knob, thicker screw whose head stands up", ha="center", fontsize=15, color="#333")
    fig.savefig(G.REPO / "docs/cards/DRYFIRE-PARTS_new.png", dpi=100)


if __name__ == "__main__":
    main()
