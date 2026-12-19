"""SEAR-CAD session 20: the ONE card picture (docs/cards/SEAR-CAD_edits.png). Left: TODAY, Gabriel's sear as read
back from his CAD (scratch/s19/sear_orig_faces.json), spring on pin D, the round sleeve on the stop dowel. Middle: AFTER,
the sear working copy as read back (docs/sear_cad/sear_rb_faces_s20.json; added material red), pin D hole moved
2.5 mm, stock spring d 1.4 x OD 7, printed 98A block (blue) on a 2.5 mm 7075 backer (black). Right: the numbers
against their limits. Both sears drawn at first contact with the block (-33.4 deg). No new solve.
    python docs/sear_cad/card_s20.py
Data: flatface_s18.json (block, ratios), spring_s18.json (cocking), flatface_fe_s19.json runs *_s20 / *_s20c (3D FE on
the read-back), latch_rows.json (latch twin, s -10.1 Wide draws) when present."""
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
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT))
import flatface_s18 as S  # noqa: E402
import flatface_s17 as FF  # noqa: E402
import pind_s15 as P  # noqa: E402
from card_s18 import fill, outline, INK, BLUE, RED, GREY, GREEN, GOLD  # noqa: E402

R = np.array([[-0.998814, 0.0, 0.048689], [-0.048689, 0.0, -0.998814], [-0.0, -1.0, -0.0]]); t0 = np.array([-327.873, 5.25, 9.59])


def p2b(xy):
    Q = np.c_[xy, np.zeros(len(xy))] @ R + t0
    return np.c_[Q[:, 0] + 132.44, Q[:, 2]]


def body(path):
    J = json.loads(Path(path).read_text())
    g = unary_union([Polygon(p2b(tr)).buffer(0.001) for b in ("m", "p") for k in J[b] for tr in np.array(J[b][k]).reshape(-1, 3, 2)
                     if Polygon(tr).area > 1e-9])
    return max(getattr(g, "geoms", [g]), key=lambda q: q.area)


def main():
    J = json.loads((HERE / "flatface_s18.json").read_text())
    SPJ = json.loads((HERE / "spring_s18.json").read_text())
    sp = next(p for p in SPJ["picks"] if p["pin_D"] == list(S.PIN_D1))
    fe = json.loads((HERE / "flatface_fe_s19.json").read_text())["runs"]
    fe20 = {k: v for k, v in fe.items() if k.endswith("_s20") or k.endswith("_s20f")}
    lt = None
    if (HERE / "latch_rows.json").exists():
        LR = json.loads((HERE / "latch_rows.json").read_text())["files"]
        lt = next((g[k] for g in LR.values() for k in g if k.startswith("l2cad_v-0.52_c2.8_s-10.1|") and k.endswith("wide_mc")), None)
    SC, PS, base, sear0, pre = S.setup()
    pk, blk = J["pick"], J["blocks"][J["pick"]["variant"]]
    old = affinity.rotate(body(ROOT / "scratch/s19/sear_orig_faces.json"), -FF.A0, origin=tuple(PS))
    new = affinity.rotate(body(HERE / "sear_rb_faces_s20.json"), -FF.A0, origin=tuple(PS))
    f, (a0, a1, a2) = plt.subplots(1, 3, figsize=(17.5, 6.6), gridspec_kw={"width_ratios": [1.0, 1.0, 1.05]})
    win = Point(-201.0, 12.0).buffer(13.5)
    for a, title, g in ((a0, "TODAY (your CAD)", old), (a1, "AFTER (drawn on a copy, not saved in yours)", new)):
        fill(a, base["tensioner"].intersection(win), color="#e2e2e2", ec=GREY, lw=0.8)
        a.text(-213.5, 20.6, "Tensioner", fontsize=9, color="#555555")
        fill(a, g, color="#d9d9d9", ec=INK, lw=1.0)
        a.text(-197.5, 1.0, "sear (where the stop starts, -33 deg)", fontsize=8.5)
        a.set_xlim(-215, -187); a.set_ylim(-1, 25); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
        a.set_title(title, fontsize=12, fontweight="bold")
    fill(a0, Point(P.PIN_D0).buffer(3.0), color="#ececec", ec=GREY, lw=1.2); a0.plot(*P.PIN_D0, "k+")
    a0.text(-213.8, 6.2, "spring coil on pin D\n(today's spring)", fontsize=8.5)
    fill(a0, Point(-202.25, 14.5).buffer(3.25), color="#f6e7b0", ec=GOLD, lw=1.4)
    fill(a0, Point(P.DOWEL0).buffer(1.5), color="#999999", ec=INK, lw=0.8)
    a0.text(-206.5, 18.6, "round sleeve\non the stop dowel", fontsize=8.5, color=GOLD)
    a0.text(-214.5, -0.4, "a 98A sleeve here holds only 0.7-0.9 x the shot at its softest", fontsize=9, color=RED)
    fill(a1, new.difference(old.buffer(0.01)), color=RED, ec=RED, lw=0.6)
    ca = S.coil_axis()
    fill(a1, Point(P.PIN_D0).buffer(1.5), color="white", ec=GREY, lw=0.8, ls=":")
    a1.annotate("", xy=S.PIN_D1, xytext=P.PIN_D0, arrowprops=dict(arrowstyle="->", color=RED, lw=1.6))
    fill(a1, Point(ca).buffer(3.5), color="#ececec", ec=GREY, lw=1.2); a1.plot(*S.PIN_D1, "k+")
    a1.text(-214.6, 5.4, "pin D hole moved %.1f mm (6 plates)\nstock spring 1.4 mm wire, OD 7, 3 turns" % sp["move_mm"], fontsize=8.5, color=RED)
    th = math.radians(pk["theta_deg"])
    er, n = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
    r, t = np.array(blk["r"]), np.array(blk["t"])
    front = [np.array(PS) + rr * er for rr in r]; back = [q + tt * n for q, tt in zip(front, t)]
    bk2 = [q + pk["backer_mm"] * n for q in back]
    fill(a1, Polygon([tuple(q) for q in front] + [tuple(q) for q in back[::-1]]), color="#cfe0f5", ec=BLUE, lw=1.8)
    fill(a1, Polygon([tuple(q) for q in back] + [tuple(q) for q in bk2[::-1]]), color="#555555", ec=INK, lw=1.0)
    a1.text(-213.0, 21.6, "printed 98A block (blue)\non a 2.5 mm 7075 bar (black)", fontsize=8.5, color=BLUE)
    a1.text(-200.5, 23.6, "stop lug added to the sear (red)", fontsize=8.5, color=RED)
    soft = blk["soft_gent"]
    rows = [("stop at the softest 98A, 408 N shot:\nenergy it can take / shot", soft["408"]["ratio"], 1.25, "min"),
            ("same, 600 N shot\n(sear stays inside its room)", soft["600"]["ratio"], 1.25, "min"),
            ("cocking margin, stock spring\n(nominal)", sp["nominal"]["balance"], 1.5, "min")]
    if fe20:
        u = fe20["stiff_secant_600_s20f"]["u_lug"] if "stiff_secant_600_s20f" in fe20 else max(v["u_lug"] for v in fe20.values())
        rows.append(("sear lug stress, stiffest 98A, 600 N\n(3D FE on the drawn sear) / limit", u, 0.85, "max"))
    if lt:
        nl = lt["draws"] - len(lt["no_latch_draws"])
        rows.append(("latch twin: random builds that latch\n(%d of %d draws, need >= 300)" % (nl, lt["draws"]), nl / 300.0, 1.0, "min"))
    y = np.arange(len(rows))[::-1]
    for yy, (lab, v, lim, kind) in zip(y, rows):
        ok = v >= lim if kind == "min" else v <= lim
        a2.barh(yy, v, height=0.5, color=BLUE if ok else RED)
        a2.plot([lim, lim], [yy - 0.35, yy + 0.35], color=GREEN, lw=2.5)
        a2.text(v + 0.03, yy, "%.2f  (%s %.2f)" % (v, ">=" if kind == "min" else "<=", lim), va="center", fontsize=9.5)
    a2.set_yticks(y); a2.set_yticklabels([q[0] for q in rows], fontsize=9)
    a2.set_xlim(0, 2.4)
    a2.set_title("After: the numbers against their limits (green)", fontsize=11)
    f.tight_layout()
    out = ROOT / "docs" / "cards" / "SEAR-CAD_edits.png"
    f.savefig(out, dpi=72, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
