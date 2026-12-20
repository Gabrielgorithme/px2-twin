"""CAM-H1-OVAL: closest distance between the served string / cable of the twin (every sample of the 190/154 gr build's
draw, latch, shot and of the dry fire) and the oval boss's new surfaces, against the same zone of today's round boss.

New surfaces (oval STEP, part frame): the extension of the cable layer outside today's R8 (d_H1 > 8.05, z -4.2..0) and
the new R0.5 corner on its top face (z 0..0.55, d_H1 8.0..8.55, far side). Reference (round STEP): the far-side R8
flange z -0.6..0.55. The loop's own seat (groove floor, z -3.6..-0.6, inside d 8.0 of the stadium axis) is where the
loop lies by design and is left out. Gap = distance from the cord centre line minus the cord radius (served string
2.845 / 2, cable 2.522 / 2, upper band, as FE-1212's sweep.py). Poses: the twin timeline, part frame of cam_left.

  PYTHONPATH=. python docs/fe/fe1212/clearance/timeline.py     (writes scratch/clr/tl_shot.json, tl_dry.json)
  python docs/cam_h1_oval/string_clear.py                      -> docs/cam_h1_oval/string_clear.json
"""
import json
import math
from pathlib import Path

import gmsh
import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[2]
H1 = np.array([-8.1149, 21.3320])
U82 = np.array([math.cos(math.radians(82.0)), math.sin(math.radians(82.0))])
R_STR, R_CAB = 2.845 / 2, 2.522 / 2


def surf_pts(step, size=0.15):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(REPO / step))
        gmsh.model.occ.synchronize()
        f = gmsh.model.mesh.field.add("Box")
        F = gmsh.model.mesh.field
        F.setNumber(f, "VIn", size)
        F.setNumber(f, "VOut", 3.0)
        for k, v in (("XMin", -18), ("XMax", 3), ("YMin", 12), ("YMax", 36), ("ZMin", -4.5), ("ZMax", 1.0)):
            F.setNumber(f, k, v)
        F.setAsBackgroundMesh(f)
        for k in ("Mesh.MeshSizeFromPoints", "Mesh.MeshSizeFromCurvature", "Mesh.MeshSizeExtendFromBoundary"):
            gmsh.option.setNumber(k, 0)
        gmsh.model.mesh.generate(2)
        _, xyz, _ = gmsh.model.mesh.getNodes()
    finally:
        gmsh.finalize()
    return xyz.reshape(-1, 3)


def zone(P, L):
    d = np.hypot(P[:, 0] - H1[0], P[:, 1] - H1[1])
    a = np.degrees(np.arctan2(P[:, 1] - H1[1], P[:, 0] - H1[0]))
    q = P[:, :2] - H1
    t = np.clip(q @ U82, 0, L) if L else np.zeros(len(P))
    ds = np.hypot(q[:, 0] - t * U82[0], q[:, 1] - t * U82[1])
    far = (a > -15) & (a < 140)
    seat = (P[:, 2] > -3.62) & (P[:, 2] < -0.58) & (ds < 7.98)
    if L:
        new = ((d > 8.05) & (ds < 8.06) & (P[:, 2] < 0.01) & (P[:, 2] > -4.21)) | ((P[:, 2] >= -0.01) & (P[:, 2] < 0.56) & (d > 7.98) & (d < 8.56) & far)
    else:
        new = (P[:, 2] > -0.62) & (P[:, 2] < 0.56) & (d > 7.98) & (d < 8.56) & far
    return P[new & ~seat]


def seg_pts(P, step=0.1):
    out = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(2, int(np.linalg.norm(b - a) / step) + 1)
        out.append(a + (b - a) * np.linspace(0, 1, n)[:, None])
    return np.vstack(out)


def to_part(P, pose):
    o = np.array(pose["origin_B"])
    a = np.radians(pose["angle_deg"])
    c, s = np.cos(a), np.sin(a)
    Q = np.asarray(P, float) - o
    return np.c_[c * Q[:, 0] + s * Q[:, 1], -s * Q[:, 0] + c * Q[:, 1], Q[:, 2]]


def main():
    res = {"label": "simulated poses (twin timeline), geometry from the CAD STEPs", "cases": {}}
    for shape, step, L in (("round", "docs/fe/inputs/LeftCam_2026-12-12_trial18.step", 0.0),
                           ("oval", "docs/fe/inputs/LeftCam_H1oval_L4.step", 4.0)):
        Z = zone(surf_pts(step), L)
        tree = cKDTree(Z)
        print(shape, "zone points", len(Z), flush=True)
        for tag in ("shot", "dry"):
            d = json.loads((REPO / f"scratch/clr/tl_{tag}.json").read_text(encoding="utf-8"))
            best = {}
            for i, s in enumerate(d["samples"]):
                pose = s["poses"].get("cam_left")
                if pose is None:
                    continue
                for name, key, rad in (("string", "string_primary_left", R_STR), ("cable", "cable_secondary_left", R_CAB)):
                    sh = s["shapes"].get(key)
                    if sh is None:
                        continue
                    X = to_part(seg_pts(np.array(sh["points_B"])), pose)
                    X = X[np.hypot(X[:, 0], X[:, 1]) < 40.0]
                    if not len(X):
                        continue
                    dd, ii = tree.query(X)
                    k = int(dd.argmin())
                    gap = float(dd[k] - rad)
                    if name not in best or gap < best[name]["gap_mm"]:
                        best[name] = dict(gap_mm=round(gap, 3), sample=i, phase=s["phase"], u=s["u"],
                                          cord_pt=X[k].round(3).tolist(), surf_pt=Z[ii[k]].round(3).tolist())
            res["cases"][f"{shape}_{tag}"] = best
            print(shape, tag, json.dumps(best), flush=True)
    (Path(__file__).parent / "string_clear.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
