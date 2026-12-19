"""SEAR-CAD session 12: the one card picture (docs/cards/SEAR-CAD_band.png): the stop tooth (finger between the sleeve
hollow and the nut's path), the tooth's use of its limit against the TPU sleeve stiffness (before / after the cheap
edits), and the mid-plate sleeve pocket. Data: open_stop_rb.json (R0.25), open_stop_rb_R0.5_n8.json, pocket_s12.json,
docs/sear_chk/cad_profiles.json. No new solve.
    python docs/sear_cad/card_s12.py
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely import affinity  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from docs.sear_cad import tooth3d_s10 as T  # noqa: E402

INK, MUTE, BEFORE, AFTER, LIM = "#222222", "#888888", "#9aa5b1", "#1f5fa8", "#b42318"


def main():
    f, ax = plt.subplots(1, 3, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1, 1.25, 1]})
    # 1. the tooth
    prof = json.loads((ROOT / "docs/sear_chk/cad_profiles.json").read_text())["plates"]
    pk = Polygon(prof["cheek_m"]["exterior"]).buffer(0)
    pc = Polygon(prof["centre"]["exterior"]).buffer(0)
    a = ax[0]
    a.fill(*pk.exterior.xy, color="#dde3ea", lw=0)
    a.fill(*pc.exterior.xy, color="#b8c4d2", lw=0)
    a.plot(*pk.exterior.xy, color=MUTE, lw=0.8)
    a.plot(*pc.exterior.xy, color=INK, lw=1.0)
    sl = affinity.rotate(Point(-202.185, 13.934).buffer(3.25), -34, origin=T.PS)
    a.plot(*sl.exterior.xy, color=AFTER, lw=2)
    a.text(-201.2, 17.0, "TPU sleeve\n(at the stop)", color=INK, fontsize=9, ha="center")
    a.plot(*Point(T.NOSE).buffer(1.5).exterior.xy, color=INK, lw=1)
    a.text(-190.6, 15.0, "latch\ndowel", fontsize=9, color=INK)
    a.annotate("", xy=(-196.05, 16.2), xytext=(-193.62, 16.2), arrowprops=dict(arrowstyle="<->", color=LIM))
    a.text(-194.85, 16.45, "2.4 mm", color=LIM, fontsize=10, ha="center")
    a.plot([-193.47, -193.18], [14.50, 18.46], "o", color=LIM, ms=6)
    a.text(-192.9, 12.6, "highest stress\n(nut slot behind:\nno room to widen)", color=LIM, fontsize=9)
    a.set_xlim(-205, -188); a.set_ylim(8, 21.5); a.set_aspect("equal"); a.axis("off")
    a.set_title("Sear stop tooth: a thin finger", fontsize=11, color=INK, loc="left")
    # 2. use of the limit vs sleeve stiffness
    a = ax[1]
    for fn, col, lab in (("open_stop_rb.json", BEFORE, "as saved (R0.25 corner)"),
                         ("open_stop_rb_R0.5_n8.json", AFTER, "ledge filled + R0.5 corner")):
        d = json.loads((HERE / fn).read_text())
        E = [r["E_c_MPa"] for r in d["rows"]]
        u = [max(r["408"]["u_tooth"], r["600"]["u_tooth"]) for r in d["rows"]]
        a.plot(E, u, color=col, lw=2, marker="o", ms=4)
        a.text(E[-1] + 2, u[-1], lab, color=INK, fontsize=9, va="center")
    a.axvspan(54.3, 143.5, color="#f2f4f7", zorder=0)
    a.text(99, 0.72, "range of TPU 95A sleeves (54-144 MPa)", ha="center", fontsize=9, color=MUTE)
    a.axhline(1.0, color=LIM, lw=1.2); a.text(56, 1.015, "limit", color=LIM, fontsize=9)
    a.axhline(0.85, color=LIM, lw=0.8, ls="--"); a.text(56, 0.86, "comfortable (15 % margin)", color=LIM, fontsize=9)
    a.annotate("passes to 68 MPa\n(was 64)", xy=(68, 1.0), xytext=(85, 0.80), fontsize=9, color=INK,
               arrowprops=dict(arrowstyle="->", color=INK, lw=0.8))
    a.set_xlabel("sleeve stiffness, MPa (bench test 0b)"); a.set_ylabel("tooth stress / limit (worst of 408 / 600 N)")
    a.set_xlim(50, 185); a.set_ylim(0.7, 1.5); a.grid(alpha=0.3)
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    a.set_title("Fillets gain 3 %; the full range needs ~40 %", fontsize=11, color=INK, loc="left")
    # 3. the pocket
    p = json.loads((HERE / "pocket_s12.json").read_text())
    od = p["od_axis_B"]; dw = p["dowel_B"]
    a = ax[2]
    edge = [(od[0] + min(r, 7.0) * math.cos(math.radians(k)), od[1] + min(r, 7.0) * math.sin(math.radians(k)))
            for k, r in sorted((int(k), v) for k, v in p["edge_from_OD_axis_mm"].items())]
    a.fill(*zip(*edge), color="#dde3ea", lw=0)
    a.text(od[0] - 5.6, od[1] - 5.2, "mid plate (left), 2 mm", fontsize=9, color=MUTE)
    pk2 = Point(od).buffer(3.3)
    a.fill(*pk2.exterior.xy, color="#c9d8ee", lw=0)
    a.plot(*pk2.exterior.xy, color=AFTER, lw=2)
    a.plot(*Point(dw).buffer(1.5).exterior.xy, color=INK, lw=1)
    a.plot(*dw, "+", color=INK); a.plot(*od, "x", color=AFTER)
    a.text(od[0], od[1] - 4.3, "pocket Ø6.6 x 0.5 deep, centred 0.4 mm\noff the dowel: the sleeve can only sit\none way (opens through the edge at top)",
           ha="center", fontsize=9, color=INK)
    a.text(od[0] + 1.6, od[1] + 0.5, "Ø3 dowel", fontsize=8, color=INK)
    a.set_xlim(od[0] - 6.5, od[0] + 6.5); a.set_ylim(od[1] - 6.5, od[1] + 6.0); a.set_aspect("equal"); a.axis("off")
    a.set_title("Sleeve locating pocket (your idea)", fontsize=11, color=INK, loc="left")
    f.tight_layout()
    out = ROOT / "docs/cards/SEAR-CAD_band.png"
    f.savefig(out, dpi=80, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
