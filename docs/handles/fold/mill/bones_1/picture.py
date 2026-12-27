"""HANDLE-MILL-BONES-1: the plan in four small sketches, drawn from the height maps of reach.py -> setups.png"""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LightSource
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

import geo as K
from geo import G, HERE

METAL, SCRAP, WALNUT, BED = (0.66, 0.70, 0.76), (0.87, 0.88, 0.90), (0.55, 0.36, 0.22), (0.97, 0.96, 0.94)


def shade(H, colour, ax, flip, ext):
    ls = LightSource(315, 50)
    h = np.where(np.isfinite(H), H, 0)
    s = ls.hillshade(h[::2, ::2], vert_exag=1.5, dx=2 * G, dy=2 * G)[..., None]
    c = np.clip(colour[::2, ::2] * (0.55 + 0.6 * s), 0, 1)
    ax.imshow(c[:, ::-1] if flip else c, origin="lower", extent=ext, interpolation="bilinear", zorder=2)


def paint(m, *q):
    c = np.empty((*m.shape, 3))
    c[:] = SCRAP
    for w, k in q:
        c[w] = k
    return c


def main():
    m = np.load(K.WORK / "maps_new.npz")
    pins = json.loads((HERE / "pins.json").read_text(encoding="utf-8"))["pins_uv_mm"]
    fill, chan, part, both = (m[k] for k in ("fill", "chan", "part", "both"))
    W, D = K.SIZE
    ext = (0, W, 0, D)
    fig, ax = plt.subplots(2, 2, figsize=(12, 9.4), facecolor="white")
    wood = both & (m["H3"] > m["H2"] + 0.3)
    T = ("1  Insides up", "2  Turned over on two pins: outsides, bare metal", "3  Walnut glued in, nothing taken off the machine", "4  Metal and walnut finished together, then cut free")
    S = ("Flat inside, holes, key slots, hollows, half the groove round\neach part. Walnut blanks cut on the same bed.", "Fields for the walnut, lever pocket, neck.\nThe opened pin holes are probed first: they show how well it turned over.",
         "Weights on the blanks, glue dries overnight.\nThe zero stays where it is.", "One ball cutter runs over both, so there is no step to feel.\nKnurl, then the thin skin that still holds the neck is cut.")
    for i, a in enumerate(ax.flat):
        a.set_facecolor(BED)
        if i == 0:
            shade(m["H1"], paint(part, (chan, BED), (fill, METAL)), a, False, ext)
            for x, w, h, n in ((-19, 124, 102, "walnut, 18 mm: four blanks"), (109, 150, 66, "walnut, 10 mm: middle")):
                a.add_patch(FancyBboxPatch((x, -6 - h), w, h, boxstyle="round,pad=0,rounding_size=2", fc=(0.76, 0.60, 0.44), ec="none", zorder=2))
                a.text(x + w / 2, -9 - h, n, ha="center", va="top", fontsize=9, color="0.25")
            for y, w, h in ((-31, 116, 18), (-55, 116, 18), (-78, 97, 17), (-101, 97, 17)):
                a.add_patch(Rectangle((-15, y), w, h, fc=WALNUT, ec="none", zorder=3))
            a.add_patch(Rectangle((114, -66), 140, 54, fc=WALNUT, ec="none", zorder=3))
        else:
            H = {1: m["H2"], 2: np.where(wood, 17.0, m["H2"]), 3: m["H3"]}[i]
            q = [(chan, BED), (fill, METAL), (~both & fill, BED)] + ([(wood, WALNUT)] if i > 1 else [])
            shade(H, paint(part, *q), a, True, ext)
        for u, v in pins:
            a.add_patch(Circle((u if i == 0 else W - u, v), 3, fc="white" if i == 0 else "0.35", ec="0.2", lw=1, zorder=5))
        a.set_title(T[i], loc="left", fontsize=13, fontweight="bold", color="0.1")
        a.set_xlim(*((-22, W + 22) if i == 0 else (-4, W + 4)))
        a.set_ylim(-122 if i == 0 else -4, D + 4)
        a.set_aspect("equal")
        a.axis("off")
        a.text(0, -0.02, S[i], transform=a.transAxes, ha="left", va="top", fontsize=10.5, color="0.25", linespacing=1.4)
    fig.suptitle("Both grip halves from one plate: on the bed once, turned over once", fontsize=16, fontweight="bold", x=0.03, ha="left", color="0.1")
    fig.subplots_adjust(left=0.03, right=0.98, top=0.90, bottom=0.08, hspace=0.30, wspace=0.05)
    fig.savefig(HERE / "setups.png", dpi=110)


if __name__ == "__main__":
    main()
