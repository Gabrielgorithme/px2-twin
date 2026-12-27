"""The two bones for the solver with this task's shape: grip_a/up.py's own bones, with
  1. the side plates' pocket: floor corner R1.0 instead of R0.75 (a stock 4 mm cutter with R1 corners does floor, wall and round), its lower wall 0.2 lower so that the plates keep their air
  2. the notch: from x 3.5 to the front the thin floor of that pocket goes, so the pocket there is open to the inside
Run: python solids.py bone_left bone_right   -> scratch/mill_bones_2/up_bone_<side>.brep"""
import sys
from pathlib import Path

import gmsh
import numpy as np
from shapely import affinity
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "grip_a"))
import up as U  # noqa: E402

S, occ, Z = U.S, U.occ, U.Z
OUT = HERE.parents[4] / "scratch/mill_bones_2"
R, LOWER = 1.0, 0.2
NOTCH_X, END_R = 3.5, 2.05
O, X, Zv = np.array([-288.5754, -30.0]), np.array([0.95106, -0.30902]), np.array([0.30902, 0.95106])     # the bone's own frame in the solver's (HANDLE-CAD-PARTS/compare.py)


def relief(k):
    q = RELIEF(k)
    if k:
        return q
    c = np.array(q.exterior.coords)                                 # its long lower wall
    i = max(range(len(c) - 1), key=lambda i: np.linalg.norm(c[i + 1] - c[i]) if min(c[i][1], c[i + 1][1]) < -24 else 0)
    t = c[i + 1] - c[i]
    n = np.array([-t[1], t[0]]) / np.linalg.norm(t)
    n = -n if n[1] > 0 else n                                       # down, into the metal
    return q.union(affinity.translate(q, *(n * LOWER))).buffer(0.01).simplify(0.004)


RELIEF = U.relief
U.relief, U.FLOOR_R = relief, R


def notch():
    w = Polygon([tuple(O + X * x + Zv * z) for x, z in ((NOTCH_X, -5), (24, -5), (24, 30), (NOTCH_X, 30))])
    g = w.intersection(U.relief(0))
    g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    corner = O + X * NOTCH_X
    r = g.buffer(-END_R, 32).buffer(END_R, 32)                       # the cutter's own round at the rear end; the front stays open past the outline
    keep = Polygon([tuple(O + X * x + Zv * z) for x, z in ((NOTCH_X, -5), (12, -5), (12, 30), (NOTCH_X, 30))])
    return r.union(g.difference(keep)).buffer(0.01).simplify(0.004)


def bone(s):
    return S.cut(U.bone(s), Z.exact(notch(), 3.0, 8.0))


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
