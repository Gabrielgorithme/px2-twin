"""DRY-LOADS part A: dry-fire and normal-shot peak loads on today's p2_sized, at the brace crossing and at the true peak.

    python docs/dryfire/dry_loads_study.py [out.json]   (default docs/dryfire/dry_loads.json; about 10 min)

DRY-PAST's method (docs/twin/DRY-PAST/dry_past_study.py) moved from p2_pick / EA 300 to the twin's front build p2_sized
after TWIN-FIX4 (cable post at the CAD knob (b), cable -3.30 mm, STR-MODEL cords and seats). The family is built exactly
as ``twin.build._run_uncached`` builds it for shot_dynamics (nock kink of the string model, nut seat, cam D drawn mass,
cord masses). For each case (knob (b) / the (c) end of the slot C, limb E 35 / 40 GPa) and EA 158.9 / 222.5 / 270.2 /
300 kN:
- the dry fire on the twin's own fields (linear past-brace table, stops at the crossing: the twin's number);
- the dry fire on the solved past-brace poses (``past_brace``) run to the bow's first stop (the true peak);
- the 154 / 250 / 400 gr shots on both field sets, peaks split: before the crossing (stroke), past it (stop), whole run.
Everything simulated on assumed inputs (masses, EA, damping, rail friction, limb E). C's cable: TENS-OPT's slot_dial
step from (b) to C (+5.127 mm) added to the build's delta_Ls (assumed: same limb strain rule as at (b)).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

EAS_KN = (158.9, 222.5, 270.2, 300.0)
BOLTS = (154.0, 250.0, 400.0)
KNOBS = {"b": None, "C": ((-196.9545, 39.9895), 1.8361129366123004 - (-3.2906240825523194))}
DL_MM = [0.5 * i for i in range(0, 97)]  # to 48 mm: low EA goes deeper than DRY-PAST's 24
KEYS = ("Tp", "Ts", "pin", "clamp", "cam", "limb_end")


def setup_case(knob: str, e_gpa: float):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
    from px2_twin.sims.shot_dynamics.sim import family_setup
    from px2_twin.twin.build import (_v, build_design, cam_mass_overrides, cam_polylines, load_definition, nock_kink,
                                     string_seats)

    defn = load_definition("p2_sized")
    design = build_design(defn)
    design.limbs_strings.E_GPa = float(e_gpa)
    if KNOBS[knob] is not None:
        post, step = KNOBS[knob]
        design.limbs_strings.secondary_post_B = tuple(post)
        design.limbs_strings.delta_Ls_mm = float(design.limbs_strings.delta_Ls_mm) + float(step)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    polys = cam_polylines(defn, design)
    lky = float(_v(defn, "length_kink_y"))
    x_l = float(_v(defn, "latched_x_B"))
    nky, nkr = nock_kink(defn)
    seats = string_seats(defn)
    cam_ov = cam_mass_overrides(defn, design, cad)
    setup = family_setup(design, cad, nky, lky, cam_ov, polys, nkr)
    dfn, pr = DRAW_SIM.solve_at_string_x(design, cad, [x_l], kink_y=seats["nut"].kink_y_B, length_kink_y=lky,
                                         cam_polylines=polys, kink_r=seats["nut"].kink_r_mm)
    e_shot = float(pr[0].U_J) - float(dfn.brace.U_J)
    return design, cad, polys, setup, e_shot, x_l, float(design.limbs_strings.delta_Ls_mm)


def summ(r, past: bool) -> dict:
    h = {k: np.asarray(v, float) for k, v in r.history.items()}
    out = {"at_crossing": {k: round(float(v), 2) for k, v in r.at_brace.items()},
           "stroke": {k: round(float(r.stroke_peaks.get(k, 0.0)), 2) for k in KEYS},
           "stop": {k: round(float(r.stop_peaks.get(k, 0.0)), 2) for k in KEYS},
           "stop_t_ms": {k: round(float(r.stop_peaks_t_ms.get(k, 0.0)), 4) for k in KEYS},
           "stop_beta_mm": {k: round(float(r.stop_peaks_beta_mm.get(k, 0.0)), 3) for k in KEYS},
           "whole": {"Tp": round(r.Tp_peak_N, 2), "Ts": round(r.Ts_peak_N, 2), "pin": round(r.axle_peak_N, 2),
                     "clamp": round(r.clamp_peak_N, 2), "cam": round(r.cam_load_peak_N, 2)},
           "whole_t_ms": {"Tp": round(r.Tp_peak_t_ms, 4), "Ts": round(r.Ts_peak_t_ms, 4)},
           "beta_min_mm": round(float(h["beta_mm"].min()), 3), "s_min_mm": round(float(h["s_mm"].min()), 3),
           "v_exit_mps": round(float(getattr(r, "v_exit_mps", 0.0) or 0.0), 3),
           "t_end_ms": round(float(r.t_end_ms), 4), "residual_mJ": round(1e3 * float(r.energy_residual_max_J), 3),
           "past_brace_solved": past}
    if past:
        out["history"] = {k: h[k][::2].round(3).tolist() for k in ("t_s", "s_mm", "beta_mm", "Tp_N", "Ts_N")}
    return out


def main(out_path: str) -> None:
    from px2_twin.sims.shot_dynamics.model import family_beta, simulate
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace, past_wrap_table, solve_past_brace
    from px2_twin.sims.shot_dynamics.sim import GRAIN_G, simulate_kwargs

    kw = simulate_kwargs()
    t0 = time.time()
    res: dict = {"note": "simulated on assumed inputs; DRY-LOADS part A", "cases": {}}
    for knob in ("b", "C"):
        for e_gpa in (35.0, 40.0):
            design, cad, polys, setup, e_shot, x_l, dls = setup_case(knob, e_gpa)
            fam = setup.family
            beta = family_beta(fam)
            poses = solve_past_brace(setup, design, cad, polys, DL_MM)
            tab = past_wrap_table(fam, beta, setup.cam_polyline, poses, s_min=-80.0)
            name = f"{knob} E{e_gpa:g}"
            case = {"E_shot_J": e_shot, "delta_Ls_mm": dls, "x_brace_B": float(fam.x_brace),
                    "brace": {k: fam.pts[0][k] for k in ("Tp_N", "Ts_N", "U_J")},
                    "poses": [{"dL": p.dL_mm, "beta": round(p.beta_mm, 4), "Tp": round(p.Tp_N, 3),
                               "Ts": round(p.Ts_N, 3)} for p in poses[::4]], "runs": {}}
            for ea in EAS_KN:
                f_tw = setup.fields(ea * 1e3)
                f_pb = fields_past_brace(setup, ea * 1e3, tab, poses, float(cad.limb.free_length_mm))
                runs = {}
                runs["dry twin"] = summ(simulate(f_tw, 0.0, e_shot, x_l, **kw), False)
                try:
                    runs["dry solved"] = summ(simulate(f_pb, 0.0, e_shot, x_l, dry_fire_past_brace=True, **kw), True)
                except Exception as ex:  # noqa: BLE001  recorded, not hidden
                    runs["dry solved"] = {"error": repr(ex), "stop": {"Tp": None, "Ts": None}}
                for gr in BOLTS:
                    runs[f"{gr:g} twin"] = summ(simulate(f_tw, gr * GRAIN_G, e_shot, x_l, **kw), False)
                    try:
                        runs[f"{gr:g} solved"] = summ(simulate(f_pb, gr * GRAIN_G, e_shot, x_l, **kw), gr == 154.0)
                    except Exception as ex:  # noqa: BLE001
                        runs[f"{gr:g} solved"] = {"error": repr(ex), "whole": {"Ts": None}}
                for k, v in runs.items():
                    if k not in ("dry solved", "154 solved"):
                        v.pop("history", None)
                case["runs"][f"{ea:g}"] = runs
                print(name, ea, "dry tw Ts", runs["dry twin"]["at_crossing"].get("Ts"),
                      "dry pk Tp/Ts", runs["dry solved"]["stop"]["Tp"], runs["dry solved"]["stop"]["Ts"],
                      "154 tw Ts", runs["154 twin"]["whole"]["Ts"], "154 pb", runs["154 solved"]["whole"]["Ts"],
                      f"{time.time() - t0:.0f}s", flush=True)
            res["cases"][name] = case
            Path(out_path).write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    res["secs"] = time.time() - t0
    Path(out_path).write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("done", res["secs"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / "dry_loads.json"))
