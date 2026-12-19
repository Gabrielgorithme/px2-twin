"""SEAR-CAD session 13: the card picture (docs/cards/SEAR-CAD_95a.png). Left: how far the sear-stop sleeve is squashed
(408 N shot) and the tooth's use of its limit against the sleeve stiffness, with where printed 95A sits (sourced
datasheets) and where the stop was sized. Right: the room behind the sleeve (the rubber column a 95A stop needs against
what fits before the sear spring's coil and the Tensioner). Data: tpu95a_band.json, block95a.py's environment.
No new solve.      python docs/sear_cad/card_s13.py
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("docs/sear_chk", "docs/trig_stops", "docs/trigger_hw", "docs/trig_stops2"):
    sys.path.insert(0, str(ROOT / p))
INK, MUTE, BLUE, RED, BAND, OLD = "#222222", "#888888", "#1f5fa8", "#b42318", "#e7eef8", "#f3f3f3"


def main():
    d = json.loads((HERE / "tpu95a_band.json").read_text())
    rows = d["rows"]
    f, ax = plt.subplots(1, 2, figsize=(15, 6.0), gridspec_kw={"width_ratios": [1.25, 1]})
    a = ax[0]
    E = [r["E_c_MPa"] for r in rows]
    eps = [r["408"]["strain"] for r in rows]
    ut = [max(r["408"].get("u_tooth", 0) or 0, r["600"].get("u_tooth", 0) or 0) if r["600"].get("F_N") else None for r in rows]
    a.axvspan(16.4, 43.1, color=BAND, zorder=0)
    a.text(29.7, 1.02, "printed 95A\n(Ultimaker / NinjaTek sheets,\n10-35 °C, either print direction)", ha="center",
           fontsize=9, color=BLUE, va="top")
    a.axvspan(5.8, 16.2, color="#f6eef6", zorder=0)
    a.text(11, 1.02, "95A\n(Bambu\nsheets)", ha="center", fontsize=9, color="#7a3e7a", va="top")
    a.axvspan(54.3, 65, color=OLD, zorder=0)
    a.text(59.6, 0.12, "what the\nstop was\nsized for", ha="center", fontsize=9, color=MUTE)
    a.plot(E, eps, color=BLUE, lw=2.2, marker="o", ms=4, label="sleeve squash, 408 N shot")
    Eu = [e for e, u in zip(E, ut) if u]
    a.plot(Eu, [u for u in ut if u], color=INK, lw=1.6, ls="--", marker="s", ms=3,
           label="sear tooth stress / its limit (600 N)")
    a.axhline(0.40, color=RED, lw=1.2)
    a.text(66, 0.41, "squash limit for long life 0.40", color=RED, fontsize=9)
    a.text(13.5, 0.88, "bottoms out", color=RED, fontsize=9)
    a.annotate("0.49-0.67 on every shot\n(and bottoms out at 600 N)", xy=(25, 0.54), xytext=(33, 0.72), fontsize=9,
               color=INK, arrowprops=dict(arrowstyle="->", color=INK, lw=0.8))
    a.set_xlim(5, 100); a.set_ylim(0.1, 1.05)
    a.set_xlabel("sleeve stiffness, MPa (what bench test 0b reads)")
    a.set_ylabel("squash (fraction of the rubber wall)  /  tooth use of limit")
    a.legend(loc="lower right", fontsize=9, frameon=False)
    a.grid(alpha=0.3)
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    a.set_title("Real 95A is about half as stiff as the stop was sized for", fontsize=11, color=INK, loc="left")

    import sear_chk as SC
    import sear_lobe_scan as SL
    a = ax[1]
    env = SL.env_all()
    coil = Point(-208.06, 11.71).buffer(3.0, 64)
    ten = env["tensioner"]
    a.fill(*ten.exterior.xy, color="#d9d9d9"); a.text(-212, 20.2, "Tensioner", fontsize=10, color=INK)
    a.fill(*coil.exterior.xy, color="#d9d9d9"); a.text(-208.06, 11.5, "sear-spring\ncoil", fontsize=9, ha="center", color=INK)
    R = SC.S2.ring()
    c = tuple(R.c)
    sl = Point(c).buffer(R.R_o, 128)
    a.fill(*sl.exterior.xy, color="#c9d8ee"); a.plot(*sl.exterior.xy, color=BLUE, lw=1.5)
    a.plot(*Point(-202.5, 14.18).buffer(1.5).exterior.xy, color=INK, lw=1)
    for n, col in (("centre", "#7d8a99"), ("cheek_m", "#aab4bf")):
        g = affinity.rotate(SC.poly(n), 39.4, origin=SC.G.PS)
        a.plot(*g.exterior.xy, color=col, lw=1.2)
    a.text(-197.5, 9.0, "sear at the stop\n(as saved, unchanged)", fontsize=9, color=INK)
    ang = math.radians(215.1)
    p0 = (c[0] - R.R_o * math.cos(ang), c[1] - R.R_o * math.sin(ang))
    p_now = (p0[0] + 2.15 * math.cos(ang), p0[1] + 2.15 * math.sin(ang))
    p_need = (p0[0] + 5.3 * math.cos(ang), p0[1] + 5.3 * math.sin(ang))
    a.annotate("", xy=p_need, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=RED, lw=2))
    a.plot(*zip(p0, p_now), color=BLUE, lw=5, solid_capstyle="butt")
    a.text(-207.5, 4.2, "95A needs ~5.3 mm of rubber\nhere; it has 2.15 mm.\nThe coil is in the way.",
           fontsize=10, color=RED, ha="center")
    a.text(c[0] - 6.5, c[1] + 2.0, "TPU sleeve on Ø3 dowel\n(0.2 mm from the Tensioner)", fontsize=9, color=BLUE, ha="center")
    a.set_xlim(-216, -192); a.set_ylim(3, 23.5); a.set_aspect("equal"); a.axis("off")
    a.set_title("No room behind the sleeve: one solved part has to move", fontsize=11, color=INK, loc="left")
    f.tight_layout()
    out = ROOT / "docs/cards/SEAR-CAD_95a.png"
    f.savefig(out, dpi=80, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
