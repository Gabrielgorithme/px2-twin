"""One small sketch per set-up, from the CAD triangles -> setups.png.   Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/rest/picture.py"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[4] / "scratch/mill"
METAL, WOOD, HOLD, CUT = np.array([.66, .70, .75]), np.array([.72, .52, .34]), "#d9d9d6", "#d6551f"
_m = {}


def mesh(n):
    if n not in _m:
        _m[n] = trimesh.load(next(p for p in SRC.iterdir() if p.stem == n and p.suffix.lower() == ".stl"))
    return _m[n]


def look(d, up):
    d, up = np.array(d, float), np.array(up, float)
    d /= np.linalg.norm(d)
    x = np.cross(up, d)
    x /= np.linalg.norm(x)
    return np.array([x, np.cross(d, x), d])


def draw(ax, items, d, up):
    """items: (part, colour, shift); seen from d"""
    R = look(d, up)
    P, C, Z = [], [], []
    for n, col, sh in items:
        m = mesh(n)
        T, N = (m.triangles + np.array(sh)) @ R.T, m.face_normals @ R.T
        k = N[:, 2] > 0.01
        P.append(T[k][:, :, :2])
        Z.append(T[k][:, :, 2].mean(1))
        C.append(np.clip(col[None] * (0.55 + 0.5 * N[k] @ np.array([-.3, .45, .84]))[:, None], 0, 1))
    P, C, Z = np.concatenate(P), np.concatenate(C), np.concatenate(Z)
    o = np.argsort(Z)
    ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=0.3, zorder=2))
    return P.reshape(-1, 2).min(0), P.reshape(-1, 2).max(0)


H3 = [("HandleLeft", METAL, (0, 0, 0)), ("HandleMiddle", METAL * .88, (0, 0, 0)), ("HandleRight", METAL, (0, 0, 0))]
CH = [("HandleCheekLeft", WOOD, None)]
iso = (-1, -1.25, .9)
S45 = math.sqrt(.5)
# row: title, [(caption, items, seen from, up, holds)]
ROWS = [
    ("Bow body, two halves together", [("1  Inside faces.\nBlank held by its rim", [("HandleLeft", METAL, (0, 0, 0)), ("HandleRight", METAL, "mirror")], (0, -1, 0), (0, 0, 1), "rim"),
                                       ("2  Turned over: outside faces.\nWood cheeks glued in here, then\nwood and metal cut in one go", [("HandleLeft", METAL, (0, 0, 0)), ("HandleRight", METAL, "mirror2")], (0, 1, 0), (0, 0, 1), "rim")]),
    ("Bow body, middle", [("1  One side, down to\njust past the middle", [("HandleMiddle", METAL, (0, 0, 0))], (0, -1, 0), (0, 0, 1), "rim"), ("2  Turned over on its\nown four holes", [("HandleMiddle", METAL, (0, 0, 0))], (0, 1, 0), (0, 0, 1), "rim")]),
    ("All three, bolted", [("3  Top edge of all three at once:\nskim, groove, eight riser holes", H3, iso, (0, 0, 1), "vice"), ("On the drill press: rear holes\nwith the drill guide", H3, (-1.6, -.9, .9), (0, 0, 1), "guide")]),
    ("Two long links together", [("1  One side", [("HandleLinkLong", METAL, (0, 0, 0))], (0, -1, 0), (0, 0, 1), "rim"), ("2  Turned over\non two pins", [("HandleLinkLong", METAL, (0, 0, 0))], (0, 1, 0), (0, 0, 1), "rim"),
                                 ("3  Small cross holes, both links\nin one go, arm at 45 degrees", [("HandleLinkLong", METAL, (0, 0, 0))], (0, -1, 0), (-1, 0, 0), "jaws")]),
    ("Short link", [("1  One side", [("HandleLinkShort", METAL, (0, 0, 0))], (0, -1, 0), (0, 0, 1), "rim"), ("2  Turned over\non two pins", [("HandleLinkShort", METAL, (0, 0, 0))], (0, 1, 0), (0, 0, 1), "rim"), ("3  Small cross holes,\nboth from the same side", [("HandleLinkShort", METAL, (0, 0, 0))], (0, -1, 0), (S45, 0, -S45), "jaws")]),
    ("One set-up each", [("Thumb lever", [("HandleLever", METAL, (0, 0, 0))], (.2, 1, .5), (0, 0, 1), "flat"), ("Middle wood\n(its windows go)", [("HandleWoodMiddle", WOOD, (0, 0, 0))], (0, 1, 0), (0, 0, 1), "flat"), ("Two cheeks", [("HandleCheekLeft", WOOD, (0, 0, 0)), ("HandleCheekRight", WOOD, "mirror")], (0, -1, 0), (0, 0, 1), "flat"),
                         ("Three spacers", [("HandleSpacer", METAL, (q, 0, 0)) for q in (-15, 0, 15)], (.3, 1, .5), (0, 0, 1), "flat")]),
]


def mirrored(n, how, d):
    """the other half beside the first, as they lie together in the blank"""
    m = mesh(n).copy()
    m.vertices = m.vertices * [1, -1, 1] + [0, 0, -34 if "Cheek" not in n else -26]
    m.fix_normals()
    _m[n + how] = m
    return n + how


def main():
    n = max(len(r[1]) for r in ROWS)
    fig, axs = plt.subplots(len(ROWS), n, figsize=(13, 2.55 * len(ROWS)), facecolor="white", gridspec_kw=dict(hspace=.42, wspace=.06, left=.17, right=.99, top=.915, bottom=.015))
    fig.text(.02, .985, "Every time a part is clamped on the machine, new plan", fontsize=19, weight="bold", va="center")
    fig.text(.02, .966, "orange arrow: the cutter's side    light grey: what holds the part", fontsize=11.5, color="#555", va="center")
    for (title, cells), row in zip(ROWS, axs):
        b = row[0].get_position()
        fig.text(.02, (b.y0 + b.y1) / 2, title.replace("halves together", "halves\ntogether").replace(", ", ",\n").replace(" links ", " links\n").replace("set-up ", "set-up\n"), fontsize=13, weight="bold", va="center")
        for ax in row:
            ax.axis("off")
        for (cap, items, d, up, hold), ax in zip(cells, row):
            items = [(mirrored(a, sh, d) if isinstance(sh, str) else a, c, (0, 0, 0) if isinstance(sh, str) else sh) for a, c, sh in items]
            lo, hi = draw(ax, items, d, up)
            w, h = hi - lo
            if hold in ("rim", "flat"):
                e = 6 if hold == "rim" else 3
                ax.add_patch(Rectangle(lo - e, w + 2 * e, h + 2 * e, fc=HOLD if hold == "rim" else "#efece4", ec="#aaa", lw=.8, zorder=0))
                lo, hi = lo - e, hi + e
                ax.plot([hi[0] - .06 * w], [hi[1] - .1 * h], "o", ms=11, mfc="none", mec=CUT, mew=1.8, zorder=6)
                ax.plot([hi[0] - .06 * w], [hi[1] - .1 * h], "o", ms=3.5, color=CUT, zorder=6)
            else:
                m = (lo + hi) / 2
                if hold == "vice":
                    ax.add_patch(Rectangle((lo[0] - 10, lo[1] - 4), w + 20, .42 * h, fc=HOLD, ec="#aaa", lw=.8, zorder=0))
                    ax.add_patch(Rectangle((m[0] - .13 * w, lo[1] - 4), .42 * w, .40 * h, fc=HOLD, ec="#aaa", lw=.8, zorder=4, alpha=.93))
                    ax.annotate("", (m[0], hi[1] + 1), (m[0], hi[1] + max(.34 * h, 12)), arrowprops=dict(arrowstyle="-|>", color=CUT, lw=3.2, mutation_scale=20))
                    hi = hi + [0, .36 * h]
                elif hold == "guide":
                    R = look(d, up)
                    q = R @ np.array([-math.sin(math.radians(66.776)), 0, math.cos(math.radians(66.776))])
                    for y in (-15, 0, 15):
                        p = (R @ np.array([-309.1, y, 15.67]))[:2]
                        ax.annotate("", p + q[:2] * 2, p + q[:2] * 26, arrowprops=dict(arrowstyle="-|>", color=CUT, lw=2.4, mutation_scale=15), zorder=6)
                    lo = lo - [16, 0]
                    hi = hi + [0, 8]
                else:
                    ax.add_patch(Rectangle((lo[0] - 6, lo[1] - 3), w + 12, .45 * h, fc=HOLD, ec="#aaa", lw=.8, zorder=3, alpha=.6))
                    pins = ((0, 0), (-23.05, 22.9)) if w > 0 and "Long" in items[0][0] else ((0, 0), (20.2, 0))
                    R = look(d, up)
                    for x, y in pins:
                        p = (R @ np.array([x, 0, y]))[:2]
                        ax.annotate("", p + [0, 9.5], p + [0, 24], arrowprops=dict(arrowstyle="-|>", color=CUT, lw=2.6, mutation_scale=16), zorder=6)
                    lo, hi = lo - [6, 3], hi + [6, 16]
            ax.set_xlim(lo[0] - 1, hi[0] + 1)
            ax.set_ylim(lo[1] - 1, hi[1] + 1)
            ax.set_aspect("equal")
            ax.set_title(cap, fontsize=10.5, loc="center", pad=4)
    fig.savefig(HERE / "setups.png", dpi=100)


if __name__ == "__main__":
    main()
