"""HANDLE-MILL-PLAN: the final grip halves for the solver -> scratch/mill_plan/up_bone_<side>.brep (about 8 minutes each).
Best of the two plans, one set of numbers:
  from bones_2: the side plates' pocket (0.1 more air, floor round R1.0, the plates' corner run-out moved off the first key slot: web 0.85 -> 1.1)
  from bones_1: the opening from the inside only to |y| 11, and x 4.8, walnut fields flat at the plate face
Left out, they only add or take metal at the screws, hollows and stub foot: seats 10.2, taps 7.8, holes 5.3, hollows 5.0, foot R0.5.
Then both key slots longer towards pin B (reserve.py). Run: python bones.py left right"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "bones_2")]
import gmsh  # noqa: E402
import numpy as np  # noqa: E402
import solids as M  # noqa: E402  bones_2's
from shapely.geometry import Polygon  # noqa: E402

M.NOTCH_X, NOTCH_Y = 4.8, 11.0                                     # at 5.8 the opening's own round left 1.9 mm3 covered; none from 5.2 on (cut.py)
ROOT = HERE.parents[4]
OUT = ROOT / "scratch/mill_plan"
occ, S, Z, U = M.occ, M.S, M.Z, M.U


def fields(side):
    """side views of the deeper middles of the walnut fields (bones_1 reads them from the CAD's walnut), in the solver's frame"""
    import importlib.util
    s = importlib.util.spec_from_file_location("geo1", HERE.parent / "bones_1/geo.py")
    K = importlib.util.module_from_spec(s)
    s.loader.exec_module(K)
    K.WORK = OUT / "mb1"                                            # triangles of the CAD parts as saved on 12-27 (copied from HANDLE-MILL-BONES-1)
    f = lambda p: Polygon(M.O + (c := np.array(p.exterior.coords)[:-1])[:, :1] * M.X + c[:, 1:] * M.Zv)
    return [f(p.buffer(0.3)).simplify(0.03) for p in K.deeper(side)], (K.FIELD_Y - 0.2, K.FACE)


def bone(side):
    old = Z.exact
    Z.exact = lambda g, y0, y1: old(g, M.FLOOR if (y0, y1) == (7.0, 11.0) else y0, y1)
    try:
        b = U.bone(1 if side == "left" else -1)
        q, (y0, y1) = fields(side)
        b = S.fuse(b, *[Z.exact(p, y0, y1) for p in q])
        return S.cut(b, Z.exact(M.notch(), 3.0, NOTCH_Y))
    finally:
        Z.exact = old


def flared(g, front, edge):
    """tool for the longer front end of a slot, with the R1 round along its outer (edge 1) or inner (edge -1) edge, as the slot has it now. front: only up to this u"""
    L = U.L
    yi, yo = U.YI, U.YO
    r = U.D["slot_edge_r"]
    zone = L.rect(front - 6, front, -12, 22)                       # the piece of the slot that is new or was its round front end
    lump = zone.buffer(4).intersection(L.rect(front - 9, front + 3, -14, 24))
    a = S.cut(S.plate(lump, yi, yo), S.plate(g, yi - 1, yo + 1))
    y, line = (yo if edge > 0 else yi), g.exterior
    a = S.soften(a, lambda k, m: k[4] - k[1] < 0.01 and abs(m[1] - y) < 0.01 and line.distance(M.Point(m[0], m[2])) < 0.03, r, "slot's new front edge")
    t = S.cut(S.plate(lump, yi, yo), a)
    return S.both(t, S.plate(zone, yi - 1, yo + 1))


def longer(n):
    """the two slots' longer front ends (reserve.py) cut into the finished half"""
    import reserve as V
    V.apply()
    L = U.L
    f = [OUT / f"_tool{n}{i}.brep" for i in (1, 2)]
    for p, g, front, e in zip(f, (L.key_slot(), L.bar_slot()), (11.2, 21.6), (1, -1)):
        S.begin("tool")
        t = flared(g, front, e)
        occ.synchronize()
        occ.remove([q for q in occ.getEntities(3) if q not in t], recursive=True)
        occ.synchronize()
        gmsh.write(str(p))
        gmsh.finalize()
    S.begin("longer")
    b = [e for e in occ.importShapes(str(OUT / f"base_{n}.brep")) if e[0] == 3]
    return S.cut(b, *[[e for e in occ.importShapes(str(p)) if e[0] == 3] for p in f])


if __name__ == "__main__":                                         # bones.py left right: base_<side>.brep first (minutes), then up_bone_<side>.brep with the longer slots
    OUT.mkdir(parents=True, exist_ok=True)
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or ("left", "right"):
        for name, make in (("base", lambda: bone(n)), ("up_bone", lambda: longer(n))):
            if name == "base" and (OUT / f"base_{n}.brep").exists():
                continue
            if name == "base":
                S.begin(n)
            b = make()
            occ.synchronize()
            v = [occ.getMass(3, e[1]) for e in b]
            k = b[int(np.argmax(v))]
            occ.remove([e for e in occ.getEntities(3) if e != k], recursive=True)
            occ.synchronize()
            print(name, n, "mm3", round(max(v), 1), "pieces", np.round(sorted(v)[::-1], 3)[:5], "faces", len(gmsh.model.getEntities(2)), flush=True)
            gmsh.write(str(OUT / f"{name}_{n}.brep"))
            gmsh.finalize()
