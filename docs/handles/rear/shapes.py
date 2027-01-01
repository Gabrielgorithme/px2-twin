"""HANDLE-REAR-LOOK: the rear of the folding handle drawn as one, three characters -> scratch/rear/<name>/*.step (frame B), *.stl.
flow: one round line (R 60) under the handle that runs into the bow piece's own low side without a corner; grip halves swell up to it.  wedge: a short round, then one straight line on through the bow piece.  slim: the line of flow, bow piece slimmed to two round ends.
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
CHEEK = json.load(open("docs/handles/rear/flank.json", encoding="utf-8"))["rows"]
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


XS = [-290.0, -293.0, -295.0, -297.0, -299.5, -302.0, -305.0, -308.0, -311.0, -314.0, -317.0, -320.0]


def flank(sh):
    """the handle's low outside, one skin through metal and wood: today's round at x -290 carried back along the line"""
    w = []
    for x in XS:
        z0 = sh.S(x)
        p = [V(x, y + Y0, z0 + z) for z, y in CHEEK]
        q = [V(x, CHEEK[-1][1] + Y0, z0 + CHEEK[-1][0]), V(x, 5 + Y0, z0 + CHEEK[-1][0]), V(x, 5 + Y0, z0), p[0]]
        w.append(b.Wire([b.Edge.make_spline(p), b.Edge.make_line(q[0], q[1]), b.Edge.make_line(q[1], q[2]), b.Edge.make_line(q[2], q[3])]))
    return b.Solid.make_loft(w, False)


def below(sh):
    """everything lower than the flank's top line, behind x -290"""
    xs = np.linspace(XF, -322, 17)
    return prism_xz([(x, sh.S(x) + CHEEK[-1][0]) for x in xs] + [(-322, -12), (XF, -12)], 5 + Y0, 40)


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
    low = below(sh)
    cheek = prism_xz([(-322, -12), (-280, -12), (-280, 5.6), (-322, 5.6)], 17.2 + Y0, 40) + prism_xz([(-322, 5.6), (-280, 5.6), (-280, 30), (-322, 30)], 20 + Y0, 40)
    for s, n in ((1, "Left"), (-1, "Right")):
        body, wood = part("Handle" + n), part("HandleCheek" + n)
        b0 = prism_xz([(-322, -12), (-280, -12), (-280, 30), (-322, 30)], 10.5 + Y0, 40) - cheek
        o["Handle" + n] = one((body - side(low, s)) + side(E & b0, s))
        o["HandleCheek" + n] = one((wood - side(low, s)) + side(E & cheek, s))
    plate = b.import_step("scratch/rear/step/MidPlate2_trim.step").solids()[0]
    o["_plate"] = E & prism_xz([(-322, -12), (-280, -12), (-280, 30), (-322, 30)], 7.5 + Y0, 10.5 + Y0)
    return o


WIDE = [(-290.0, 18.7), (-293.0, 18.35), (-297.0, 18.15), (-301.0, 18.0), (-305.0, 17.5), (-308.5, 16.3), (-311.0, 14.4), (-312.6, 12.2), (-313.3, 10.4)]
ROOT = -15.0


def shoulder(sh):
    """the grip half's swell: today's wood outline at x -290 carried back, its top 0.4 under the handle's line, one round at the rear; melts into the half's side at z -15"""
    w = []
    for x, wide in WIDE:
        zt = sh.S(x) - GAP
        g = (wide - 9.15) / (18.7 - 9.15)
        k = [(ROOT + (z - ROOT) * (zt - ROOT) / (-3.4 - ROOT), 9.15 + (v - 9.15) * g) for z, v in WOOD] + [(ROOT, 9.15)]
        p = [V(x, v + Y0, z) for z, v in k]
        q = [V(x, 6.0 + Y0, zt), V(x, 6.0 + Y0, ROOT)]
        w.append(b.Wire([b.Edge.make_spline(p), b.Edge.make_line(p[-1], q[1]), b.Edge.make_line(q[1], q[0]), b.Edge.make_line(q[0], p[0])]))
    s = b.Solid.make_loft(w, False)
    # the key's room (ends at 7.0 either side) stays: the window in the lip, 0.3 deeper than the key
    key = prism_xz([(-307.95, -7.6), (-307.35, -4.4), (-305.9, -3.95), (-291.3, -7.05), (-290.6, -9.0), (-290.2, -11.0), (-292.5, -12.6), (-306.9, -9.55)], 4 + Y0, 7.3 + Y0)
    return s - key


def halves(sh):
    o = {}
    S_ = shoulder(sh)
    for s, n in ((1, "Left"), (-1, "Right")):
        o["HandleBone" + n] = one(part("HandleBone" + n) + side(S_, s))
        tip = prism_xz([(-300, ROOT), (XF, ROOT), (XF, 0), (-300, 0)], 5, 40)          # the wood's thin tip gives way to the metal
        w = part("HandleWood" + n) - side(tip, s)
        o["HandleWood" + n] = b.Compound([q for q in w.solids() if q.volume > 5])
    return o


def bow(sh, back=0.5):
    """plate redrawn to the handle's own rear outline, one even set-back; ears, nose, slot, holes as today"""
    old = part("HandleBowPiece")
    n3, u3 = (float(N[0]), 0, float(N[1])), (float(U[0]), 0, float(U[1]))
    W, up, r = CHEEK[-1][1] - back, 7.1, 5.8
    if sh.name == "slim":                                            # round ends about the outer screws
        r, lo = 8.0, -8.0
        pts = None
    q = lambda y, z: V(*P(0, z, y))
    e = []
    for s in (1, -1):
        t = []
        if sh.name == "slim":
            a = np.linspace(np.arcsin(7.1 / 8.0), -np.pi / 2, 3)
            arc = b.Edge.make_three_point_arc(*[q(s * (15 + 8.0 * np.cos(k)), 8.0 * np.sin(k)) for k in a])
            t = [b.Edge.make_line(q(0, 7.1), arc.position_at(0)), arc, b.Edge.make_line(arc.position_at(1), q(0, -8.0))]
        else:
            k = [(y - back, sh.low + z / U[1]) for z, y in CHEEK]
            c = (W - r, up - r)
            m = np.sqrt(.5) * r
            t = [b.Edge.make_line(q(0, up), q(s * c[0], up)), b.Edge.make_three_point_arc(q(s * c[0], up), q(s * (c[0] + m), c[1] + m), q(s * W, c[1])), b.Edge.make_line(q(s * W, c[1]), q(s * k[-1][0], k[-1][1])),
                 b.Edge.make_spline([q(s * y, z) for y, z in k[::-1]]), b.Edge.make_line(q(s * k[0][0], k[0][1]), q(0, k[0][1]))]
        e += t
    f = b.Face(b.Wire(e))
    plate = b.Solid.extrude(f, V(*n3) * 10.0)
    ax = b.Axis(P(0, 0), n3)
    rear = plate.faces().sort_by(ax)[-1]
    plate = one(b.chamfer(rear.edges(), 1.0))
    cut = [P(-1, 20), P(10, 20), P(10, -40), P(-1, -40)]
    xz = [(p[0], p[2]) for p in cut]
    for y0, y1 in ((9.2, 30), (-30, -9.2)):
        old = one(old - prism_xz(xz, y0 + Y0, y1 + Y0))
    new = one(old + plate)
    cyl = lambda y, u, d, h: b.Solid.make_cylinder(d / 2, h, b.Plane(origin=P(u, 0, y), z_dir=n3))
    for y in (0, 15, -15):
        new = new - cyl(y, -1, 6.6, 30)
    for y in (15, -15):
        new = new - cyl(y, 9.15, 11.0, 40)
    new = new - cyl(0, 10.0, 11.0, 50)
    sl = prism_xz([P(u, z)[::2] for u, z in ((11, -10.3), (60, -10.3), (60, -60), (11, -60))], -4.2 + Y0, 4.2 + Y0)
    return one(new - sl)


def middle(sh):
    """rear low corners of the middle: round instead of square (seen from outside over the seam)"""
    m = part("HandleMiddle")
    return m


def write(d, n, s):
    b.export_step(s, str(d / f"{n}.step"))
    b.export_stl(s, str(d / f"{n}.stl"), tolerance=0.03, angular_tolerance=0.15)
    print(n, "mm3", round(s.volume, 1), "valid", s.is_valid, flush=True)


if __name__ == "__main__":
    sh = Shape(sys.argv[1])
    d = Path("scratch/rear") / sh.name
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
