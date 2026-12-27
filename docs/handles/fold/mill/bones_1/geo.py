"""HANDLE-MILL-BONES-1: the two bones as height maps lying together in one plate, seen by the cutter from the inside (set-up 1) and from the outside (set-up 2).
CAD side: the triangles HANDLE-CAD-PARTS made of the saved parts (STEP, gmsh), copied to scratch/mb1/stl. |y| is measured from the bow's middle plane on both sides, as in bone.py: inside face 4.2, plate face 9.2.
Plate view: (u, v) = the plate seen from the inside faces; the outside view is the same map mirrored, distances are equal, so everything stays in (u, v)."""
from pathlib import Path

import manifold3d as mf
import numpy as np
import shapely
import trimesh
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = ROOT / "scratch/mb1"
G = 0.2                                                            # mm, cell of the height maps
IN, FACE = 4.2, 9.2                                                # |y| of inside face and plate face
SKIM, PLATE = 0.4, 20.0                                            # taken off the inside of the bought plate
RAW = IN + PLATE - SKIM                                            # |y| of the plate's other face, never faced as a whole
SIZE = (240.0, 120.0)                                              # plate
EDGE_A, EDGE_D = 24.8, 2.2                                         # PlateEdge_A (from the vertical 114.8) and PlateEdge_D of bone.py: lower edge of the side plates
NEW_REAR_X = 4.0                                                   # rear end of the room opened to the inside, x of the part; its front end runs into Cut_PlateCorner at 19
LIP_Y = 11.0                                                       # it stops where Cut_PlatePocket stops, so the lip outside keeps its thickness (the solves took 13: more metal gone)


def solid(name):
    """closed solid in (x, z, |y|)"""
    f = next(g for g in (WORK / "stl").iterdir() if g.stem.lower() == name.lower())
    m = trimesh.load(f)
    m.merge_vertices()
    s = -1 if "Right" in name else 1
    M = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
    assert M.status() == mf.Error.NoError
    return M.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, s, 0, 0]], float))


def edge_z(x):
    return EDGE_D / np.cos(np.radians(EDGE_A)) + x * np.tan(np.radians(EDGE_A))


def lip_cut(rear=NEW_REAR_X, r=1.5):
    """side view of the room opened to the inside: from `rear` to Cut_PlateCorner, down to the side plates' edge, rear corner R1.5"""
    p = Polygon([(rear, edge_z(rear)), (21.0, edge_z(21.0)), (21.0, 32.0), (rear, 32.0)])
    p = p.buffer(-r, 32).buffer(r, 32).union(Polygon([(rear + 4, edge_z(rear + 4)), (21, edge_z(21)), (21, 32), (rear + 4, 32)]))
    return p


def prism(p, y0, y1):
    return mf.CrossSection([np.array(shapely.geometry.polygon.orient(p).exterior.coords)[:-1]]).extrude(y1 - y0).translate([0, 0, y0])


def bone(side, new=True):
    M = solid("HandleBone" + side.capitalize())
    return M - prism(lip_cut(), 0.0, LIP_Y) if new else M


def heights(M, x0, y0, nx, ny, g=G):
    """top height of the solid over each cell centre, -inf where there is none"""
    m = M.to_mesh()
    v, f = np.asarray(m.vert_properties, float)[:, :3], np.asarray(m.tri_verts)
    t = v[f]
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    nz = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    k = nz > 1e-9
    a, b, c, nz = a[k], b[k], c[k], nz[k]
    H = np.full((ny, nx), -np.inf)
    q = np.stack([a, b, c])[..., :2]
    lo = np.ceil((q.min(0) - [x0, y0]) / g - 0.5 - 1e-6).astype(int)
    hi = np.floor((q.max(0) - [x0, y0]) / g - 0.5 + 1e-6).astype(int)
    n = np.maximum(hi - lo + 1, 0)
    size = n.max(1)
    for s0, s1 in [(1, 2), (3, 4), (5, 8), (9, 16), (17, 32), (33, 64), (65, 10000)]:
        w = np.nonzero((size >= s0) & (size <= s1) & (n.min(1) > 0))[0]
        if not len(w):
            continue
        s = int(size[w].max())
        step = max(1, int(4e6 // (s * s)))
        jj, ii = np.meshgrid(np.arange(s), np.arange(s), indexing="ij")
        for i in range(0, len(w), step):
            e = w[i:i + step]
            X, Y = lo[e, 0][:, None, None] + ii, lo[e, 1][:, None, None] + jj
            px, py = x0 + (X + .5) * g, y0 + (Y + .5) * g
            A, B, C, N = a[e][:, None, None], b[e][:, None, None], c[e][:, None, None], nz[e][:, None, None]
            l2 = ((B[..., 0] - A[..., 0]) * (py - A[..., 1]) - (B[..., 1] - A[..., 1]) * (px - A[..., 0])) / N
            l1 = ((C[..., 1] - A[..., 1]) * (px - A[..., 0]) - (C[..., 0] - A[..., 0]) * (py - A[..., 1])) / N
            z = A[..., 2] + l1 * (B[..., 2] - A[..., 2]) + l2 * (C[..., 2] - A[..., 2])
            ok = (l1 >= -1e-7) & (l2 >= -1e-7) & (l1 + l2 <= 1 + 1e-7) & (X >= 0) & (Y >= 0) & (X < nx) & (Y < ny)
            np.maximum.at(H, (Y[ok], X[ok]), z[ok])
    return H


def outline(M):
    p = Polygon(max((Polygon(q) for q in M.project().to_polygons()), key=lambda q: q.area).exterior).buffer(0)
    return p if p.geom_type == "Polygon" else max(p.geoms, key=lambda q: q.area)
