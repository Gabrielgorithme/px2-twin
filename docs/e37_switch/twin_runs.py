"""E37-SWITCH: p2_sized at E 35/37/40 and tip assembly 61.43 (twin today) / 73.08 g per side (BOW-CAD).
Runs draw_force (seat + STR-03 holders), shot_energy, shot_dynamics, carriage_statics exactly as
px2_twin.twin.build._run_uncached does, latch_contact replaced by its latched-x shim (as build does for shot_dynamics).
Usage: python docs/e37_switch/twin_runs.py <case index>...   -> scratch/e37/runs2_<indices>.json (one key per case);
docs/e37_switch/summarise.py writes the committed summary. "tipbase" = 61.428331 g (CAD-01 export rest 43.892867 + cam 17.535464,
the twin before E37-SWITCH), set explicitly since p2_sized now carries tip_assembly_mass 73.08."""
import json, sys, time
from px2_twin.twin import build as B
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine

CASES = [(35.0, None), (37.0, None), (40.0, None), (35.0, 73.08), (37.0, 73.08), (40.0, 73.08)]
defn = B.load_definition("p2_sized")
cad = load_snapshot(B._v(defn, "cad_snapshot"))
eng = TwinEngine()
OUT = "scratch/e37/runs2_" + "_".join(sys.argv[1:]) + ".json"  # raw output, summarised by summarise.py into docs/e37_switch/twin_runs.json
try:
    res = json.load(open(OUT))
except Exception:
    res = {}

def dump(o):
    return o if isinstance(o, dict) else o.model_dump(mode="json")

for i in [int(a) for a in sys.argv[1:]]:
    E, tip = CASES[i]
    key = f"E{E:g}_tip{tip or 'base'}"
    t0 = time.time()
    design = B.build_design(defn)
    design.limbs_strings.E_GPa = E
    polys = B.cam_polylines(defn, design)
    lky = float(B._v(defn, "length_kink_y")); x_lat = float(B._v(defn, "latched_x_B"))
    seats = B.string_seats(defn)
    seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink}
    df = eng.sims["draw_force"]
    out_df, ch_df, probes, _ = df._solve(design, cad, probe_string_xs=[x_lat], length_kink_y=lky, cam_polylines=polys, **seat_kw)
    print(key, "draw_force", round(time.time() - t0, 1), flush=True)
    ref, _, rprobes, _ = df._solve(design, cad, probe_string_xs=[x_lat], length_kink_y=lky, cam_polylines=polys)
    print(key, "draw_force ref", round(time.time() - t0, 1), flush=True)
    latched = B._probe_dict(x_lat, probes[0] if probes else None, out_df)
    latched_ref = B._probe_dict(x_lat, rprobes[0] if rprobes else None, ref)
    cs_out, cs_ch = eng.sims["carriage_statics"].run(design, cad, {"draw_force": out_df})
    print(key, "carriage_statics", round(time.time() - t0, 1), flush=True)
    cam_ov = B.cam_mass_overrides(defn, design, cad)
    if True:
        cam_ov = dict(cam_ov)
        cam_ov["tip_assembly_total"] = {"value": tip or 61.428331, "provenance": "simulated",
            "source": ("BOW-CAD: A. Cam with HK0608 72.89 g + 0.19 g POM spacers, CAD read (data/cad_snapshots/2026-12-14_BOW-CAD.json)"
                       if tip else "CAD-01 export rest + cam (the twin before E37-SWITCH)")}
    shim = B._latched_shim(x_lat, None)
    se_out, se_ch = eng.sims["shot_energy"].run(design, cad, {"draw_force": out_df, "latch_contact": shim})
    print(key, "shot_energy", round(time.time() - t0, 1), flush=True)
    nut_kw = {"nut_kink": seats["nut"].kink_y_B, "nut_kink_r": seats["nut"].kink_r_mm}
    nky, nkr = B.nock_kink(defn)
    if nkr is not None:
        nut_kw["nock_kink_r"] = nkr
    sd_out, sd_ch = eng.sims["shot_dynamics"].run(design, cad, {"draw_force": out_df, "latch_contact": shim, "shot_energy": se_out},
        nock_kink_y=nky, length_kink_y=lky, bolts_gr=tuple(float(g) for g in B._v(defn, "bolts_gr")),
        ea_n=float(B._v(defn, "ea_kN")) * 1e3, cam_polylines=polys, calibration=cam_ov, **nut_kw)
    print(key, "shot_dynamics", round(time.time() - t0, 1), flush=True)
    d_df = dump(out_df); d_ref = dump(ref); d_cs = dump(cs_out); d_sd = dump(sd_out)
    res[key] = dict(
        E=E, tip=tip, latched=latched, latched_ref=latched_ref,
        df={k: v for k, v in d_df.items() if not isinstance(v, list)},
        df_ref={k: v for k, v in d_ref.items() if not isinstance(v, list)},
        rear_stop_seat_N=max((p["hook_N"] for p in d_df["overtravel_points"]), default=None),
        rear_stop_ref_N=max((p["hook_N"] for p in d_ref["overtravel_points"]), default=None),
        hook_points_last=d_df["hook_points"][-1] if d_df.get("hook_points") else None,
        overtravel_last=d_df["overtravel_points"][-1] if d_df.get("overtravel_points") else None,
        cs={k: v for k, v in d_cs.items() if not isinstance(v, list)}, cs_rear=d_cs.get("rear_stop"),
        sd={k: v for k, v in d_sd.items() if k != "timeline"},
        checks=[c.model_dump(mode="json") for c in list(ch_df) + list(cs_ch) + list(sd_ch)],
    )
    json.dump(res, open(OUT, "w"), default=str, indent=0)
    print(key, "done", round(time.time() - t0, 1), flush=True)
