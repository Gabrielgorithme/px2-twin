"""HANDLE-GRIP: clean solids of the RAISED handle for the stress solves -> scratch/handle_grip/solids/up_<part>.brep, in the handle's frame (real place 21 mm higher).
Bones: grip A's clean bones (solid.py) with the raised handle's four changes: the lever turned round, the side plates' two pockets, the two rounds over the web.
Bow body halves: the shorter outside as a loft. The others come from option6/bodies.py with LIFT 21.
Run: python up.py bone_left | bone_right | half_left | half_right | middle | bow | key"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
import shapely
from scipy.interpolate import PchipInterpolator
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import grip_a as G                                                 # first: LIFT, the new outline
from grip_a import D, I, L, O2, YI, YO

import bodies as S
import solid as Z
import web_round as W

occ = S.occ
OUT = Path(Z.C.OUT)
OLD_LEVER = json.loads((Path(__file__).with_name("lever_old.json")).read_text(encoding="utf-8"))
CORNER = np.array([0.6, 0.6])                                       # mm from the side plates' sharp corner to the middle of the R1.5 cutter: leaves 0.65 there
PLUG = np.array([-304.9, -0.2 - I.LIFT])                            # the third cross M4: gone, its hole is not drilled


def relief(k):
    """What the frame's side plates need of the handle, all through the first 12 % of the fold, 0.5 free. k 0: outer plate, |y| 7.0-11.0; 1: the front corner, all layers."""
    P = I.side_plates()
    g = [P[0][0]] if k == 0 else [P[1][0], P[2][0]]
    q = unary_union([L.on_handle(p, s).buffer(0.5, 16) for p in g for s in np.linspace(0, .12, 49)]).buffer(0.01)
    q = q.union(affinity.translate(q, 0, 6)).buffer(2.0, 32).buffer(-2.0, 32)
    q = q.intersection(box(-345, -40, -230, -15))
    q = q.buffer(-1.5, 32).buffer(1.5, 32)
    if k == 0:                                                     # the plate's sharp rear corner: the cutter goes 1 mm past it
        c = np.array(min(P[0][0].exterior.coords, key=lambda p: p[1]))
        ends = [L.on_handle(Point(c), t).coords[0] for t in np.linspace(0, .12, 49)]
        q = q.union(LineString(np.array(ends) + np.array([0.80, 0.60]) * 0.95).buffer(1.5, 32).intersection(box(-345, -40, -300, -21))).buffer(1.2, 32).buffer(-1.2, 32)
    else:                                                          # hinge_up/1 touched here at the end stop (0.0 mm): the pocket's round corner sat on the plates' sharp one. The cutter now goes past it, unseen
        c = np.array(min((p for g in (P[1][0], P[2][0]) for p in g.exterior.coords), key=lambda p: p[0] + p[1]))
        ends = [L.on_handle(Point(c), t).coords[0] for t in np.linspace(0, .12, 49)]
        q = q.union(LineString(np.array(ends) + CORNER).buffer(1.5, 32).intersection(box(-345, -40, -230, -15))).buffer(1.2, 32).buffer(-1.2, 32)
    return q.simplify(0.004)


def rear_corners():
    """the rear end of the second bar's slot with its smaller corners: what is cut out of a bone that still has the R2 there"""
    u0, _, t0, t1 = D["bar"]
    return L.bar_slot().intersection(L.rect(u0 - 3, u0 + 3, t0 - 3, t1 + 3))


FLOOR_R = 0.75                                                      # corner of the cutter that mills the side plates' pocket: without it the bone reached 448 MPa where the pocket's lower wall meets the end of the second bar's slot


def floor_round():
    """the round along the pocket's lower wall: ((two ends of the wall on the floor, side view), its section [(up from the wall, out from the floor)]), 0.1 deep in the metal"""
    c = np.array(relief(0).exterior.coords)
    k = max(range(len(c) - 1), key=lambda i: np.linalg.norm(c[i + 1] - c[i]) if min(c[i][1], c[i + 1][1]) < -24 else 0)
    (x0, z0), (x1, z1) = sorted(c[k:k + 2].tolist())
    a, b = (np.array([x, np.interp(x, [x0, x1], [z0, z1])]) for x in (x0 + 0.3, -267.0))
    r, t = FLOOR_R, np.radians(np.linspace(0, 90, 13))
    return (a, b), [(-0.1, -0.1), (r, -0.1), *zip(r - r * np.sin(t), r - r * np.cos(t)), (-0.1, r)]


def floor_bead(s=1):
    (a, b), sec = floor_round()
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]])
    p = [occ.addPoint(a[0] + n[0] * u, s * (7.0 + y), a[1] + n[1] * u) for u, y in sec]
    c = occ.addCircleArc(p[2], occ.addPoint(a[0] + n[0] * FLOOR_R, s * (7.0 + FLOOR_R), a[1] + n[1] * FLOOR_R), p[-2])
    k = [occ.addLine(p[0], p[1]), occ.addLine(p[1], p[2]), c, occ.addLine(p[-2], p[-1]), occ.addLine(p[-1], p[0])]
    v = b - a
    q = [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(k)]))], v[0], 0, v[1]) if e[0] == 3]
    return S.cut(q, S.plate(L.bar_slot(), 3, 12))


def bone(s):
    """on its own side; s -1: the right one"""
    n = "left" if s > 0 else "right"
    b = [e for e in occ.importShapes(str(OUT / f"fe_{n}.brep")) if e[0] == 3]      # both drawn on +y
    ex = lambda g, a, c: Z.exact(g.simplify(0.02), a, c)
    if s > 0:
        b = S.fuse(b, ex(shapely.from_wkt(OLD_LEVER["crank_window"]).buffer(0.3), YI, YO), S.cyl(OLD_LEVER["PV"], 6.6, YI, YO))
        b = S.cut(b, ex(L.crank_window(), 3, 10), S.cyl(L.PV, D["lever_pin_d"], 3, 10), ex(L.lever_pocket(), YO, 45))
    else:                                                          # hinge_up/1 left the lever pin's hole of the right bone at the old place: 93 mm3 of pin in solid metal
        b = S.fuse(b, S.cyl(OLD_LEVER["PV"], 6.6, YI, YO))
        b = S.cut(b, S.cyl(L.PV, D["lever_pin_d"], 3, YO))
    b = S.cut(b, ex(relief(0), 7.0, 11.0), ex(relief(1), 3.0, 13.0))
    b = S.cut(b, S.plate(rear_corners(), 3, 10))
    b = S.fuse(b, floor_bead())
    b = [max(b, key=lambda e: occ.getMass(3, e[1]))]
    for r, o in W.TOOLS:
        b = S.cut(b, W.occ_tool(occ, r, 1, o))
    return b


C, PH = np.array([-268.0, 0.0]), np.linspace(0, 2 * np.pi, 96, endpoint=False)


def oval(z):
    """the grip's own ovals cut level at height z: (x, half width)"""
    x = np.unique(np.r_[np.linspace(-330, -225, 3000), np.linspace(-292, -284, 2000)])
    o = I.g(0, 0)
    u, v = (np.c_[x - o[0], np.full(len(x), z - o[1])] @ np.array(q) for q in (I.AX, I.NRM))
    y = np.zeros_like(x)
    for i in range(len(x)):
        v0, v1, b, n = O2.grip_at(float(np.clip(u[i], -26, 30)))
        t = abs(2 * (v[i] - (v0 + v1) / 2) / (v1 - v0))
        y[i] = b * (1 - t ** n) ** (1 / n) if t < 1 else 0
    k = y > 0
    return Polygon(np.r_[np.c_[x[k], y[k]], np.c_[x[k], -y[k]][::-1]]).buffer(0)


def rad(p):
    d = np.c_[np.cos(PH), np.sin(PH)]
    far = lambda g: max(np.hypot(*(np.array(c)[:2] - C)) for c in shapely.get_coordinates(g))
    return np.array([far(LineString([C, C + q * 90]).intersection(p.exterior)) for q in d])


def flow(z0=-24.0, H=(9.5, 14.0), top=8.0):
    """the bow body's outside, from the grip's oval up into today's box: the sections of hinge_up/1's halves_up.py, 14 of its 156"""
    rise = PchipInterpolator((0, .2, .4, .6, .75, .88, 1), (0, .015, .07, .22, .5, .83, 1))
    full = rad(box(-321.5, -24.5, -246.0, 24.5).buffer(-4).buffer(4, 32))
    w = np.clip(((1 + np.cos(PH)) / 2 - .55) / .35, 0, 1)
    h = H[0] + (H[1] - H[0]) * w * w * (3 - 2 * w)
    wires = []
    for z in [z0 - 1.0, *np.linspace(z0, z0 + 15, 13), top]:
        ro = rad(oval(min(z, z0 + 4))) + .4
        r = ro + (full - ro) * rise(np.clip((z - z0) / h, 0, 1))
        p = [occ.addPoint(C[0] + a * np.cos(t), a * np.sin(t), z) for a, t in zip(r, PH)]
        wires.append(occ.addWire([occ.addSpline(p[:49]), occ.addSpline(p[48:] + p[:1])]))
    return [e for e in occ.addThruSections(wires, makeSolid=True, makeRuled=True) if e[0] == 3]


def half(s):
    a = S.both(S.cad("HandleLeft" if s > 0 else "HandleRight"), S.above(I.CHEEK_CUT_Z))
    a = S.both(a, S.fuse(flow(), [(3, occ.addBox(-250, -30, -9.4, 40, 60, 60))]))
    b = shapely.transform(G.leaves(-1)[1], G.xz).intersection(L.cheek_side())
    b = unary_union([b.buffer(-2, 32).buffer(2, 32), b.intersection(O2.below(-19))])
    f0, f1 = D["cheek_floor"]
    d, w = Z.stack(b, b.intersection(O2.below(-15.3)))
    return S.cut(a, S.mirror(Z.exact(w, f1, 60), s), S.mirror(Z.exact(d, f0, f1), s))


def middle():
    return S.fuse(S.body_middle(), S.both(S.cyl(PLUG, 4.6, -7.4, 7.4), S.above(L.TOP_Z)))


MAKE = {"bone_left": lambda: bone(1), "bone_right": lambda: bone(-1), "half_left": lambda: half(1), "half_right": lambda: half(-1), "middle": middle, "bow": S.bow_piece, "key": S.key}


def main(n):
    S.begin(n)
    b = MAKE[n]()
    occ.synchronize()
    v = [occ.getMass(3, e[1]) for e in b]
    k = b[int(np.argmax(v))]
    occ.remove([e for e in occ.getEntities(3) if e != k], recursive=True)
    occ.synchronize()
    print(n, "mm3", round(max(v), 1), "pieces", np.round(sorted(v)[::-1], 2)[:5], "faces", len(gmsh.model.getEntities(2)), "box", np.round(gmsh.model.getBoundingBox(*k), 1), flush=True)
    gmsh.write(str(OUT / f"up_{n}.brep"))
    gmsh.finalize()


if __name__ == "__main__":
    for a in sys.argv[1:]:
        main(a)
