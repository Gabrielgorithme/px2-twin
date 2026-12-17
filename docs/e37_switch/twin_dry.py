"""E37-SWITCH (usage: python docs/e37_switch/twin_dry.py 37 40; "tipbase" = 61.428331 g set explicitly): dry fire (and the 154 gr shot) at string EA 270 / 300 kN, E 37 / 40, tip base / 73.08 g; same calls as runs2.py."""
import json, sys, time
from px2_twin.twin import build as B
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine
defn = B.load_definition("p2_sized"); cad = load_snapshot(B._v(defn, "cad_snapshot")); eng = TwinEngine()
OUT = "scratch/e37/dry_" + "_".join(sys.argv[1:]) + ".json"; res = {}
for E in [float(a) for a in sys.argv[1:]]:
    t0 = time.time()
    design = B.build_design(defn); design.limbs_strings.E_GPa = E
    polys = B.cam_polylines(defn, design)
    lky = float(B._v(defn, "length_kink_y")); x_lat = float(B._v(defn, "latched_x_B"))
    seats = B.string_seats(defn)
    out_df, _, _, _ = eng.sims["draw_force"]._solve(design, cad, probe_string_xs=[x_lat], length_kink_y=lky, cam_polylines=polys,
                                                   points_seat=seats["nut"].kink, hook_seat=seats["sliders"].kink)
    shim = B._latched_shim(x_lat, None)
    se_out, _ = eng.sims["shot_energy"].run(design, cad, {"draw_force": out_df, "latch_contact": shim})
    nut_kw = {"nut_kink": seats["nut"].kink_y_B, "nut_kink_r": seats["nut"].kink_r_mm}
    nky, nkr = B.nock_kink(defn)
    if nkr is not None: nut_kw["nock_kink_r"] = nkr
    for tip in (None, 73.08):
        ov = dict(B.cam_mass_overrides(defn, design, cad))
        ov["tip_assembly_total"] = {"value": tip or 61.428331, "provenance": "simulated", "source": "BOW-CAD 72.89 + 0.19 g POM" if tip else "CAD-01 export rest + cam (the twin before E37-SWITCH)"}
        for ea in (270.0, 300.0):
            sd, _ = eng.sims["shot_dynamics"].run(design, cad, {"draw_force": out_df, "latch_contact": shim, "shot_energy": se_out},
                nock_kink_y=nky, length_kink_y=lky, bolts_gr=(154.0,), ea_n=ea * 1e3, cam_polylines=polys, calibration=ov, **nut_kw)
            d = sd if isinstance(sd, dict) else sd.model_dump(mode="json")
            df = d["dry_fire"]; r154 = d["rows"][0]
            key = f"E{E:g}_tip{tip or 'base'}_EA{ea:g}"
            res[key] = {q: df.get(q) for q in ("Ts_peak_N", "Tp_peak_N", "axle_peak_N", "cam_load_peak_N", "clamp_peak_N")}
            res[key].update({f"shot154_{q}": r154[q] for q in ("Ts_peak_N", "Tp_peak_N", "axle_peak_N", "KE_bolt_J")})
            print(key, json.dumps(res[key]), round(time.time() - t0, 1), flush=True)
            json.dump(res, open(OUT, "w"), indent=1)
