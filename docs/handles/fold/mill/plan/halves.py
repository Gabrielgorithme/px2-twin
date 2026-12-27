"""HANDLE-MILL-PLAN: the final grip halves as exact meshes, cut into the CAD's own triangles -> scratch/mill_plan/bone_<side>.stl (CAD axes of the half: x front, y sideways, z up the grip).
bones_1/geo.py does its own changes (walnut fields flat, hollows, head seats, taps, stub foot), bones_2's side plates' pocket goes in first, the opening is this task's.
`bone(side)` and `wood(side)` in (x, z, |y|) as geo.py; `to_fold(m, side)` puts them in the fold's frame (grip_a/swing.py). Run: python halves.py"""
import importlib.util
import sys
from pathlib import Path

import manifold3d as mf
import numpy as np
import shapely
import trimesh

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import bones as Q  # noqa: E402  first: this task's opening in bones_2's outlines

M, OUT = Q.M, Q.OUT
M.OUT_BY = 1.55                                                    # the pocket's run-out 0.2 farther from the longer key slot: web 0.82 instead of 0.65. The solved solids (bones.py) still have 1.35, less metal
M.relief.cache_clear()
_s = importlib.util.spec_from_file_location("geo1", HERE.parent / "bones_1/geo.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)
K.WORK = OUT / "mb1"
K.ROOM_Y = Q.NOTCH_Y
solid = K.solid
flat = lambda g: shapely.transform(g, lambda p: np.c_[(p - M.O) @ M.X, (p - M.O) @ M.Zv])      # solver's frame -> the half's own side view


def many(g, y0, y1):
    return K.mf.CrossSection([np.array(r.coords)[:-1] for q in getattr(g, "geoms", [g]) for r in (q.exterior, *q.interiors)], mf.FillRule.EvenOdd).extrude(y1 - y0).translate([0, 0, y0])


def pocketed(name):
    """bones_2/newshape.pocket in this frame, without its opening"""
    b = solid(name)
    if "Bone" not in name:
        return b
    L = M.U.L
    old, new = M.RELIEF(0), M.relief(0)
    b += many(flat(old.buffer(0.03).difference(new).intersection(M.box(-345, -40, -300, -20))), 6.95, 9.2) - many(flat(L.key_slot()), 3, 12)
    b -= many(flat(new), M.FLOOR, 11.0)
    p, q, t, n = M.wall()
    far = float(np.dot(M.O + M.X * (M.NOTCH_X + 2) - p, t))
    e = mf.CrossSection([np.array(M.bead_section())], mf.FillRule.NonZero).extrude(far)
    c = lambda v: np.array([v @ M.X, v @ M.Zv])
    n2, t2, p2 = c(n), c(t), c(p - M.O)
    e = e.transform(np.array([[n2[0], 0, t2[0], p2[0]], [n2[1], 0, t2[1], p2[1]], [0, 1, 0, M.FLOOR]], float))
    return b + (e - many(flat(L.bar_slot()), 3, 12))


K.solid, K.lip_cut = pocketed, lambda *a: flat(M.notch())
wood = K.wood


def bone(side):
    import reserve as V
    b = K.bone(side, True)
    keep = V.L.key_slot, V.L.bar_slot, dict(V.D)
    V.apply()
    b -= many(flat(V.L.key_slot()), 3, 9.3) + many(flat(V.L.bar_slot()), 3, 9.3)
    if side == "left":
        b -= many(flat(V.window()), 3, 9.3)
    V.L.key_slot, V.L.bar_slot = keep[:2]
    V.D.clear()
    V.D.update(keep[2])
    V.fresh()
    return max(b.decompose(), key=lambda q: q.volume())


def tri(m, tol=0.004):
    m = m.simplify(tol).to_mesh()
    t = trimesh.Trimesh(np.round(m.vert_properties[:, :3], 4), m.tri_verts, process=False)
    t.merge_vertices(digits_vertex=4)
    return t


def to_fold(m, side):
    s = 1 if side == "left" else -1
    return m.transform(np.array([[M.X[0], M.Zv[0], 0, M.O[0]], [0, 0, s, 0], [M.X[1], M.Zv[1], 0, M.O[1]]], float))


if __name__ == "__main__":
    for s in ("left", "right"):
        a, b = solid("HandleBone" + s.capitalize()), bone(s)
        t = tri(b)
        t.export(OUT / f"bone_{s}.stl")
        print(s, "mm3", round(a.volume()), "->", round(b.volume()), "closed", t.is_watertight, "pieces", [round(q.volume(), 2) for q in K.bone(s, True).decompose()][:5], "wood", round(wood(s).volume()), "wood in metal", round((b ^ wood(s)).volume(), 3), flush=True)
