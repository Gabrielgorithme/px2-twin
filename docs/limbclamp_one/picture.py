"""LIMBCLAMP-ONE: one picture, the clamp now beside the one-piece clamp. python -m docs.limbclamp_one.picture"""
from __future__ import annotations

import json

import gmsh
import numpy as np
import pyvista as pv
import trimesh

from docs.limbclamp_one.clamp import HERE, REPO

OUT = REPO / "docs/cards/LIMBCLAMP-ONE_old_new.png"


def main():
    stl = REPO / "scratch/lc1/new.stl"
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(HERE / "clamp_new.step"))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.8)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40)
    gmsh.model.mesh.generate(2)
    gmsh.write(str(stl))
    gmsh.finalize()
    glb = sorted((REPO / "data/meshes").glob("px2_2026-12-*/px2.glb"))[-1]
    s = trimesh.load(str(glb))
    t = np.array(json.loads((REPO / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]["LimbClamp"]["instances"][0]["transform"], float)
    R, o = t[:9].reshape(3, 3), t[9:12]

    def get(n):
        T, g = s.graph[n]
        m = s.geometry[g].copy()
        m.apply_transform(T)
        m.vertices = (m.vertices - o) @ R.T
        return pv.wrap(m)

    def add(p, m, c):
        m = m.clean()
        p.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, feature_angle=30)
        p.add_mesh(m.extract_feature_edges(28, boundary_edges=False), color="k", line_width=2)

    import shapely.geometry as g
    m = trimesh.creation.extrude_polygon(g.LineString([(-12.5, 0), (12.5, 0)]).buffer(2.5, quad_segs=24), 22)
    v = m.vertices.copy()
    m.vertices = np.c_[v[:, 2] + 26, v[:, 1], v[:, 0]]
    m.fix_normals()
    limb = pv.wrap(m)
    p = pv.Plotter(shape=(1, 2), window_size=(1300, 700), off_screen=True, border=False)
    p.set_background("white")
    cam = [(80, 42, 62), (12, -1, 3), (0, 1, 0)]
    p.subplot(0, 0)
    add(p, get("LimbClamp#1"), "#9fb8d3")
    add(p, get("LimbClampSpacer#1"), "#444444")
    for n in ("M4x14#5", "M4x14#6", "M4 Nut#1", "M4 Nut#2", "M4 Washer#1", "M4 Washer#2"):
        add(p, get(n), "#d08a4a")
    add(p, limb, "#d8c27a")
    p.add_text("Now: 8 pieces, 20.3 g", font_size=16, color="k")
    p.add_text("black: plastic block, held by 2 screws", position="lower_left", font_size=11, color="k")
    p.camera_position = cam
    p.camera.zoom(0.95)
    p.subplot(0, 1)
    add(p, pv.read(str(stl)), "#9fb8d3")
    add(p, limb, "#d8c27a")
    p.add_text("New: 1 piece, 12.1 g", font_size=16, color="k")
    p.add_text("yellow: the limb, slides in as today", position="lower_left", font_size=11, color="k")
    p.camera_position = cam
    p.camera.zoom(0.95)
    try:
        p.screenshot(str(OUT))
    finally:
        p.close()


if __name__ == "__main__":
    main()
