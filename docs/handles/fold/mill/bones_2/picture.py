"""The left half in its two clampings, drawn from the CAD's own columns with the new shape -> bones_2.png"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LightSource, to_rgb

import dexel as X

HERE = Path(__file__).resolve().parent
d = np.load(X.ROOT / "scratch/reach_left_new.npz")
w = np.load(X.ROOT / "scratch/dex_wood_left.npz")
x, z = X.grid(0.2)
part, wood = d["part"], np.isfinite(w["high"])
E_ = [x[0], x[-1], z[0], z[-1]]


def shade(h, colour):
    s = LightSource(315, 50).hillshade(h.T, vert_exag=1.0, dx=0.2, dy=0.2)
    return np.clip(np.array(colour) * (0.45 + 0.65 * s[..., None]), 0, 1)


def show(ax, h, metal, timber=None):
    im = np.ones((len(z), len(x), 3))
    a = shade(h, to_rgb("#c9ced6"))
    im[metal.T] = a[metal.T]
    if timber is not None:
        im[timber.T] = shade(h, to_rgb("#9a6236"))[timber.T]
    ax.imshow(im, origin="lower", extent=E_, interpolation="bilinear")
    ax.set_xlim(-66, 56)
    ax.set_ylim(-131, 24)
    ax.axis("off")


def note(ax, text, at, to):
    ax.annotate(text, at, to, fontsize=13, ha="center", color="#1c2733", arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=1.8), bbox=dict(fc="white", ec="none", pad=1))


fig, ax = plt.subplots(1, 3, figsize=(15, 7.8))
A, B = d["A"], d["B"]
show(ax[0], np.where(part, A, -12), part)
ax[0].invert_xaxis()
note(ax[0], "pins, key slots, stop:\nall in one go", (-20, -5), (-32, -62))
note(ax[0], "new: open here", (8, 8), (30, 21))
show(ax[1], np.where(part, B, -3), part)
note(ax[1], "beds for the\nwalnut", (5, -60), (-34, -72))
both = part | wood
top = np.where(wood, w["high"], np.where(part, B, -3))
show(ax[2], top, both & ~wood, wood)
note(ax[2], "wood and metal\nmilled as one skin", (9, -60), (-34, -72))
for a, t in zip(ax, ("1  Inside up", "2  Turned over once", "3  Not moved: walnut glued in")):
    a.set_title(t, fontsize=17, color="#1c2733", loc="center")
fig.suptitle("Each grip half: turned over once, never clamped a third time", fontsize=21, color="#1c2733")
fig.text(0.5, 0.03, "Left half shown. Today's plan clamps each half three times.", ha="center", fontsize=13, color="#4a5563")
plt.subplots_adjust(0.01, 0.06, 0.99, 0.86, 0.02)
plt.savefig(HERE / "bones_2.png", dpi=80, facecolor="white")
