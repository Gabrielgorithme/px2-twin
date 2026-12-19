"""SEAR-CAD session 16: the card picture (docs/cards/SEAR-CAD_95a_stop.png). Left: the stop corner from the side with
the largest rubber block the best possible flat stop face could squeeze in today's room (inside the plates, clear of
the coil, the Tensioner and the sear's own swing). Right: the energy that best possible stop can take before the
rubber is squashed 40 % (the 408 N shot's limit), against the rubber's stiffness, today's room and with the coil moved
3 mm (session 15), with the printed-95A spread and the energy that must be taken. Data: flatstop_s16.json. No new solve.
    python docs/sear_cad/card_s16.py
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
from shapely.ops import unary_union  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import pind_s15 as P  # noqa: E402
import flatstop_s16 as F  # noqa: E402

INK, BLUE, RED, GREY, GREEN = "#222222", "#1f5fa8", "#b42318", "#8a8a8a", "#2e7d32"


def fill(a, g, **kw):
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon":
            x, y = p.exterior.xy
            a.fill(x, y, **kw)


def main():
    J = json.loads((HERE / "flatstop_s16.json").read_text())
    T = J["targets"]
    E, SC = P.env()
    P.SC_PS = SC.G.PS
    f, (a1, a2) = plt.subplots(1, 2, figsize=(15.5, 6.8), gridspec_kw={"width_ratios": [1.0, 1.2]})
    # ---- left: today's corner and the best possible rubber block in it
    PLs = P.plates()
    inner = None
    for g in PLs.values():
        sh = Polygon(g.exterior.coords)
        inner = sh if inner is None else inner.intersection(sh)
    x, y = inner.exterior.xy
    a1.plot(x, y, color=GREY, lw=1.0)
    win = Point(-200.0, 13.0).buffer(13.0)
    fill(a1, E["tensioner"].intersection(win), color="#d9d9d9", ec=GREY, lw=0.8)
    a1.text(-212.5, 19.0, "Tensioner", fontsize=10)
    fill(a1, Point(P.PIN_D0).buffer(3.0), color="#e8e8e8", ec=GREY, lw=1.0)
    a1.text(-210.3, 7.6, "spring coil", fontsize=9)
    for a, ls in ((0.0, "-"), (F.A0, "--")):
        g = affinity.rotate(SC.poly("centre"), -a, origin=SC.G.PS)
        x, y = g.exterior.xy
        a1.plot(x, y, color=INK, lw=1.3 if a == 0 else 0.9, ls=ls)
    a1.text(-194.0, 3.0, "sear (solid: at rest,\ndashed: where the stop\nstarts to work)", fontsize=9)
    x, y = Point(-202.25, 14.5).buffer(3.25).exterior.xy
    a1.fill(x, y, color="#f5d76e", alpha=0.6)
    a1.text(-207.6, 16.4, "today's\nsleeve", fontsize=9)
    # the best block of the bound, today's room
    c = J["cases"]["today_pinD"]["summary"]
    th = math.radians(c["best_theta_deg"])
    PS = np.array(SC.G.PS)
    er, et = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
    r1, r2 = c["soft_408"]["r1"], c["soft_408"]["r2"]
    pts = []
    for r in np.arange(r1, r2 + 1e-6, 0.25):
        pts.append(PS + r * er)
    tmax = c["soft_408"]["t_max"]
    blk = Polygon([pts[0], pts[-1], pts[-1] + tmax * et, pts[0] + tmax * et])
    fill(a1, blk, color="#cfe0f5", ec=BLUE, lw=1.8)
    a1.plot([pts[0][0], pts[-1][0]], [pts[0][1], pts[-1][1]], color=RED, lw=3)
    a1.text(-213.5, 1.2, "Best possible: a flat face on the sear (red) pushing\na flat 95A block (blue) of %.0f-%.0f mm, as big as the\nroom allows" % (c["soft_408"]["t_min"], tmax), fontsize=9.5, color=BLUE)
    a1.set_xlim(-214, -184)
    a1.set_ylim(0, 26)
    a1.set_aspect("equal")
    a1.axis("off")
    a1.set_title("Where the stop can go (side view)", fontsize=12)
    # ---- right: energy capacity against stiffness
    Es = np.linspace(5, 60, 100)
    need = T["U408_mJ"]
    a2.axvspan(16.4, 43.1, color="#f5d76e", alpha=0.35)
    a2.text(22.5, 2.22 * need, "printed TPU 95A (16-43 MPa)", fontsize=10)
    for key, col, lab in (("today_pinD", BLUE, "best possible stop, today's room"),
                          ("pinD_moved_s15", GREEN, "same, spring coil moved 3 mm")):
        s = J["cases"][key]["summary"]
        U = s["soft_408"]["U_mJ"] / 16.4 * Es * (8.1 / T["W_mm"])     # realistic loaded width 8.1 mm
        a2.plot(Es, U, color=col, lw=2.4, label=lab)
    a2.axhline(need, color=RED, lw=2)
    a2.text(46, need * 1.04, "energy the stop must take\n(408 N shot): %.0f mJ" % need, color=RED, fontsize=10)
    a2.axhline(1.25 * need, color=RED, lw=1, ls=":")
    a2.text(46, need * 1.27, "with real margin (x1.25)", color=RED, fontsize=9)
    a2.set_xlabel("rubber stiffness E_c (MPa)", fontsize=11)
    a2.set_ylabel("energy taken before the rubber is squashed 40 % (mJ)", fontsize=10)
    a2.set_xlim(5, 60)
    a2.set_ylim(0, 2.4 * need)
    a2.grid(alpha=0.3)
    a2.legend(loc="upper left", fontsize=10)
    ct, cm = J["cases"]["today_pinD"]["summary"], J["cases"]["pinD_moved_s15"]["summary"]
    a2.text(5.8, 0.06 * need,
            "Soft 95A (16.4 MPa), today's room: the best stop takes only %.0f-%.0f %% of the energy\n"
            "(needs E_c >= %.0f-%.0f MPa). Coil moved: just reaches it (%.0f-%.0f %%), but the stock\n"
            "spring then loses its cocking margin (1.2-1.3, rule 1.5; session 15)."
            % (100 * ct["ratio_408_linear"] * 8.1 / T["W_mm"], 100 * ct["ratio_408_linear"],
               ct["E_c_needed_408_linear_MPa"], ct["E_c_needed_408_linear_MPa"] * T["W_mm"] / 8.1,
               100 * cm["ratio_408_linear"] * 8.1 / T["W_mm"], 100 * cm["ratio_408_linear"]), fontsize=9.5)
    a2.set_title("Can any stop shape hold the shot with printed 95A?", fontsize=12)
    f.tight_layout()
    out = ROOT / "docs/cards/SEAR-CAD_95a_stop.png"
    f.savefig(out, dpi=80, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
