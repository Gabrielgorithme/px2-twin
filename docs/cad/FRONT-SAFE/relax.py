"""FRONT-SAFE: the strap that holds the limbs while the string and cables are changed: pull, energy, bend. Hand calculation (one straight beam per side, two limbs).
python docs/cad/FRONT-SAFE/relax.py  -> relax.json"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
b = json.loads((REPO / "docs/fe/limb_root/loads.json").read_text(encoding="utf-8"))["states"]["brace"]
EI, L = 21.54e6, 212.0                              # two limbs, limb E 37; root to axle (DRYFIRE-SETTLE's bow model)
rest = abs(b["f_sim"][1])
free = rest * L**3 / (3 * EI)                       # tips this far inside their free place at rest
out = {"label": "hand calculation on simulated rest force; not tried", "rest_force_per_side_N": round(math.hypot(*b["f_sim"])), "tips_inside_free_place_mm": round(free, 1), "rows": []}
for axles in (256.0, 250.0, 240.0):
    y = free + (256.0 - axles) / 2
    for a in (140.0, 160.0):                        # strap from the root
        F = y * 6 * EI / (a**2 * (3 * L - a))
        d = F * a**3 / (3 * EI)
        out["rows"].append(dict(axle_to_axle_mm=axles, strap_from_root_mm=a, per_side_N=round(F), each_run_N=round(F / 2), energy_both_sides_J=round(F * d / 1000, 2),
                                limb_strain_pct=round(100 * F * a / EI * 2.5, 2), strap_loop_shorter_than_free_mm=round(4 * d)))
out["limb_slope_at_strap_deg"] = [round(b["tip_deg"], 1), 15.0]
out["friction_needed_to_stay"] = [round(math.tan(math.radians(b["tip_deg"])), 2), round(math.tan(math.radians(15)), 2)]
(HERE / "relax.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
