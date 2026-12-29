"""Old against new, from the STEPs of the files before and after the save: python docs/cad/OTHER-EDGES-CAD/picture.py <folder of the old STEPs> -> old_new.png"""
import sys
from pathlib import Path

import gmsh
import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
OLD = Path(sys.argv[1])

pv.OFF_SCREEN = True
ROWS = [("PlateSliderV3", "Carriage side plate:\nround front corner", (0.15, 0.0, -1), (0, -1, 0), (-23.0, 0.5, 0)),
        ("FrontSpacer", "Front spacer:\nround notch again", (0.35, -0.25, 1), (-1, 0, 0), (-9.8, 246.7, 3)),
        ("TriggerLeft", "Trigger halves: smooth front corner,\nbevelled back edge", (-0.35, 0.05, 1), (0, -1, 0), (2.4, 17.0, 0))]


def mesh(f):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(f))
    gmsh.model.occ.synchronize()
    for k, v in (("MeshSizeMax", 3.0), ("MeshSizeMin", 0.05), ("MeshSizeFromCurvature", 36), ("MeshSizeExtendFromBoundary", 0)):
        gmsh.option.setNumber("Mesh." + k, v)
    gmsh.model.mesh.generate(2)
    out = []
    for _, s in gmsh.model.getEntities(2):                               # one piece per face: sharp edges stay sharp
        t, X, _ = gmsh.model.mesh.getNodes(2, s, includeBoundary=True)
        ix = {int(a): i for i, a in enumerate(t)}
        F = np.array([ix[int(a)] for a in gmsh.model.mesh.getElementsByType(2, s)[1]]).reshape(-1, 3)
        out.append(pv.PolyData(X.reshape(-1, 3), np.c_[np.full(len(F), 3), F].ravel()))
    gmsh.finalize()
    m = out[0].append_polydata(*out[1:])
    m = m.clean(tolerance=1e-4, absolute=True)
    return m.compute_normals(split_vertices=True, feature_angle=20), m.extract_feature_edges(20, boundary_edges=False, non_manifold_edges=False)


p = pv.Plotter(shape=(3, 2), window_size=(1200, 1650), border=False)
p.set_background("white")
for i, (part, text, view, up, at) in enumerate(ROWS):
    a, b = mesh(OLD / f"{part}.step"), mesh(HERE / f"{part}.step")
    for j, (m, lines) in enumerate((a, b)):
        p.subplot(i, j)
        p.add_mesh(m, color="#b9bec6", smooth_shading=True, specular=0.2)
        p.add_mesh(lines, color="#30343a", line_width=1.5)
        d = np.array(view, float) / np.linalg.norm(view)
        for q, r in [(at, 3.0 if part == "TriggerLeft" else 5.0)] + ([((-13.4, 15.8, 0), 10.0)] if part == "TriggerLeft" else []):
            p.add_mesh(pv.Disc(center=np.array(q) + 12 * d, inner=r - .15, outer=r + .15, normal=d, c_res=90), color="#d1495b", lighting=False)
        p.enable_parallel_projection()
        p.view_vector(view, up)
        p.camera.zoom(1.15)
        p.add_text(("Old" if j == 0 else "New") + (": " + text if j else ""), font_size=12, color="black", position="upper_left")
p.screenshot(str(HERE / "old_new.png"))
p.close()
