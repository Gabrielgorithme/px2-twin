"""BOLT-190: twin p2_sized shot at the design case E 37 with the as-built tip (73.08 g per side, the build's own
tip_assembly_mass since E37-SWITCH), bolts 154 (regression row), 180, 185, 190, 200, 250, 400 gr and the dry fire.
Same calls as docs/e37_switch/twin_runs.py (which follows px2_twin.twin.build._run_uncached): draw_force on the seats,
shot_energy, shot_dynamics; only E is set to 37 and the bolt list is this task's.
Usage: python docs/bolt/bolt_190/twin_runs.py  -> docs/bolt/bolt_190/twin_runs.json (simulated)."""
import json, time
from pathlib import Path
from px2_twin.twin import build as B
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine

BOLTS = (154.0, 180.0, 185.0, 190.0, 200.0, 250.0, 400.0)
E = 37.0
HERE = Path(__file__).resolve().parent
defn = B.load_definition("p2_sized")
cad = load_snapshot(B._v(defn, "cad_snapshot"))
eng = TwinEngine()
t0 = time.time()
design = B.build_design(defn)
design.limbs_strings.E_GPa = E
polys = B.cam_polylines(defn, design)
lky = float(B._v(defn, "length_kink_y")); x_lat = float(B._v(defn, "latched_x_B"))
seats = B.string_seats(defn)
seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink}
out_df, ch_df, probes, _ = eng.sims["draw_force"]._solve(design, cad, probe_string_xs=[x_lat], length_kink_y=lky,
                                                         cam_polylines=polys, **seat_kw)
print("draw_force", round(time.time() - t0, 1), flush=True)
cam_ov = B.cam_mass_overrides(defn, design, cad)
shim = B._latched_shim(x_lat, None)
se_out, _ = eng.sims["shot_energy"].run(design, cad, {"draw_force": out_df, "latch_contact": shim})
print("shot_energy", round(time.time() - t0, 1), flush=True)
nut_kw = {"nut_kink": seats["nut"].kink_y_B, "nut_kink_r": seats["nut"].kink_r_mm}
nky, nkr = B.nock_kink(defn)
if nkr is not None:
    nut_kw["nock_kink_r"] = nkr
sd_out, sd_ch = eng.sims["shot_dynamics"].run(design, cad, {"draw_force": out_df, "latch_contact": shim, "shot_energy": se_out},
                                              nock_kink_y=nky, length_kink_y=lky, bolts_gr=BOLTS,
                                              ea_n=float(B._v(defn, "ea_kN")) * 1e3, cam_polylines=polys,
                                              calibration=cam_ov, **nut_kw)
print("shot_dynamics", round(time.time() - t0, 1), flush=True)
sd = sd_out if isinstance(sd_out, dict) else sd_out.model_dump(mode="json")
KEYS = ("v_bolt_mps", "KE_bolt_J", "efficiency", "Ts_peak_N", "Tp_peak_N", "axle_peak_N", "clamp_peak_N")
out = dict(task="BOLT-190", provenance="simulated (twin shot_dynamics, p2_sized, E 37 GPa, tip_assembly_total "
           f"{cam_ov['tip_assembly_total']['value']} g, EA {B._v(defn, 'ea_kN')} kN)",
           script="docs/bolt/bolt_190/twin_runs.py", E_GPa=E, tip_assembly_total_g=cam_ov["tip_assembly_total"]["value"],
           ea_kN=float(B._v(defn, "ea_kN")), E_shot_J=sd.get("E_shot_J"),
           shots={f"{float(r['bolt_gr']):g}": {k: r.get(k) for k in KEYS} for r in sd["rows"]},
           dry_fire={k: sd["dry_fire"].get(k) for k in KEYS if k in sd["dry_fire"]},
           checks=[{"name": c.name, "status": str(c.status)} for c in sd_ch] if sd_ch and hasattr(sd_ch[0], "name") else None)
(HERE / "twin_runs.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
for g, r in out["shots"].items():
    print(g, {k: round(v, 3) for k, v in r.items() if v is not None}, flush=True)
print("done", round(time.time() - t0, 1), flush=True)
