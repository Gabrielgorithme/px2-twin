"""This task's shape cut into the CAD's own exports of the two halves -> scratch/mill_bones_2/<side>.stl, in the bone's own frame. For the cutter checks (reach.py, hard.py); pocket() is also fold.py's.
Changes 1 to 5 and 7 to 9 of DESIGN.md. Run: python newshape.py"""
from pathlib import Path

import manifold3d as mf
import numpy as np
import shapely
import trimesh
from shapely import affinity
from shapely.geometry import Point, Polygon

import solids as M
from grip_a import L

ROOT = Path(__file__).resolve().parents[5]
OUT = ROOT / "scratch/mill_bones_2"
CAD = {"right": "HandleBoneRight.STL", "left": "HandleBoneLeft.stl"}
IN_FE = np.array([[M.X[0], 0, M.Zv[0], M.O[0]], [0, 1, 0, 0], [M.X[1], 0, M.Zv[1], M.O[1]]])      # the bone's own frame -> the solver's


def prism(g, y0, y1, s):
    """side-view outline g between |y| y0 and y1 on side s"""
    cs = mf.CrossSection([np.array(r.coords)[:-1] for q in getattr(g, "geoms", [g]) for r in (q.exterior, *q.interiors)], mf.FillRule.EvenOdd)
    m = cs.extrude(y1 - y0)                                          # (x, z, up) -> (x, y, z)
    return m.transform(np.array([[1, 0, 0, 0], [0, 0, s, s * y0], [0, 1, 0, 0]], float))


def pocket(b, s):
    """as drawn -> new shape. The old run-out by the first key slot is filled first: it lies elsewhere now"""
    old, new = M.RELIEF(0), M.relief(0)
    fill = old.buffer(0.03).difference(new).intersection(M.box(-345, -40, -300, -20))
    b += prism(fill, 6.95, 9.2, s) - prism(L.key_slot(), 3, 12, s)
    b -= prism(new, M.FLOOR, 11.0, s)
    p, q, t, n = M.wall()
    far = float(np.dot(M.O + M.X * (M.NOTCH_X + 2) - p, t))
    bead = mf.CrossSection([np.array(M.bead_section())], mf.FillRule.NonZero).extrude(far)
    b += bead.transform(np.array([[n[0], 0, t[0], p[0]], [0, s, 0, s * M.FLOOR], [n[1], 0, t[1], p[1]]], float)) - prism(L.bar_slot(), 3, 12, s)
    return b - prism(M.notch(), 3.0, 13.0, s)


def level(m, h, s):
    """section at |y| h, side view of the frame m is in"""
    p = m.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, s, 0, 0]], float)).slice(h).to_polygons()
    q = [Polygon(r).buffer(0) for r in p]
    out = q and max(q, key=lambda g: g.area)
    return out, [g for g in q if g is not out]


def void(m, h, s, at):
    """the pocket at level h that holds the point `at`"""
    v = [g for g in level(m, h, s)[1] if g.contains(Point(at))]
    return min(v, key=lambda g: g.area)


def rest(b, s):
    """in the bone's own frame: beds' ends and corners, toe hollow, screws"""
    for at in ((6, -60), (29, -60)):
        old = void(b, 7.7, s, at)
        b += prism(old.buffer(0.05).difference(old.buffer(-2.1, 32).buffer(2.1, 32)), 6.15, 9.2, s)
    toe = void(b, 7.0, s, (20, -105))
    b += prism(toe.buffer(0.05).difference(affinity.translate(toe, 1, 0).union(toe.intersection(shapely.box(16, -130, 60, -90)))), 4.2, 10.05, s)
    for c in ((19, -30), (18, -56), (18, -90)):
        b -= prism(Point(c).buffer(2.65, 48), 4.0, 9.25, s) if s > 0 else prism(Point(c).buffer(2.1, 48), 4.0, 12.2, s)
    return b


def make(side):
    s = 1 if side == "left" else -1
    t = trimesh.load(ROOT / "scratch/cad" / CAD[side])
    t.merge_vertices()
    b = mf.Manifold(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
    assert abs(b.volume() - abs(t.volume)) < 5, (b.status(), b.volume())
    inv = np.linalg.inv(np.vstack([IN_FE, [0, 0, 0, 1]]))[:3]
    n = rest(pocket(b.transform(IN_FE), s).transform(inv), s)
    n = max(n.decompose(), key=lambda q: q.volume())
    m = n.simplify(0.004).to_mesh()                                 # no slivers: the checkers need a clean mesh
    q = trimesh.Trimesh(np.round(m.vert_properties[:, :3], 3), m.tri_verts, process=False)      # rounded first, or the STL's own rounding opens it
    q.merge_vertices(digits_vertex=3)
    assert abs(abs(q.volume) - n.volume()) < 5
    q.export(OUT / f"{side}.stl")
    print(side, "mm3", round(b.volume()), "->", round(n.volume()), "closed" if q.is_watertight else "hairline gaps", flush=True)


if __name__ == "__main__":
    for q in ("right", "left"):
        make(q)
