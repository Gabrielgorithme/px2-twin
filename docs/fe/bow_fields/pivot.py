"""BOW-FIELDS: is the 402 MPa at the mouth of the lever arm's hinge hole (rear stop, u 0.87 at one node, one mesh) real? BOW-EDITS-CAD's contact solve (arm_fe.py: arm as drawn, half the pin, plates),
with the mesh at the loaded mouth made finer step by step, and the reading made at fixed depths under the skin.

    python -m docs.fe.bow_fields.pivot 0.3 0.15 0.1 [0.15:plastic]       -> pivot.json   (element at the mouth, mm)
Load 644 N on the crank, both arms: the rear stop on limbs of 40 GPa. Simulated; geometry from the CAD (PlateArm_cad.step has the volume of the 12-29 read)."""
import gc
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "docs/cad/BOW-EDITS-CAD"), str(ROOT / "docs/cad/BODY-PINS")]
import arm_fe as A  # noqa: E402
from tools import fe  # noqa: E402

OUT = HERE / "pivot.json"


def case(h, plastic):
    c = A.case("stop", h)
    if plastic:
        c["material"] = [A.C.PLASTIC, A.C.PIN, "7075-T6"]
        c["name"] += "_plastic"
    return c


def skin(X, te):
    """boundary nodes of the arm, to measure depth from."""
    f = np.concatenate([te[:, list(q)] for q in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))])
    k = np.sort(f, 1)
    _, i, n = np.unique(k, axis=0, return_index=True, return_counts=True)
    return f[i[n == 1]]


def read(r):
    from scipy.spatial import cKDTree
    f = r.fields()
    X, te, vm, S = f["nodes"], f["tets"][f["body"] == 0], f["vm"], f["stress"]
    T = skin(X, te)
    P = np.concatenate([X[T[:, 0]] * a + X[T[:, 1]] * b + X[T[:, 2]] * (1 - a - b) for a in np.linspace(0, 1, 9) for b in np.linspace(0, 1, 9) if a + b <= 1.001])
    n = np.unique(te)
    n = n[np.hypot(X[n, 0], X[n, 1]) < 5]
    dep = cKDTree(P[np.hypot(P[:, 0], P[:, 1]) < 7]).query(X[n])[0]
    out = {"key": r["key"], "nodes": len(X)}

    def spot(j):
        xx, yy, zz, xy, yz, zx = S[j]
        w = np.linalg.eigvalsh([[xx, xy, zx], [xy, yy, yz], [zx, yz, zz]])
        return {"vm_MPa": round(float(vm[j]), 1), "principal_MPa": w.round(0).tolist(), "at": X[j].round(3).tolist()}
    for name, lo, hi in (("skin", -1, 1e-3), ("0.05 to 0.1 mm under", 0.05, 0.1), ("0.1 to 0.2 mm under", 0.1, 0.2), ("0.2 to 0.4 mm under", 0.2, 0.4), ("0.4 mm under and deeper", 0.4, 9)):
        q = n[(dep > lo) & (dep <= hi)]
        if len(q):
            out[name] = {**spot(q[vm[q].argmax()]), "n": len(q)}
    s1 = np.array([np.linalg.eigvalsh([[a, d, g], [d, b, e], [g, e, c]])[-1] for a, b, c, d, e, g in S[n]])
    out["largest tension"] = {**spot(n[s1.argmax()]), "tension_MPa": round(float(s1.max()), 1)}
    j = n[vm[n].argmax()]
    near = n[np.linalg.norm(X[n] - X[j], axis=1) < 0.6]
    out["span of the metal over 391 MPa (u 0.85), mm"] = round(float(np.linalg.norm(np.ptp(X[near[vm[near] > 391]], axis=0))), 2) if (vm[near] > 391).any() else 0.0
    out["nodes over 391"] = int((vm[n] > 391).sum())
    out["contact peak MPa"] = round(float(np.nanmax(f["cpress"])))
    if "peeq" in f:
        out["plastic strain"] = round(float(np.nanmax(f["peeq"][n])), 6)
    return out


if __name__ == "__main__":
    for a in sys.argv[1:]:
        h, *o = a.split(":")
        r = fe.solve(case(float(h), "plastic" in o), where="winder", timeout_s=6000, quiet=True)
        row = read(r)
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated; load 644 N on the crank, rear stop, limb E 40"}
        d[a] = row
        OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(row), flush=True)
        del r
        gc.collect()
