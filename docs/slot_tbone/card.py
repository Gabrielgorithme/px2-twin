"""SLOT-TBONE picture: MidPlateV2 slot before (SEAR-BACKER save) and after (T-bone reliefs, saved 12-20), drawn from the
CAD read-back (Sketch19 from disk, data/readback_mp.json), the HSS flat in it, the relief centres, the end wall the flat
pushes on, and the 408 N average end bearing against 369.8 MPa from docs/hss_fatigue/slot_table.json.

    python docs/slot_tbone/card.py  -> docs/cards/SLOT-TBONE_slot.png
Labels: outlines measured in CAD; bearing numbers simulated (CalculiX, h 0.08).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "docs/sear_margin/fe"))
import hss_geom as G  # noqa: E402

toB = lambda p: np.array([p[1] - 235.8867, -p[0]])  # noqa: E731  (Sketch19 -> frame B, x/z)
up = lambda b: (float(b @ G.U), float(b @ G.P))     # noqa: E731


def arc(c, r, a, b, outside):
    c, a, b = np.asarray(c), np.asarray(a), np.asarray(b)
    a0, b0 = np.arctan2(*(a - c)[::-1]), np.arctan2(*(b - c)[::-1])
    best = None
    for s in (1, -1):
        sw = ((b0 - a0) * s) % (2 * np.pi)
        t = a0 + s * np.linspace(0, sw, 300)
        pts = np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]
        if best is None or outside(pts[150]) > outside(best[150]):
            best = pts
    return best


def main():
    S = json.loads((HERE / "data/readback_mp.json").read_text(encoding="utf-8"))["segs"]
    T = json.loads((REPO / "docs/hss_fatigue/slot_table.json").read_text(encoding="utf-8"))["cases"]
    A, Bc, Dc = (np.array(S["Line14"][2]), np.array(S["Line15"][2]), np.array(S["Line16"][3]))
    Cc = Bc + (Dc - A)
    rect = Polygon([A, Bc, Cc, Dc])
    outside = lambda p: 0 if rect.contains(Point(p)) else 1  # noqa: E731
    old = unary_union([rect] + [Point(c).buffer(0.75, 256) for c in (A, Bc, Cc, Dc)])
    ring = [A, np.array(S["Line14"][3])]
    ring += list(arc(S["Arc14"][1], 0.75, S["Line14"][3], S["Line15"][2], outside))
    ring += [np.array(S["Line15"][3])] + list(arc(S["Arc15"][1], 0.75, S["Line15"][3], S["Line16"][2], outside))
    ring += [np.array(S["Line16"][3])] + list(arc(S["Arc16"][1], 0.75, S["Line16"][3], S["Arc17"][3], outside))
    ring += list(arc(S["Arc17"][1], 0.75, S["Arc16"][4], A, outside))
    new = Polygon(ring)
    U = lambda poly: np.array([up(toB(p)) for p in np.asarray(poly.exterior.coords)])  # noqa: E731
    Bu = np.array(up(toB(Bc)))
    bar = np.array([Bu, Bu + [-4.0, 0], Bu + [-4.0, 2.0], Bu + [0, 2.0], Bu])
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), dpi=100)
    rows = {"s408_h080": None, "tb408_h080": None}
    for k in rows:
        if k in T:
            rows[k] = T[k]["sides"]["minus"]
    for ax, poly, cen, title, key in (
            (axs[0], old, [A, Bc, Cc, Dc], "Before (SEAR-BACKER save): reliefs on the corners", "s408_h080"),
            (axs[1], new, [S[n][1] for n in ("Arc14", "Arc15", "Arc16", "Arc17")], "After (saved 12-20): T-bone reliefs, same Ø1.5 cutter", "tb408_h080")):
        q = U(poly)
        ax.fill(q[:, 0], q[:, 1], color="#dfe7f0", ec="#33475b", lw=1.6, label="slot in the 7075 plate (measured in CAD)")
        ax.fill(bar[:, 0], bar[:, 1], color="#9aa3ab", ec="#222", lw=1.0, alpha=0.85, label="HSS flat 2 x 4 (seated)")
        cu = np.array([up(toB(c)) for c in cen])
        ax.plot(cu[:, 0], cu[:, 1], "+", color="#c0392b", ms=11, mew=2, label="relief centres (r 0.75)")
        flat = 0.55 if key == "s408_h080" else 2.05
        p0 = Bu[1] + (0.75 if key == "s408_h080" else 0.0)
        ax.plot([Bu[0] + 0.06] * 2, [p0, p0 + flat], color="#e67e22", lw=5, solid_capstyle="butt",
                label=f"end wall the flat pushes on: {flat:.2f} mm flat")
        r = rows[key]
        if r:
            bn, u = r["avg_bearing_nominal_MPa"]["end"], r["u_avg_nominal"]["end"]
            txt = f"408 N shot, worse side: average end bearing {bn:.0f} MPa\nfatigue limit 369.8 MPa  ->  {100 * u:.0f} % of the limit (simulated)"
        else:
            txt = "408 N T-bone solve: pending"
        ax.text(0.02, 0.03, txt, transform=ax.transAxes, fontsize=10.5, va="bottom",
                bbox=dict(fc="white", ec="#888", boxstyle="round,pad=0.4"))
        ax.set_title(title, fontsize=12)
        ax.set_aspect("equal")
        ax.set_xlim(Bu[0] - 5.4, Bu[0] + 1.3)
        ax.set_ylim(Bu[1] - 1.9, Bu[1] + 4.2)
        ax.set_xlabel("along the slot (mm), pin D side to the right")
        ax.grid(alpha=0.25)
        ax.legend(loc="upper left", fontsize=8, framealpha=0.9, bbox_to_anchor=(0.0, 1.0))
    fig.suptitle("MidPlateV2 backer slot: reliefs moved so the flat's end bears on the full 2.05 mm wall", fontsize=13)
    fig.tight_layout()
    out = REPO / "docs/cards/SLOT-TBONE_slot.png"
    fig.savefig(out, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
