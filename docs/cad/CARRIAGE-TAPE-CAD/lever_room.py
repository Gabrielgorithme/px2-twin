"""CARRIAGE-TAPE-CAD: does the lever's arm come near the plate's new outer 0.10 (|y| 10.00 to 10.10)? In plane, at |y| 10.05 and 10.10.
Carriage plate upright at the rear stop (rear pin B x -183.52, z 6.0) and along the slot; arm turned about its pivot from folded (7.0 deg) to the stop (139.7 deg).
Arm outline: twin mesh of 12-27 (its hub was changed a little on 12-28, BOW-EDITS-CAD); plate: the drawn STEP. Every lever angle is tried with every carriage place, more than can happen."""
import json, math, sys
from pathlib import Path
import numpy as np, trimesh, shapely, gmsh
from shapely.geometry import Polygon
from shapely import affinity
H = Path(__file__).resolve().parent; REPO = H.parents[2]; sys.path[:0] = [str(H)]
from cord import b2c
SC = trimesh.load(str(REPO / "data/meshes/px2_2026-12-27/px2.glb")); names = list(SC.graph.nodes_geometry)
def part(n): t, g = SC.graph[n]; m = SC.geometry[g].copy(); m.apply_transform(t); m.merge_vertices(); return m
def sec(m, y):
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0]); q = Polygon()
    if s is None: return q
    for h in sorted((Polygon(np.asarray(d)[:, [0, 2]]).buffer(0) for d in s.discrete if len(d) > 3), key=lambda p: -p.area): q = q.symmetric_difference(h)
    return q
piv = np.array([-229.8867, -16.7, 6.0])                     # the lever's pivot pin, 3x31.4 Dowel, read from PX2 (Load)
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.occ.importShapes(str(REPO / "scratch/fe_final_L.step")); gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", 1.0); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40); gmsh.model.mesh.generate(2); f = str(REPO / "scratch/plateL.stl"); gmsh.write(f); gmsh.finalize()
P = trimesh.load(f); P.merge_vertices(); P.vertices = b2c(P.vertices); lane = sec(P, 9.9)
arm = part("PlateArm#1"); out = {"label": "simulated (geometry)", "pivot_B": [round(float(piv[0]), 3), round(float(piv[2]), 3)], "rows": {}}
for y in (10.05, 10.10):
    A = sec(arm, y); best = (9e9,)
    for sg in (-1,):                                         # the lever opens downwards: from 7 deg below forward, clockwise seen with x right, z up
        b = (9e9,)
        for x in (-183.52, -170, -150, -120, -80, -40):
            Q = affinity.translate(lane, x, 6.0)
            for a in np.arange(0, 132.8, 1.0):
                d = affinity.rotate(A, sg * a, origin=(piv[0], piv[2])).distance(Q)
                if d < b[0]: b = (round(d, 2), x, float(a + 7))
        out["rows"][f"|y| {y:.2f}, lever opening"] = dict(gap_mm=b[0], rear_pin_x=b[1], lever_deg=b[2])
print(json.dumps(out, indent=1)); (H / "lever_room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
