"""HANDLE-MILL-BONES-1: the two bones as height maps lying together in one plate, seen by the cutter from the inside (set-up 1) and from the outside (set-up 2).
CAD side: the triangles HANDLE-CAD-PARTS made of the saved parts (STEP, gmsh), copied to scratch/mb1/stl. |y| is measured from the bow's middle plane on both sides, as in bone.py: inside face 4.2, plate face 9.2.
Plate view: (u, v) = the plate seen from the inside faces; the outside view is the same map mirrored, distances are equal, so everything stays in (u, v)."""
from pathlib import Path

import manifold3d as mf
import numpy as np
import shapely
import shapely.affinity
import trimesh
from shapely.geometry import Point, Polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = ROOT / "scratch/mb1"
G = 0.2                                                            # mm, cell of the height maps
IN, FACE = 4.2, 9.2                                                # |y| of inside face and plate face
SKIM, PLATE = 0.4, 20.0                                            # taken off the inside of the bought plate
RAW = IN + PLATE - SKIM                                            # |y| of the plate's other face, never faced as a whole
SIZE = (240.0, 120.0)                                              # plate
EDGE_A, EDGE_D = 24.8, 2.2                                         # PlateEdge_A (from the vertical 114.8) and PlateEdge_D of bone.py: lower edge of the side plates
REAR_X, CORNER_R, CORNER_Z = 5.8, 1.5, 6.9                          # a new small sketch on the inside face: opens the side plates' room under the top lip to the inside, runs into Cut_PlateCorner at x 19
ROOM_Y = 11.0                                                      # its depth, the room's own outer face; Cut_PlateCorner goes to 13, which would thin the neck of the stub behind the lever pocket (left)
SCREWS = ((19, -30), (18, -56), (18, -90))                         # clamp screws M5x20, low head
SEAT_Y, TAP_Y, SCREW_D = 10.2, 12.0, 5.3                            # floor of the head seats (9.2 in the CAD), bottom of the tap holes (11.2), screw holes left (5.0): 5.6 of the 6.6 past the spacer stay in the thread and the end is 2.2 off the bottom
HOLLOW_Y = 9.2                                                     # floor of the hollows (10.0 in the CAD); the upper one goes
SLOT1_R = 2.7                                                      # rear upper corner of the first bar's slot (2.0 in the CAD): thicker wall to the side plates' room, the key as drawn still clears
STUB_R = 0.5                                                       # round where the stub behind the lever pocket stands on the plate face: what the floor cutter leaves
PB, KEY_A = (-36.73, -15.83), 6.0                                  # pin B, the key's line
FIELD_Y = 6.2                                                      # floor of the walnut fields' deeper middles in the CAD: they go, the fields are flat at FACE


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


def lip_cut(rear=REAR_X, r=CORNER_R, zc=CORNER_Z):
    """side view of the room opened to the inside: from the rear wall to Cut_PlateCorner, down to the side plates' edge"""
    c = Point(rear + r, zc)
    p = Polygon([(rear, zc), (rear + r, zc), (rear + r, edge_z(rear + r)), (21.0, edge_z(21.0)), (21.0, 32.0), (rear, 32.0)]).union(c.buffer(r, 64))
    return p.buffer(1.3, 32).buffer(-1.3, 32)                      # Lip_R 1.3 where the dip runs out into the edge


def prism(p, y0, y1):
    return mf.CrossSection([np.array(shapely.geometry.polygon.orient(p).exterior.coords)[:-1]]).extrude(y1 - y0).translate([0, 0, y0])


def deeper(side):
    """side view of the two deeper middles, read from the walnut that fills them"""
    return [Polygon(p) for p in solid("HandleWood" + side.capitalize()).slice(7.7).to_polygons() if Polygon(p).area > 50]


def disc(p, d, y0, y1):
    return prism(Point(p).buffer(d / 2, 64), y0, y1)


def hollows(M):
    """side views of the three hollows, top to bottom"""
    r = [Polygon(p) for p in M.slice(9.6).to_polygons()]
    r = [p for p in r if 60 < p.area < 700 and any(p.contains(Point(q)) for q in ((18.5, -43), (18, -73), (22, -107)))]
    return sorted(r, key=lambda p: -p.centroid.y)


def slot_corner(r=SLOT1_R):
    """what a larger radius leaves standing in the slot's rear upper corner"""
    u, v = 8.7, 3.55
    p = shapely.box(u - .3, v - r, u + r, v + .3).difference(Point(u + r, v - r).buffer(r, 64)).difference(shapely.box(u + r - .01, v - 9, u + 9, v + 9))
    c, q = np.cos(np.radians(KEY_A)), np.sin(np.radians(KEY_A))
    return shapely.affinity.affine_transform(p, [c, -q, q, c, *PB])


def stub_root(M, r=STUB_R, n=10):
    """round at the foot of the stub behind the lever pocket (left)"""
    q = max((Polygon(p) for p in M.slice(9.8).to_polygons() if Polygon(p).intersects(shapely.box(7, 5, 12, 8)) and Polygon(p).area < 400), key=lambda p: p.area)
    below = Polygon([(7.6, -5), (30, -5), (30, edge_z(30)), (7.6, edge_z(7.6))])      # on the lever's side only: walnut behind it, the side plates' room above
    out = mf.Manifold()
    for i in range(n):
        h = r * i / n
        out = out + prism(q.buffer(r - np.sqrt(r * r - (r - h) ** 2) + 1e-3, 16).intersection(below), FACE + h - .02, FACE + r * (i + 1) / n)
    return out


def bone(side, new=True):
    M = solid("HandleBone" + side.capitalize())
    if not new:
        return M
    H = hollows(M)
    assert len(H) == 3, [p.area for p in H]
    M = M + prism(H[0].buffer(.1), IN, 10.1)
    for p in H[1:]:
        M = M + prism(p.buffer(.1), HOLLOW_Y, 10.1)
    for p in deeper(side):
        M = M + prism(p.buffer(0.3), FIELD_Y - 0.2, FACE)
    M = M + prism(slot_corner(), IN, FACE)
    if side == "left":
        M = M + stub_root(M)
        for p in SCREWS:
            M = (M + disc(p, 9.2, FACE - .1, SEAT_Y)) - disc(p, SCREW_D, 0, SEAT_Y + 1)
    else:
        for p in SCREWS:
            M = M - disc(p, 4.2, IN - 1, TAP_Y)
    return M - prism(lip_cut(), 0.0, ROOM_Y)


def wood(side, new=True):
    """the two walnut pieces of a side, their underside flat at the plate face"""
    M = solid("HandleWood" + side.capitalize())
    return M.trim_by_plane([0, 0, 1], FACE) if new else M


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
