"""CARRIAGE-TAPE-CAD: served cord (main string's leg, 2.67, at most 2.85) to the post in front of the string window, at the rear stop, old and new right plate.
Plate solid: its STEP, carriage frame C (x forward, z up, rear pin at 0). Cord: a straight cylinder leaving the tooth's R1.5 round (axis x 0.215, |y| 4.40 old, 4.50 new) at
z 19.389, direction 0.935 back to front, 0.355 outward (TWIST_CHECK.md). Gap: plate surface points ahead of x 11 (the post), distance to the cylinder's axis minus its radius."""
import json, math, sys
from pathlib import Path
import numpy as np, gmsh
H = Path(__file__).resolve().parent; REPO = H.parents[2]; sys.path[:0] = [str(H)]
TH = math.radians(55.235441899007625)
def b2c(X):
    X = np.asarray(X, float) + [19.133, 0, -6.013]; c, s = math.cos(TH), math.sin(TH)
    return np.stack([X[:, 0] * c - X[:, 2] * s, X[:, 1], X[:, 0] * s + X[:, 2] * c], -1)
def pts(step):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.occ.importShapes(str(step)); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.15); gmsh.model.mesh.generate(2)
    X = np.array(gmsh.model.mesh.getNodes()[1]).reshape(-1, 3); gmsh.finalize(); return b2c(X)
def gap(X, yc, slope, dia, dy):
    X = X * [1, -1, 1] + [0, dy, 0]                          # right plate shown on +y
    X = X[(X[:, 0] > 11.0) & (X[:, 1] > 7)]            # the post: window front and what is ahead of it
    d = np.array([math.cos(slope), math.sin(slope)]); n = np.array([-d[1], d[0]])
    c = np.array([0.215, yc]) + (1.5 + dia / 2) * n
    v = X[:, [0, 1]] - c; lat = v @ n
    r = np.hypot(lat, X[:, 2] - 19.389) - dia / 2; i = r.argmin()
    return round(float(r[i]), 3), X[i].round(2).tolist()
if __name__ == "__main__":
    out = {"label": "simulated (geometry)", "rows": {}}
    S0 = math.atan2(0.355, 0.935)
    new = REPO / "scratch/fe_final_R.step"; old = H.parents[1] / "fe/inputs/PlateSliderV3_M_CARW.step"
    for lab, st, yc, dy in (("old, lane 1.90, outer face 10.00", old, 4.40, 0.0), ("new, lane 2.25, outer face 10.10", new, 4.50, 0.10)):
        X = pts(st)
        out["rows"][lab] = {k: gap(X, yc, S0 + math.radians(a), dia, dy) for k, a, dia in (("cord 2.67", 0, 2.67), ("cord 2.85", 0, 2.85), ("cord 2.67, string 1 deg flatter", -1, 2.67))}
        print(lab, out["rows"][lab])
    (H / "cord.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
