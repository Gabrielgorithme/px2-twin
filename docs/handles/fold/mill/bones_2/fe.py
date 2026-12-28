"""grip_a's own solves again on the two bones with this task's shape (solids.py): same loads, contacts, supports and meshes -> fe.json. Winder.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/bones_2/fe.py [case ...] [--fine]"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "grip_a"))
_s = importlib.util.spec_from_file_location("grip_a_fe", HERE.parents[1] / "grip_a/fe.py")
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)
WORK = HERE.parents[4] / "scratch/mill_bones_2"
ALL = ("tongue_down_spot", "grip_right", "grip_left", "side_folded", "arm_folded")


def bone_file():
    return WORK / f"up_bone_{G.SIDE['left']}.brep"


G.bone_file = bone_file
G.W = G.F.W = WORK / "fe"
G.W.mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    f, fine = HERE / "fe.json", "--fine" in sys.argv
    old = json.loads((HERE.parents[1] / "grip_a/fe.json").read_text(encoding="utf-8"))
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or ALL:
        if n.startswith(("lock", "arm", "tongue")):
            G.F.declare(3300.0 if fine else 1500.0, 9.0 if fine else 6.5)
        try:
            c = G.CASES[n](G.FINE if fine else 1.0) | {"high_order_optimize": 0, "straighten_bad": True}
            c["name"] = c["name"].replace("gripa_", "bones2_")
            c["refine"] = c.get("refine", []) + [{"at": [-291.3 + 8 * k * 0.993, 6.0, -28.1 + 8 * k * 0.118], "r": 2.5, "h": 0.5} for k in (0.5, 1, 1.5)]      # along the pocket's round, over the notch's rear end
            r = G.fe.solve(c, timeout_s=5400.0)
        except G.fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k = n + ("_fine" if fine else "")
        out[k] = {"key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "warnings": [str(w)[:200] for w in (r.warnings or [])], "parts": G.F.peaks(r, G.PART[n.split("_")[0]]), "drawn_today": {"max_disp_mm": old[k]["max_disp_mm"], "parts": old[k]["parts"]}}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(k, json.dumps({a: out[k]["parts"].get("bone") if a == "new" else old[k]["parts"].get("bone") for a in ("new", "old")}), out[k]["max_disp_mm"], old[k]["max_disp_mm"], flush=True)
