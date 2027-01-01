"""CAD-RESYNC-REAR: the solved rear and front holders against the saved parts: how far each skin node of the solve lies from his part's surface (steps/*.step, facets within 0.005 mm), and where it is over 0.05 mm.

    python docs/cad/CAD-RESYNC-REAR/holder_shape.py      -> holder_shape.json"""
import json
import sys
import tempfile
from pathlib import Path

import cascadio
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools.fe.case import settings  # noqa: E402

J = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
P, I = J(REPO / "data/cad_sync/records/2027-01-01_wholebow_rear.json")["parts"], J(HERE / "holder_import.json")["states"]


def surface(name):
    with tempfile.TemporaryDirectory() as td:
        g = Path(td) / "a.glb"
        assert cascadio.step_to_glb(str(HERE / f"steps/{name}.step"), str(g), tol_linear=0.005, tol_angular=0.1, merge_primitives=True) == 0
        m = trimesh.load(str(g), force="mesh", process=False)
    m.apply_scale(1000.0)
    return m


out = {}
for k, name in (("dry", "RearLimbHolder"), ("shot", "RearLimbHolder"), ("front", "FrontLimbHolder")):
    z = np.load(settings()["cache"] / I[k]["fe_key"] / "fields.npz")
    N, X, vm = z["tets"], z["nodes"], z["vm"]
    F = np.sort(np.vstack([N[:, [0, 1, 2]], N[:, [0, 1, 3]], N[:, [0, 2, 3]], N[:, [1, 2, 3]]]), 1)
    q, n = np.unique(F, axis=0, return_counts=True)
    skin = np.unique(q[n == 1])
    L = X[skin]
    if k != "front":
        t = np.array(P[name]["instances"][0]["transform"])
        L = (L - t[9:12]) @ t[:9].reshape(3, 3).T
    d = trimesh.proximity.closest_point(surface(name), L)[1]
    far = d > 0.05
    boxes = []
    left = np.nonzero(far)[0]
    while len(left):                                                   # clusters 4 mm across, worst first
        i = left[np.argmax(d[left])]
        near = left[np.linalg.norm(L[left] - L[i], axis=1) < 4]
        boxes.append({"at_part": L[i].round(2).tolist(), "off_mm": round(float(d[i]), 3), "nodes": len(near), "highest_MPa_there": round(float(vm[skin[near]].max()), 1)})
        left = np.setdiff1d(left, near)
    out[k] = {"skin_nodes": len(skin), "over_0.05_mm_pct": round(100 * float(far.mean()), 2), "worst_mm": round(float(d.max()), 3), "where": boxes[:24]}
    print(k, {a: b for a, b in out[k].items() if a != "where"}, *out[k]["where"], sep="\n  ")
(HERE / "holder_shape.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
