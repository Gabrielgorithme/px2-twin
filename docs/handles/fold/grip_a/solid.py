"""HANDLE-GRIP: the picked grip's bones as clean solids for the stress solves (OpenCASCADE through gmsh). Same shape functions as grip_p.py's meshes.

cad_p.py's STEP can't be meshed: its pocket walls are cut twice from polygons that differ by 0.01 mm, which leaves some 80 faces thinner than 0.01 mm. Here the
stacked pockets share their walls exactly (2D first, then the plates), and the metal above and below y 9.2 comes out of one cut of the loft.
Left out: the butt's edge round, the knurl and the 0.7 mm line between metal and wood. Also the slots' edge rounds are today's (bodies.py).
Run: python solid.py [bone|body] left|right   -> scratch/handle_grip/solids/fe_<side>.brep, fe_body_<side>.brep
"""
import sys

import gmsh
import numpy as np
import shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import grip_p as P
import cad_p as C
import bodies as S
from grip_a import D, L, YI, YO, ZT
from bodies import both, cut, cyl, fuse, occ

TIDY, AREA = 0.03, 0.12                                          # mm off the curve; the same for shared walls, as the root of the triangle left out
vol = lambda b: sum(occ.getMass(3, e[1]) for e in b)


def exact(g, y0, y1):
    """plates with straight facets through the polygon's own points, so that two plates of one plan share their walls (S.plate fits arcs, each time others)"""
    out = []
    for q in P.geoms(g):
        if q.area < 0.05:
            continue
        loops = []
        for r in (q.exterior, *q.interiors):
            pt = [occ.addPoint(x, y0, z) for x, z in np.array(shapely.remove_repeated_points(r, 0.01).coords)[:-1]]
            loops.append(occ.addCurveLoop([occ.addLine(pt[i], pt[(i + 1) % len(pt)]) for i in range(len(pt))]))
        out += [e for e in occ.extrude([(2, occ.addPlaneSurface(loops))], 0, y1 - y0, 0) if e[0] == 3]
    return out


def stack(big, small, least=0.2):
    """small inside big, sharing big's edge exactly wherever they are closer than about `least`: (small, whole)"""
    ledge = P.opened(big.difference(small), least)
    ledge = unary_union([g for g in P.geoms(ledge) if g.area > 0.3])
    inner = unary_union([g for g in P.geoms(big.difference(ledge)) if g.area > 1])
    a = [q for q in (*P.geoms(inner), *P.geoms(big.difference(inner))) if q.area > 1e-6]
    t = shapely.coverage_simplify(a, AREA)
    return unary_union(list(t[:len(P.geoms(inner))])), unary_union(list(t))


def pockets(s):
    """(deep plan, whole plan) of the outer wood, side view in B"""
    w = unary_union(P.wood_plan(s)).intersection(P.edge().buffer(3).simplify(0.5))
    d, w = stack(w, unary_union(P.deep_plan(s)))
    return P.to_xz(d), P.to_xz(w)


def hollows():
    (g0, y0), (g1, y1) = P.hollows()
    a = unary_union(g0)
    d, w = stack(a, unary_union(g1).intersection(a))
    return (P.to_xz(w), y0), (P.to_xz(d), y1)


def bone(s, knock_seam=False):
    """the bone on the +y side; s -1: the right one, still drawn on +y"""
    n = "left" if s > 0 else "right"
    low = P.to_xz(Polygon([(12, 7), (12, 90), (150, 90), (150, -60), (27, -60), (27, 7)]))
    low = unary_union([low, P.to_xz(box(-30, 30, 13, 90)).intersection(L.O2.below(-24.0))])      # the front of the neck too: one cut of the loft above and below y 9.2
    room = fuse([(3, occ.addBox(-420, YO, -200, 220, 40, 200 + ZT))], exact(low.intersection(L.O2.below(-24.0)), YI, YO))
    g = both(C.loft(butt_round=False), room)
    C.say("loft trimmed", len(g), round(vol(g)))
    front = L.front_corner(0.0)
    g = cut(g, exact(front.simplify(TIDY), YI - 1, 45))
    C.say("front corner", len(g), round(vol(g)))
    g = cut(g, exact(L.wood_window(s).simplify(TIDY), YO, 45))
    C.say("wood window", len(g), round(vol(g)))
    if s > 0:
        c = L.TAB
        g = cut(g, both([(3, occ.addSphere(c[0], D["scoop_y"] + D["scoop_r"], c[1] - 4.0, D["scoop_r"]))], [(3, occ.addBox(-420, YO, -200, 220, 40, 300))]), *[cyl(q, D["screw_head_d"] + 0.6, YO, 45) for q in L.screw_at()])
    C.say("thumb hollow", len(g), round(vol(g)))
    d, w = pockets(s)
    C.say("points", len(shapely.get_coordinates(d)), len(shapely.get_coordinates(w)))
    g = cut(g, exact(w, YO, 46), exact(d, P.FL, YO))
    C.say("wood pockets", len(g), round(vol(g)))
    b0 = [e for e in occ.importShapes(C.OLD + f"bone {n}.brep") if e[0] == 3]
    if s < 0:
        occ.mirror(b0, 0, 1, 0, 0)
    b0 = both(b0, exact(P.to_xz(Polygon([(-200, -300), (-200, 300), (12, 300), (12, 7), (27, 7), (27, -300)])).difference(low), YI - 1, YO + 1))
    g = fuse(b0, g, exact(P.to_xz(P.neck_fillet().intersection(box(0, -30, 31, 30))), YI, YO))
    C.say("with the neck", len(g), round(vol(g)))
    slots = unary_union([L.key_slot(), L.bar_slot()] + ([L.crank_window()] if s > 0 else [])).intersection(low)
    g = cut(g, *[exact(q, YI - 1, y) for q, y in hollows()])
    slots = [exact(q.simplify(TIDY), YI - 1, YO) for q in P.geoms(slots) if q.area > 0.5]
    g = cut(g, *slots, *[cyl(c, D["screw_d"], YI - 1, 45 if s > 0 else 11.2) for c in L.screw_at()], cyl(L.PV, D["lever_pin_d"], YI - 1, YO))
    C.say("hollows, slots, holes", len(g), round(vol(g)))
    v = [occ.getMass(3, e[1]) for e in g]
    return [g[int(np.argmax(v))]]


def body(s):
    """bow body half with the pocket for its wood cheek, as cad_p.upper; on its own side"""
    b = P.to_xz(P.A.leaves(-1)[1]).intersection(L.cheek_side())
    b = unary_union([b.buffer(-2, 32).buffer(2, 32), b.intersection(L.O2.below(-19))])
    d, w = stack(b, b.intersection(L.cheek_deep()))
    (f0, f1), g = D["cheek_floor"], S.body_half(s, False)
    return cut(g, S.mirror(exact(w, f1, 60), s), S.mirror(exact(d, f0, f1), s))


if __name__ == "__main__":
    what, side = sys.argv[1:] if len(sys.argv) > 2 else ("bone", sys.argv[1])
    s = 1 if side == "left" else -1
    S.begin(what)
    b = bone(s) if what == "bone" else body(s)
    occ.synchronize()
    occ.remove([e for e in occ.getEntities(3) if e not in b], recursive=True)
    occ.synchronize()
    print(what, side, "mm3", round(vol(b), 1), "pieces", len(b), "faces", len(gmsh.model.getEntities(2)))
    gmsh.write(C.OUT + ("fe_" if what == "bone" else "fe_body_") + side + ".brep")
    gmsh.finalize()
