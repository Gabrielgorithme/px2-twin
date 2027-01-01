"""HANDLE-REAR-LOOK: shape A's bow piece ("flow", docs/handles/rear/shapes.py) in HANDLE-LOOK's own cases (docs/fe/handle_look/solve.py: loads, holds, contacts, limits unchanged) -> fe.json. CalculiX on Winder. simulated.
Only the solid differs. Outer end: |y| over 10, below the screw head.
Run: python docs/fe/handle_rear/solve.py [case ...] [--mesh] [--fine | --light]      (first: shapes.py flow bow; docs/handles/fold/easy_mill/easy.py key bow)"""
import importlib.util
import json
import os
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
SHAPE = os.environ.get("REAR_SHAPE", "flow")


def own_axes():
    """frame B -> the part's axes, where handle_look/solve.py looks for it"""
    t = json.loads((ROOT / "data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json").read_text(encoding="utf-8"))["load_B"]["places"]["HandleBowPiece-1"]
    R, o = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    gmsh.initialize(["g", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    b = [e for e in occ.importShapes(str(ROOT / f"scratch/rear/{SHAPE}/HandleBowPiece.step")) if e[0] == 3]
    I = np.c_[R.T, -R.T @ o]
    occ.affineTransform(b, I.ravel().tolist())
    occ.synchronize()
    print("part axes box", np.round(occ.getBoundingBox(*b[0]), 2), "mm3", round(occ.getMass(*b[0]), 1))
    (ROOT / "scratch/look").mkdir(exist_ok=True)
    gmsh.write(str(ROOT / "scratch/look/bow_new.brep"))
    gmsh.finalize()


own_axes()
_s = importlib.util.spec_from_file_location("look_solve", ROOT / "docs/fe/handle_look/solve.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
E, fe = K.E, K.fe


def read(r):
    q = r.fields()
    i = np.unique(q["tets"][np.asarray(q["body"]) == 0] if "body" in q else q["tets"])
    p, v = q["nodes"][i], q["vm"][i]
    x, z = (p[:, [0, 2]] - E.C0) @ E.FN, (p[:, [0, 2]] - E.C0) @ E.FS
    end = (abs(p[:, 1]) > 10) & (z < -7)
    return K.read(r) | {"outer_end_MPa_highest_median": [round(float(v[end].max()), 1), round(float(np.median(v[end])), 1)]}


if __name__ == "__main__":
    z, tag = (K.M.G.FINE, "_fine") if "--fine" in sys.argv else (1.3, "_light") if "--light" in sys.argv else (1.0, "")
    f = HERE / "fe.json"
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or K.CASES:
        c = K.outer(K.CASES[n](z)) | {"high_order_optimize": 0, "straighten_bad": True}
        on = c["fix"][-1]["on"]
        if SHAPE.startswith("keep") and "box" in on and np.mean(on["box"], axis=0)[2] < -10:      # low edge: only where something stands behind the face (docs/handles/rear/behind.json: HandleMiddle, half-width 7.45)
            on["box"][1][1] = 7.45
        c["name"] = c["name"].replace("look_", f"rear_{SHAPE}_") + tag
        if "--mesh" in sys.argv:
            from tools.fe import mesh
            from tools.fe.case import normalise
            q = normalise(c)
            m, _ = mesh.build_mesh(q, q["h"], q["refine"])
            area = lambda s, w: round(float(m.bf_area[mesh.faces_or_fail(m, s, w)].sum()), 1)
            print(n, "nodes", len(m.nodes), "ties mm2", [area(t["a"], "tie") for t in c["ties"]], "loads mm2", [area(t["on"], "load") for t in c["loads"]], "holds mm2", [area(t["on"], "fix") for t in c["fix"] if "point" not in t["on"] and "nodes_in" not in t["on"]], flush=True)
            continue
        try:
            r = fe.solve(c, timeout_s=5400.0)
        except fe.FEError as err:
            print(n, "FAILED", str(err)[:1500], flush=True)
            continue
        row = {"key": r["key"], "nodes": r["n_nodes"], **read(r), "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()}, "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated, one density unless _fine; limit 460 MPa (7075-T6 yield) once; loads 400 N knock, 150 N sideways assumed"}
        out[f"{SHAPE} {n}{tag}"] = row
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(n, json.dumps({k: v for k, v in row.items() if k not in ("warnings", "reactions_N")}), flush=True)
