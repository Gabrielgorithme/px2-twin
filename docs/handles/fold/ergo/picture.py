"""HANDLE-ERGO: the one picture for Gabriel's phone (720 px wide) -> docs/cards/HANDLE-ERGO_angle.png
Run through the gate: python C:/PX2work/scratch/handle_catalogue/kit/slot.py docs/handles/fold/ergo/picture.py"""
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if (HERE.parent / "interface.py").exists():
    sys.path.insert(0, str(HERE.parent))
import interface as I  # noqa: E402

import arms as A  # noqa: E402

RES = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
SKIN, SKIN2, BOW, ARM, WOOD, INK, GOOD, BAD = "#c98a70", "#e3b8a4", "#c9ced4", "#f5a623", "#d9a066", "#22272e", "#2f8f5b", "#c8402a"


def place(geom, R, G, at):
    """Side view of a bow outline in the person's view (x forward, z up)."""
    out = []
    for p in getattr(geom, "geoms", [geom]):
        if p.geom_type == "Polygon" and not p.is_empty:
            q = np.asarray(p.exterior.coords)
            v = np.column_stack([q[:, 0], np.zeros(len(q)), q[:, 1]]) - G
            out.append((v @ R.T + at)[:, [0, 2]])
    return out


def scene(ax, fold, c, title, colour):
    g = c["geom"]
    R = np.array(g["R9"]).reshape(3, 3)
    G, ax_g = A.handle(fold)
    at = np.array(g["hand"])
    for shape, col, z in ((I.body(46), BOW, 2), (I.arm_at(-103), ARM, 3), (I.fold(I.unary_union([I.grip_outline(), I.neck_outline()]), fold), WOOD, 5)):
        for q in place(shape, R, G, at):
            ax.fill(q[:, 0], q[:, 1], fc=col, ec="#6b7178", lw=1, zorder=z)
    k = c["i103"]
    for s, e, w, h, z, col in ((g["lever_shoulder"], g["lever_elbow"][k], g["lever_wrist"][k], g["lever_hand"][k], 1, SKIN2),
                               (g["hold_shoulder"], g["hold_elbow"], g["hold_wrist"], g["hand"], 6, SKIN)):
        s, e, w, h = [np.array(q)[[0, 2]] for q in (s, e, w, h)]
        ax.plot(*zip(s, e), color=col, lw=30, solid_capstyle="round", zorder=z, alpha=.9)
        ax.plot(*zip(e, w), color=col, lw=24, solid_capstyle="round", zorder=z, alpha=.9)
        ax.plot(*zip(w, h), color=col, lw=30, solid_capstyle="round", zorder=z, alpha=.8)
    e, w, h = [np.array(g[q])[[0, 2]] for q in ("hold_elbow", "hold_wrist", "hand")]
    u, v = (w - e) / np.linalg.norm(w - e), (h - w) / np.linalg.norm(h - w)
    ax.plot(*zip(e, w), color=INK, lw=2.5, zorder=8)
    ax.plot(*zip(w, w + 150 * u), color=INK, lw=2, ls=(0, (3, 3)), zorder=8)
    ax.plot(*zip(w, w + 150 * v), color=colour, lw=4, zorder=9)
    head = np.array([-20, 190])
    ax.add_patch(plt.Circle(head, 88, fc=SKIN2, ec="none", zorder=0))
    ax.plot([-20, -20], [60, -560], color="#e7e9ec", lw=95, solid_capstyle="round", zorder=0)
    ax.set_xlim(-170, 830)
    ax.set_ylim(-560, 290)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(815, 270, title, fontsize=20, weight="bold", color=INK, ha="right", va="top")
    ax.text(815, 205, c["words"], fontsize=17, color=colour, ha="right", va="top", weight="bold")


def main():
    fig, axs = plt.subplots(3, 1, figsize=(7.2, 15.2), dpi=100, gridspec_kw=dict(height_ratios=[1, 1, .52], left=.0, right=1, top=.945, bottom=.075, hspace=.03))
    fig.text(.5, .985, RES["picture"]["headline"], ha="center", va="top", fontsize=22, weight="bold", color=INK)
    for ax, s in zip(axs, RES["picture"]["scenes"]):
        scene(ax, s["fold"], s, s["title"], {"good": GOOD, "bad": BAD}[s["tone"]])
    ax = axs[2]
    ax.set_position([.09, .085, .86, .2])
    x, y = np.array(RES["picture"]["curve"]).T
    lo, hi = RES["band_deg"]
    ax.axvspan(lo, hi, color="#d9efe2", zorder=0)
    ax.plot(x, y, color=INK, lw=3.5)
    ax.text((lo + hi) / 2, .97, RES["picture"]["band_words"], transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=17, color=GOOD, weight="bold")
    ax.set_yticks([min(y) + .04 * np.ptp(y), max(y) - .04 * np.ptp(y)], ["easy", "hard"], fontsize=17)
    ax.set_ylim(min(y) - .08 * np.ptp(y), max(y) + .35 * np.ptp(y))
    ax.set_xticks([120, 140, 160, 180], ["120°", "140°", "160°", "180°"], fontsize=17)
    ax.set_xlabel("how far the handle folds", fontsize=17)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    out = I.ROOT / "docs/cards/HANDLE-ERGO_angle.png" if (HERE.parent / "interface.py").exists() else HERE.parents[2] / "cards/HANDLE-ERGO_angle.png"
    fig.savefig(out, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
