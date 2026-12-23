"""DRYFIRE-REJUDGE: stress and u of every loaded part in a dry fire, at the real cord's loads and at EA 1200 kN.

    python -m docs.dryfire.rejudge.rejudge   -> results.json, table.md and docs/cards/DRYFIRE-REJUDGE.png

No solve here: each row takes a recorded stress, the load it was solved at and the load that drives it, and scales it to
DRYFIRE-EA-LOAD's true peaks (limb E 37, ea_load.json). ``scaling``: "linear" = linear model, exact at fixed cord
directions; "contact" / "slip" = the scaled number is an estimate, reason in ``note``. Limits (ledger #24): 7075-T6 460 MPa
yield, 338 MPa fatigue; 6061-T6 276 MPa. Everything simulated or assumed, as each row says."""

from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SY, SF, SY61 = 460.0, 338.0, 276.0
CASES = {"222.5": "222.5", "256": "222.5 x factor", "313": "272 x factor", "1200": "1200"}
MAIN = ("313", "1200")


def load(p: str):
    return json.loads((REPO / p).read_text(encoding="utf-8"))


def loads() -> dict:
    rows = load("docs/dryfire/ea_load/ea_load.json")["today"]["E37"]["rows"]
    return {c: rows[k]["dt 0.25 us"]["peak"] for c, k in CASES.items()}


# ---------------------------------------------------------------- the cable knob's thin lip
# AS-SIZE-FE's linear knob model at Ts 1829.8 N with 0, 2, 5 and 8 kN of screw clamp (report.json, "eye" load). The stress is
# homogeneous in (Ts, clamp), so stress / Ts depends on clamp / Ts only, and it is convex in it: a line between two solved
# ratios is on the safe side.
LIP_TS = 1829.8


def lip(ts: float, clamp: float) -> float:
    rep = load("docs/as_size_fe/report.json")
    rep = rep.get("knob", rep)
    pts = [(p * 1000 / LIP_TS, rep[f"154 gr E40 | eye | preload {p} kN"]["lip_MPa"] / LIP_TS) for p in (0, 1, 2, 3, 5, 8)]
    r = clamp / ts
    for (a, fa), (b, fb) in zip(pts, pts[1:]):
        if a <= r <= b:
            return ts * (fa + (r - a) / (b - a) * (fb - fa))
    raise ValueError(r)


# ---------------------------------------------------------------- the knob's M6 screw: BOW-PAPER's hand model
D3, D2, AS6 = 4.773, 5.350, 20.12
A3, W3, WP3 = math.pi * D3**2 / 4, math.pi * D3**3 / 32, math.pi * D3**3 / 16
CLAMP = (4167.0, 5833.0)   # 5.0-5.6 N m
LOOSE = 1256.0 / 1708.44   # FE-KNOB, head lifted, MPa per N
# clamp that keeps the cone head down under a cable load of 1 N: 4/pi without friction (BOW-PAPER); on a 45 deg cone with
# friction mu the wedge falls by (1 - mu) / (1 + mu), mu 0.2 assumed as in the slot contact model
SEAT0 = 4 / math.pi
SEAT = SEAT0 * (1 - 0.2) / (1 + 0.2)


def screw(ts: float, clamp: float, arm: float = 3.5) -> float:
    tors = 0.5 * clamp * (0.16 + 0.58 * D2 * 0.12) / WP3
    return math.sqrt((clamp / AS6 + ts * arm / W3) ** 2 + 3 * (4 / 3 * ts / A3 + tors) ** 2)


def collapse(clamp: float, ts: float, sy: float, arm: float = 3.5) -> float:
    """BOW-PAPER's factor on the cable load at which the screw bends through (plastic section)."""
    lo, hi = 0.0, 5.0
    for _ in range(60):
        m = (lo + hi) / 2
        s = sy * math.sqrt(max(1e-9, 1 - 3 * (m * ts / A3 / sy) ** 2))
        lo, hi = (m, hi) if m * ts * arm / (D3**3 / 6 * s) + (clamp / (A3 * s)) ** 2 < 1 else (lo, m)
    return lo


# ---------------------------------------------------------------- the Tensioner's M4 riser screws
AS4, DX, MU, T_LIP = 8.78, 0.7533, 0.2, 4.0
GRADES = {"12.9": 1100.0, "10.9": 940.0, "8.8": 640.0}


def m4(ts: float) -> dict:
    p = DX * ts
    bear = p / (4.0 * T_LIP)
    return {"P_per_screw_N": round(p), "bearing_MPa": round(bear), "u_bearing_on_yield_460": round(bear / SY, 2),
            "u_bearing_on_1.5_yield": round(bear / (1.5 * SY), 2),
            **{g: {"friction_N": round(MU * 0.7 * rp * AS4), "slips": p > MU * 0.7 * rp * AS4,
                   "shear_margin": round(0.577 * rp * AS4 / p, 2)} for g, rp in GRADES.items()}}


# part, spot, picture group, stress MPa at reference load, load key, reference N, limit, geometry, current?, label, scaling, note
CAM = "his CAD cam, saved 12-20 (ff360b5a)"
CAM18 = "cam of 12-14 (trial 18); 12-20 edit is elsewhere"
ROWS = [
    ("Cam", "window corner R4.5, top edge", "Cams", 685.61, "Ts", 2749.17, SY, CAM, "yes", "simulated, converged", "linear", "cam_floor/factors.md"),
    ("Cam", "window outline edge", "Cams", 683.93, "Ts", 2749.17, SY, CAM, "yes", "simulated, converged", "linear", "cam_floor/factors.md"),
    ("Cam", "raised floor to lobe, R0.5", "Cams", 670.83, "Ts", 2749.17, SY, CAM, "yes", "simulated, +6 % at the last step", "linear", "cam_floor/factors.md"),
    ("Cam", "ledge fill", "Cams", 653.46, "Ts", 2749.17, SY, CAM, "yes", "simulated, one density", "linear", "cam_floor/factors.md"),
    ("Cam", "floor end, R0.5 foot", "Cams", 616.83, "Ts", 2749.17, SY, CAM, "yes", "simulated, +20 % at the last step", "linear", "cam_floor/factors.md"),
    ("Cam", "string post root, R0.5", "Cams", 691.4, "Tp", 1389.96, SY, "cam of 12-12 (trial 7), root unchanged since", "same spot", "simulated, converged", "linear", "DRY-FIX.md 1.2"),
    ("Cam", "H1 cable boss root, R0.5", "Cams", 651.5, "Ts", 2749.17, SY, CAM18, "same spot", "simulated, converged", "linear", "CAM-H1-OVAL.md"),
    ("Cam", "hub step, R0.5", "Cams", 552.8, "Ts", 2749.17, SY, CAM18, "same spot", "simulated, converged", "linear", "CAM-H1-OVAL.md"),
    ("Cam", "string post lug", "Cams", 520.0, "Tp", 1587.3, SY, "cam of 12-12 (trial 7)", "same spot", "simulated, superposed", "linear", "DRY-FIX.md 3.1"),
    ("Tensioner", "knob slot edge", "Tensioner", None, "Ts", None, SY, "his CAD, saved 12-22 (02bd291f)", "yes", "simulated, one density above 3245 N", "contact", "solved at 3005 and 3245 N; 3173 between them, higher loads scaled from 3245 N"),
    ("Tensioner", "rear corner, R3", "Tensioner", 114.5, "Ts", 1000.0, SY, "his CAD, saved 12-22 (corner shape b286aa92)", "yes", "simulated, converged", "linear", "tens_resolve/corner/final.json x slot_nose/root.json"),
    ("Cable knob", "lip between groove and countersink", "Cable knobs", None, "Ts", None, SY, "CAD export of 11-30; part unchanged since the 12-05 read", "yes", "simulated, converged; clamp 4.17-5.83 kN assumed", "contact", "worst clamp of the band; not valid once the head lifts (EA 1200)"),
    ("Cable knob", "cable groove", "Cable knobs", 46.73, "Ts", 1000.0, SY, "twin mesh of 12-04; part unchanged since the 12-05 read", "yes", "simulated, converged", "linear", "FE-KNOB.md 3"),
    ("Knob screw", "M6x20, 12.9, bending at the wing", "Knob screws", None, "Ts", None, 1100.0, "M6x20 in his CAD since 12-22", "yes", "assumed (hand, upper bound: no help from friction)", "contact", "head seated with mu 0.2 on its cone, lifted at EA 1200. Without any friction it lifts from 3270 N at the low clamp: 2559 MPa, u 2.33 at EA 313"),
    ("Limb clamp", "axle bore end, R0.5, tension", "Limb clamps", 189.4, "pin", 1985.0, SY, "STEP of 12-14 (R0.5); volume unchanged at the 12-21 read", "yes", "simulated, converged at the shot", "contact", "contact patch widens with load: scaling reads high. The pin end also presses a mark into the bore (700 MPa, compression) at every normal shot"),
    ("Limb clamp", "wall beside the limb slot", "Limb clamps", 157.0, "pin", 1985.0, SY, "STEP of 12-14 (R0.5); volume unchanged at the 12-21 read", "yes", "simulated, converged", "contact", "as above; elastic-plastic solve at 3589 N read 298-305 MPa"),
    ("Rear limb holder", "slot corner at the butt lip", "Rear limb holders", 239.5, "clamp", 3789.0, SY61, "STEP of 12-05; file not saved since 12-03", "yes", "simulated, converged", "slip", "stress linear; its three M4 slip onto the shanks (shear margin 4.5 at EA 313, 2.1 at EA 1200 in 12.9, hand), the model holds them bonded"),
    ("Riser", "window end nearest the body", "Risers", 347.3, "clamp", 3789.0, SY, "STEP of 12-05; volume unchanged at the 12-21 read", "yes", "simulated, converged", "linear", "FE-RISER2.md; +4.1 % if the 7075 stiffness is counted"),
    ("Riser clamp", "central groove", "Riser clamp", 43.0, "clamp", 3789.0, SY61, "STEP of 12-05; file not saved since 11-29", "yes", "simulated, converged", "linear", "FE-RISER2.md"),
    ("Tensioner mount", "two M4x12 12.9 in shear", "Tensioner mount screws", None, "Ts", None, 1.0, "his CAD, M4x12 (12-21 read)", "yes", "assumed (hand)", "slip", "slips at every dry-fire load, then shear; see the M4 table"),
    ("Axle pin", "6 x 25, bending", "Axle pins", 0.1532706, "pin", 1.0, 1300.0, "CAD read 11-30, span 17.2", "yes", "assumed (hand)", "linear", "superseded 12-23 by the next row (AXLE-BEND): the span is between the limbs, not the bores; as_size/hand_checks.json"),
    ("Axle pin", "bending between the limbs", "Axle pins", 1696.2, "pin", 4534.5, 3150.0, "saved clamp and cam of 12-23; axle 26.1 long as it will be cut (his CAD still 25)", "yes", "simulated (beam and rod model in time)", "contact", "axle_bend/results.json; solved at EA 313, scaled elsewhere. Limit since 12-23: ASP23 at 62 HRC, bend yield read off the steel maker's plot, +-100 (axle_bend/SOURCES.md). Was the needle roller on 1300 MPa (assumed): 1686 MPa, u 1.30 at EA 313"),
    ("Cable", "tension at the eye, N", "Cables", 1.0, "Ts", 1.0, 7200.0, "-", "yes", "assumed (cord strength)", "linear", "as_size/hand_checks.json"),
    ("String", "tension at the eye, N", "String", 1.0, "Tp", 1.0, 6000.0, "-", "yes", "assumed (cord strength)", "linear", "as_size/hand_checks.json"),
]


def slot_edge(ts: float) -> float:
    r = load("docs/tens_resolve/slot_nose/results.json")
    a, b = (r[k]["slot_edge_MPa"] for k in ("r100:low_3005", "r100:low_3245"))
    return b * ts / 3245.0 if ts > 3245.0 else a + (ts - 3005.0) / 240.0 * (b - a)


def knob_screw(ts: float) -> float:
    seated = max(screw(ts, c) for c in CLAMP)
    return max(LOOSE * ts, seated) if CLAMP[0] < SEAT * ts else seated


def value(row: tuple, L: dict) -> float:
    ts = L["Ts"]
    if row[1] == "knob slot edge":
        return slot_edge(ts)
    if row[0] == "Cable knob" and row[3] is None:
        return max(lip(ts, c) for c in CLAMP)
    if row[0] == "Knob screw":
        return knob_screw(ts)
    if row[0] == "Tensioner mount":
        return 1.0 / (0.577 * GRADES["12.9"] * AS4 / (DX * ts))
    return row[3] * L[row[4]] / row[5]


def shot() -> dict:
    s = {(r["limb_E_GPa"], r["EA_kN"]): r for r in load("docs/dryfire/rejudge/shot_load.json")["rows"] if r["dt_us"] == 0.25}
    out = {}
    for e in (35.0, 37.0):
        r = s[e, 222.5]
        ts, k = r["Ts"], max(r["Ts"] / 1403.998, r["Tp"] / 652.001)
        out[f"E{e:g}"] = {"Ts_N": round(ts, 1), "Tp_N": round(r["Tp"], 1), "pin_N": round(r["pin"], 1),
                          "u_cam": round(335.97 * k / SF, 3), "cam_MPa": round(335.97 * k, 1),
                          "u_tensioner_corner": round(114.5 * ts / 1000 / SF, 3),
                          "u_tensioner_slot_edge": round(169.3 * ts / 1348.7 / SF, 3)}
    for ea in (255.875, 272.0):
        r = s[37.0, ea]
        out[f"E37 EA {ea:g}"] = {"Ts_N": round(r["Ts"], 1),
                                 "u_cam": round(335.97 * max(r["Ts"] / 1403.998, r["Tp"] / 652.001) / SF, 3)}
    return out


def main() -> None:
    LL = loads()
    out = {"note": __doc__.split("\n\n")[2].replace("\n", " "), "loads_N": LL, "rows": [], "m4_mount": {c: m4(L["Ts"]) for c, L in LL.items()},
           "shot_190gr": shot(),
           "knob_screw": {c: {"clamp_needed_to_seat_N": {"mu 0": round(SEAT0 * L["Ts"]), "mu 0.2": round(SEAT * L["Ts"])},
                              "seated_MPa": [round(screw(L["Ts"], p)) for p in CLAMP], "loose_MPa": round(LOOSE * L["Ts"]),
                              "bend_through_factor": {g: [round(collapse(p, L["Ts"], GRADES[g]), 2) for p in CLAMP] for g in ("12.9", "10.9")}}
                          for c, L in LL.items()},
           "knob_lip_MPa_at_clamp_4167_5833_N": {c: [round(lip(L["Ts"], p)) for p in CLAMP] for c, L in LL.items()}}
    head = "| Part | Spot | Limit | " + " | ".join(f"EA {c}" for c in CASES) + " | Geometry solved | Still his CAD | Label | Scaling | Note |"
    md = [head, "|" + "---|" * (head.count("|") - 1)]
    for r in ROWS:
        v = {c: value(r, L) for c, L in LL.items()}
        u = {c: v[c] / r[6] for c in v}
        out["rows"].append({"part": r[0], "spot": r[1], "group": r[2], "limit": r[6], "load": r[4], "value": {c: round(x, 3) for c, x in v.items()},
                            "u": {c: round(x, 3) for c, x in u.items()}, "geometry": r[7], "current": r[8], "label": r[9],
                            "scaling": r[10], "note": r[11]})
        cell = [(f"{v[c]:.0f} / **{u[c]:.2f}**" if r[6] > 1.0 else f"**{u[c]:.2f}**") for c in CASES]
        md.append(f"| {r[0]} | {r[1]} | {r[6]:.0f} | " + " | ".join(cell) + f" | {r[7]} | {r[8]} | {r[9]} | {r[10]} | {r[11]} |")
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    (HERE / "table.md").write_text("Stress in MPa (cords: N) / **u** on the limit. EA in kN. Written by `rejudge.py`.\n\n" + "\n".join(md) + "\n",
                                   encoding="utf-8", newline="\n")
    print("\n".join(md))
    print(json.dumps({k: out[k] for k in ("m4_mount", "shot_190gr", "knob_screw", "knob_lip_MPa_at_clamp_4167_5833_N")}, indent=1))
    picture(out["rows"])


def picture(rows: list[dict]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    g: dict[str, list[float]] = {}
    for r in rows:
        a = g.setdefault(r["group"], [0.0, 0.0])
        for i, c in enumerate(MAIN):
            a[i] = max(a[i], r["u"][c])
    names = sorted(g, key=lambda k: -g[k][0])
    fig, ax = plt.subplots(figsize=(12, 7.6), dpi=100)
    cut = 2.6
    for i, n in enumerate(names):
        for j, (col, dy) in enumerate((("#2a78d6", -0.19), ("#e0762f", 0.19))):
            ax.barh(i + dy, min(g[n][j], cut), height=0.34, color=col, zorder=3)
            if g[n][j] > cut:
                ax.text(cut + 0.02, i + dy, "goes on", va="center", fontsize=11, color="#555")
    ax.axvline(1.0, color="#222", lw=2, zorder=4)
    ax.text(1.0, -0.78, "past this line it bends for good (cords: snap)", ha="center", va="bottom", fontsize=13, color="#222")
    ax.set_yticks(range(len(names)), names, fontsize=14)
    ax.set_ylim(len(names) - 0.45, -0.75)
    ax.set_xlim(0, cut + 0.3)
    ax.set_xticks([])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.text(0.02, 0.955, "One dry fire: which parts bend?", fontsize=22, weight="bold")
    fig.text(0.02, 0.905, "■ your real cord, at its stiffest", fontsize=15, color="#2a78d6", weight="bold")
    fig.text(0.42, 0.905, "■ the old rule's cord, stiffer than yours can be", fontsize=15, color="#c05f1c", weight="bold")
    fig.subplots_adjust(left=0.215, right=0.985, top=0.845, bottom=0.03)
    fig.savefig(REPO / "docs/cards/DRYFIRE-REJUDGE.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
