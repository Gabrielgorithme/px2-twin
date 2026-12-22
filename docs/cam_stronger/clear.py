"""CAM-STRONGER: string and cable against the added metal of a shape, every sample of the twin's draw, latch, shot and dry fire.

New surface = the added faces: the pad's face (z -0.6, outside the hub's r 11.05 and the H1 boss's r 8.05) with its two
end arcs; on the string side the blend at the string post's foot and the fill at the pocket's lower end (or, on s3, the
whole floor at z 0.6). Cords: the twin's own
polylines (scratch/clr/tl_shot.json, tl_dry.json: docs/fe/fe1212/clearance/timeline.py), centre line minus the cord
radius (served string 2.845 / 2, cable 2.522 / 2 mm, upper band). For each cord the same distance to today's cam (whole
surface) is given, since both cords lie on the groove walls by design: the pad and the floor are flush with those walls.
Also: the lateral gap of the string to metal standing above the track floor (z > 0.605) round the raised floor, FE-1212's
1.0 mm guideline, for both shapes.

  python docs/cam_stronger/clear.py s7 [timeline folder]
"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_h1_oval.string_clear import R_CAB, R_STR, seg_pts, to_part  # noqa: E402
from docs.cam_stronger.shapes import H1, POST, SHAPES, step_of  # noqa: E402


def surf(step, size=0.12):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(REPO / step))
        gmsh.model.occ.synchronize()
        F = gmsh.model.mesh.field
        f = F.add("Box")
        F.setNumber(f, "VIn", size)
        F.setNumber(f, "VOut", 2.0)
        for k, v in (("XMin", -18), ("XMax", 18), ("YMin", -13), ("YMax", 25), ("ZMin", -0.75), ("ZMax", 1.2)):
            F.setNumber(f, k, v)
        F.setAsBackgroundMesh(f)
        for k in ("Mesh.MeshSizeFromPoints", "Mesh.MeshSizeFromCurvature", "Mesh.MeshSizeExtendFromBoundary"):
            gmsh.option.setNumber(k, 0)
        gmsh.model.mesh.generate(2)
        return gmsh.model.mesh.getNodes()[1].reshape(-1, 3)
    finally:
        gmsh.finalize()


def main():
    shape = sys.argv[1]
    tl = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "scratch/clr"
    T, N = surf(step_of("today")), surf(step_of(shape))
    box = lambda P: (P[:, 2] > -0.75) & (P[:, 2] < 1.25) & (P[:, 1] > -13) & (P[:, 1] < 25)  # noqa: E731
    pad = SHAPES[shape]["pad"]
    x, y, z = N.T
    r, d1, dp = np.hypot(x, y), np.hypot(x - H1[0], y - H1[1]), np.hypot(x - POST[0], y - POST[1])
    out = (r > 11.05) & (d1 > 8.05) & (y > pad["y_end"] - 1.9) & (y < 24) & (x > pad["x_end"] - 1.9) & (x < 1.95) & (z < -0.005) & (z > -0.605)
    far = cKDTree(T).query(N)[0] > 0.1                                       # not on today's surface (points 0.12 mm apart)
    string = far & (z > 0.105) & (z < 0.605) & (x > 0.0) & (r > 7.65) & (dp > 4.02) & (y > -12.0) & (y < 13)
    flat = string
    new = N[out | flat]
    sets = {"new metal, cable side": new[new[:, 2] < 0.02], "new metal, string side": new[new[:, 2] > 0.05],
            "today, cable side z -0.75..0": T[box(T) & (T[:, 2] < 0.02)], "today, string side z 0..0.6": T[box(T) & (T[:, 2] > 0.05) & (T[:, 2] < 0.605)]}
    fl = lambda P: P[(P[:, 0] > -4) & (P[:, 0] < 2.4) & (P[:, 1] > 8) & (P[:, 1] < 17.0) & (P[:, 2] > 0.605) & (P[:, 2] < 1.15)]  # noqa: E731
    sets["raised-floor rounds above z 0.605, today"], sets["raised-floor rounds above z 0.605, new"] = fl(T), fl(N)
    res = dict(shape=shape, label="simulated poses (twin timelines), geometry from the STEPs", n={k: len(v) for k, v in sets.items()}, gaps={})
    trees = {k: cKDTree(v) for k, v in sets.items() if len(v)}
    for tag in ("shot", "dry"):
        D = json.loads((tl / f"tl_{tag}.json").read_text(encoding="utf-8"))
        for i, s in enumerate(D["samples"]):
            pose = s["poses"].get("cam_left")
            if pose is None:
                continue
            for cord, key, rad in (("string", "string_primary_left", R_STR), ("cable", "cable_secondary_left", R_CAB)):
                sh = s["shapes"].get(key)
                if sh is None:
                    continue
                X = to_part(seg_pts(np.array(sh["points_B"])), pose)
                X = X[np.hypot(X[:, 0], X[:, 1]) < 40]
                if not len(X):
                    continue
                for k, t in trees.items():
                    dd, ii = t.query(X)
                    j = int(dd.argmin())
                    g = float(dd[j] - rad)
                    kk = f"{tag} | free {cord} | {k}"
                    if kk not in res["gaps"] or g < res["gaps"][kk]["gap_mm"]:
                        res["gaps"][kk] = dict(gap_mm=round(g, 3), phase=s["phase"], sample=i, cord_pt=X[j].round(3).tolist(), surf_pt=sets[k][ii[j]].round(3).tolist())
        cam = next(x for x in D["parts"] if x["id"] == "cam_left")["geometry_ref"]
        for cord, key, zc, rad in (("string", "primary_local_xy", 0.6 + R_STR, R_STR), ("cable", "secondary_local_xy", -2.1, R_CAB)):
            G = np.array(cam[key], float)
            X = seg_pts(np.c_[G, np.full(len(G), zc)], 0.05)
            for k, t in trees.items():
                dd, ii = t.query(X)
                j = int(dd.argmin())
                res["gaps"][f"{tag} | wrapped {cord} | {k}"] = dict(gap_mm=round(float(dd[j] - rad), 3), cord_pt=X[j].round(3).tolist(), surf_pt=sets[k][ii[j]].round(3).tolist())
    for k, v in sorted(res["gaps"].items()):
        print(k, v)
    (Path(__file__).parent / f"clear_{shape}.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
