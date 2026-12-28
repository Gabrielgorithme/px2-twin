"""FEWER-SCREWS: the bolt hold bracket with two countersunk M3 in line against today's three, string hitting the hold arm in a dry fire.

    python -m docs.fe.fewer_screws.bracket <three|two|ear>:<h at the holes> ...     -> bracket_results.json
Shape: docs/cad/SMALL-PARTS/solids/BoltHoldBracket_new.step (in the CAD since 28 December, same volume). two: the pair at (8.66, +-5) gives way to one
hole at (8.66, 0), same countersink. ear: only the hole at (8.66, 5), away from the ear, goes. The bracket stands on a stiff block (contact, no friction); each screw holds its cone, no tightening counted.
Load: 280 N straight up at the hold arm's hinge, the worst of 30 dry fires (docs/handoffs/DRYFIRE-HITS.md). 5052-H32, yield 193 MPa.
Simulated, elastic; load simulated on assumed inputs.
"""
import json
import sys
from pathlib import Path

import numpy as np

from tools import fe

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "bracket_results.json"
AT = {"three": ((0.0, 0.0), (8.6603, -5.0), (8.6603, 5.0)), "two": ((0.0, 0.0), (8.6603, 0.0)), "ear": ((0.0, 0.0), (8.6603, -5.0))}
HINGE, SY = (15.15, 12.5), 193.0


def build(gmsh, kind):
    o = gmsh.model.occ
    b = o.importShapes(str(ROOT / "docs/cad/SMALL-PARTS/solids/BoltHoldBracket_new.step"))
    if kind == "two":
        b, _ = o.fuse(b, [(3, o.addCylinder(8.6603, y, 0, 0, 0, 2.5, 3.21)) for y in (-5.0, 5.0)])
        b, _ = o.cut(b, [(3, o.addCylinder(8.6603, 0, -1, 0, 0, 5, 1.55)), (3, o.addCone(8.6603, 0, 0.85, 0, 0, 1.65, 1.55, 3.2))])
    if kind == "ear":
        b, _ = o.fuse(b, [(3, o.addCylinder(8.6603, 5.0, 0, 0, 0, 2.5, 3.21))])
    o.addBox(-8, -13, -3, 26.15, 26, 3.0 + 0.0005)
    o.synchronize()


def case(kind, h):
    hold = [fe.fix({"box": [[x - 3.25, y - 3.25, 0.84], [x + 3.25, y + 3.25, 2.49]], "body": 0, "cyl": [[x, y, 0], [0, 0, 1], 2.4], "tol": 0.82}, "xyz") for x, y in AT[kind]]
    return dict(name=f"FS_bracket_{kind}", geometry={"py": "docs.fe.fewer_screws.bracket:build", "args": {"kind": kind}, "cache_tag": "v2"},
                material=[dict(name="5052-H32", E=70300.0, nu=0.33, Sy=SY), "steel"], h=1.6, curvature=10, converge=False, high_order_optimize=0, straighten_bad=True,
                fix=hold + [fe.fix(fe.plane("z", -3.0), "xyz")],
                loads=[fe.bearing({"cyl": [[HINGE[0], 0, HINGE[1]], [0, 1, 0], 0.8], "tol": 0.06, "body": 0}, [0, 0, 280.0])],
                contacts=[fe.contact({"plane": ["z", 0.0], "tol": 0.002, "body": 0}, {"plane": ["z", 0.0005], "tol": 0.0004, "body": 1}, 0.0, 1e5)],
                refine=[dict(at=[x, y, 1.5], r=4.0, h=h) for x, y in AT[kind]] + [dict(at=[14.5, -4.0, 2.0], r=4.0, h=h)])


def main(args):
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for a in args:
        k, h = a.split(":")
        r = fe.solve(case(k, float(h)), where="local", quiet=True, timeout_s=1500)
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        n = np.unique(f["tets"][f["body"] == 0])
        d = np.min([np.hypot(X[n, 0] - x, X[n, 1] - y) for x, y in AT[k]], 0)
        plate = n[(X[n, 2] < 2.51) & (d > 3.7) & (X[n, 1] > -4.4)]
        bend = n[(X[n, 1] <= -2.4) & (X[n, 2] > 0.0) & (X[n, 2] < 7.4) & (d > 3.7)]
        row = dict(key=r["key"], label="simulated", nodes=int(len(X)))
        for w, m in (("plate, 0.5 off the screw heads", plate), ("bend at the ear", bend)):
            i = m[np.argmax(vm[m])]
            row[w] = dict(MPa=round(float(vm[i]), 1), u=round(float(vm[i] / SY), 2), at=X[i].round(2).tolist())
        row["screw_pull_N"] = [round(abs(v[2])) for v in list(r["reactions"].values())[: len(AT[k])]]
        out[a] = row
        OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, row, r["warnings"][:2], flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
