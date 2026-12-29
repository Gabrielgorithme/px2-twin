"""CAD-RESYNC-BOW: the safety stop's bush with its one straight slot (saved 12-28) under the load of docs/fe/knob/bush1217.py: 100 N on the bore, the outer round held.

    python docs/cad/CAD-RESYNC-BOW/bush_solve.py      -> bush_solve.json      (small, on this PC)
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "docs/fe/knob")]
import fe_knob as K  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.twin import part_mesh  # noqa: E402

SET, PART = "px2_2026-12-29", "EccentricBush#1"


def circle(P):
    a, b, c = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]
    return np.array([a, b]), float(np.sqrt(c + a * a + b * b))


def rounds():
    """centre and radius of the outer round and the bore, from the walls along y of the twin's mesh"""
    m = part_mesh(PART, SET)
    wall = np.abs(m.face_normals[:, 1]) < 0.01
    P, N = m.triangles_center[wall][:, [0, 2]], m.face_normals[wall][:, [0, 2]]
    V = np.asarray(m.vertices)[m.faces[wall]][:, :, [0, 2]]
    mid = m.bounds.mean(0)[[0, 2]]
    out = ((P - mid) * N).sum(1) > 2.7
    inn = (((P - mid) * N).sum(1) < -1.5)
    return circle(np.unique(V[out].reshape(-1, 2).round(4), axis=0)), circle(np.unique(V[inn].reshape(-1, 2).round(4), axis=0)), m


def main():
    (co, ro), (cb, rb), m = rounds()
    print("outer", co.round(3), round(ro, 3), "bore", cb.round(3), round(rb, 3), "volume", round(float(m.volume), 2), m.bounds.round(2).tolist(), flush=True)
    assert abs(ro - 3.0) < 0.02 and abs(rb - 2.0) < 0.02
    cy, ax = float(m.bounds.mean(0)[1]), [0.0, 1.0, 0.0]
    c = K.bush_case(F=100.0, name="CRB_bush_pull45")
    c["geometry"] = {"part": PART, "mesh_set": SET}
    c["fix"] = [fe.fix({"cyl": [[float(co[0]), cy, float(co[1])], ax, 3.0], "tol": 0.05}, "xyz")]
    c["loads"] = [fe.bearing({"cyl": [[float(cb[0]), cy, float(cb[1])], ax, 2.0], "tol": 0.05, "centroid": True}, [0.0, 0.0, 100.0])]
    r = fe.solve(c, where="local", quiet=True, timeout_s=500)
    out = {"label": "simulated", "key": r["key"], "peak_vm_MPa": round(float(r["peak_vm"]), 2), "peak_at_B": [round(float(v), 3) for v in r["peak_at"]], "converged": r.get("converged"), "change_pct": r.get("change_pct"),
           "peaks_by_pass": r.get("peaks_by_pass"), "equilibrium_ok": r.get("equilibrium_ok"), "outer": [*co.round(3).tolist(), round(ro, 3)], "bore": [*cb.round(3).tolist(), round(rb, 3)]}
    (HERE / "bush_solve.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, default=str))


if __name__ == "__main__":
    main()
