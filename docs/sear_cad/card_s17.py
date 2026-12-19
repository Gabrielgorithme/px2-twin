"""SEAR-CAD session 17: the card picture (docs/cards/SEAR-CAD_flat98a.png). Left: the stop corner from the side, today's
sleeve beside the best REAL flat face (red) and 98A block (blue) with its backer (black). Right: the share of the shot's
energy each stop holds at the soft end of Flexfill 98A (42 MPa) before the rubber is squashed too far, against the
1.25 Gabriel asks for. Data: flatface_s17.json (and session 14's ring-law row for today's sleeve). No new solve.
    python docs/sear_cad/card_s17.py
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import flatface_s17 as FF  # noqa: E402
import pind_s15 as P  # noqa: E402

INK, BLUE, RED, GREY, GREEN = "#222222", "#1f5fa8", "#b42318", "#8a8a8a", "#2e7d32"


def fill(a, g, **kw):
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon":
            x, y = p.exterior.xy
            a.fill(x, y, **kw)


def main():
    J = json.loads((HERE / "flatface_s17.json").read_text())
    SC, PS, base, sear0, pre = FF.setup()
    f, (a1, a2) = plt.subplots(1, 2, figsize=(15.5, 6.8), gridspec_kw={"width_ratios": [1.0, 1.15]})
    win = Point(-200.0, 12.0).buffer(13.0)
    fill(a1, base["tensioner"].intersection(win), color="#d9d9d9", ec=GREY, lw=0.8)
    a1.text(-212.5, 19.3, "Tensioner", fontsize=10)
    fill(a1, Point(P.PIN_D0).buffer(3.0), color="#e8e8e8", ec=GREY, lw=1.0)
    a1.text(-210.6, 7.4, "spring coil\n(stays)", fontsize=9)
    fill(a1, pre.intersection(win), color="#eef0f6", ec="none")
    g = affinity.rotate(SC.poly("centre"), -FF.A0, origin=PS)
    x, y = g.exterior.xy
    a1.plot(x, y, color=INK, lw=1.0, ls="--")
    a1.text(-195.2, 1.4, "sear where the stop starts\n(shaded: where it swings\nbefore that: no rubber there)", fontsize=9)
    x, y = Point(-202.25, 14.5).buffer(3.25).exterior.xy
    a1.plot(x, y, color="#c9a227", lw=1.4, ls=":")
    a1.text(-207.8, 17.2, "today's sleeve", fontsize=9, color="#8a6d00")
    pk = J["pick"]
    ev = FF.evaluate(SC, PS, base, sear0, pre, pk["theta_deg"], pk["r1"], pk["r2"], pk["t1"], pk["t2"], pk["backer"], 8.1)
    fill(a1, ev["block"], color="#cfe0f5", ec=BLUE, lw=1.8)
    fill(a1, ev["backer"], color="#555555", ec=INK, lw=1.0)
    fill(a1, affinity.rotate(ev["lug"], 0.0, origin=PS), color="#f3c4bf", ec=RED, lw=1.0, alpha=0.8)
    th = math.radians(pk["theta_deg"])
    p1 = np.array(PS) + pk["r1"] * np.array([math.cos(th), math.sin(th)])
    p2 = np.array(PS) + pk["r2"] * np.array([math.cos(th), math.sin(th)])
    a1.plot([p1[0], p2[0]], [p1[1], p2[1]], color=RED, lw=3)
    a1.text(-213.6, 0.6, "Best real flat stop: flat face on the sear (red),\n98A block %.1f-%.1f mm thick (blue), steel backer (black)"
            % (pk["t1"], pk["t2"]), fontsize=9.5, color=BLUE)
    a1.set_xlim(-214, -186)
    a1.set_ylim(0, 25)
    a1.set_aspect("equal")
    a1.set_xticks([]); a1.set_yticks([])
    a1.set_title("Side view of the stop corner (pin D and spring unchanged)", fontsize=11)
    # ---- right: energy held at the soft end of 98A
    rows = J["card_rows"]
    labels = [r["label"] for r in rows]
    v4 = [r["r408"] for r in rows]
    v6 = [r["r600"] for r in rows]
    y = np.arange(len(rows))[::-1]
    a2.barh(y + 0.18, v4, height=0.34, color=BLUE, label="408 N shot (rubber squashed <= 40 %)")
    a2.barh(y - 0.18, v6, height=0.34, color="#7fa7d6", label="600 N shot (<= 60 %, sear inside its room)")
    for yy, a, b in zip(y, v4, v6):
        a2.text(a + 0.02, yy + 0.18, "%.2f" % a, va="center", fontsize=9)
        a2.text(b + 0.02, yy - 0.18, "%.2f" % b, va="center", fontsize=9)
    a2.axvline(1.0, color=INK, lw=1.0)
    a2.axvline(1.25, color=GREEN, lw=2.0, ls="--")
    a2.text(1.27, y[1] + 0.3, "real margin\nasked: 1.25", color=GREEN, fontsize=9.5)
    a2.text(1.02, y[1] - 0.6, "just\nstops", fontsize=9)
    a2.set_yticks(y)
    a2.set_yticklabels(labels, fontsize=9.5)
    a2.set_xlim(0, 1.75)
    a2.set_xlabel("energy the stop can take / energy of the shot, softest 98A (42 MPa)")
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=9)
    a2.set_title("Soft end of Flexfill 98A: no stop in today's room reaches 1.25", fontsize=11)
    f.tight_layout()
    out = ROOT / "docs" / "cards" / "SEAR-CAD_flat98a.png"
    f.savefig(out, dpi=78, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
