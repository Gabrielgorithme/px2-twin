"""The limb-tip clamp as drawn in his CAD (R0.5 at the axle hole's floor, opened pocket ends), same loads, contact and reading as docs/axle_cap_flush/model.py:
the study's solid had a sharp corner there.

    python docs/cad/BOW-EDITS-CAD/clamp_fe.py dry:2.0 shot:2.0   -> clamp_fe.json      (load : element size)      mesh:2.0 only meshes
Simulated; friction free, limb load direction assumed as in that model."""
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
from docs.axle_cap_flush import model as A  # noqa: E402
from tools import fe  # noqa: E402

STEP, OUT, R5 = HERE / "LimbClamp_cad.step", HERE / "clamp_fe.json", 0.5


def build(gmsh):
    o = gmsh.model.occ
    v = [x for x in o.importShapes(str(STEP)) if x[0] == 3]
    o.translate(v, 0, 0.1, 0)                       # part frame to the model's frame
    A.axle(o, gmsh)
    o.synchronize()
    assert len(gmsh.model.getEntities(3)) == 2


def case(load, h):
    c = A.closed_case(load, h, True, 1.0)
    c["name"] = f"BEC_clamp_{load}_h{int(100 * h)}"
    c["geometry"] = {"py": "clamp_fe:build", "cache_tag": "cad1"}
    c["straighten_bad"] = True                                       # one curved element at the corner's round was folded
    c["contacts"][0]["slave"]["box"][1][2] = A.FLOOR - R5 + 0.01      # the straight wall ends where the corner's round starts
    return c


def corner(f):
    """the round between the hole's wall and floor"""
    n = np.unique(f["tets"][f["body"] == 0])
    P, S = f["nodes"][n], f["stress"][n]
    r = np.hypot(P[:, 0] - A.B.PX, P[:, 1] - A.B.PY)
    m = (r > A.B.RB - R5 - .05) & (r < A.B.RB + .3) & (P[:, 2] > A.FLOOR - R5 - .02) & (P[:, 2] < A.FLOOR + .3)
    T = S[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
    vm, s1 = f["vm"][n], np.linalg.eigvalsh(T)[:, 2]
    i, j = np.argmax(np.where(m, vm, -1)), np.argmax(np.where(m, s1, -1e9))
    out = dict(vm_MPa=round(float(vm[i])), at=P[i].round(2).tolist(), tension_MPa=round(float(s1[j])), tension_at=P[j].round(2).tolist(), nodes=int(m.sum()))
    return out | ({"plastic_pct": round(100 * float(f["peeq"][n][m].max()), 3)} if "peeq" in f else {})


if __name__ == "__main__":
    for a in sys.argv[1:]:
        load, h = a.split(":")
        if load == "mesh":
            from tools.fe.case import normalise
            from tools.fe.mesh import build_mesh, faces_or_fail
            c = normalise(case("dry", float(h)))
            m, _ = build_mesh(c, c["h"], [])
            from tools.fe.mesh import min_jacobian
            print("least jacobian", float(np.min(min_jacobian(m.nodes[m.tets]))))
            print(len(m.nodes), [round(float(m.bf_area[faces_or_fail(m, q["on"], "l")].sum()), 1) for q in c["loads"]], [round(float(m.bf_area[faces_or_fail(m, c["contacts"][0][w], w)].sum()), 1) for w in ("slave", "master")])
            continue
        r = fe.solve(case(load, float(h)), where=os.environ.get("BEC_WHERE", "winder"), timeout_s=5400, quiet=True)
        f = r.fields()
        row = dict(key=r["key"], n_nodes=r["n_nodes"], axle_N=A.LOADS[load], solve_s=r["solve_s"], warnings=r["warnings"], corner_R05=corner(f),
                   spots=A.spots(f["nodes"], f["tets"], f["body"], f["stress"], f["peeq"] if "peeq" in f else None))
        d = json.loads(OUT.read_text()) if OUT.exists() else {"label": "simulated", "solid": "LimbClamp_cad.step, exported from the edited CAD, 5639.72 mm3"}
        d[a] = row
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", newline="\n")
        print("DONE", a, json.dumps(row, default=float), flush=True)
