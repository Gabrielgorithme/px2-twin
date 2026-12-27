"""The two bones for the solver with this task's shape: grip_a/up.py's own bones, with
  1. the side plates' pocket made for one stock cutter, 4 mm with R1.0 corners: 0.6 of air round the plates instead of 0.5 (lower wall and floor 0.1 farther), floor corner R1.0 instead of R0.75,
     and the run-out for the plates' sharp corner is R2 and goes straight up the grip, away from the first key slot: it left a 0.85 mm web there (0.44 with the slot's R1 edge)
  2. the cut for the side plates' front corner (Cut_PlateCorner, all layers up to |y| 13) starts at x 3.5 instead of 19: the pocket's thin floor under the band goes, and the pocket there is open to the inside
Run: python solids.py bone_left bone_right   -> scratch/mill_bones_2/up_bone_<side>.brep (8 minutes each)"""
import sys
from functools import lru_cache
from pathlib import Path

import gmsh
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "grip_a"))
import up as U  # noqa: E402

S, occ, Z = U.S, U.occ, U.Z
OUT = HERE.parents[4] / "scratch/mill_bones_2"
AIRP, R, FLOOR, CUT_R, OUT_BY = 0.6, 1.0, 6.9, 2.0, 1.35                # air round the plates; floor corner; floor |y|; cutter; from the plates' sharp corner to the middle of the run-out
NOTCH_X, END_R = 3.5, 2.05
O, X, Zv = np.array([-288.5754, -30.0]), np.array([0.95106, -0.30902]), np.array([0.30902, 0.95106])     # the bone's own frame in the solver's (HANDLE-CAD-PARTS/compare.py)
RELIEF = U.relief


@lru_cache(2)
def relief(k):
    """up.relief(0) again with this task's sizes"""
    if k:
        return RELIEF(k)
    L, I = U.L, U.I
    p, steps = I.side_plates()[0][0], np.linspace(0, .12, 49)
    q = unary_union([L.on_handle(p, s).buffer(AIRP, 16) for s in steps]).buffer(0.01)
    q = q.union(affinity.translate(q, 0, 6)).buffer(2.0, 32).buffer(-2.0, 32).intersection(box(-345, -40, -230, -15))
    q = q.buffer(-CUT_R, 32).buffer(CUT_R, 32)
    c = Point(min(p.exterior.coords, key=lambda v: v[1]))
    way = np.array([L.on_handle(c, t).coords[0] for t in steps]) + OUT_BY * Zv
    q = q.union(LineString(way).buffer(CUT_R, 32).intersection(box(-345, -40, -300, -21))).buffer(1.2, 32).buffer(-1.2, 32)
    return q.simplify(0.004)


def wall():
    """the pocket's long lower wall, rear to front: two points, direction, the way out of the metal"""
    c = np.array(relief(0).exterior.coords)
    i = max(range(len(c) - 1), key=lambda i: np.linalg.norm(c[i + 1] - c[i]) if min(c[i][1], c[i + 1][1]) < -24 else 0)
    a, b = sorted(c[i:i + 2].tolist())
    a, b = np.array(a), np.array(b)
    t = (b - a) / np.linalg.norm(b - a)
    return a + 0.3 * t, b, t, np.array([-t[1], t[0]])


def bead_section():
    t = np.radians(np.linspace(0, 90, 13))
    return [(-0.1, -0.1), (R, -0.1), *zip(R - R * np.sin(t), R - R * np.cos(t)), (-0.1, R)]


def floor_bead(s=1):
    """called by up.bone after its cuts (floor at 7.0): takes the floor to FLOOR, then lays the round"""
    a, b, t, n = wall()
    b = a + t * np.dot(O + X * (NOTCH_X + 2) - a, t)
    sec = bead_section()
    p = [occ.addPoint(a[0] + n[0] * u, s * (FLOOR + y), a[1] + n[1] * u) for u, y in sec]
    arc = occ.addCircleArc(p[2], occ.addPoint(a[0] + n[0] * R, s * (FLOOR + R), a[1] + n[1] * R), p[-2])
    k = [occ.addLine(p[0], p[1]), occ.addLine(p[1], p[2]), arc, occ.addLine(p[-2], p[-1]), occ.addLine(p[-1], p[0])]
    v = b - a
    q = [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(k)]))], v[0], 0, v[1]) if e[0] == 3]
    return S.cut(q, S.plate(U.L.bar_slot(), 3, 12))


U.relief, U.floor_bead = relief, floor_bead


def notch():
    w = Polygon([tuple(O + X * x + Zv * z) for x, z in ((NOTCH_X, -5), (24, -5), (24, 30), (NOTCH_X, 30))])
    g = w.intersection(U.relief(0))
    g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    corner = O + X * NOTCH_X
    r = g.buffer(-END_R, 32).buffer(END_R, 32)                       # the cutter's own round at the rear end; the front stays open past the outline
    keep = Polygon([tuple(O + X * x + Zv * z) for x, z in ((NOTCH_X, -5), (12, -5), (12, 30), (NOTCH_X, 30))])
    return r.union(g.difference(keep)).buffer(0.01).simplify(0.004)


def bone(s):
    old = Z.exact
    Z.exact = lambda g, y0, y1: old(g, FLOOR if (y0, y1) == (7.0, 11.0) else y0, y1)      # the pocket's cut in up.bone, to the new floor
    try:
        return S.cut(U.bone(s), Z.exact(notch(), 3.0, 13.0))
    finally:
        Z.exact = old


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[1:]:
        S.begin(n)
        b = bone(1 if n.endswith("left") else -1)
        occ.synchronize()
        v = [occ.getMass(3, e[1]) for e in b]
        k = b[int(np.argmax(v))]
        occ.remove([e for e in occ.getEntities(3) if e != k], recursive=True)
        occ.synchronize()
        print(n, "mm3", round(max(v), 1), "pieces", np.round(sorted(v)[::-1], 3)[:5], "faces", len(gmsh.model.getEntities(2)), flush=True)
        gmsh.write(str(OUT / f"up_{n}.brep"))
        gmsh.write(str(OUT / f"up_{n}.step"))
        gmsh.finalize()
