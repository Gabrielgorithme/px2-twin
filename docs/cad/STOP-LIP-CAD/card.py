"""STOP-LIP-CAD: the one picture for Gabriel: the real parts on the bow cut open through the stop block, today beside with the lip.
Needs draft.py's two meshes in scratch/stop_block.    python docs/cad/STOP-LIP-CAD/card.py"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv
import trimesh

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO)]
from tools.fe import twin  # noqa: E402

MESH, CUT = "px2_2027-01-01_rear", -3.0
SHOW = {"Tensioner#1": "#c9ced4", "SliderBody_MidPlateV2#1": "#e6e9ec", "Sear#1": "#7fa8cf", "NutV2#1": "#dcdfe3", "SearRoller#1": "#c9ced4", "TriggerPivotPin#2": "#8e959d",
        "StopDowel3x24#2": "#8e959d", "SearSpringSpacerA#1": "#d9d2c4", "BackerFlatHSS2x4#1": "#6d757d"}
A = np.radians(130)
LIP = np.array([(6.20, 2.99), (6.755, 3.383), (6.061, 4.362), (5.506, 3.968)])
to_B = lambda p: np.c_[-195.43273 + p[:, 0] * np.cos(A) - p[:, 1] * np.sin(A), 9.5901 + p[:, 0] * np.sin(A) + p[:, 1] * np.cos(A)]


def half(m):
    """The part behind the cut, its cut face closed."""
    m.merge_vertices()
    return pv.wrap(trimesh.intersections.slice_mesh_plane(m, [0, 1, 0], [0, CUT, 0], cap=m.is_watertight))


def view(which):
    b = trimesh.load(REPO / f"scratch/stop_block/{which}.stl")
    v = b.vertices.copy()
    b.vertices = np.c_[to_B(v[:, 1:])[:, 0], 2.6 - v[:, 0], to_B(v[:, 1:])[:, 1]]
    if b.volume < 0:
        b.invert()
    p = pv.Plotter(off_screen=True, window_size=(1160, 1160))
    p.set_background("white")
    for n, c in SHOW.items():
        m = twin.part_mesh(n, MESH)
        if m.bounds[1, 1] > CUT:
            p.add_mesh(half(m.copy()), color=c, smooth_shading=False, ambient=0.35, opacity=0.35 if "MidPlate" in n else 1.0)
    p.add_mesh(half(b), color="#f2913d", ambient=0.4)
    p.enable_parallel_projection()
    c = (-203.2, 0, 13.2)
    p.camera_position = [(c[0], -100, c[2]), c, (0, 0, 1)]
    p.camera.parallel_scale = 7.0
    im = p.screenshot(return_img=True)
    p.close()
    return im, c


if __name__ == "__main__":
    fig, ax = plt.subplots(1, 2, figsize=(12, 7.2), dpi=100, facecolor="white")
    fig.suptitle("A small lip so the rubber block can't slide out", fontsize=25, y=0.975)
    for a, which, t in ((ax[0], "old", "Today: mostly friction holds it"), (ax[1], "new", "New: small lip grips the steel bar")):
        im, c = view(which)
        a.imshow(im, extent=(c[0] - 7, c[0] + 7, c[2] - 7, c[2] + 7))
        a.set_title(t, fontsize=19)
        a.axis("off")
        q = to_B(np.array([[8.1, 1.6], [8.25, 5.6]]))
        a.text(*q[0], "rubber\nblock", ha="center", va="center", fontsize=15, weight="bold")
        a.text(*q[1], "steel\nbar", ha="center", va="center", fontsize=14, color="white", weight="bold")
        a.text(c[0] + 5.0, c[2] - 3.6, "sear", ha="center", fontsize=14)
        if which == "new":
            z = to_B(LIP)
            a.fill(*z.T, fc="#d4202a", ec="#7d0d14", lw=1.5)
            a.annotate("small lip", z.mean(0), (c[0] - 4.6, c[2] - 6.1), fontsize=20, color="#c01822", weight="bold", ha="center", arrowprops=dict(arrowstyle="-|>", color="#c01822", lw=3))
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(REPO / "docs/cards/STOP-LIP-CAD_lip.png")
