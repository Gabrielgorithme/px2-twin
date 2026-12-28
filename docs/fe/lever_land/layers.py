"""LEVER-LAND: the flat (plane-stress) layers of one side of the body, meshed from the CAD's own solids. Frame B, x forward, z up, mm.

Mid plate: docs/cad/LEVER-MAGNET/solids/MidPlateV2_2026-12-26.brep (his file 3ff41b6cce14). Outer plate: the 12-25 CAD read's STEP
(his file 68751e4c650e of 12-24, unchanged in the 12-27 read). Front block and spacer: outlines cut from the twin's 12-27 mesh set (or 12-25: same)."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MID = REPO / "docs/cad/LEVER-MAGNET/solids/MidPlateV2_2026-12-26.brep"
OUT = REPO / "docs/fe/inputs/SliderBody_OutPlateV2_frameB_2026-12-25.step"
PINS = ((10.29, 18.0), (9.5, 0.99))


def section(gmsh, path, y, edit=None):
    """cut the solid at height y; returns the surface tags of the section (in the model, alone)"""
    occ = gmsh.model.occ
    v = [q for q in occ.importShapes(str(path)) if q[0] == 3]
    occ.synchronize()
    if edit:
        v = edit(gmsh, v)
        occ.synchronize()
    r = occ.addRectangle(-300, -60, 0, 360, 120)
    occ.rotate([(2, r)], 0, 0, 0, 1, 0, 0, np.pi / 2)
    occ.translate([(2, r)], 0, y, 0)
    o, _ = occ.intersect([(2, r)], v, removeObject=True, removeTool=True)
    occ.synchronize()
    return [t for d, t in o if d == 2]


def loops(part, y):
    """the outline of a part of the twin at height y, as closed loops, the outer one first"""
    import trimesh
    from shapely.geometry import Polygon
    s = trimesh.load(REPO / "data/meshes/px2_2026-12-25/px2.glb")
    t, g = s.graph[part]
    m = s.geometry[g].copy()
    m.apply_transform(t)
    q = [Polygon(d[:, [0, 2]]).simplify(0.01) for d in m.section([0, 1, 0], [0, y, 0]).discrete]
    return [np.array(p.exterior.coords)[:-1] for p in sorted(q, key=lambda p: -p.area)]


def mesh(path, y, h=1.6, fine=0.35, edit=None):
    """6-node triangles: nodes (n, 2) in x, z; triangles (m, 6). Fine round the front slots and the touch."""
    import gmsh
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    if isinstance(path, (str, Path)):
        section(gmsh, path, y, edit)
    else:                                                                    # closed loops of (x, z), the outer one first
        occ = gmsh.model.occ
        w = []
        for q in path:
            p = [occ.addPoint(a, y, b) for a, b in q]
            w.append(occ.addCurveLoop([occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]))
        occ.addPlaneSurface(w)
        occ.synchronize()
    f = gmsh.model.mesh.field
    e = [f.add("MathEval") for _ in range(2)]
    f.setString(e[0], "F", f"{fine}+0.12*Max(0,Sqrt((x+6)^2+(z-1)^2)-13)")
    f.setString(e[1], "F", f"{fine}+0.12*Max(0,Abs(x+186)-3)")
    m = f.add("Min")
    f.setNumbers(m, "FieldsList", e)
    f.setAsBackgroundMesh(m)
    for k in ("MeshSizeFromPoints", "MeshSizeExtendFromBoundary"):
        gmsh.option.setNumber("Mesh." + k, 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24 if isinstance(path, (str, Path)) else 0)
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.model.mesh.generate(2)
    gmsh.model.mesh.setOrder(2)
    tag, X, _ = gmsh.model.mesh.getNodes()
    X = X.reshape(-1, 3)
    _, tri = gmsh.model.mesh.getElementsByType(9)
    gmsh.finalize()
    at = np.zeros(int(tag.max()) + 1, int)
    at[tag.astype(int)] = np.arange(len(tag))
    tri = at[tri.astype(int)].reshape(-1, 6)
    use = np.unique(tri)
    new = np.full(len(X), -1)
    new[use] = np.arange(len(use))
    return X[use][:, [0, 2]], new[tri]
