"""HANDLE-REAR-LOOK: the rear of the folding handle drawn as one, three characters -> scratch/rear/<name>/*.step (frame B), *.stl.
flow: one round line (R 60) under the handle that runs into the bow piece's own low side without a corner; grip halves swell up to it.  wedge: a short round, then one straight line on through the bow piece.  slim: the line of flow, bow piece slimmed to two round ends.
hybrid (Gabriel 01-01): line and bow piece of flow; one skin through the seam from the grip half to the handle side, and the wood's rear edge runs on across the seam and sweeps back to the bow piece, metal behind it.
keep (Gabriel 01-01, after the hybrid): today's handle, two changes only. Bow piece's ends take the handle side's own end outline; the grip half's flat side is carried up to the seam. Handle sides and all wood are today's files.
Frame B mm. Changed: HandleBowPiece, HandleBone L/R, HandleLeft/Right, HandleCheek L/R, HandleMiddle, SliderBody_MidPlate2, HandleWood L/R (tip only).
Run: PYTHONPATH=scratch/ocp python docs/handles/rear/shapes.py flow|wedge|slim [part ...]"""
import json
import sys
from pathlib import Path

import build123d as b
import numpy as np

V = b.Vector
PL = json.load(open("data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json", encoding="utf-8"))["load_B"]["places"]
STEP = Path("scratch/rear/step")
A_ = np.radians(23.227)
N, U = np.array([-np.cos(A_), np.sin(A_)]), np.array([np.sin(A_), np.cos(A_)])          # bow piece's axes in (x, z): out of the bow's face, up along it
C0 = np.array([-309.0411, 15.6463])
Y0 = -0.05                                                                              # the handle's middle plane in frame B
XF, GAP = -290.0, 0.4                                                                   # where the new surfaces leave today's; the seam
# today's flank at x -290: height over the handle side's lowest line -3.0 -> half-width
_F = json.load(open("docs/handles/rear/flank.json", encoding="utf-8"))
TOP = 7.1                                                                               # above this the side is flat, half-width 23.45


HY = sys.argv[1:2] == ["hybrid"]
OVER = 0.7 if HY else 0.0                                            # hybrid: flat wall carried 0.7 higher, over a 0.2 dip in today's
# hybrid: one surface from the wood's front edge to the bow piece: how far the seam's edge lies inside the flat wall. x -284 to -290: today's less its own 0.3 to 0.5 step to the grip wood below
_D = np.array([(-279, 1.20), (-281, 1.42), (-282.5, 1.75), (-284, 2.13), (-286, 2.71), (-288, 3.30), (-289, 3.72), (-290, 4.10), (-292, 4.38), (-295, 4.48), (-298, 4.52), (-330, 4.52)])[::-1]


def pchip(x):
    """smooth through _D without overshoot (Fritsch-Carlson)"""
    X, Y = _D.T
    h, d = np.diff(X), np.diff(_D[:, 1]) / np.diff(X)
    m = np.r_[d[0], [0 if a * c <= 0 else (3 * (k + l)) / ((2 * l + k) / a + (l + 2 * k) / c) for a, c, k, l in zip(d[:-1], d[1:], h[:-1], h[1:])], d[-1]]
    i = int(np.clip(np.searchsorted(X, x) - 1, 0, len(h) - 1))
    t = (x - X[i]) / h[i]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


def cheek(x):
    """section of the handle's low outside at x: as read at -290, goes on narrowing for 2 to 3 mm and smooths out, then stays"""
    if HY:
        h = np.array([0, .7, 1.4, 2.2, 3, 4, 5, 6, TOP])
        q = np.clip((x + 295) / 10, 0, 1)
        return list(zip(h, 23.45 - float(pchip(x)) * (1 - h / TOP) ** (1.46 + .24 * q)))
    f = np.clip((XF - x) / 5, 0, 1)
    f = f * f * (3 - 2 * f)
    h, a = np.array(_F["read"][:9]).T                                                   # read, height 0 to 7.1
    sm = 23.45 - 3.82 * (1 - h / TOP) ** 1.45                                           # smooth rows, within 0.15 of the read ones
    in_ = 0.7 * (1 - h / TOP) ** 1.5 * (1 - np.exp((x - XF) / 2))
    y = (1 - f) * a + f * sm - in_
    y[-1] = 23.45
    return list(zip(h, y))


CHEEK = cheek(-320.0)
WOOD = [(-3.4, 18.7), (-5, 16.6), (-6.5, 14.6), (-8, 12.8), (-9.5, 11.5), (-11, 10.55), (-13, 9.6)]


def loc(n):
    t = PL[n]
    R, o = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    return b.Location(b.Plane(origin=tuple(o), x_dir=tuple(R[:, 0]), z_dir=tuple(R[:, 2])))


def part(n, inst=None):
    s = b.import_step(STEP / f"{n}.step")
    s = b.Compound(s.solids()) if len(s.solids()) > 1 else s.solids()[0]
    return s.moved(loc(inst or n + "-1"))


def P(u, z, y=0.0):
    """bow piece's own place (out of the face, up the face, sideways) -> frame B"""
    q = C0 + N * u + U * z
    return (float(q[0]), float(y + Y0), float(q[1]))


def poly(pts, push):
    f = b.Face(b.Wire.make_polygon([V(*p) for p in pts], close=True))
    return b.Solid.extrude(f, V(*push))


def prism_xz(pts, y0, y1):
    return poly([(x, y0, z) for x, z in pts], (0, y1 - y0, 0))


class Shape:
    """the line under the handle sides: level at -3.0, a round, and (wedge) a straight rest; it meets the bow's face square, so the bow piece's low side carries it on"""
    def __init__(s, name):
        s.name = name
        xe = lambda z: C0[0] + U[0] * (z - C0[1]) / U[1]             # the bow's face at height z
        z = 0.0
        if name == "wedge":
            R, x0 = 10.0, XF - 3
            x1 = x0 - R * np.sin(A_)
            z1 = -3 + R * (1 - np.cos(A_))
            for _ in range(30):
                z = z1 + (x1 - xe(z)) * np.tan(A_)
        else:
            for _ in range(30):
                R = (XF - xe(z)) / np.sin(A_)
                z = -3 + R * (1 - np.cos(A_))
            x0, x1, z1 = XF, xe(z), z
        s.R, s.x0, s.x1, s.z1, s.end = R, x0, x1, z1, (xe(z), z)
        s.low = (z - C0[1]) / U[1]                                   # same point, up the face from the middle screw

    def S(s, x):
        if x >= s.x0:
            return -3.0
        if x >= s.x1:
            return float(-3 + s.R - np.sqrt(s.R ** 2 - (s.x0 - x) ** 2))
        return float(s.z1 + (s.x1 - x) * np.tan(A_))


def side(f, s):
    """left as drawn, right mirrored about the handle's middle"""
    return f if s > 0 else f.mirror(b.Plane((0, Y0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


XS = [-290.0, -291.0, -292.5, -295.0, -298.0, -301.0, -304.5, -308.0, -312.0, -316.0, -320.0]


def flank(sh, xs=None):
    """the handle's low outside, one skin through metal and wood: today's round at x -290 carried back along the line"""
    w = []
    for x in xs or ([-287.0, -288.5] if HY else []) + XS:
        z0 = sh.S(x)
        p = [V(x, y + Y0, z0 + z) for z, y in cheek(x)]
        q = [V(x, CHEEK[-1][1] + Y0, z0 + CHEEK[-1][0] + OVER), V(x, 5 + Y0, z0 + CHEEK[-1][0] + OVER), V(x, 5 + Y0, z0), p[0]]
        w.append(b.Wire([b.Edge.make_spline(p)] + ([b.Edge.make_line(p[-1], q[0])] if OVER else []) + [b.Edge.make_line(q[0], q[1]), b.Edge.make_line(q[1], q[2]), b.Edge.make_line(q[2], q[3])]))
    return b.Solid.make_loft(w, False)


def below(sh):
    """everything lower than the flank's top line, behind x -290"""
    xs = np.linspace(XF, -322, 17)
    return prism_xz([(x, sh.S(x) + CHEEK[-1][0] + OVER) for x in xs] + [(-322, -12), (XF, -12)], 5 + Y0, 40)


def front_of_face(u=0.0):
    a, c = P(u, 60), P(u, -60)
    return prism_xz([(a[0], a[2]), (a[0] + 90, a[2]), (c[0] + 90, c[2]), (c[0], c[2])], -60, 60)


def one(x):
    s = x.solids() if hasattr(x, "solids") else [q for k in x for q in k.solids()]
    s = sorted(s, key=lambda q: -q.volume)
    if len(s) > 1:
        print("   pieces", [round(q.volume, 2) for q in s][:6])
    return s[0]


def handle_sides(sh):
    o = {}
    E = flank(sh) & front_of_face()
    Ef = flank(sh, [-279.0, -281.0, -283.0, -285.0, -287.0, -289.0, -291.0, -293.0]) if HY else None      # overlap of two lofts: same slope at -290
    low = below(sh)
    if HY:                                                           # the same skin in front of x -290, for the wood only
        Ef, E = Ef & prism_xz([(XF, -3), (-276, -3), (-276, 4.8), (XF, 4.8)], 5, 40), E & prism_xz([(-330, -20), (XF, -20), (XF, 30), (-330, 30)], 5, 40)
    box = lambda y, z0=-12, z1=30: prism_xz([(-322, z0), (-280, z0), (-280, z1), (-322, z1)], y + Y0, 40)

    more = lambda y: prism_xz([(-322, 5.5), (-303, 5.5), (-303, 9.5), (-322, 9.5)], y + Y0, 30) if sh.name == "wedge" else b.Compound([])      # the straight line climbs past the wood's step: wood down to the line there too

    def good(make):
        """today's planes are 17.15 and 20.05 (wood | metal) and 10.55 (metal | middle plate) off the handle's middle; faces exactly on them fail at times, so up to 0.05 beside them"""
        for a in ((17.2, 17.18, 17.17) if sh.name == "slim" else (17.18, 17.2, 17.17)) + (17.13, 17.1, 17.15):
            for c in ((20.0, 20.03) if sh.name == "slim" else (20.03, 20.0)) + (20.07, 20.08, 20.05):
                try:
                    q = one(make(box(a, -12, 5.6) + box(c, 5.6) + more(a)))
                except IndexError:
                    continue
                if q.is_valid:
                    return q
        raise SystemExit("no valid solid")

    d = Path("scratch/rear") / sh.name / "tool"                     # the tools, for sides_mesh.py
    d.mkdir(exist_ok=True)
    if sh.name == "hybrid":
        we = wood_edge(sh)
        zone = prism_xz([(-330, -12), (-303.5, -12), (-303.5, 5.6), (-330, 5.6)], 5, 40)      # deep seat (17.15) ends at -303.5, shallow one (20.05) behind it: the deep one would be a wedge no cutter enters
        box_ = box

        def box(y, z0=-12, z1=30):
            q = box_(y, z0, z1)
            if y > 17:
                q = (q - zone if z1 == 5.6 else q + (box_(y, -12, 5.6) & zone)) - we
            return q
    if HY:
        b.export_step(flank(sh, [-279.0, -281.0, -283.0, -285.0, -287.0, -289.0, -291.0, -293.0]), str(d / "Ef.step"))
    for k, q in {"E": flank(sh), "front": front_of_face(), "low": low, "wood": box(17.15, -12, 5.6) + box(20.05, 5.6) + more(17.15), "metal": box(10.55), "plate": box(7.55)}.items():
        b.export_step(q, str(d / f"{k}.step"))
    for s, n in ((1, "Left"), (-1, "Right")):
        body, wood = part("Handle" + n), part("HandleCheek" + n)
        o["Handle" + n] = good(lambda w: (body - side(low, s)) + side(E & (box(10.56) - w), s))
        o["HandleCheek" + n] = good(lambda w: (wood - side(low, s)) + side(E & w, s))
        if HY:
            k = o["HandleCheek" + n] & side(prism_xz([(XF, -4), (-276, -4), (-276, 4.8), (XF, 4.8)], 5, 40), s)
            fp = k
            for m in (.3, .6):
                fp = fp + k.moved(b.Location((0, m * s, 0)))
            o["HandleCheek" + n] = one((o["HandleCheek" + n] - k) + (fp & side(Ef, s)))
        if sh.name == "slim":                                        # the rear end is seen: a metal band closes the wood
            fr, band = front_of_face(-3.0), prism_xz([(-330, -12), (-280, -12), (-280, 40), (-330, 40)], 5, 40)
            band = side(band, s) - fr
            k = o["HandleCheek" + n] & band
            o["Handle" + n] = one(o["Handle" + n] + (k + k.moved(b.Location((0, -0.1 * s, 0)))))
            o["HandleCheek" + n] = one(o["HandleCheek" + n] - band)
    plate = b.import_step("scratch/rear/step/MidPlate2_trim.step").solids()[0]
    o["_plate"] = E & prism_xz([(-322, -12), (-280, -12), (-280, 30), (-322, 30)], 7.5 + Y0, 10.5 + Y0)
    return o


WIDE = [(-290.0, 18.7), (-293.0, 18.35), (-297.0, 18.15), (-301.0, 18.0), (-305.0, 17.5), (-308.5, 16.3), (-311.0, 14.4), (-312.6, 12.2), (-313.3, 10.4)]
ROOT, EDGE = -15.0, -290.49                                                              # the swell melts in here; the wood's own rear edge at that height


def wood_edge(sh):
    """hybrid: rear edge of the wood above the seam: leaves the grip wood's edge upright, sweeps back, meets the bow's face square. Region behind and below it"""
    c = np.array([-290.49, -3.0]), np.array([-290.49, 1.2]), None, np.array(sh.end) + 4.6 * U
    p0, p1, p3 = c[0], c[1], c[3]
    p2 = p3 - 13.0 * N
    t = np.linspace(0, 1, 15)[:, None]
    q = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
    e = q[-1] + 8 * N
    w = b.Wire([b.Edge.make_line(V(q[0][0], 5, -12), V(q[0][0], 5, q[0][1])), b.Edge.make_spline([V(x, 5, z) for x, z in q], tangents=[V(0, 0, 1), V(N[0], 0, N[1])]),
                b.Edge.make_line(V(q[-1][0], 5, q[-1][1]), V(e[0], 5, e[1])), b.Edge.make_line(V(e[0], 5, e[1]), V(e[0], 5, -12)), b.Edge.make_line(V(e[0], 5, -12), V(q[0][0], 5, -12))])
    return b.Solid.extrude(b.Face(w), V(0, 40, 0))


REAR = -313.7                                                        # 1.0 in front of the long links' sweep
_T = (0, .1, .2, .32, .45, .6, .75, .88, 1.0)


def under(sh, x):
    """hybrid: section of the grip half's skin at x, as (z, half-width): the handle side's own skin carried on below the seam, then in to the half's flat side; at x -290 the grip wood's outline"""
    f = np.clip((-296.0 - x) / 10.5, 0, 1)
    root = ROOT + 4.2 * f * f * (3 - 2 * f)                          # over the key's low bar, as in shoulder()
    S, c = sh.S(x), np.array(cheek(x))
    y1, m1, L = c[0, 1], np.polyfit(c[:3, 0], c[:3, 1], 2)[1], S - root
    t = np.array(_T)
    top = y1 * (3 * t ** 2 - 2 * t ** 3) + 9.15 * (1 - 3 * t ** 2 + 2 * t ** 3) + m1 * L * (t ** 3 - t ** 2)
    wz, wy = np.array(WOOD[::-1]).T
    wood = np.interp(-15 + 12.0 * t, [-15, *wz, -3.0], [9.15, *wy, 19.3])
    g = np.clip((XF - x) / 9, 0, 1)
    g = g * g * (3 - 2 * g)
    y = g * top + (1 - g) * wood
    up = [(S + h, g * v + (1 - g) * (19.3 + 1.0 * h)) for h, v in c[1:3]]
    return [(root + L * k, v) for k, v in zip(t, y)] + up


def shoulder_hybrid(sh, full=False):
    """one skin with the handle side; full: up to the seam's upper face, for the strip"""
    w = []
    for x in [*XS[:-2], -313.0, -316.0]:
        k = under(sh, x)
        w.append(b.Wire([b.Edge.make_spline([V(x, v + Y0, z) for z, v in k]), *[b.Edge.make_line(V(x, *i), V(x, *j)) for i, j in
                 (((k[-1][1] + Y0, k[-1][0]), (6 + Y0, k[-1][0])), ((6 + Y0, k[-1][0]), (6 + Y0, k[0][0])), ((6 + Y0, k[0][0]), (k[0][1] + Y0, k[0][0])))]]))
    s = b.Solid.make_loft(w, False)
    # rear wall: sweeps from the half's side up to the bow piece's low corner, upright to the cutter
    zt = sh.S(REAR)
    a = [V(REAR - 0.3, 3, zt + 3), V(REAR, 3, zt - .4), V(-312.35, 3, -4.0), V(-312.0, 3, -7.0), V(-313.1, 3, -9.5), V(-316.0, 3, -10.75)]      # its foot runs out level on the half's own top, no notch
    f = b.Wire([b.Edge.make_spline(a), b.Edge.make_line(a[-1], V(-325, 3, -10.75)), b.Edge.make_line(V(-325, 3, -10.75), V(-325, 3, zt + 3)), b.Edge.make_line(V(-325, 3, zt + 3), a[0])])
    s = one(s - b.Solid.extrude(b.Face(f), V(0, 30, 0)))
    edge = [e for e in s.edges() for q in [e.bounding_box()] if q.max.Y - q.min.Y > 4 and q.max.X < -304 and q.max.Z - q.min.Z > 5]
    for R in (2.5, 2.2, 2.0, 1.8, 1.5, 1.2, 1.0):
        try:
            k = s.fillet(R, edge)
            if k.is_valid:
                s = k
                print("   rear corner R", R)
                break
        except Exception:
            continue
    else:
        print("   rear corner NOT rounded", len(edge))
    xs = np.linspace(XF, -318, 29)
    s = one(s & prism_xz([(x, sh.S(x) - (0 if full else GAP)) for x in xs] + [(-318, -20), (XF, -20)], 4, 40))
    return s - key_room()


def key_room(y=7.95):
    # the key's room (ends at 7.0 either side) stays: the window in the lip, 0.3 deeper than the key
    f = b.Face(b.Wire.make_polygon([V(x, 4 + Y0, z) for x, z in ((-307.95, -7.6), (-307.35, -4.4), (-305.9, -3.95), (-290.9, -7.1), (-289.0, -7.1), (-289.0, -12.95), (-292.5, -12.95), (-306.9, -9.55))], close=True))
    f = f.fillet_2d(1.1, [v for v in f.vertices() if v.X < -306.5 or v.X > -290])
    key = b.Solid.extrude(f, V(0, 3.3, 0))
    return key + prism_xz([(-325, 0.0), (-285, 0.0), (-285, 12), (-325, 12)], 4, y)


def shoulder(sh):
    """the grip half's swell: today's wood outline at x -290 carried back, its top 0.4 under the handle's line, one round at the rear; melts into the half's side at z -15"""
    w = []
    for x, wide in WIDE:
        zt = sh.S(x) - GAP
        g = (wide - 9.15) / (18.7 - 9.15)
        f = np.clip((-296.0 - x) / 10.5, 0, 1)
        root = ROOT + 4.2 * f * f * (3 - 2 * f)                      # rises to -10.8 at the rear: over the key's low bar (reaches x -307.9, z -11.5 when pulled)
        k = [(root + (z - ROOT) * (zt - root) / (-3.4 - ROOT), 9.15 + (v - 9.15) * g) for z, v in WOOD] + [(root, 9.15)]
        p = [V(x, v + Y0, z) for z, v in k]
        q = [V(x, 6.0 + Y0, zt), V(x, 6.0 + Y0, root)]
        w.append(b.Wire([b.Edge.make_spline(p), b.Edge.make_line(p[-1], q[1]), b.Edge.make_line(q[1], q[0]), b.Edge.make_line(q[0], p[0])]))
    s = b.Solid.make_loft(w, False)
    # the key's room (ends at 7.0 either side) stays: the window in the lip, 0.3 deeper than the key
    key = prism_xz([(-307.95, -7.6), (-307.35, -4.4), (-305.9, -3.95), (-290.9, -7.1), (-289.5, -7.6), (-289.5, -12.95), (-292.5, -12.95), (-306.9, -9.55)], 4 + Y0, 7.3 + Y0)
    return s - key - prism_xz([(-325, 0.0), (-285, 0.0), (-285, 12), (-325, 12)], 4, 7.95)      # and 0.5 beside the body's middle (7.4); floor level with the lip, so the cutter gets there from inside


INLAY = [(-272.7, -5.7), (-253.2, -5.7), (-254.2, -9.5), (-255.7, -14.0), (-256.4, -20.6), (-264.6, -21.4), (-274.8, -13.0)]


def lever_side(p):
    """left half only. The rim of the lever's pocket and the front edge above it, which a finger meets: 1.0 x 45 all the way, from the wood to the boss"""
    p0 = p
    fs = [(f, f.bounding_box()) for f in p.faces()]
    skin = next(f for f, q in fs if f.geom_type == b.GeomType.BSPLINE and f.area > 2000 and q.max.Y < 15)
    flat = next(f for f, q in fs if f.geom_type == b.GeomType.PLANE and abs(q.max.Y - 9.15) < .01 and q.max.Y - q.min.Y < .01 and f.area > 2000)
    rim = [e for e in skin.edges() for q in [e.bounding_box()] if q.max.Y > 9.3 and q.min.X > -291 and q.min.Z > -56 and q.max.Z < -9 and not (q.min.Z < -36 and q.max.X > -280)]
    front = sorted([e for e in flat.edges() for q in [e.bounding_box()] if q.min.X > -256 and q.min.Z > -12], key=lambda e: -e.center().Z)
    p = p.chamfer(1.0, None, rim)
    p = one(p + (p0 & prism_xz([(-300, -26), (-282.63, -26), (-282.63, -29.5), (-275, -50), (-275, -60), (-300, -60)], 8, 30)))      # not along the wood: flush there
    at = [(-272.7, -3.465), (-262.0, -3.465)]
    for e in front:
        k = sorted([e @ t for t in np.linspace(0, 1, 5)], key=lambda v: -v.Z)
        at += [(v.X, v.Z) for v in (k if len(at) == 2 else k[1:])]
    at = np.array(at + [(at[-1][0] - .02, -10.5)])
    t = np.gradient(at, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    ins = at + np.c_[t[:, 1], -t[:, 0]] * 1.0                        # into the metal
    out = at - np.c_[t[:, 1], -t[:, 0]] * 0.5
    w = []
    for (a, k), (c, _), (g, _) in zip(zip(at, t), zip(ins, t), zip(out, t)):
        w.append(b.Wire.make_polygon([V(a[0], 8.15, a[1]), V(c[0], 9.15, c[1]), V(c[0], 9.65, c[1]), V(g[0], 9.65, g[1]), V(g[0], 8.15, g[1])], close=True))
    p1 = one(p - b.Solid.make_loft(w, True))
    print("   edges broken: rim", round(sum(e.length for e in rim), 1), "front and top", round(sum(e.length for e in front) + 18, 1), "mm3", round(p0.volume - p1.volume, 1), p1.is_valid)
    return p1


def inlay():
    f = b.Face(b.Wire.make_polygon([V(x, 9.15, z) for x, z in INLAY], close=True))
    f = f.fillet_2d(1.5, f.vertices())
    return b.Solid.extrude(f, V(0, -2.0, 0))


def seal(sh, swell, wood, t=1.4, w=2.0):
    """soft strip along the seam: bed w wide from the outside in and t deep in the top of swell and wood; the strip fills bed and seam. Gives bed and strip, left side"""
    xs = [-318.0, *np.linspace(-314, XF, 13), -284.0, -280.9]
    up = prism_xz([(x, sh.S(x) - GAP - t) for x in xs] + [(xs[-1], 9), (xs[0], 9)], 9.3, 40)
    bed = []
    for q in (swell, wood):
        rear = q is swell and sh.name == "hybrid"
        k = q & (up + prism_xz([(-318, 0.5), (-311.0, 0.5), (-311.0, 9), (-318, 9)], 7.9, 9.4) if rear else up)
        k = k & prism_xz([(x, sh.S(x) - GAP - t) for x in xs] + [(xs[-1], 9), (xs[0], 9)], 5, 40)
        keep = k.moved(b.Location((0, -w, 0))) & q.moved(b.Location((0, -w, t / 2))) & q.moved(b.Location((0, -w, t)))      # inner wall straight up, not leaning out over the bed: the cutter comes from the side
        if rear:
            keep = keep & prism_xz([(-311.7, -20), (-280, -20), (-280, 20), (-311.7, 20)], 5, 40)             # full width along the rear wall too
        bed += [v for v in (k - keep).solids() if v.volume > 1.0]
    strip = [v + v.moved(b.Location((0, 0, GAP))) for v in bed]
    return bed, strip


FLAT = 9.15003                                                       # the half's own side plane, so the faces join


FRONT, KNEE = -281.0, 2.0                                            # the filler goes on behind the grip wood to here; smallest hollow radius of its edge (4 mm flat cutter)
GY, GD, FOOT, LIP, SQ = (7.7, 8.6), 1.2, 0.5, 0.4, 0.2                # groove: from, to half-width, depth; strip: foot's height, lip's thickness, squeeze
BULB = (-284.5, -290.5, -308.6, -311.2)                              # strip's round bulbs, x; 2.0 across, neck 1.5


def face(h):
    """0.5 in front of the line of the bow's face, which the handle side ends on too, at height h"""
    return C0[0] - U[0] / U[1] * (C0[1] - h) + 0.5


def under_(x):
    """today's underside over the gap (middle plate), its facets smoothed over 2 mm"""
    u = np.array(json.load(open("docs/handles/rear/outline.json", encoding="utf-8"))["under"])
    z = np.convolve(np.pad(u[:, 1], 2, mode="reflect", reflect_type="odd"), np.ones(5) / 5, "valid")
    return np.interp(x, np.r_[u[:, 0], -270.0], np.r_[np.minimum(z, u[:, 1]), -2.5])


_X = np.arange(-322.0, -272.0, .05)


def edge_z(x):
    """the filler's top edge: 0.4 under that, its one hollow corner opened so that a disc of KNEE rolls through without coming closer"""
    u = under_(_X)
    w = np.clip(np.minimum(_X + 307.0, -290.5 - _X) / 3.0, 0, 1)      # where the strip is a flat band the gap is 0.5 square to the edge, elsewhere 0.4 in height
    t = u - GAP - w * w * (3 - 2 * w) * (0.52 * np.sqrt(1 + np.gradient(np.convolve(np.pad(u, 20, mode="edge"), np.ones(41) / 41, "valid"), _X) ** 2) - GAP)
    k = np.arange(-int(KNEE / .05) + 1, int(KNEE / .05))
    h = np.sqrt(KNEE ** 2 - (k * .05) ** 2)
    pad = lambda a: np.pad(a, len(k) // 2, mode="reflect", reflect_type="odd")
    roll = lambda a: np.lib.stride_tricks.sliding_window_view(pad(a), len(k))
    c = (roll(t) + h).max(1)
    return np.interp(x, _X, (roll(c) - h).min(1))


def filler(soft=False):
    """keep: closes the hollow over the grip half, in the plane of the half's own flat side (half-width 9.2), 0.4 under today's wavy edge; rear edge parallel to the bow's face"""
    x0 = face(4.5)
    X = np.r_[np.linspace(x0, -299.0, 11), np.linspace(-298, -291, 8), np.linspace(-289, FRONT, 4)]
    v = lambda x, h: V(x, 6.0, h)
    top = [v(a, c) for a, c in zip(X, edge_z(X))]
    rear = [v(face(-4.6), -4.6), top[0]]
    low = [v(FRONT, -7.0), v(-287.5, -8.0), v(-287.5, -13.2), v(-295.0, -13.0), v(-303.0, -11.6), v(-317.0, -10.6), v(-321.8, -10.4), v(-321.8, -4.6), rear[0]]                # foot: the narrow pocket towards the pin's boss is closed, no cutter enters it
    f = b.Face(b.Wire([b.Edge.make_spline(top), *[b.Edge.make_line(i, j) for i, j in zip([top[-1]] + low[:-1], low)], b.Edge.make_line(*rear)]))
    s = b.Solid.extrude(f, V(0, FLAT - 6.0, 0))
    c = [e for e in s.edges() for q in [e.bounding_box()] if q.max.Y - q.min.Y > 3 and abs(q.max.X - top[0].X) < .02 and q.min.Z > 2]
    s = s.fillet(1.5, c)
    return s - key_room(7.7)


REAR_END, FRONT_END, BAND = -303.4, -294.4, 0.4                      # the groove's two parts end here; between them the strip is a flat band this thick lying in the seam


def soft_strip():
    """soft strip (left side): bed in the filler and strip, straight cuts only. Behind REAR_END a groove open to the inside (the handle's middle stands 0.35 beside it), in front of FRONT_END one open to the
    outside (the grip wood covers it), in between a flat band without groove: there the key's lip stands inside and the skin is bare outside. Foot on the floor, lip 0.4 leaning outwards, its tip SQ into the
    middle plate's underside when drawn free; round bulbs snap into pockets through a neck"""
    slope = np.gradient(edge_z(_X), _X)
    c = np.sqrt(1 + slope ** 2)
    g0, g1 = GY

    def loft(X, row):
        w = [b.Wire.make_polygon([V(x, y, z) for y, z in row(edge_z(x), under_(x), np.interp(x, _X, c))], close=True) for x in X]      # depths are square to the edge
        return b.Solid.make_loft(w, False)

    def part(X, out, bulbs, bedX):
        bed = loft(bedX, lambda e, u, k: [(g0 - .1, e - GD * k), (out, e - GD * k), (out, e + 3), (g0 - .1, e + 3)])
        t = min(out, FLAT) - (0.1 if out > FLAT else 0)                                # foot and bulbs reach to here
        st = loft(X, lambda e, u, k: [(g0 + .05, e - GD * k), (t, e - GD * k), (t, e - (GD - FOOT) * k), (g0 + .13 + LIP, e - (GD - FOOT) * k), (g1, u + SQ), (g1 - LIP, u + SQ), (g0 + .05, e - (GD - FOOT) * k)])
        for x in bulbs:
            n = np.array([-np.interp(x, _X, slope), 1.0]) / np.interp(x, _X, c)
            m, q = np.array([x, float(edge_z(x))]) - n * (GD + .75), np.array([n[1], -n[0]])
            cyl = lambda r, a, z: b.Solid.make_cylinder(r, z - a, b.Plane((m[0], a, m[1]), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))
            nk = lambda w, a, z: prism_xz([tuple(m + q * w), tuple(m + q * w + n), tuple(m - q * w + n), tuple(m - q * w)], a, z)
            bed = bed + cyl(1.05, g0 - .1, out) + nk(.8, g0 - .1, out)
            st = st + cyl(1.0, g0 + .05, t) + nk(.75, g0 + .05, t)
        return bed, st
    r, f = np.linspace(-315.5, REAR_END, 10), np.r_[FRONT_END, -293.4, -292.2, -291, -288.5, -286, -283.5, FRONT + .6]
    bed0, s0 = part(np.r_[r[:-1], REAR_END - .2], g1, BULB[2:], r)
    bed1, s1 = part(np.r_[FRONT_END + .2, f[1:]], FLAT + 1, BULB[:2], f)
    m = np.r_[REAR_END - .7, np.linspace(REAR_END, FRONT_END, 14), FRONT_END + .7]
    band = loft(m, lambda e, u, k: [(g0 + .05, e + .02), (g1, e + .02), (g1, e + .02 + BAND * k), (g0 + .05, e + .02 + BAND * k)])
    a = np.linspace(REAR_END, FRONT_END, 60)
    print("   seam over the band: gap square to the edge, least and most", ((under_(a) - edge_z(a)) / np.interp(a, _X, c)).min().round(2), ((under_(a) - edge_z(a)) / np.interp(a, _X, c)).max().round(2))
    web = lambda x0, x1: loft([x0, x1], lambda e, u, k: [(g0 + .07, e - (GD - .03) * k), (g1 - .02, e - (GD - .03) * k), (g1 - .02, e + BAND * k), (g0 + .07, e + BAND * k)])      # joins band and foot
    s = s0 + web(REAR_END - .9, REAR_END - .2) + band + web(FRONT_END + .2, FRONT_END + .9) + s1
    box = lambda g: prism_xz([(face(-20) + g, -20), (face(10) + g, 10), (FRONT - .6, 10), (FRONT - .6, -20)], 5, 12)
    return (bed0, bed1 & prism_xz([(-330, -20), (-330, 20), (FRONT - .5, 20), (FRONT - .5, -20)], 5, 12)), one(s & box(.4))


def wood_tip(w):
    """keep, second version: the grip wood's jag at the junction. Its tip stops at half-width 11.0 while the wood just below goes on to 9.2; here the tip goes on too, on its own skin carried on (quadratic, from today's surface), down to the filler"""
    fs = [(f, f.bounding_box()) for f in w.faces()]
    def skin(y, z):
        x = [p.X for f, q in fs if q.min.Y - .01 <= y <= q.max.Y + .01 and q.min.Z - .01 <= z <= q.max.Z + .01 and q.min.X < -286 for p, _ in f.find_intersection_points(b.Axis((-310, y, z), (1, 0, 0)))]
        return min(x)
    ys = np.linspace(11.02, FLAT, 6)
    row = {}
    for z in (-7.9, -7.3, -6.5, -5.5, -4.5, -3.7):
        k = np.array([11.05, 11.7, 12.4, 13.2, 14.0])
        row[z] = np.array([skin(y, z) for y in ys]) if z < -7.25 else np.polyval(np.polyfit(k, [skin(y, z) for y in k], 2), ys)
    row[-3.2] = row[-3.7] + (row[-3.7] - row[-4.5]) / .8 * .5
    wires = []
    for z, xs in row.items():
        P = [V(x, y, z) for x, y in zip(xs, ys)]
        q0, q1 = V(-286.0, FLAT, z), V(-286.0, ys[0], z)
        wires.append(b.Wire([b.Edge.make_spline(P), b.Edge.make_line(P[-1], q0), b.Edge.make_line(q0, q1), b.Edge.make_line(q1, P[0])]))
    add = b.Solid.make_loft(wires, False) & prism_xz([(-300, -3.474), (-280, -3.474), (-280, -7.6), (-300, -7.6)], 5, 20)
    big = max(w.solids(), key=lambda q: q.volume if q.bounding_box().max.Z > -5 else 0)
    for d in (0, .01, -.01, .02, -.02, .03):                          # a hair along the edge where faces on faces don't join
        n = one(big + add.moved(b.Location((d, 0, d / 2))))
        if n.is_valid and n.volume - big.volume > 20:
            break
    print("   wood tip: added mm3", round(n.volume - big.volume, 1), "edge x on the filler, low to top", [round(float(v[-1]), 2) for v in row.values()], n.is_valid)
    return b.Compound([n] + [q for q in w.solids() if q is not big and abs(q.volume - big.volume) > 1])


def halves(sh):
    o = {}
    if sh.name == "keep":
        for s, n in ((1, "Left"), (-1, "Right")):
            bone = part("HandleBone" + n)
            o["HandleBone" + n] = one((lever_side(bone) if s > 0 else bone) + side(filler(), s))
            print("   added mm3", round(o["HandleBone" + n].volume - bone.volume, 1))
            if sh.name == "keep" and "soft" in sys.argv:
                bed, st = soft_strip()
                o["HandleBone" + n] = one(o["HandleBone" + n] - side(bed[0], s) - side(bed[1], s))
                o["HandleSeal" + n] = side(st, s)
            if "smooth" in sys.argv:
                w = part("HandleWood" + n)
                o["HandleWood" + n] = side(wood_tip(side(w, s)), s)
        return o
    S_ = shoulder_hybrid(sh) if sh.name == "hybrid" else shoulder(sh)
    soft = sh.name in ("flow", "hybrid")
    for s, n in ((1, "Left"), (-1, "Right")):
        tip = prism_xz([(-300, ROOT), (EDGE, ROOT), (XF, -9), (XF, 0), (-300, 0)], 5, 40)   # the wood's thin tip gives way to the metal
        w = part("HandleWood" + n) - side(tip, s)
        o["HandleWood" + n] = b.Compound([q for q in w.solids() if q.volume > 5])
        bone = part("HandleBone" + n)
        if s > 0:
            bone = lever_side(bone)
        o["HandleBone" + n] = one(bone + (side(S_, s) - o["HandleWood" + n]))
        if s > 0:
            if soft:                                    # the two ideas, each can be left out
                i = inlay()
                o["HandleBone" + n], o["HandleWoodInlay"] = one(o["HandleBone" + n] - (i + i.moved(b.Location((0, 1.0, 0))))), i
        if soft:
            m = lambda q: side(q, s)
            bed, strip = seal(sh, S_, b.Compound([m(q) for q in o["HandleWood" + n].solids()]), 0.6 if sh.name == "hybrid" else 1.4)
            for v in bed:
                o["HandleBone" + n] = one(o["HandleBone" + n] - m(v))
                o["HandleWood" + n] = b.Compound([q for q in (o["HandleWood" + n] - m(v)).solids() if q.volume > 5])
            o["HandleSeal" + n] = b.Compound([q for v in strip for q in m(v).solids()])
    return o


TOPC = [19.35, (20.7, 6.0), (21.4, 5.0), (22.0, 4.0), (22.55, 3.0), (23.02, 2.0), (23.34, 1.0), (23.45, 0.0)]      # keep: the handle's top corner touches the riser; here 0.5 beside it, like today's bow piece


def bow(sh, back=0.5):
    """two wings redrawn to the handle's own rear outline, one even set-back; the core between the ears, nose, slot and holes as today"""
    own = loc("HandleBowPiece-1")                                    # drawn in the part's own exact axes (x out of the face, y sideways, z up it); N, U above are 0.00006 rad off
    ax = b.Plane((0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))        # local: sideways, up the face, out of the face
    old = ax.to_local_coords(b.import_step(STEP / "HandleBowPiece.step").solids()[0])
    E, T, r = 9.2, 10.0, 5.8                                         # ears' outside, plate, top corner
    W, up = CHEEK[-1][1] - back, 7.1
    F, H = E + 3.0, 5.9                                              # the ear's fillet ends at F; above H its end and the top chamfer stay today's
    core = one(old & b.Solid.make_box(2 * E, 80, 60, b.Plane((-E, -40, -1))) + [old & b.Solid.make_box(F - E, 10, 30, b.Plane((x, H, -1))) for x in (E, -F)])
    if sh.name == "slim":                                            # round ends about the outer screws
        R = 8.0
        top, bot = (15 + np.sqrt(R * R - up * up), up), (15.0, -R)
        ln = [b.Edge.make_line((F, up), top), b.Edge.make_three_point_arc(top, (15 + R, 0.0), bot), b.Edge.make_line(bot, (E, -R)), b.Edge.make_line((E, -R), (E, H))]
    else:
        k = [(y - back, sh.low + z / U[1]) for z, y in CHEEK]
        c, m = (W - r, up - r), np.sqrt(.5) * r
        ln = [b.Edge.make_line((F, up), (c[0], up)), b.Edge.make_three_point_arc((c[0], up), (c[0] + m, c[1] + m), (W, c[1])), b.Edge.make_line((W, c[1]), k[-1]),
              b.Edge.make_spline([V(*q) for q in k[::-1]]), b.Edge.make_line(k[0], (E, k[0][1])), b.Edge.make_line((E, k[0][1]), (E, H))]
    ln += [b.Edge.make_line((E, H), (F, H)), b.Edge.make_line((F, H), (F, up))]
    lo = min(e.bounding_box().min.Y for e in ln)
    w = b.Solid.extrude(b.Face(b.Wire(ln)), V(0, 0, T))
    if sh.name == "keep":                                            # the handle side's own end outline, as read 0.3 in front of the face; underside goes on at the handle's own slope, 0.2 per mm
        def ring(h, dz, ins=0.0):
            hi = np.array([(TOPC[0], up)] + TOPC[1:])
            bt = np.array([(23.45, -9.7), (23.22, -10.65), (22.8, -11.08), (22.0, -11.48), (21.2, -11.69), (20.0, -11.87), (18.4, -11.99)]) + (0, dz)

            def off(k, t0, t1):                                      # inwards by ins
                t = np.gradient(k, axis=0)
                t[0], t[-1] = t0, t1
                t /= np.linalg.norm(t, axis=1)[:, None]
                return k + np.c_[t[:, 1], -t[:, 0]] * ins
            hi, bt = off(hi, (1, 0), (0, -1)), off(bt, (0, -1), (-1, 0))
            q = lambda c: V(c[0], c[1], h)
            t_, l_ = (E, up - ins), (E, -11.99 + dz + ins)
            return b.Wire([b.Edge.make_line(q(t_), q(hi[0])), b.Edge.make_spline([q(c) for c in hi]), b.Edge.make_line(q(hi[-1]), q(bt[0])), b.Edge.make_spline([q(c) for c in bt]),
                           b.Edge.make_line(q(bt[-1]), q(l_)), b.Edge.make_line(q(l_), q(t_))])
        w = one(b.Solid.make_loft([ring(0, 0), ring(T - 1, -0.2 * (T - 1))], True) + b.Solid.make_loft([ring(T - 1, -0.2 * (T - 1)), ring(T, -0.2 * T, 1.0)], True))
        w = w - b.Solid.make_box(F - E, 10, 30, b.Plane((E, H, -1)))
    if sh.name == "keep":
        lo = -20.0
    else:
        rim = [e for e in w.faces().sort_by(b.Axis.Z)[-1].edges() if not (e.center().X < F + 0.01 and e.center().Y > lo + 0.01)]
        w = one(w.chamfer(1.0, None, rim))
    # R3 from wing to ear, as today
    fil = b.Face(b.Wire([b.Edge.make_line((E, 0, T), (E + 3, 0, T)), b.Edge.make_three_point_arc((E + 3, 0, T), (E + 3 - 3 * np.sqrt(.5), 0, T + 3 - 3 * np.sqrt(.5)), (E, 0, T + 3)), b.Edge.make_line((E, 0, T + 3), (E, 0, T))]))
    fil = b.Solid.extrude(fil, V(0, H - lo - 1, 0)).moved(b.Location((0, lo + 1, 0)))
    if sh.name == "keep":                                            # its low end: on with the underside, bevelled with the rim
        fil = fil & poly([(E - 1, -11.99 - .2 * (T - 1), T - 1), (E - 1, -11.99 - .2 * T + 1, T), (E - 1, -11.99 - .2 * T + 1, 30), (E - 1, 30, 30), (E - 1, 30, T - 1)], (6, 0, 0))
    cyl = lambda z, d, h: b.Solid.make_cylinder(d / 2, h, b.Plane((15, 0, z)))
    w = one(one(w + fil) - cyl(-1, 6.6, 30))
    w = one(w - cyl(9.15, 11.0, 30))
    # the slot's low bevel looks into the slot, no set-up sees it (it was filed): square there
    for x0, d in ((4.9, -0.7), (-5.5, 0.7)):
        sl = core & b.Solid.make_box(0.6, 4.5, 8.0, b.Plane((x0, -26, 28.5)))
        for g in (d / 2, d):
            core = one(core + sl.moved(b.Location((g, 0, 0))))
    new = one(one(core + w) + w.mirror(b.Plane.YZ))
    return ax.from_local_coords(new).moved(own)


def write(d, n, s):
    if not s.is_valid:
        s = s.fix()
    b.export_step(s, str(d / f"{n}.step"))
    s = b.import_step(d / f"{n}.step")                               # fresh, so no old triangles are reused and the mesh closes
    b.export_stl(s, str(d / f"{n}.stl"), tolerance=0.03, angular_tolerance=0.15)
    print(n, "mm3", round(s.volume, 1), "valid", s.is_valid, flush=True)


if __name__ == "__main__":
    sh = Shape(sys.argv[1])
    d = Path("scratch/rear") / (sh.name + ("_soft" if "soft" in sys.argv else "_smooth" if "smooth" in sys.argv else ""))
    d.mkdir(exist_ok=True)
    want = sys.argv[2:] or ["sides", "halves", "bow"]
    if "sides" in want:
        for n, s in handle_sides(sh).items():
            if n == "_plate":
                b.export_stl(s, str(d / "_plate_add.stl"), tolerance=0.03)
                continue
            write(d, n, s)
    if "halves" in want:
        for n, s in halves(sh).items():
            write(d, n, s)
    if "bow" in want:
        write(d, "HandleBowPiece", bow(sh))
