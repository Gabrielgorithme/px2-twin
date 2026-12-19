"""SEAR-CAD session 15: the card picture (docs/cards/SEAR-CAD_coil.png). Left: the stop corner from the side, today
(sleeve on its dowel, spring coil on pin D) and the study (keyed block with 5.3 mm of rubber, coil moved 3.0 mm back).
Right: how far the rubber is squashed on a 408 N shot against its stiffness, today's sleeve and the block, with the
printed-95A and Flexfill-98A spreads. Data: pind_s15.json, tpu95a_band.json, tpu98a_band.json. No new solve.
    python docs/sear_cad/card_s15.py
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from shapely.geometry import Point  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import pind_s15 as M  # noqa: E402

INK, BLUE, RED, GREY = "#222222", "#1f5fa8", "#b42318", "#8a8a8a"


def fill(a, g, **kw):
    gs = getattr(g, "geoms", [g])
    for p in gs:
        if p.geom_type == "Polygon":
            x, y = p.exterior.xy
            a.fill(x, y, **kw)


def main():
    J = json.loads((HERE / "pind_s15.json").read_text())
    st = J["stop"]["s2.8_dphi-30"]
    E, _ = M.env()
    f, (a1, a2) = plt.subplots(1, 2, figsize=(15.5, 6.6), gridspec_kw={"width_ratios": [1.0, 1.25]})
    # --- left: outlines
    win = Point(-206.0, 13.0).buffer(11.5)
    for k, c in (("tensioner", "#d9d9d9"), ("pin_C", "#bdbdbd")):
        fill(a1, E[k].intersection(win), color=c, ec=GREY, lw=0.8)
    a1.text(-205.5, 21.6, "Tensioner", fontsize=10, color=INK)
    a1.text(-217.4, 15.0, "pin C", fontsize=9, color=INK)
    old = Point(-202.25, 14.50).buffer(3.25)
    x, y = old.exterior.xy
    a1.plot(x, y, color=GREY, lw=1.6, ls="--")
    x, y = Point(M.PIN_D0).buffer(3.0).exterior.xy
    a1.plot(x, y, color=GREY, lw=1.6, ls="--")
    a1.text(-209.6, 7.9, "coil today", fontsize=9, color=GREY)
    blk, D, t = M.block(2.8, -30)
    fill(a1, blk, color="#cfe0f5", ec=BLUE, lw=1.8)
    fill(a1, Point(D).buffer(1.5), color="white", ec=BLUE, lw=1.2)
    newpin = st and J["scan"]["fits"]
    pd = (-211.0, 11.75)
    x, y = Point(pd).buffer(3.0).exterior.xy
    a1.plot(x, y, color=RED, lw=2.0)
    a1.annotate("", xy=(pd[0] + 0.4, pd[1]), xytext=(M.PIN_D0[0] - 0.2, M.PIN_D0[1]),
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.8))
    a1.text(-217.4, 8.2, "coil moved 3.0 mm (pin D)", fontsize=10, color=RED)
    a1.text(-203.0, 9.0, "new TPU block:\n%.1f mm of rubber\n(today 2.15)" % t, fontsize=10, color=BLUE)
    a1.text(-217.6, 5.4, "Spring from the moved coil (same stock spring, legs re-bent):\n"
            "  same latch feel -> cocking margin 1.2-1.3 (rule 1.5)\n"
            "  margin 1.5 -> latch spring torque +43 to +60 %", fontsize=9.5, color=RED, va="bottom",
            bbox=dict(fc="white", ec=RED, lw=0.8))
    a1.set_xlim(-218, -195); a1.set_ylim(2.5, 23); a1.set_aspect("equal")
    a1.set_xticks([]); a1.set_yticks([])
    a1.set_title("Stop corner, side view (dashed: today)", fontsize=12, color=INK)
    # --- right: squash vs stiffness
    today = {r["E_c_MPa"]: r for r in json.loads((HERE / "tpu95a_band.json").read_text())["rows"]}
    Et = [e for e in sorted(today) if 14 <= e <= 125 and today[e]["408"].get("strain")]
    a2.axvspan(16.4, 43.1, color="#f6e3e1", alpha=0.8)
    a2.axvspan(42.3, 111.0, color="#e4f1e0", alpha=0.6)
    a2.text(17.5, 1.02, "printed TPU 95A\n(what you have)", fontsize=10, color=INK, va="top")
    a2.text(58, 1.02, "TPU 98A (Flexfill): estimate 42-111\n(a second estimate: 77-200)", fontsize=10, color=INK, va="top")
    a2.plot(Et, [min(today[e]["408"]["strain"], 0.95) for e in Et], color=GREY, lw=2, marker="o", ms=3,
            ls="--", label="today's sleeve (2.15 mm)")
    rows = [r for r in st["rows"] if r["408"].get("strain") is not None]
    a2.plot([r["E_c_MPa"] for r in rows], [r["408"]["strain"] for r in rows], color=BLUE, lw=2.6, marker="o", ms=5,
            label="block with the coil moved (5.3 mm)")
    a2.axhline(0.40, color=RED, lw=1.6)
    a2.text(118, 0.41, "limit 0.40", color=RED, fontsize=10, ha="right", va="bottom")
    u = [(r["E_c_MPa"], max(r["408"].get("u_tooth") or 0, r["600"].get("u_tooth") or 0)) for r in rows
         if r["600"].get("u_tooth")]
    for e, v in u:
        a2.text(e, 0.03, "tooth %.2f" % v, fontsize=8.5, color=INK, ha="center", rotation=90, va="bottom")
    a2.text(45, 0.62, "600 N shot: below 43 MPa the sear swings past its room (-48.5 deg)\n"
            "tooth stress / limit printed at each point (target 0.85)", fontsize=9.5, color=INK)
    a2.set_xlim(14, 122); a2.set_ylim(0.0, 1.05)
    a2.set_xlabel("rubber stiffness, squeeze-test value (MPa)", fontsize=11)
    a2.set_ylabel("how far the rubber is squashed, 408 N shot", fontsize=11)
    a2.set_title("Soft 95A still squashes too far; the block suits 98A", fontsize=12, color=INK)
    a2.legend(loc="upper right", bbox_to_anchor=(1.0, 0.80), fontsize=10, frameon=False)
    for s in ("top", "right"):
        a2.spines[s].set_visible(False)
    f.tight_layout()
    out = ROOT / "docs/cards/SEAR-CAD_coil.png"
    f.savefig(out, dpi=80, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
