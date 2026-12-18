"""BOLT-190: every row that E37-SWITCH judged at a 154 gr shot, re-judged at the 190 gr design case (Gabriel 12-17),
same method: each audited stress scaled by the ratio of the load that drives it (linear elastic), the loads from
the twin's own shot (docs/bolt/bolt_190/twin_runs.json: p2_sized, E 37, as-built tip 73.08 g, EA 222.5 kN, simulated).

- F1 (cam H1 root fatigue) exactly as E37-SWITCH F1: smax = FE-1212's 352.9 MPa (at Ts 1404.6 N, E35 old tip)
  x Ts(gr, E37 + 73.08 g) / Ts(154 gr, E35 old tip); allowed = the lower of AS-SIZE extended (387.2) and the
  project 7075 Goodman (358.9) at 25 000 cycles. The twin's FE field (FE-CAM manifest, mode linear on Ts_N) scales the
  same way, so its colour moves by the same ratio.
- Every other row: the E37-SWITCH value at 154 gr x Ts(190)/Ts(154) (or the axle ratio for the LimbClamp rows);
  the CableKnob lip keeps its 264 MPa preload part fixed (as E37-SWITCH H4).
- The bolt mass where F1 is exactly 1.0: Ts interpolated linearly in bolt mass between the twin's runs at 180 / 185 /
  190 / 200 gr; also with LIMB-PATH's +1.5 % cable force (estimate, static beam result carried onto the shot).
- Knob screw (BOW-PAPER's band, judged at the scaled E37 (c) shot): its own screw_vm model at Ts x the same ratio.
- Cam bearing static safety C0 / P0 with P0 = the twin's axle peak (shopping list P30).

    python docs/bolt/bolt_190/rows.py   -> docs/bolt/bolt_190/rows.json, rows.md
"""
from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = json.loads((HERE / "twin_runs.json").read_text(encoding="utf-8"))
spec = importlib.util.spec_from_file_location("e37v", ROOT / "docs/e37_switch/verdicts.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)  # defines ROWS at import; main() (which writes files) is not called

S = RUN["shots"]
OLD, NEW = "154", "190"
R_TS = S[NEW]["Ts_peak_N"] / S[OLD]["Ts_peak_N"]
R_AX = S[NEW]["axle_peak_N"] / S[OLD]["axle_peak_N"]
TS35_154 = V.c(V.B35, "shots", "154", "Ts_peak_N")  # FE-1212's basis (E35, old tip), 1404.6 N
assert abs(S[OLD]["Ts_peak_N"] - V.c(V.T37, "shots", "154", "Ts_peak_N")) < 1e-6, "today's 154 gr shot must equal E37-SWITCH's"
ALLOW = min(V.A25, V.P25["goodman"])
CAM35 = 352.9


def f1(ts):
    return CAM35 * ts / TS35_154


def mass_for(ts_target):
    pts = sorted((float(g), r["Ts_peak_N"]) for g, r in S.items())
    for (g0, t0), (g1, t1) in zip(pts, pts[1:]):
        if t1 <= ts_target <= t0:
            return g0 + (g1 - g0) * (t0 - ts_target) / (t0 - t1)
    return None


ts_one = ALLOW * TS35_154 / CAM35  # Ts at which F1 is exactly 1.0
cam = {
    "allowed_MPa": round(ALLOW, 1), "Ts_for_factor_1_N": round(ts_one, 1),
    "by_bolt": {g: {"Ts_N": round(r["Ts_peak_N"], 1), "smax_MPa": round(f1(r["Ts_peak_N"]), 1),
                    "factor": round(ALLOW / f1(r["Ts_peak_N"]), 3),
                    "factor_limbpath_+1.5%": round(ALLOW / (1.015 * f1(r["Ts_peak_N"])), 3)} for g, r in S.items()},
    "mass_for_factor_1_gr": round(mass_for(ts_one), 1),
    "mass_for_factor_1_with_limbpath_+1.5%_gr": round(mass_for(ts_one / 1.015), 1),
    "basis": "E37-SWITCH F1: 352.9 MPa (FE-1212 trial 13, part max) x Ts / 1404.6 N; allowed min(AS-SIZE extended "
             f"{V.A25:.1f}, project 7075 Goodman {V.P25['goodman']:.1f}) at 25 000 cycles; simulated loads, assumed S-N",
}

# ---------------------------------------------------------------- the E37-SWITCH rows judged at a 154 gr shot
E37 = {r["id"]: r for r in V.ROWS}
ROWS = []


def add(rid, file, what, old, new, unit, limit, scale_note, old_margin=None, new_margin=None):
    mo = old_margin if old_margin is not None else (limit / old if (limit and old) else None)
    mn = new_margin if new_margin is not None else (limit / new if (limit and new) else None)
    ROWS.append(dict(id=rid, file=file, what=what, old_154=None if old is None else round(old, 1),
                     new_190=None if new is None else round(new, 1), unit=unit, limit=limit,
                     margin_old=None if mo is None else round(mo, 3), margin_new=None if mn is None else round(mn, 3),
                     class_old=V.cls(mo), class_new=V.cls(mn), basis=scale_note))


VF = "docs/e37_switch/verdicts.md"
for rid in ("H1", "H2", "H3"):
    r = E37[rid]
    add(rid, VF, f"{r['part']}: {r['check']}", r["new_value"], r["new_value"] * R_TS, "MPa", 503.0, f"x{R_TS:.4f} on Ts")
r = E37["H4"]
add("H4", VF, f"{r['part']}: {r['check']}", r["new_value"], 264.0 + (r["new_value"] - 264.0) * R_TS, "MPa", 503.0,
    f"preload part 264 MPa fixed, cable part x{R_TS:.4f}")
r = E37["H5"]
add("H5", VF, f"{r['part']}: {r['check']}", r["new_value"], r["new_value"] * R_AX, "MPa", 503.0, f"x{R_AX:.4f} on the axle load")
add("H6", VF, "cam H1 boss root, trial 13: part max vs Sy 503", f1(S[OLD]["Ts_peak_N"]), f1(S[NEW]["Ts_peak_N"]), "MPa",
    503.0, "as F1")
r = E37["H7"]
add("H7", VF, f"{r['part']}: {r['check']}", None, None, "margin", None,
    "not re-derived (preload-dominated, E37-SWITCH decision 8); the cable share falls 12 %, so the margin can only rise",
    old_margin=0.92, new_margin=0.92)
add("F1", VF, "cam H1 boss root, trial 13: fatigue 25 000 cycles, 0 -> max", f1(S[OLD]["Ts_peak_N"]),
    f1(S[NEW]["Ts_peak_N"]), "MPa smax", round(ALLOW, 1), f"x{S[NEW]['Ts_peak_N'] / TS35_154:.4f} on Ts over FE-1212's basis")
for rid in ("F3", "F4", "F5", "F10"):
    r = E37[rid]
    add(rid, VF, f"{r['part']}: fatigue 25 000 cycles", r["new_value"], r["new_value"] * R_TS, "MPa smax",
        round(ALLOW, 1), f"x{R_TS:.4f} on Ts")
r = E37["F6"]
add("F6", VF, f"{r['part']}: fatigue 25 000 cycles", r["new_value"], r["new_value"] * R_AX, "MPa smax",
    round(V.P25["goodman"], 1), f"x{R_AX:.4f} on the axle load")

# ---------------------------------------------------------------- shopping list rows at the 154 gr E37 shot
bp_src = (ROOT / "docs/bow_paper/bow_paper.py").read_text(encoding="utf-8")
ns: dict = {"__file__": str(ROOT / "docs/bow_paper/bow_paper.py")}
exec(bp_src.split("# minimum preload")[0], ns)  # BOW-PAPER's constants and screw model only (no file is written)
ts_bp = ns["TS"][ns["TS_SHOT"]]
P_HI = 5830.0  # BOW-PAPER's band top (K 0.16 at 5.6 N m)
knob = {}
for lab, ts in (("154", ts_bp), ("190", ts_bp * R_TS)):
    knob[lab] = {"Ts_N": round(ts, 1),
                 "margin_10.9_arm3.5_torsion": round(ns["SY"] / ns["screw_vm"](P_HI, ts, 3.5, ns["residual_torsion"](P_HI)), 3),
                 "margin_12.9_arm3.5_torsion": round(ns["SY129"] / ns["screw_vm"](P_HI, ts, 3.5, ns["residual_torsion"](P_HI)), 3),
                 "lip_7075_margin": round(503.0 / (115.0 * ts / 1000 + 33.0 * P_HI / 1000), 3)}
SL = "docs/procurement/SHOPPING_LIST.md + shopping_list.csv"
add("SL-F07a", SL, "CableKnob M6 screw at the band top 5.83 kN, arm 3.5, torsion kept, 10.9 (BOW-PAPER model)",
    None, None, "margin", None, f"BOW-PAPER's shot Ts {ts_bp:.1f} N (E37 (c) scaled) x{R_TS:.4f}",
    old_margin=knob["154"]["margin_10.9_arm3.5_torsion"], new_margin=knob["190"]["margin_10.9_arm3.5_torsion"])
add("SL-F07b", SL, "same, 12.9", None, None, "margin", None, "as SL-F07a",
    old_margin=knob["154"]["margin_12.9_arm3.5_torsion"], new_margin=knob["190"]["margin_12.9_arm3.5_torsion"])
add("SL-F07c", SL, "CableKnob 7075 lip at 5.83 kN (BOW-PAPER model)", None, None, "margin", None, "as SL-F07a",
    old_margin=knob["154"]["lip_7075_margin"], new_margin=knob["190"]["lip_7075_margin"])
C0 = {"Koyo": 1950.0, "SKF": 1730.0, "INA": 1650.0}
for k, c0 in C0.items():
    add(f"SL-P30-{k}", SL, f"cam bearing HK0608 {k} static safety C0 {c0:.0f} N / axle peak", S[OLD]["axle_peak_N"],
        S[NEW]["axle_peak_N"], "N", c0, "C0 / the twin's axle peak (p2_sized E37 + 73.08 g); Schaeffler asks >= 3")

energy = {g: {k: round(v, 4) for k, v in r.items()} for g, r in S.items()}
OUT = dict(task="BOLT-190", provenance="simulated loads (twin shot_dynamics, docs/bolt/bolt_190/twin_runs.json); "
           "stresses scaled linearly from the audited sources; S-N assumed",
           ratios={"Ts_190_over_154": R_TS, "axle_190_over_154": R_AX}, cam_h1=cam, rows=ROWS, knob=knob, energy=energy,
           dry_fire=RUN["dry_fire"])


def md() -> str:
    f = lambda x: "-" if x is None else f"{x:g}"
    L = ["| id | file | row | 154 gr | 190 gr | unit | limit | margin 154 -> 190 | class | basis |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in ROWS:
        cl = r["class_old"] if r["class_old"] == r["class_new"] else f"**{r['class_old']} -> {r['class_new']}**"
        L.append(f"| {r['id']} | {r['file']} | {r['what']} | {f(r['old_154'])} | {f(r['new_190'])} | {r['unit']} | "
                 f"{f(r['limit'])} | {f(r['margin_old'])} -> {f(r['margin_new'])} | {cl} | {r['basis']} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    (HERE / "rows.json").write_text(json.dumps(OUT, indent=1) + "\n", encoding="utf-8", newline="\n")
    (HERE / "rows.md").write_text(md(), encoding="utf-8", newline="\n")
    print(json.dumps({"ratios": OUT["ratios"], "cam_h1": cam, "knob": knob}, indent=1))
    print(md())
