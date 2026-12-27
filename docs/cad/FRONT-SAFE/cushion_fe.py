"""FRONT-SAFE: does the printed cushion push the limb as before without its screw? Small, linear, one density: only the ratio counts.

The flat that meets the limb (7 x 5 mm) is pressed in by 0.1 mm, back face held, rubber E 26 MPa, nu 0.48.
    today_screw  the hole with the M3 in it (rigid, gripped by the rubber, 5 mm deep)
    today_hole   the hole alone
    new          no hole, a 3.0 stud on the back that stands in the holder's 3.1 hole
    python docs/cad/FRONT-SAFE/cushion_fe.py      -> cushion_fe.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools import fe  # noqa: E402

STEP = "C:/PX2work/scratch/ahead/BENCH-FRONT/solids/LimbCushion.step"
X = -0.5


def build(gmsh, shape="hole"):
    occ = gmsh.model.occ
    v = occ.importShapes(STEP)
    if shape == "new":
        v, _ = occ.fuse(v, [(3, occ.addCylinder(X, 0, 0, 0, 0, 7.4, 1.25))])
        v, _ = occ.fuse(v, [(3, occ.addCylinder(X, 0, 0.5, 0, 0, -3.5, 1.5))])
    occ.synchronize()


def case(k):
    c = dict(name="FS_cushion_" + k, geometry={"py": "FRONT_SAFE_cushion:build", "args": {"shape": "new" if k == "new" else "hole"}, "cache_tag": "fs1"},
             material={"E": 26.0, "nu": 0.48}, allowable=20.0, h=0.7, converge=False,
             fix=[fe.fix(fe.plane("z", 0.0), "xyz"), fe.fix(fe.plane("z", 7.5), "z", -0.1)])
    if k == "today_screw":
        c["fix"].append(fe.fix(fe.cyl([X, 0, 0], [0, 0, 1], 1.25, box=[[-3, -3, -0.1], [2, 3, 5.0]]), "xyz"))
    return c


if __name__ == "__main__":
    sys.modules["FRONT_SAFE_cushion"] = sys.modules["__main__"]
    out = {"label": "simulated, linear, one density; E 26 MPa assumed", "N_per_0p1mm": {}}
    for k in ("today_screw", "today_hole", "new"):
        r = fe.solve(case(k), where="local", timeout_s=900, quiet=True)
        F = [abs(v[2]) for v in r["reactions"].values()]
        out["N_per_0p1mm"][k] = round(F[1], 2)
        print(k, r["n_nodes"], r["reactions"], r["warnings"], flush=True)
    (HERE / "cushion_fe.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
