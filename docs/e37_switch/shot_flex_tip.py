"""E37-SWITCH: SHOT-FLEX's nominal case (BAL-11's four losses, 154 / 250 gr, EA 222.5 kN, E 35) with the tip assembly
61.43 g (the twin before this task) and 73.08 g (BOW-CAD as built), same code both times.

E_shot, latched x, dt and EA come from twin_runs.py's E35 run (scratch/e37/runs2_2_0.json, the shot_dynamics output; the
tip mass does not change them). Writes docs/e37_switch/shot_flex_tip.json. simulated (assumed loss options: BAL-11 nominal).
    python docs/e37_switch/shot_flex_tip.py
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "ballistics" / "shot_flex"))
sd = json.loads((ROOT / "scratch" / "e37" / "runs2_2_0.json").read_text(encoding="utf-8"))["E35_tipbase"]["sd"]
tmp = ROOT / "scratch" / "e37" / "sd_E35.json"
tmp.write_text(json.dumps({"sims": {"shot_dynamics": sd}}), encoding="utf-8")
os.environ["SHOT_FLEX_SD"] = str(tmp)

import flex  # noqa: E402
import study  # noqa: E402
from px2_twin.twin import build as B  # noqa: E402

_cm = B.cam_mass_overrides
out = {}
for tip in (61.428331, 73.08):
    def cm(defn, design, cad, _t=tip):
        ov = dict(_cm(defn, design, cad))
        ov["tip_assembly_total"] = {"value": _t, "provenance": "assumed", "source": "E37-SWITCH shot_flex_tip"}
        return ov
    B.cam_mass_overrides = cm
    flex._CTX.clear()
    for gr in (154.0, 250.0):
        r = study._run(dict(tag="cfg", name="all", gr=gr, ea=222.5, opts=study.CONFIGS["all"]))
        b = study._run(dict(tag="bal03", gr=gr, ea=222.5))
        k = f"tip{tip:g}_{gr:g}gr"
        out[k] = dict(all_four=dict(v=r["v"], eff=r["eff"], ke=r["ke"]), bal03=dict(v=b["v"], eff=b["eff"], ke=b["ke"]),
                      e_shot=flex._CTX["e_shot"])
        print(k, json.dumps(out[k]), flush=True)
B.cam_mass_overrides = _cm
(Path(__file__).with_name("shot_flex_tip.json")).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
