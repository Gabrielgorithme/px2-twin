"""SEAR-CAD session 18: the card picture (docs/cards/SEAR-CAD_coil98a.png). Left: the stop corner from the side
TODAY (spring coil on pin D, round sleeve on the stop dowel). Middle: AFTER (pin D hole moved 2.5 mm back in the six
slider plates, stiffer stock spring d 1.4 x OD 7, flat stop face on the sear (red), printed 98A block (blue) on a
2.5 mm 7075 backer (black)). Right: the numbers against their limits. Data: flatface_s18.json, spring_s18.json,
flatface_fe_s18.json when present. No new solve.
    python docs/sear_cad/card_s18.py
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
import flatface_s18 as S  # noqa: E402
import flatface_s17 as FF  # noqa: E402
import pind_s15 as P  # noqa: E402

INK, BLUE, RED, GREY, GREEN, GOLD = "#222222", "#1f5fa8", "#b42318", "#8a8a8a", "#2e7d32", "#8a6d00"


def fill(a, g, **kw):
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon":
            x, y = p.exterior.xy
            a.fill(x, y, **kw)


def outline(a, g, **kw):
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon":
            x, y = p.exterior.xy
            a.plot(x, y, **kw)


def main():
    J = json.loads((HERE / "flatface_s18.json").read_text())
    SPJ = json.loads((HERE / "spring_s18.json").read_text())
    sp = next(p for p in SPJ["picks"] if p["pin_D"] == list(S.PIN_D1))
    fe = json.loads((HERE / "flatface_fe_s18.json").read_text()) if (HERE / "flatface_fe_s18.json").exists() else None
    SC, PS, base, sear0, pre = S.setup()
    pk, blk = J["pick"], J["blocks"][J["pick"]["variant"]]
    f, (a0, a1, a2) = plt.subplots(1, 3, figsize=(17.5, 6.6), gridspec_kw={"width_ratios": [1.0, 1.0, 1.05]})
    win = Point(-201.0, 12.0).buffer(13.5)
    sear_fc = affinity.rotate(SC.poly("centre"), -FF.A0, origin=PS)
    for a, title in ((a0, "TODAY"), (a1, "AFTER (proposed)")):
        fill(a, base["tensioner"].intersection(win), color="#e2e2e2", ec=GREY, lw=0.8)
        a.text(-213.5, 20.6, "Tensioner", fontsize=9, color="#555555")
        outline(a, sear_fc, color=INK, lw=1.0, ls="--")
        a.text(-196.0, 1.0, "sear (dashed: where the\nstop starts, -33 deg)", fontsize=8.5)
        a.set_xlim(-215, -187); a.set_ylim(-1, 25); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
        a.set_title(title, fontsize=12, fontweight="bold")
    # today
    fill(a0, Point(P.PIN_D0).buffer(3.0), color="#ececec", ec=GREY, lw=1.2)
    a0.plot(*P.PIN_D0, "k+")
    a0.text(-213.8, 6.2, "spring coil on pin D\n(stock 1.2 mm, OD 6)", fontsize=8.5)
    fill(a0, Point(-202.25, 14.5).buffer(3.25), color="#f6e7b0", ec=GOLD, lw=1.4)
    fill(a0, Point(P.DOWEL0).buffer(1.5), color="#999999", ec=INK, lw=0.8)
    a0.text(-206.5, 18.6, "round 95A sleeve\non the stop dowel", fontsize=8.5, color=GOLD)
    a0.text(-214.5, -0.4, "98A in this room: about 0.7-0.9 x the shot at its softest", fontsize=9, color=RED)
    # after
    ca = S.coil_axis()
    fill(a1, Point(P.PIN_D0).buffer(1.5), color="white", ec=GREY, lw=0.8, ls=":")
    a1.annotate("", xy=S.PIN_D1, xytext=P.PIN_D0, arrowprops=dict(arrowstyle="->", color=RED, lw=1.6))
    fill(a1, Point(ca).buffer(3.5), color="#ececec", ec=GREY, lw=1.2)
    a1.plot(*S.PIN_D1, "k+")
    a1.text(-214.6, 5.4, "pin D hole moved %.1f mm\nstock spring 1.4 mm, OD 7" % sp["move_mm"], fontsize=8.5, color=RED)
    outline(a1, base["S1_leg_sweep"], color=GREY, lw=0.6)
    th = math.radians(pk["theta_deg"])
    er, n = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
    r, t = np.array(blk["r"]), np.array(blk["t"])
    front = [np.array(PS) + rr * er for rr in r]
    back = [q + tt * n for q, tt in zip(front, t)]
    bk2 = [q + pk["backer_mm"] * n for q in back]
    fill(a1, Polygon([tuple(q) for q in front] + [tuple(q) for q in back[::-1]]), color="#cfe0f5", ec=BLUE, lw=1.8)
    fill(a1, Polygon([tuple(q) for q in back] + [tuple(q) for q in bk2[::-1]]), color="#555555", ec=INK, lw=1.0)
    if pk.get("beta_deg"):
        lug = FF.sector(PS, th - math.radians(pk["beta_deg"]), th, r[0], r[-1])
        fill(a1, lug, color="#f3c4bf", ec=RED, lw=1.0, alpha=0.85)
    a1.plot([front[0][0], front[-1][0]], [front[0][1], front[-1][1]], color=RED, lw=3)
    a1.text(-207.0, 21.6, "98A block %.1f-%.1f mm (blue)\n2.5 mm 7075 backer (black)" % (t.min(), t.max()), fontsize=8.5, color=BLUE)
    a1.text(-199.5, 16.4, "flat stop face\non the sear (red)", fontsize=8.5, color=RED)
    # right: numbers vs limits
    soft = blk["soft_gent"]
    rows = [("stop at softest 98A (42 MPa)\n408 N shot: energy it can take / shot", soft["408"]["ratio"], 1.25, "min"),
            ("same, 600 N shot\n(sear stays inside its room)", soft["600"]["ratio"], 1.25, "min"),
            ("cocking margin, stock spring\n(nominal; >= 1.5 in all tolerance corners*)", sp["nominal"]["balance"], 1.5, "min")]
    if fe and "runs" in fe and fe["runs"]:
        u = max(v["u_lug"] for v in fe["runs"].values())
        rows.append(("sear lug stress, stiffest 98A\n(3D FE) / limit", u, 0.85, "max"))
    y = np.arange(len(rows))[::-1]
    for yy, (lab, v, lim, kind) in zip(y, rows):
        ok = v >= lim if kind == "min" else v <= lim
        a2.barh(yy, v, height=0.5, color=BLUE if ok else RED)
        a2.plot([lim, lim], [yy - 0.35, yy + 0.35], color=GREEN, lw=2.5)
        a2.text(v + 0.03, yy, "%.2f  (%s %.2f)" % (v, ">=" if kind == "min" else "<=", lim), va="center", fontsize=9.5)
    a2.set_yticks(y); a2.set_yticklabels([r[0] for r in rows], fontsize=9)
    a2.set_xlim(0, 2.4)
    a2.set_title("After: the numbers against their limits (green)", fontsize=11)
    a2.text(0.0, -0.95, "* spring accepted on the kitchen scale at the top of today's latch band", fontsize=8, transform=a2.transData)
    f.tight_layout()
    out = ROOT / "docs" / "cards" / "SEAR-CAD_coil98a.png"
    f.savefig(out, dpi=72, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
