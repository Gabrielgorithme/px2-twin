"""TRIG-12 rework (audit TRIG-12.1 F1, F4): R8 judged as D5 writes it, over a finger band taken from the part.

No solve: reads pull_model_cases.json (finger torque of every model at the latched pose, trigger 0, where every model
peaks) and the CAD trigger blade (2026-12-01_asbuilt.json, `trigger_finger`). Writes pull_model_r8.json and prints the
tables of pull_model.md sections 5 and 6.

    python docs/trigger_v3/pull_model_r8.py

Geometry (CAD): the blade's front edge is a concave R 26 arc about c; a finger pulling rearward settles at its
rearmost point (vertical tangent, c - (R, 0)), where the edge normal is horizontal. Positions on the edge are given by
s, the arc length from that point, + toward the pivot (up). Force direction: normal to the edge (a frictionless pad)
or along -x (a finger pulling straight back, held on the edge by skin friction).

Band (assumed): every placement whose pad covers the rearmost point, i.e. the centre of pressure within half a pad
of it: s in [-9, +9] mm (a pad 18 mm wide, assumed; the audit's 15 mm is inside it).

D5 (docs/trigger_v2/00_constraints.md): 15-30 N at mu 0.15; >= 10 N at mu 0.05; <= 45 N at mu 0.30; all at 517 and
600 N. Upper limits: the largest pull, i.e. the largest model at the band position with the smallest arm. Lower
limits: the smallest pull, i.e. the smallest model at the position on the whole front edge with the largest arm (the
bottom end of the edge, force along x): a finger can sit there, and it is where the trigger is lightest.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
SNAP = ROOT / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json"
R_RULE = 38.0                     # R8's r_finger (preset trigger_finger_radius_mm), the radius the models report at
PAD_HALF = 9.0                    # mm of arc either side of the rearmost point (assumed)
SENS_HALF = (0.0, 5.0, 7.5, 9.0, 12.0, 15.0)
D5 = {0.05: (10.0, None), 0.15: (15.0, 30.0), 0.30: (None, 45.0)}


def edge():
    tf = json.loads(SNAP.read_text())["trigger_finger"]
    seg = tf["front_edge"]["segment"]
    P, c, R = tf["pivot_B"], seg["c"], seg["r"]
    phi = lambda q: math.atan2(q[1] - c[1], c[0] - q[0])            # 0 at the rearmost point, + up
    return P, c, R, phi(seg["p1"]), phi(seg["p0"])


def point(P, c, R, s):
    f = s / R
    q = (c[0] - R * math.cos(f), c[1] + R * math.sin(f))
    n = (-math.cos(f), math.sin(f))                                   # force on the trigger, normal to the edge
    rx, rz = q[0] - P[0], q[1] - P[1]
    return {"s_mm": s, "point_B": [round(q[0], 4), round(q[1], 4)], "r_mm": round(math.hypot(rx, rz), 3),
            "arm_normal_mm": round(abs(rx * n[1] - rz * n[0]), 4), "arm_along_x_mm": round(abs(rz), 4)}


def main() -> None:
    P, c, R, f_lo, f_hi = edge()
    s_lo, s_hi = R * f_lo, R * f_hi
    band = [point(P, c, R, s) for s in [-PAD_HALF + 1.5 * i for i in range(int(2 * PAD_HALF / 1.5) + 1)]]
    seat = point(P, c, R, 0.0)
    bottom = point(P, c, R, s_lo)
    arm_up = min(min(p["arm_normal_mm"], p["arm_along_x_mm"]) for p in band)
    p_up = min(band, key=lambda p: min(p["arm_normal_mm"], p["arm_along_x_mm"]))
    arm_low = max(bottom["arm_normal_mm"], bottom["arm_along_x_mm"])
    whole = [point(P, c, R, s_lo + i * (s_hi - s_lo) / 20) for i in range(21)]

    cases = json.loads((HERE / "pull_model_cases.json").read_text())
    rows, check = [], []
    for run in cases["runs"]:
        if run["string_mode"] != "contact":
            continue
        keys = run["governing_keys"]
        for sc, Fm in run["springs_at_0deg_F_N"].items():
            Fk = {k: v for k, v in Fm.items() if k in keys and math.isfinite(v)}
            tau = {k: v * R_RULE for k, v in Fk.items()}               # finger torque, N.mm
            kmax, kmin = max(tau, key=tau.get), min(tau, key=tau.get)
            up, low = tau[kmax] / arm_up, tau[kmin] / arm_low
            lo_lim, hi_lim = D5[run["mu"]]
            fails = []
            if lo_lim is not None and low < lo_lim:
                fails.append(f"< {lo_lim:g}")
            if hi_lim is not None and up > hi_lim:
                fails.append(f"> {hi_lim:g}")
            rows.append({"preset": run["preset"], "F_string": run["F_string"], "mu": run["mu"], "springs": sc,
                         "F_r38": {k: round(v, 2) for k, v in Fk.items()}, "model_max": kmax, "model_min": kmin,
                         "F_seat_max": round(tau[kmax] / seat["arm_along_x_mm"], 2),
                         "F_upper_judged": round(up, 2), "F_lower_judged": round(low, 2),
                         "limits": {"min": lo_lim, "max": hi_lim}, "R8": "PASS" if not fails else "FAIL " + ", ".join(fails)})
        # the peak of the true run is the latched (trigger 0) value of every model: the band factors apply to it
        for k, v in run["peak_models_N"].items():
            check.append(abs(v - run["springs_at_0deg_F_N"]["x1"].get(k, v)))
    sens = []
    for h in SENS_HALF:
        pts = [point(P, c, R, s) for s in (-h, h)] + [point(P, c, R, s) for s in [x * 0.25 for x in range(int(-4 * h), int(4 * h) + 1)]]
        a = min(min(p["arm_normal_mm"], p["arm_along_x_mm"]) for p in pts)
        sens.append({"half_width_mm": h, "arm_min_mm": round(a, 3), "factor_on_F_r38": round(R_RULE / a, 4)})
    a_whole = min(min(p["arm_normal_mm"], p["arm_along_x_mm"]) for p in whole)
    sens.append({"half_width_mm": "whole front edge", "arm_min_mm": round(a_whole, 3), "factor_on_F_r38": round(R_RULE / a_whole, 4)})

    out = {"provenance": "edge geometry CAD (2026-12-01_asbuilt.json trigger_finger); band and force directions "
                         "assumed; finger torques simulated (pull_model_cases.json)",
           "pivot_B": P, "edge_centre_B": c, "edge_R": R, "edge_s_range_mm": [round(s_lo, 3), round(s_hi, 3)],
           "seat": seat, "band_half_width_mm": PAD_HALF, "band": band, "band_point_of_smallest_arm": p_up,
           "arm_upper_mm": arm_up, "edge_bottom": bottom, "arm_lower_mm": arm_low,
           "factor_upper_on_F_r38": round(R_RULE / arm_up, 4), "factor_lower_on_F_r38": round(R_RULE / arm_low, 4),
           "band_width_sensitivity": sens, "whole_edge": whole, "peak_vs_trigger0_max_abs_N": max(check),
           "rows": rows}
    (HERE / "pull_model_r8.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")  # LF

    print(f"edge s {s_lo:.2f} .. {s_hi:.2f} mm; seat {seat}; bottom {bottom}")
    print(f"upper: smallest arm in the band {arm_up:.3f} at {p_up}; factor {R_RULE / arm_up:.4f}")
    print(f"lower: largest arm on the edge {arm_low:.3f}; factor {R_RULE / arm_low:.4f}")
    print("peak of the true runs vs trigger 0, max |diff| N:", round(max(check), 4))
    print("\n| band half-width (mm of edge) | smallest arm | factor on F at r 38 |\n|---|---|---|")
    for x in sens:
        print(f"| {x['half_width_mm']} | {x['arm_min_mm']} | {x['factor_on_F_r38']} |")
    print("\n| case | load | mu | springs | F r 38: min model / max model | lower judged (smallest model, edge bottom) "
          "| at the seat (largest) | upper judged (largest model, band) | D5 | R8 |\n|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        lim = r["limits"]
        d5 = " and ".join(x for x in (f">= {lim['min']:g}" if lim["min"] else "", f"<= {lim['max']:g}" if lim["max"] else "") if x)
        print(f"| {r['preset'][:8]} | {r['F_string']:.0f} | {r['mu']} | {r['springs']} | "
              f"{r['F_r38'][r['model_min']]:.2f} ({r['model_min']}) / {r['F_r38'][r['model_max']]:.2f} ({r['model_max']}) | "
              f"{r['F_lower_judged']:.1f} | {r['F_seat_max']:.1f} | {r['F_upper_judged']:.1f} | {d5} | {r['R8']} |")


if __name__ == "__main__":
    sys.exit(main())
