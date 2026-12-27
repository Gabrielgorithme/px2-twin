"""CAD-RESYNC-MOUNT: the bow's numbers of the p2_sized build as it is in this checkout.

    python docs/cad/CAD-RESYNC-MOUNT/bow_summary.py old|new   -> bow_old_new.json   (reads or fills the build cache)
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.twin import build as B  # noqa: E402

OUT = Path(__file__).with_name("bow_old_new.json")
print("warm:", B.is_warm("p2_sized"), flush=True)
r = B.run_build("p2_sized")
d, s, b = r.sims["draw_force"], r.sims["shot_dynamics"], r.summary["build"]
K = ("KE_bolt_J", "v_bolt_mps", "efficiency", "Tp_peak_N", "Ts_peak_N", "axle_peak_N", "clamp_peak_N")
row = dict(brace_x_B=d["brace"]["x_B"], stroke_mm=d["stroke_mm"], peak_hook_N=d["peak_hook_N"], stored_J=d["stored_energy_J"],
           strain_pct=d["peak_strain_pct"], latched=b["latched"], rear_stop_N=b["rear_stop_N"], E_shot_J=s["E_shot_J"],
           shots={str(int(x["bolt_gr"])): {k: x[k] for k in K} for x in s["rows"]}, dry_fire={k: s["dry_fire"][k] for k in K[3:]})
j = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated, limb E 35 GPa, cord EA 222.5 kN (the build's own), no losses taken off"}
j[sys.argv[1]] = row
OUT.write_text(json.dumps(j, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(row, indent=0)[:3500])
