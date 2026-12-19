"""SEAR-CAD session 14: the card picture (docs/cards/SEAR-CAD_98a.png). Today's sleeve (2.15 mm of rubber, nothing
else moved): how far it is squashed on a 408 N shot and the sear tooth's use of its limit, against the sleeve
stiffness, with where printed 95A, Flexfill 98A and Ultrafuse 64D sit. Data: tpu95a_band.json, tpu98a_band.json.
No new solve.      python docs/sear_cad/card_s14.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
INK, BLUE, RED = "#222222", "#1f5fa8", "#b42318"


def main():
    rows = {r["E_c_MPa"]: r for f in ("tpu95a_band.json", "tpu98a_band.json")
            for r in json.loads((HERE / f).read_text())["rows"]}
    E = sorted(e for e in rows if e >= 17)
    eps = [rows[e]["408"]["strain"] for e in E]
    ut = [max(rows[e]["408"]["u_tooth"], rows[e]["600"].get("u_tooth") or 0) for e in E]
    f, a = plt.subplots(figsize=(15, 6.2))
    for lo, hi, c, t in ((16.4, 43.1, "#e7eef8", "TPU 95A\n(you have it)"), (42.3, 200.4, "#eef6e7", "TPU 98A (Flexfill)"),
                         (106.2, 339.5, "#f8eee7", "TPU 64D (Ultrafuse)")):
        y = {"TPU 95A\n(you have it)": 1.98, "TPU 98A (Flexfill)": 1.86, "TPU 64D (Ultrafuse)": 1.74}[t]
        a.plot([lo, hi], [y, y], color="#7a7a7a", lw=7, solid_capstyle="butt", alpha=0.45)
        a.text(hi + 4, y, t.replace("\n", " "), va="center", fontsize=10, color=INK)
    a.plot(E, eps, color=BLUE, lw=2.4, marker="o", ms=4, label="sleeve squash on a 408 N shot (limit 0.40)")
    a.plot(E, ut, color=INK, lw=1.8, ls="--", marker="s", ms=3, label="sear tooth stress / its limit (target 0.85, limit 1.00)")
    a.axhline(0.40, color=BLUE, lw=1, ls=":")
    a.axhline(0.85, color=RED, lw=1, ls=":")
    a.axhline(1.0, color=RED, lw=1.2)
    a.axvspan(45.6, 50, color="#d9ead3", zorder=0)
    a.annotate("only 45.6-50 MPa passes both\n(one reel moves ±20 % with temperature)", xy=(48, 0.45), xytext=(95, 0.55),
               fontsize=10, arrowprops=dict(arrowstyle="->", color=INK, lw=0.8))
    a.text(330, 1.03, "tooth limit", color=RED, fontsize=9, ha="right")
    a.text(12, 0.76, "95A: squashed too much", color=BLUE, fontsize=10)
    a.text(150, 1.25, "98A: tooth over its limit\n(1.0-1.3 at room temp)", color=RED, fontsize=10)
    a.text(250, 1.52, "64D: tooth 1.5-2x its limit", color=RED, fontsize=10)
    a.set_xlim(10, 420); a.set_ylim(0, 2.08)
    a.set_xlabel("sleeve stiffness, MPa (what the bench squeeze test reads), with each TPU's range: brands, 10-35 °C, print direction")
    a.set_ylabel("squash  /  tooth use of limit")
    a.legend(loc="center right", fontsize=10, frameon=False, bbox_to_anchor=(1.0, 0.42))
    a.grid(alpha=0.3)
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    a.set_title("Today's sear-stop sleeve (2.15 mm of rubber): no printable TPU passes both checks. "
                "Room for ~5 mm of 95A (move the spring coil) would pass from 17 to ~100 MPa.", fontsize=11,
                color=INK, loc="left")
    f.tight_layout()
    out = HERE.parents[1] / "docs/cards/SEAR-CAD_98a.png"
    f.savefig(out, dpi=80, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
