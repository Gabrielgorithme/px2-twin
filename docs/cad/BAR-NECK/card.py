"""BAR-NECK: the picture for Gabriel. Above: the neck from below, now and new, shaded from the surfaces' own normals. Below: the same cut along the bar through the middle plate (y 6.5), now and new.

    python docs/cad/BAR-NECK/card.py        -> docs/cards/BAR-NECK_neck.png"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO)]
from docs.tens_topo.stripes import load  # noqa: E402

R = REPO / "docs/tens_topo/result"
M = np.array([[0, 1, 0, -235.886735], [0, 0, -1, 7.5], [-1, 0, 0, 0]])     # plate's part frame -> frame B (PLATE-BAR-FIT)
BG, INK, BAR, PLATE = "#f6f5f1", "#22262b", "#8fa3b8", "#d9b98a"


def mesh(path, to=None):
    P, T, N = load(str(path))
    if to is not None:
        P, N = P @ to[:, :3].T + to[:, 3], N @ to[:, :3].T
    m = pv.PolyData(P, np.c_[np.full(len(T), 3), T].ravel())
    m.point_data.active_normals = N
    return m


def shaded(m):
    pl = pv.Plotter(off_screen=True, window_size=(1160, 800))
    pl.set_background(BG)
    pl.add_mesh(m, color="#aab4c0", smooth_shading=True, specular=.5, specular_power=20)
    v = np.array([-.75, .45, -1]) / np.linalg.norm([-.75, .45, -1])
    c = np.array([-220, 3.5, 17.])
    pl.camera_position = [c + v * 120, c, (0, 0, -1)]
    pl.camera.parallel_projection, pl.camera.parallel_scale = True, 9.5
    im = pl.screenshot(return_img=True)
    pl.close()
    return im


def cut(ax, m, color):
    """Filled cut at y 6.5, drawn from its closed loops (even-odd, so holes stay open)."""
    from matplotlib.path import Path as MP
    from matplotlib.patches import PathPatch
    s = m.clean(tolerance=1e-5, absolute=True).slice(normal="y", origin=(0, 6.5, 0)).strip(join=True, max_length=10**6)
    V, C = [], []
    L, i = s.lines, 0
    while i < len(L):
        q = s.points[L[i + 1:i + 1 + L[i]]][:, [0, 2]]
        i += 1 + L[i]
        V += [*q, q[0]]
        C += [MP.MOVETO, *[MP.LINETO] * (len(q) - 1), MP.CLOSEPOLY]
    ax.add_patch(PathPatch(MP(V, C), fc=color, ec=INK, lw=1.3))


def main():
    rows = [("Now", mesh(R / "final_frame_B.step"), mesh(HERE.parent / "PLATE-BAR-FIT/plate_after.step", M)),
            ("New", mesh(R / "neck_frame_B.step"), mesh(HERE / "plate_neck.step"))]
    fig = plt.figure(figsize=(12, 9.4), facecolor=BG)
    for j, (name, bar, plate) in enumerate(rows):
        x = 0.015 + 0.49 * j
        fig.text(x + 0.24, 0.962, name, ha="center", va="center", fontsize=26, weight="bold", color=INK)
        ax = fig.add_axes([x, 0.505, 0.48, 0.425])
        ax.axis("off")
        ax.imshow(shaded(bar))
        ax = fig.add_axes([x, 0.075, 0.48, 0.36])
        ax.set_xlim(-232, -210)
        ax.set_ylim(10.2, 22.4)
        ax.set_aspect("equal")
        ax.axis("off")
        cut(ax, bar, BAR)
        cut(ax, plate, PLATE)
        ax.text(-218, 20.6, "cable bar", ha="center", va="center", fontsize=15, color=INK)
        ax.text(-223.5, 11.7, "middle plate", ha="center", va="center", fontsize=15, color=INK)
    fig.text(0.5, 0.468, "Cable bar from below, where its mount meets the arms.   Under it: cut along the bar.", ha="center", fontsize=15, color=INK)
    fig.text(0.5, 0.03, "The plate's edge follows the new line, gap 0.3 mm. A drawing: nothing is changed in the CAD yet.", ha="center", fontsize=14, color=INK)
    fig.savefig(REPO / "docs/cards/BAR-NECK_neck.png", dpi=100, facecolor=BG)


if __name__ == "__main__":
    main()
