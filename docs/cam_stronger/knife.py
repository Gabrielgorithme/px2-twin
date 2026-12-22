"""CAM-STRONGER: knife edges on the new metal of s10. Material angle at every sharp convex edge of a fine surface mesh, in
the pad's box and the post blend's box (edge_wedges.py's ring test fails on the .brep). Under 30 deg = knife edge.
  python docs/cam_stronger/knife.py
"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_stronger.shapes import step_of  # noqa: E402

out = {}
for tag in ("today", "s10"):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(REPO / step_of(tag)))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.4)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 60)
    gmsh.model.mesh.generate(2)
    gmsh.write(str(REPO / "scratch/cs/knife.stl"))
    gmsh.finalize()
    m = trimesh.load(REPO / "scratch/cs/knife.stl")
    ang, conv = np.degrees(m.face_adjacency_angles), m.face_adjacency_convex
    mid = m.vertices[m.face_adjacency_edges].mean(1)
    L = np.linalg.norm(np.diff(m.vertices[m.face_adjacency_edges], axis=1)[:, 0], axis=1)
    ok = m.area_faces[m.face_adjacency].min(1) > 1e-5
    for name, b in (("pad", (-18, 6, 3, 25, -0.75, 0.05)), ("lobe", (-4, 1, 7, 15, 0.55, 2.2)), ("post", (6.5, 13, 3, 13.5, 0.05, 0.65)), ("low_end", (4.5, 11, -12.5, -3.5, 0.05, 0.65))):
        w = ok & (mid[:, 0] > b[0]) & (mid[:, 0] < b[1]) & (mid[:, 1] > b[2]) & (mid[:, 1] < b[3]) & (mid[:, 2] > b[4]) & (mid[:, 2] < b[5])
        mat = 180 - ang[w & conv]
        i = int(np.argmin(mat))
        rec = 180 + ang[w & ~conv]
        j = int(np.argmax(rec))
        out[f"{tag}_{name}"] = dict(smallest_material_angle_deg=round(float(mat[i]), 1), at=mid[w & conv][i].round(3).tolist(),
                                    sharpest_inside_corner_deg=round(float(rec[j]), 1), at_inside=mid[w & ~conv][j].round(3).tolist(),
                                    length_sharp_inside_over_225_mm=round(float(L[w & ~conv][rec > 225].sum()), 2))
print(json.dumps(out, indent=1))
Path(__file__).with_name("knife.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
