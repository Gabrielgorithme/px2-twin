"""DRYFIRE-GAINS session 2: how far the brace and the draw move when the cam axle sits 0.10 mm further from the limb (LimbClamp D3@Sketch1 3.1).
draw_force on the build of today, same strings, axle offset (10, 7.76) against (10, 7.86) in the limb tip's frame.
    python -m docs.dryfire.gains.clamp_shift_bow    -> clamp_shift_bow.json"""
import json
from pathlib import Path

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.draw_force.root import TipGrip
from px2_twin.sims.draw_force.sim import SIM, twin_root_option
from px2_twin.twin import build as B

out = {}
defn = B.load_definition("p2_sized")
design = B.build_design(defn)
cad = load_snapshot(B._v(defn, "cad_snapshot"))
seats = B.string_seats(defn)
kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink} if seats else {}
for name, y in (("old", 7.76), ("new", 7.86)):
    o, ch, _, _ = SIM._solve(design, cad, length_kink_y=float(B._v(defn, "length_kink_y")), root=twin_root_option(),
                             tip=TipGrip(axle_offset_local=(10.0, y)), cam_polylines=B.cam_polylines(defn, design), **kw)
    d = o.model_dump(mode="json")
    out[name] = dict(axle_offset=y, brace_x_B=d["brace"]["x_B"], brace_axle=d["brace"]["axle_xy"], brace_Tp_N=d["brace"]["Tp_N"], brace_Ts_N=d["brace"]["Ts_N"], stroke_mm=d["stroke_mm"],
                     full_draw_x=d["points"][-1]["string_x_B"], peak_hook_N=d["peak_hook_N"], full_hook_N=d["points"][-1]["hook_N"], energy_J=d["stored_energy_J"], strain_pct=d["peak_strain_pct"],
                     cam_rotation_deg=d["cam_rotation_deg"], not_ok=[c.id for c in ch if str(c.status) not in ("pass", "Status.PASS")])
out["E_GPa"], out["label"] = design.limbs_strings.E_GPa, "simulated"
out["change"] = {k: round(out["new"][k] - v, 4) for k, v in out["old"].items() if isinstance(v, float)}
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1, default=str))
