"""DRY-LOADS part C, second set: a string stopper (pad the string's centre hits past brace) alone and with the
limb-tip pad of stop_study.py.

    python docs/dryfire/stop_study2.py   -> docs/dryfire/stop_study2.json (about 5 min, < 0.3 GB)

The string stopper enters BAL-03's model through its ``drag`` hook (BAL-05): a force on the nock opposing its motion,
F = k_ss * max(0, -gap_s - s) (s < 0: nock forward of brace). The hook makes it dissipative (it also opposes the
rebound), i.e. a pad with full hysteresis: right for the inbound peak, which is what is judged. Simulated; pad
stiffness assumed (handoff). p2_sized, knob (b), E 35, EA 222.5 kN unless stated.
"""
import copy
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))


def main():
    from dry_loads_study import setup_case
    from stop_study import DL, with_pad
    from px2_twin.sims.shot_dynamics.model import family_beta, simulate
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace, past_wrap_table, solve_past_brace
    from px2_twin.sims.shot_dynamics.sim import GRAIN_G, simulate_kwargs

    kw = simulate_kwargs()
    t0 = time.time()
    res = {"runs": []}
    for knob, e in (("b", 35.0), ("C", 40.0)):
        design, cad, polys, setup, e_shot, x_l, _ = setup_case(knob, e)
        fam = setup.family
        poses = solve_past_brace(setup, design, cad, polys, DL)
        tab = past_wrap_table(fam, family_beta(fam), setup.cam_polyline, poses, s_min=-80.0)
        r_tip = 0.4643  # stop_study.json places.tip, mean of r_0_4 and r_4_8 (b E35)
        cases = [(0, 0, 0, 0)] + [(k, g, 0, 0) for k in (500.0, 1000.0, 2000.0) for g in (2.0, 4.0, 7.0)] + \
                [(1000.0, 4.0, 2000.0, 3.0), (2000.0, 4.0, 2000.0, 3.0), (2000.0, 4.0, 4000.0, 3.0)]
        if knob == "C":
            cases = [(0, 0, 0, 0), (1000.0, 4.0, 0, 0), (2000.0, 4.0, 2000.0, 3.0)]
        for ea in ((222.5,) if knob == "C" else (222.5, 158.9, 270.2)):
            base = fields_past_brace(setup, ea * 1e3, tab, poses, float(cad.limb.free_length_mm))
            for k_ss, gap_s, k_tip, gap_b in (cases if ea == 222.5 else [(0, 0, 0, 0), (2000.0, 4.0, 2000.0, 3.0)]):
                f = with_pad(copy.deepcopy(base), r_tip, k_tip, gap_b) if k_tip > 0 else base
                drag = (lambda s, c, k=k_ss, g=gap_s: k * max(0.0, -g - s)) if k_ss > 0 else None
                row = {"case": f"{knob} E{e:g}", "EA_kN": ea, "string_stop_k_N_per_mm": k_ss, "string_stop_gap_mm": gap_s,
                       "tip_pad_k_N_per_mm": k_tip, "tip_pad_gap_beta_mm": gap_b}
                for gr in (0.0, 154.0, 400.0):
                    rr = simulate(f, gr * GRAIN_G, e_shot, x_l, dry_fire_past_brace=(gr == 0.0), drag=drag, **kw)
                    hs = np.asarray(rr.history["s_mm"], float)
                    ht = np.asarray(rr.history["t_s"], float)
                    hb = np.asarray(rr.history["beta_mm"], float)
                    first = ht <= (rr.stop_peaks_t_ms.get("Ts", 0.0) * 1e-3 + 0.6e-3)
                    smin = float(hs[first].min()) if first.any() else float(hs.min())
                    bmin = float(hb[first].min()) if first.any() else float(hb.min())
                    row["dry" if gr == 0 else f"{gr:g}gr"] = {
                        "Tp": round(rr.stop_peaks["Tp"], 1), "Ts": round(rr.stop_peaks["Ts"], 1), "pin": round(rr.stop_peaks["pin"], 1),
                        "s_min": round(smin, 2), "beta_min": round(bmin, 3),
                        "string_stop_N": round(k_ss * max(0.0, -gap_s - smin), 1),
                        "tip_pad_N_per_side": round(k_tip * r_tip * max(0.0, -gap_b - bmin), 1),
                        "v_bolt": round(float(rr.v_bolt_mps), 3) if gr else None}
                res["runs"].append(row)
                print(json.dumps(row), f"{time.time() - t0:.0f}s", flush=True)
    (HERE / "stop_study2.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("done")


if __name__ == "__main__":
    main()
