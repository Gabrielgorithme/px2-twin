"""BOLT-HINGE: how much the tongue under the stop screw gives, and what the string's downward hits do to it. -> tongue.json

    python -m docs.fe.bolt_hinge.tongue <h> ...        194 N down on the stop screw's thread (the hardest of replay.py)
Tongue y -2 to 4 with sharp inside corners, as drawn (the cutter leaves a round there).
The plate is held by its two screws and leans on a stiff block (one-way contact, no friction) that ends at the front edge of the Tensioner, part x 18.65 (B x -202.5, read from the 27 December export).
Simulated, elastic; part frame of the bracket."""
import json
import sys
from pathlib import Path

import numpy as np

from docs.fe.bolt_hinge import ear as H
from tools import fe

HERE = Path(__file__).resolve().parent
SX, SY_, EDGE, LOAD = 21.65, 1.0, 18.65, 194.0


def build(gmsh, z1=6.0):
    o = gmsh.model.occ
    b = H.E.shape(gmsh, -5.0, 0.0)
    b, _ = o.cut(b, [(3, o.addCylinder(SX, SY_, -1, 0, 0, 5, 1.3375))])
    o.fragment(b, [(3, o.addCylinder(SX, SY_, 0, 0, 0, z1, 1.3375))])
    o.addBox(-8, -13, -3, EDGE + 8, 26, 3.0 - 0.0005)
    o.synchronize()


def main(args):                                                         # rows of tongue.json: at LOAD
    p = HERE / "tongue.json"
    for a in args:
        h = float(a)
        c = H.case(2.0, 0.8, (1.0, 0, 0))
        c.update(name=f"HINGE_tongue_{h:g}".replace(".", "p"), geometry={"py": "docs.fe.bolt_hinge.tongue:build", "args": {}, "cache_tag": "v4"}, material=[c["material"], "steel", "steel"],
                 fix=c["fix"] + [fe.fix(fe.plane("z", -3.0), "xyz")],
                 contacts=[fe.contact({"plane": ["z", 0.0], "tol": 0.0002, "body": 0}, {"plane": ["z", -0.0005], "tol": 0.0002, "body": 2}, 0.0, 1e5)],
                 loads=[fe.force({"plane": ["z", 6.0], "tol": 0.01}, [0, 0, -LOAD])],
                 refine=[dict(at=[SX, SY_, z], r=3.5, h=h) for z in (0.5, 2)] + [dict(at=[18.15, y, 1.25], r=2.2, h=h) for y in (-2, 1, 4)] + [dict(at=[x, 0, 1.5], r=4.0, h=h * 1.6) for x in (0, H.E.X2, 13)])
        r = fe.solve(c, where="local", quiet=True, timeout_s=1500)
        f = r.fields()
        X, vm, u = f["nodes"], f["vm"], f["disp"]
        n = np.unique(f["tets"][f["body"] == 0])
        q = X[n]
        rs, heads = np.hypot(q[:, 0] - SX, q[:, 1] - SY_), np.min([np.hypot(q[:, 0] - x, q[:, 1]) for x in (0, H.E.X2)], 0)
        far = (rs > 1.34 + 0.3) & (heads > 3.7)
        root = np.min([np.hypot(q[:, 0] - 18.15, q[:, 1] - y) for y in (-2, 4)], 0)
        far &= (q[:, 2] > 0.3) | (np.abs(q[:, 0] - 18.65) > 0.6)          # the Tensioner's edge itself
        row = dict(key=r["key"], label="simulated, one density per row", nodes=len(X), down_um=round(float(-u[(X[:, 2] > 5.99) & (np.hypot(X[:, 0] - SX, X[:, 1] - SY_) < 1.4), 2].mean() * 1e3), 2))
        for w, m in {"sharp inside corners, within 0.3": root < 0.3, "tongue and plate, 0.3 off hole and sharp corners": far & (root > 0.3), "hole's edge": rs < 1.36}.items():
            i = n[m][np.argmax(vm[n[m]])]
            row[w] = dict(MPa=round(float(vm[i]), 1), u=round(float(vm[i] / H.E.SY), 2), at=X[i].round(2).tolist())
        out = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        out[a] = row
        p.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(row), r["warnings"][:2], flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
