"""HANDLE-EASY-MILL: old against new of the key and the bow piece, one picture -> easy_mill.png
Run after easy.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/easy_mill/picture.py"""
from pathlib import Path

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

import easy as E  # noqa: E402  first: paths
from grip_a import L  # noqa: E402

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[3] / "scratch/handle_grip/final"
Y = np.array([0, 1.0, 0])
KEYAX = (np.array([L.U[0], 0, L.U[1]]), np.array([L.V[0], 0, L.V[1]]))                       # along the slide, up
BOWAX = (np.array([E.FN[0], 0, E.FN[1]]), np.array([E.FS[0], 0, E.FS[1]]))                   # out of the bow, up
SHOW = [("Key", (OLD / "key.stl", E.OUT / "key.stl"), KEYAX, (-0.55, -0.75, 0.55), ("tiny inside corners, and a hook\nno mill can reach under", "straight passes with flat mills,\nfrom the top and the two sides")),
        ("Piece behind the bow", (OLD / "bow piece.stl", E.OUT / "bow.stl"), BOWAX, (0.85, -0.6, -0.3), ("curved pocket, sloping roof,\nthree deep screw seats", "one straight slot, flat back, and a nose\nthat stops the fold, cut with the pin holes"))]


def draw(ax, f, axes, look):
    m = trimesh.load(f)
    R = np.array([axes[0], Y, axes[1]])
    v = m.vertices @ R.T
    v -= (v.max(0) + v.min(0)) / 2
    d = np.array(look) / np.linalg.norm(look)
    r = np.cross([0, 0, 1.0], d)
    r /= np.linalg.norm(r)
    u = np.cross(d, r)
    t = v[m.faces]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    n *= np.sign(np.linalg.det(R))
    li = d + 0.5 * u - 0.55 * r
    li /= np.linalg.norm(li)
    k = np.nonzero(n @ d > 0)[0]
    k = k[np.argsort((t[k] @ d).mean(1))]
    c = np.clip((0.35 + 0.65 * np.clip(n[k] @ li, 0, 1))[:, None] * np.array([0.80, 0.85, 0.92]) * 1.08, 0, 1)
    ax.add_collection(PolyCollection(np.stack([t[k] @ r, t[k] @ u], -1), facecolors=c, edgecolors=c, linewidths=0.3))
    q = np.stack([v @ r, v @ u], -1)
    ax.set_xlim(q[:, 0].min() - 2, q[:, 0].max() + 2)
    ax.set_ylim(q[:, 1].min() - 2, q[:, 1].max() + 2)
    ax.set_aspect("equal")
    ax.axis("off")


fig, ax = plt.subplots(2, 2, figsize=(12, 10.5), facecolor="white")
for i, (name, files, axes, look, notes) in enumerate(SHOW):
    for j in (0, 1):
        draw(ax[i, j], files[j], axes, look)
        ax[i, j].set_title(f"{name}, {('today', 'new')[j]}", fontsize=17, color=("#8a3b2a", "#1f6b3a")[j])
        ax[i, j].text(0.5, -0.04, notes[j], transform=ax[i, j].transAxes, ha="center", va="top", fontsize=14)
fig.suptitle("Same handle, two parts that are easier to mill", fontsize=21)
fig.subplots_adjust(0.02, 0.07, 0.98, 0.88, 0.03, 0.32)
fig.savefig(HERE / "easy_mill.png", dpi=100)
