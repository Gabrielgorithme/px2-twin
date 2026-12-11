"""TWIN-FIX3 items 2 and 3: the carriage string seat numbers and the CAR-W side load / joint preload, per build.

    python docs/carriage/TWIN-FIX3/seat_and_side_load.py <tag> [build ...]   -> docs/carriage/TWIN-FIX3/<tag>.json

For each build (run_build, disk-cached), at E 35 (the build's) and scaled to E 40 by 40/35 (BAL-04 / STR-SIZE rule,
assumed), it reads:
- the seat draw_force used on the carriage (hook / overtravel kink y and arc radius);
- the rear-stop force on the carriage (carriage_statics.rear_stop.F_N), the hand force (worst over hook-held cocking
  and over-travel), the cocking limb strain (bending and total, up to the rear stop), the hook-held hand force of
  summary['build']['hooks'] where present;
- the carriage side load per side at the rear stop, by both derivations:
  (A) FE-COCK's (docs/fe/cocking/fe_cock.py get_governing_loads): ux = F / (2 Tp) from the rear-stop force and the
      seat's Tp, Fx = F / 2, Fy = Tp (1 - uy);
  (B) CAR-W's (docs/carriage/CAR-W/car_w_study.py): the leg direction (ux, uy) of draw_force at the rear stop,
      Fx = Tp ux, Fy = Tp (1 - uy).
  Both say: the cord between the two seats pulls each seat inward with Tp, the leg to the cam pulls it forward with
  Tp ux and outward with Tp uy. (A) and (B) are the same formula; they differ only in where ux comes from.
- the head-spacer joint: the preload that keeps the interface closed, CAR-W's spacer_joint.preload_no_gap with its
  contact section (A, xc, I, front x from docs/carriage/CAR-W/spacer_joint_metrics.json), the screw at x_C 6.0, the
  seat force at the R1.5 round x_C 0.215 and the lever 9.05 - (4.40 + 0.75); margin = least preload (mu 0.14,
  1123 N) / needed. Linear in the loads: needed = a Fx + b Fy.

Labels: forces and strains simulated (twin sims on assumed inputs); preload band assumed (friction); geometry from CAD.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from px2_twin.twin.build import load_definition, run_build  # noqa: E402

HERE = Path(__file__).resolve().parent
E40 = 40.0 / 35.0
JOINT = json.loads((REPO / "docs" / "carriage" / "CAR-W" / "spacer_joint_metrics.json").read_text(encoding="utf-8"))
CARW = json.loads((REPO / "docs" / "carriage" / "CAR-W" / "car_w_metrics.json").read_text(encoding="utf-8"))
XS = 6.00  # screw x_C (spacer_joint CHOSEN hole_C)
X_R = float(CARW["seat"]["turning_round"]["centre_x_C"])  # 0.215
LEVER = 9.05 - (4.40 + 0.75)  # spacer_joint main(): lane |y| 9.05 vs seat |y| 5.15
P_MIN = float(JOINT["joint"]["preload_N"]["min (mu 0.14)"])  # 1123
P_DRY = float(JOINT["joint"]["preload_N"]["dry thread (mu 0.16), for reference"])  # 1000


def preload_needed(Fx: float, Fy: float) -> float:
    """CAR-W spacer_joint.preload_no_gap on the stored contact section (reproduces 1094 N at 204.3 / 142.9)."""
    ng = JOINT["joint"]["cases"]["E40 rear stop (nominal peak)"]["no_gap"]
    A, xc, I, x1 = ng["A_mm2"], ng["xc"], ng["I_mm4"], ng["front_x"]
    coef = 1 / A + (XS - xc) * (x1 - xc) / I
    need = -(Fy / A + (Fy * (X_R - xc) - Fx * LEVER) * (x1 - xc) / I) / coef
    return max(need, 0.0)


def _d(x):
    return x if isinstance(x, dict) else x.model_dump()


def one(name: str) -> dict:
    defn = load_definition(name)
    r = run_build(name)
    cs, df = _d(r.sims["carriage_statics"]), _d(r.sims["draw_force"])
    rs = cs["rear_stop"]
    ov = sorted(df["overtravel_points"], key=lambda p: p["string_x_B"])
    ov_last = ov[-1]
    Tp = float(ov_last["Tp_N"])
    F = float(rs["F_N"])
    # (A) FE-COCK
    uxA = min(0.9999, F / (2.0 * Tp))
    uyA = math.sqrt(max(0.0, 1.0 - uxA * uxA))
    A = {"Tp_N": Tp, "ux": uxA, "uy": uyA, "Fx_N": F / 2.0, "Fy_N": Tp * (1.0 - uyA)}
    # (B) CAR-W: Tp and the leg direction of draw_force at ITS rear-stop point (the most drawn over-travel point,
    # rear pin at carriage.rear_stop_x_B): the twin's hook force is 2 Tp ux there, so ux = hook_N / (2 Tp).
    rsp = min(df["overtravel_points"], key=lambda p: p["string_x_B"])
    TpB = float(rsp["Tp_N"])
    uxB = min(0.9999, float(rsp["hook_N"]) / (2.0 * TpB))
    uyB = math.sqrt(max(0.0, 1.0 - uxB * uxB))
    B = {"Tp_N": TpB, "ux": uxB, "uy": uyB, "Fx_N": TpB * uxB, "Fy_N": TpB * (1.0 - uyB),
         "draw_force_point": {"pin_x_B": rsp["pin_x_B"], "string_x_B": rsp["string_x_B"], "hook_N": rsp["hook_N"],
                              "kink_y_B": rsp.get("kink_y_B"), "kink_r_mm": rsp.get("kink_r_mm"),
                              "strain_total_pct": rsp.get("strain_total_pct")}}
    A["picked_point"] = {"pin_x_B": ov_last["pin_x_B"], "string_x_B": ov_last["string_x_B"],
                         "note": "fe_cock.py: sorted(overtravel_points, key=string_x_B)[-1] = the LEAST drawn point"}
    side = {}
    for tag, L in (("A_fe_cock", A), ("B_car_w", B)):
        if L is None:
            continue
        Fx40, Fy40 = L["Fx_N"] * E40, L["Fy_N"] * E40
        need = preload_needed(Fx40, Fy40)
        side[tag] = {**{k: (round(v, 4) if isinstance(v, float) else v) for k, v in L.items()},
                     "Fx_E35_N": round(L["Fx_N"], 2), "Fy_E35_N": round(L["Fy_N"], 2),
                     "Fx_E40_N": round(Fx40, 1), "Fy_E40_N": round(Fy40, 1), "preload_needed_E40_N": round(need, 0),
                     "margin_min_preload": round(P_MIN / need, 3) if need else None,
                     "margin_dry": round(P_DRY / need, 3) if need else None}
    pts = cs.get("hook_points") or []
    hand_hook = max((p["hand_N"] for p in pts), default=None)
    hooks = (r.summary.get("build", {}) if isinstance(r.summary, dict) else {}).get("hooks") if hasattr(r, "summary") else None
    ss = defn.get("string_seat", {})
    out = {
        "build": name,
        "seat_in_definition": {k: ss.get(k) for k in ("sliders_edge_y_B", "sliders_edge_r_mm")},
        "overtravel_kink_y_B": cs.get("overtravel_kink_y_B"),
        "hook_kink": {k: df.get(k) for k in df if "kink" in k and not isinstance(df.get(k), (list, dict))},
        "E35": {
            "rear_stop_F_N": F, "rear_stop_hand_N": rs["hand_N"], "rear_stop_C_N": rs["C_N"],
            "rear_stop_N1_N": rs["N1_N"], "rear_stop_N2_N": rs["N2_N"],
            "worst_hand_hook_N": hand_hook, "worst_hand_overtravel_N": cs.get("worst_hand_overtravel_N"),
            "worst_hand_N_brace_to_full": cs.get("worst_hand_N"),
            "overtravel_strain_pct": cs.get("overtravel_strain_pct"),
            "overtravel_strain_total_pct": cs.get("overtravel_strain_total_pct"),
            "Tp_rear_stop_N": Tp,
            "worst_hand_hook_cs_N": cs.get("worst_hand_hook_N"),
            "hand_peak_whole_travel_N": cs.get("hand_peak_whole_travel_N"),
            "hand_peak_kink_y_B": cs.get("hand_peak_kink_y_B"),
            "draw_force_peak_strain_pct": df.get("peak_strain_pct"),
            "stored_energy_J": df.get("stored_energy_J"),
        },
        "E40": {"rear_stop_F_N": F * E40, "rear_stop_hand_N": rs["hand_N"] * E40,
                "worst_hand_overtravel_N": (cs.get("worst_hand_overtravel_N") or 0) * E40},
        "side_load_per_side": side,
        "summary_hooks": hooks,
        "headline": headline(r, defn),
    }
    return out


def headline(r, defn) -> dict:
    """What the front page's five headline numbers are made of, from run_build (the page shows the 250 gr shot at the
    build's EA: shot_dynamics' 250 gr row; checks = run_build's list; measured = twin.measured)."""
    from px2_twin.twin.measured import measured_inputs

    sd = _d(r.sims["shot_dynamics"])
    rows = [x for x in (sd.get("rows") or sd.get("bolts") or []) if isinstance(x, dict)]
    row250 = next((x for x in rows if abs(float(x.get("bolt_gr", 0)) - 250.0) < 0.5), None)
    ch = [c if isinstance(c, dict) else c.model_dump() for c in (r.checks or [])]
    n = lambda st: sum(1 for c in ch if c.get("status") == st)  # noqa: E731
    try:
        mi = measured_inputs(r.design, defn)
        n_meas = {"count": mi.get("count"), "names": mi.get("names")}
    except Exception as exc:  # reported, not hidden
        n_meas = f"error {exc}"
    return {"E_shot_J": sd.get("E_shot_J"), "shot_250gr": row250, "checks_total": len(ch), "PASS": n("PASS"),
            "WARN": n("WARN"), "FAIL": n("FAIL"),
            "warn_fail": [(c.get("name") or c.get("id"), c.get("status"), c.get("value")) for c in ch
                          if c.get("status") in ("WARN", "FAIL")],
            "measured": n_meas}


def main(argv: list[str]) -> None:
    tag = argv[0]
    builds = argv[1:] or ["p2_pick", "p2_sized"]
    res = {"task": "TWIN-FIX3", "labels": {"forces, strains": "simulated (twin sims on assumed inputs)",
                                           "E40 scaling 40/35, friction, preload band": "assumed",
                                           "joint section, seat geometry": "from CAD (CAR-W)"},
           "joint_check_reproduces_CAR_W_1094_N": round(preload_needed(204.3, 142.9), 1),
           "joint_linear_coefficients": {"a_per_Fx": round(preload_needed(1.0, 0.0), 4),
                                         "b_per_Fy": round(preload_needed(0.0, 1.0) if preload_needed(0.0, 1.0) else
                                                           (preload_needed(1.0, 1.0) - preload_needed(1.0, 0.0)), 4)},
           "builds": {b: one(b) for b in builds}}
    p = HERE / f"{tag}.json"
    p.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main(sys.argv[1:])
