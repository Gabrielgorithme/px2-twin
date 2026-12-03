"""CAD-C: TRIG-22's A3 (Ø5) rear pin on STR-03's pick (cam D, 30x5), E 35/40, mu 0.1/0.3. Optional argv[1]: hand force (N)
for the end-cap case (default limits.hand_force_limit_N). Run from the repo root: python docs/cad/CAD-C/pin_check.py [120]
Simulated (twin); E, mu, fixity bounds and the 500 MPa limit assumed."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.string_opt.build_pick import cam_polylines_d
from px2_twin.sims.string_opt.cam_variants import LENGTH_KINK_Y
from px2_twin.sims.slider_beam.pin_options import evaluate

cad = load_snapshot()
res = {}
for preset in ("str03_pick_camD_30x5",):
    for E in (35.0, 40.0):
        for mu in (0.1, 0.3):
            d = apply_overrides(load_preset(preset), {"limbs_strings.E_GPa": E, "plates_sliders.mu": mu, **({"limits.hand_force_limit_N": float(sys.argv[1])} if len(sys.argv)>1 else {})})
            polys = cam_polylines_d(d.solver.cam_polyline_step_mm)
            out, _ = DRAW_SIM.solve_at_string_x(d, cad, [], length_kink_y=LENGTH_KINK_Y, cam_polylines=polys)
            cs, _ = CAR_SIM.run(d, cad, {"draw_force": out})
            row = {}
            for opt in ("A0", "A3"):
                r = evaluate(d, cs, opt)
                row[opt] = {k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if "MPa" in kk})
                            for k, v in r.items()}
            row["n_hook"] = len(cs.hook_points); row["n_ov"] = len(cs.overtravel_points)
            row["F_rear_stop_N"] = cs.overtravel_points[-1].F_N if cs.overtravel_points else None
            res[f"{preset}|E{E:g}|mu{mu}"] = row
            print(f"E{E:g} mu{mu}", json.dumps(row["A3"], default=float)[:900], row["F_rear_stop_N"], flush=True)
json.dump(res, open("scratch/cadc_pin_check%s.json" % (sys.argv[1] if len(sys.argv)>1 else ""), "w", newline="\n"), indent=1, default=float)
