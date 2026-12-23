"""CAM-FLOW: the dry-fire cam redrawn as one shape (Gabriel 12-23: no inside corner a cutter cannot make, no metal stuck on the hot spots).

Base: the export of his cam before the dry-fire metal, docs/cad/DRYFIRE-GAINS/LeftCam_gr02.step (its tracks, bore, posts, three of its
four windows are kept as they are). Part frame, mm, axle at (0, 0), +z = string side. Four outlines, every joint tangent:
  neck   string side: one straight edge from the cable post to an arc round the string post, on to the hub (string groove's depth all along)
  waist  string side: one long hollow arc (R100) from the hub to the string's dead end, same groove; the hub's arc between the two is his
  arm    the string post's arm: one straight edge from the post into the hub over a round; its top edge runs into the neck over a round
  hub    cable side: the arm's top edge carried on round the hub at its full radius, then down into the cable's groove
  window the one by the dead end: sides parallel to the waist and to the next rib, top level with the ring where the other three end
  python -m docs.cam_flow.shape f1 ...     -> docs/cam_flow/geom/<tag>.step, shape.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_dryproof.shapes import POST, RHO, _blend, _fil, _poly  # noqa: E402

BASE = "docs/cad/DRYFIRE-GAINS/LeftCam_gr02.step"
O, H1, DEAD = (0.0, 0.0), (-8.114873432729656, 21.331970333936098), (0.4394132755192476, -22.50683082039189)      # axes of his CAD
G_DEAD, G_POST, G_HUB = 10.0 - 8.503081736554526, 8.0 - 6.503088922931568, 7.5 - 6.00309146771996       # 1.4969,                                                              # depth of the string's groove
ARM_N = math.degrees(math.atan2(POST[1], POST[0])) + math.degrees(math.acos((11.0 - 4.0) / math.hypot(*POST)))
ARM = lambda x: (11.0 - x * math.cos(math.radians(ARM_N))) / math.sin(math.radians(ARM_N))  # noqa: E731    # the arm's top edge: tangent to the post's R4 and the hub's R11

SHAPES = {
    "f2": dict(plate_r=5.0, arm_r=4.0, arm_deg=-10.0, foot_r=1.49, tip_deg=105.0, web=3.0, ring=13.0),
    "f4": dict(plate_r=5.0, arm_r=4.0, arm_deg=-10.0, foot_r=1.5, web=3.0, ring=13.0, nose_r=5.0, nose_deg=105.0, exit_deg=-60.0),      # cable groove by the real cutter, one line
}


def step_of(tag):
    return BASE if tag == "base" else f"docs/cam_flow/geom/{tag}.step"


def U(deg, r=1.0, c=O):
    return c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg))


def deg(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# the neck's edge touches the cable post's flange (R8) and the arc round the string post; the waist's edge touches hub (R7.5) and dead end (R10)
PH = math.hypot(*POST)
R_POST = PH - 7.5                                                       # arc round the string post, touching the hub's flange
TH_N = deg(H1, POST) + math.degrees(math.acos((8.0 + R_POST) / math.dist(H1, POST)))
TH_H = deg(O, POST)                                                     # where that arc and the hub touch, seen from the axle


def meet(c1, r1, c2, r2, right=True):
    """Crossing of two circles, the one with the larger x (or the smaller)."""
    d, th = math.dist(c1, c2), deg(c1, c2)
    q = math.degrees(math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1)))
    p = U(th + q, r1, c1), U(th - q, r1, c1)
    return max(p) if right else min(p)


R_WAIST = 100.0                                                         # the waist: one long hollow arc touching hub (R7.5) and dead end (R10)
C_WAIST = meet(O, 7.5 + R_WAIST, DEAD, 10.0 + R_WAIST)
TH_W, TH_D = deg(O, C_WAIST), deg(DEAD, C_WAIST)                        # where it touches them


def _groove(occ, runs):
    """The string's groove (his section: 3.0 wide, 1.5 deep, R1.49) along a flange edge, cut run by run. A run is (start, end, outward normal in
    deg, depth at start, depth at end), and for an arc its angle and centre. His three grooves differ by a few
    1e-6 mm in depth: each run starts and ends at the depth it meets, or OpenCASCADE leaves steps that size."""
    r, z0, z1 = 1.49, 0.6, 3.6

    def loop(p, normal_deg, G):
        n = U(normal_deg)
        q = lambda d, z: occ.addPoint(p[0] - d * n[0], p[1] - d * n[1], z)  # noqa: E731
        A, B, C, D, E, F = q(-1.0, z0), q(G - r, z0), q(G, z0 + r), q(G, z1 - r), q(G - r, z1), q(-1.0, z1)
        return occ.addCurveLoop([occ.addLine(A, B), occ.addCircleArc(B, q(G - r, z0 + r), C), occ.addLine(C, D),
                                 occ.addCircleArc(D, q(G - r, z1 - r), E), occ.addLine(E, F), occ.addLine(F, A)])

    out = []
    for start, end, nd, g0, g1, *centre in runs:
        if centre:
            turn, c = centre
            w, n = math.radians(turn), U(nd + turn)
            M = np.eye(2) - np.array([[math.cos(w), -math.sin(w)], [math.sin(w), math.cos(w)]])
            c = np.array(c) + np.linalg.solve(M, -(g1 - g0) * np.array(n))      # turned about a centre 1e-5 mm off: ends at the other depth
            out += occ.revolve([(2, occ.addPlaneSurface([loop(start, nd, g0)]))], *c, 0, 0, 0, 1, w)
        else:
            out += occ.addThruSections([loop(start, nd, g0), loop(end, nd, g1)], makeSolid=True, makeRuled=True)
    return [d for d in out if d[0] == 3]


def _neck(occ, s):
    a, b, c = U(TH_N, 8.0, H1), U(TH_N + 180, R_POST, POST), U(TH_H + 180, R_POST, POST)
    wall = _poly(occ, [U(TH_N, 4.6, H1), a, b, (*c, *POST), U(TH_H, 5.6), U(75, 5.6), U(110, 5.8), (-5.2, 9.0), (-5.0, 14.0), (-4.7, 17.4)], 0.0, 4.2)
    g = _groove(occ, [(a, b, TH_N, G_POST, G_HUB), (b, c, TH_N, G_HUB, G_HUB, TH_H - TH_N, POST)])
    # the plate under it (z -0.6..0.1): same edge, rounded into the arm's top edge
    x = 3.0
    for _ in range(40):
        y = ARM(x)
        x = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
    e, f = _fil(a, (x, ARM(x)), (x + 8, ARM(x + 8)), s["plate_r"])
    plate = [U(TH_N, 4.6, H1), a, e, f, (f[0], f[1] - 2.0), (4.0, 8.5), (-4.0, 8.5), (-5.0, 14.0), (-4.7, 17.4)]
    return wall, g, _poly(occ, plate, -0.6, 0.1), plate


def _foot(occ, c, r, z, a0, a1, out=1, up=1, rf=0.5):
    """Quarter-round foot, radius rf, on a wall that is an arc of radius r about c; out: the floor lies outside (+1) or inside (-1) the arc."""
    q = lambda rr, zz: occ.addPoint(*U(a0, rr, c), zz)  # noqa: E731
    e = 0.05
    P = [q(r - out * e, z - up * e), q(r + out * rf, z - up * e), q(r + out * rf, z), q(r, z + up * rf), q(r - out * e, z + up * rf)]
    cu = [occ.addLine(P[0], P[1]), occ.addLine(P[1], P[2]), occ.addCircleArc(P[2], q(r + out * rf, z + up * rf), P[3]), occ.addLine(P[3], P[4]), occ.addLine(P[4], P[0])]
    f = occ.addPlaneSurface([occ.addCurveLoop(cu)])
    return [d for d in occ.revolve([(2, f)], *c, 0, 0, 0, 1, math.radians(a1 - a0)) if d[0] == 3]


def _straight_foot(occ, a, b, n, z=0.1, rf=0.5):
    """The same foot along a straight wall a-b, floor on the side of the unit normal n."""
    q = lambda d, h: occ.addPoint(a[0] + d * n[0], a[1] + d * n[1], h)  # noqa: E731
    P = [q(-0.05, z - 0.05), q(rf, z - 0.05), q(rf, z), q(0, z + rf), q(-0.05, z + rf)]
    cu = [occ.addLine(P[0], P[1]), occ.addLine(P[1], P[2]), occ.addCircleArc(P[2], q(rf, z + rf), P[3]), occ.addLine(P[3], P[4]), occ.addLine(P[4], P[0])]
    return [d for d in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(cu)]))], b[0] - a[0], b[1] - a[1], 0) if d[0] == 3]


def _waist(occ, s):
    a, b = U(TH_W, 7.5), U(TH_D, 10.0, DEAD)
    body = _poly(occ, [a, (*b, *C_WAIST), U(TH_D, 6.5, DEAD), (4.0, -17.0), (-1.0, -11.0), U(-70, 5.6), U(-30, 5.6), U(TH_W, 5.6)], 0.0, 4.2)
    return body, _groove(occ, [(b, a, TH_D, G_DEAD, G_HUB, TH_W - TH_D, C_WAIST)])


def _waist_feet(occ):
    """R0.5 foot of the waist's edge on the hub's disc (z 0.1), the same on the disc under the lobe (z 0), and the round between the two edges."""
    r, a, b, x = 3.0, U(TH_W, 7.5), U(TH_D, 10.0, DEAD), meet(O, 11.0, C_WAIST, R_WAIST)
    x = min((U(deg(O, C_WAIST) + q, 11.0) for q in _cross(11.0, R_WAIST)), key=lambda p: p[1])
    c = min((U(deg(O, C_WAIST) + q, 11.0 + r) for q in _cross(11.0 + r, R_WAIST - r)), key=lambda p: p[1])      # touches the disc and the waist's edge
    f, g = U(deg(C_WAIST, c), R_WAIST, C_WAIST), U(deg(O, c), 11.0)
    i = U(deg(C_WAIST, x), R_WAIST + 0.6, C_WAIST)                      # a little inside the lobe
    wedge = [i, g, (*f, *c)]
    a0, a1 = deg(C_WAIST, a) % 360, deg(C_WAIST, f) % 360
    foot = _foot(occ, C_WAIST, R_WAIST, 0.1, a0, a1, out=-1)
    foot, _ = occ.intersect(foot, _poly(occ, wedge, 0.0, 1.0) + [(3, occ.addCylinder(0, 0, 0, 0, 0, 1.0, 11.0))])
    under = _foot(occ, O, 11.0, 0.0, -75.0, deg(O, x) + 6.0, up=-1)
    under, _ = occ.intersect(under, _poly(occ, [a, U(deg(O, c), 7.5), g, (*f, *c), (*b, *C_WAIST), (-3.0, -20.0), (0.0, 0.0)], -1.0, 1.0))
    return dict(wedge=_poly(occ, wedge, 0.0, 0.1), foot=[d for d in foot if d[0] == 3], under=[d for d in under if d[0] == 3])


def _cross(r1, r2):
    """Angles (deg, from the line axle to waist centre) where a circle r1 about the axle meets one of r2 about the waist's centre."""
    d = math.dist(O, C_WAIST)
    q = math.degrees(math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1)))
    return q, -q


def _arm(occ, s):
    r = s["arm_r"]
    c = U(s["arm_deg"], 11.0 + r)
    psi = deg(POST, c) + math.degrees(math.acos((4.0 + r) / math.dist(POST, c)))
    a, b = U(psi, 4.0, POST), U(psi + 180, r, c)
    return _poly(occ, [POST, a, b, (*U(s["arm_deg"], 11.0), *c), U(s["arm_deg"], 8.0), (6.0, 6.0)], -4.2, 0.1)


HUB_END = math.degrees(math.atan2(-2.4814, 9.17))                       # his cable floor line ends here, by the arm


def cable_path(s):
    """The groove cutter's centre line on the cable side, one tangent line: round the cable post, over to the hub on a nose, along the hub to
    the end of his floor line, out. Elements ("arc", centre, axis radius, from deg, to deg, which side the hub lies: -1 inside) and ("line", from, to)."""
    rp, rh, rn = 6.5 + 3.0, 9.5 + 3.0, s["nose_r"] + 3.0
    D, w = math.hypot(*H1), math.radians(deg(O, H1) - s["nose_deg"])    # nose centre: on its angle, its arc touching the pass round the post
    h = D * math.cos(w) - math.sqrt((rn + rp) ** 2 - (D * math.sin(w)) ** 2)
    c = U(s["nose_deg"], h)
    a = deg(c, H1)                                                      # nose and post passes touch here
    b = s["nose_deg"] + math.degrees(math.acos(-(rn - rh) / h)) if h > rh - rn else None        # common normal of nose and hub passes
    return [("arc", H1, rp, a + 180 + 360, a + 180), ("arc", c, rn, a, b), ("line", U(b, rn, c), U(b, rh)), ("arc", O, rh, b, 360 + HUB_END),
            ("line", U(HUB_END, rh), tuple(np.add(U(HUB_END, rh), U(s["exit_deg"], 14.0))))]


def _tool(occ, x0, x1, p, n):
    """Half section of his cutter (D6, edge R1.49, 3.0 thick, shank 2.7; cable side) in the plane through p and the unit direction n, from the
    axis out. The real edge is R1.5: R1.49 as in his CAD keeps a 0.01 flat instead of a knife edge, 0.004 mm of difference at most."""
    q = lambda d, z: occ.addPoint(p[0] + d * n[0], p[1] + d * n[1], z)  # noqa: E731
    r, z0, z1 = 1.49, -3.6, -0.6
    A, B, C, E, F, G, H, K = q(0, z1), q(3 - r, z1), q(3, z1 - r), q(3, z0 + r), q(3 - r, z0), q(1.35, z0), q(1.35, -5.0), q(0, -5.0)
    return occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(A, B), occ.addCircleArc(B, q(3 - r, z1 - r), C), occ.addLine(C, E), occ.addCircleArc(E, q(3 - r, z0 + r), F),
                                                  occ.addLine(F, G), occ.addLine(G, H), occ.addLine(H, K), occ.addLine(K, A)])])


def _cut_cable(occ, s):
    """The cutter swept along cable_path. Round the post only its outer half is swept, and only past the hub: his groove there already is that pass."""
    out, P = [], cable_path(s)
    solid = lambda t: [d for d in t if d[0] == 3]  # noqa: E731
    _, c, r, _, a1 = P[0]
    f = _tool(occ, 0, 0, U(a1 - 25, r, c), U(a1 - 25))
    out += solid(occ.revolve([(2, f)], *c, 0, 0, 0, 1, math.radians(75)))
    for e in P[1:4]:
        if e[0] == "arc":
            _, c, r, a0, a1 = e
            f = _tool(occ, 0, 0, U(a0, r, c), U(a0 + 180))
            out += solid(occ.revolve([(2, f)], *c, 0, 0, 0, 1, math.radians(a1 - a0)))
        else:
            _, p, q = e
            n = U(P[1][4] + 180)
            out += solid(occ.extrude([(2, _tool(occ, 0, 0, p, n))], q[0] - p[0], q[1] - p[1], 0))
    p, q = P[4][1], P[4][2]
    out += solid(occ.revolve([(2, _tool(occ, 0, 0, p, U(HUB_END + 180)))], *p, 0, 0, 0, 1, 2 * math.pi))       # the round end the head leaves
    for w in (90, -90):
        out += solid(occ.extrude([(2, _tool(occ, 0, 0, p, U(s["exit_deg"] + w)))], q[0] - p[0], q[1] - p[1], 0))
    return out


def _hub_round(occ):
    """His hub's cable groove filled out to its R11, all the way round: the cutter passes make the new one."""
    a, b = occ.addCylinder(0, 0, -4.2, 0, 0, 3.6, 11.0), occ.addCylinder(0, 0, -4.2, 0, 0, 3.6, 8.0)
    return [d for d in occ.cut([(3, a)], [(3, b)])[0] if d[0] == 3]


def _hub(occ, s, plate, gmsh):
    t, R = s.get("tip_deg", 105.0), 5.0                                            # R11 to there, then an R5 nose and a straight run down to the groove's root
    c = U(t, 11.0 - R)
    ph = math.degrees(math.acos((9.5 - R) / (11.0 - R)))
    m = ARM_N
    if "nose_r" in s:                                                   # full R11 to 148 deg; the nose is what the cutter leaves
        t, ph = 148.0, 0.0
        low = _poly(occ, [(9.0, ARM(9.0)), U(m, 11.0), (*U(t, 11.0), *O), U(t, 7.5), (0.0, 7.5), (9.0, 7.5)], -4.2, -0.6)
    else:
        low = _poly(occ, [(9.0, ARM(9.0)), U(m, 11.0), (*U(t, 11.0), *O), (*U(t + ph, R, c), *c), U(t + ph, 9.5), U(t + ph, 7.5), (0.0, 7.5), (9.0, 7.5)], -4.2, -0.6)
    slab = _poly(occ, [(-13.0, 3.0), (13.0, 3.0), (13.0, 17.0), (-13.0, 17.0)], -0.6, 0.0)
    body, _ = occ.fuse(low, slab)
    occ.synchronize()
    E = []
    for _, k in gmsh.model.getBoundary(gmsh.model.getBoundary([body[0]], oriented=False), combined=False, oriented=False):
        q = occ.getBoundingBox(1, abs(k))
        end = max(abs(q[0] - U(t + ph, 11.0 if "nose_r" in s else 9.5)[0]), abs(q[1] - U(t + ph, 7.5)[1])) < 1e-2      # the radial closing edge, inside the hub
        if abs(q[2] + 0.6) < 1e-3 and abs(q[5] + 0.6) < 1e-3 and q[4] > 7.6 and q[0] > -9.4 and q[3] < 9.01 and not end and q[4] - q[1] < 4 and abs(k) not in E:
            if q[4] > 8.0 and not (abs(q[0] - 9) < 1e-3):
                E.append(abs(k))
    print("   foot edges", [[round(v, 2) for v in occ.getBoundingBox(1, k)] for k in E], flush=True)
    body = [d for d in occ.fillet([body[0][1]], E, [s["foot_r"]]) if d[0] == 3]
    keep = _poly(occ, plate, -4.3, -0.55) + _poly(occ, [(-9.0, 12.0), U(t + ph, 12.0), U(t + ph, 6.5), (0.0, 7.0), (4.0, 8.5), (-4.0, 12.0), (-5.0, 15.0)], -4.3, -0.55) \
        + _poly(occ, [(3.0, 7.0), (9.0, 7.0), (9.0, ARM(9.0)), (plate[3][0], ARM(plate[3][0])), (3.0, 11.0)], -4.3, -0.55)
    keep, _ = occ.fuse(keep[:1], keep[1:])
    print("   trim", [occ.getMass(*d) for d in keep], flush=True)
    out, _ = occ.intersect(body, keep)
    out = sorted({d for d in out if d[0] == 3})
    print("   hub pieces", [(round(occ.getMass(*d), 3), [round(q, 2) for q in occ.getBoundingBox(*d)]) for d in out], flush=True)
    return out


def _window_fill(occ):
    return _poly(occ, [(-7.5, -29.75), (DEAD[0], -29.75), (*U(-45, 7.25, DEAD), *DEAD), (*U(45, 7.25, DEAD), *DEAD), (-2.2, -11.0), (-6.9, -13.4), (-10.9, -25.3), (-10.4, -28.4)], 0.0, 4.2)


def _window(occ, s):
    """The new window by the dead end (R2.5 corners; his R1 edge rounds follow)."""
    r0, top = 8.5 - s["web"], s["ring"]
    left = lambda y: -8.85 + (y + 25.26) * (8.85 - 4.67) / (25.26 - 14.89)  # noqa: E731    # his edge along the rib to the next window
    yb, R, r = DEAD[1] - r0, R_WAIST + 10.0 - r0, 2.5                   # right side: about the waist's centre, touching the arc about the dead end
    A, C = (left(-top), -top), (left(yb), yb)
    e, f = _fil((left(-20.0), -20.0), A, (0.0, -top), r)
    c = (C_WAIST[0] - math.sqrt((R + r) ** 2 - (-top - r - C_WAIST[1]) ** 2), -top - r)      # centre of the corner round between top and right side
    j, k = _fil(A, C, (DEAD[0], yb), r)
    return _poly(occ, [(DEAD[0], yb), (*U(TH_D, r0, DEAD), *DEAD), (*U(deg(C_WAIST, c), R, C_WAIST), *C_WAIST), (c[0], -top, *c), (f[0], f[1]), (*e, f[2], f[3]), j, k], 0.0, 4.2)


def build(tag):
    import gmsh
    s = SHAPES[tag]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        cam = occ.importShapes(str(REPO / BASE))[0]
        v0, info = occ.getMass(*cam), dict(tag=tag, parameters=s, change_mm3={})

        def step(k, tools, op="fuse"):
            nonlocal cam
            v = occ.getMass(*cam)
            # OpenCASCADE can hand the old solid back without an error: the volume each tool shares with the cam says what must change
            both, _ = occ.intersect([cam], tools, removeObject=False, removeTool=False)
            shared = sum(occ.getMass(*d) for d in both if d[0] == 3)
            occ.remove([d for d in both if d not in tools and d != cam], recursive=True)       # a tool wholly inside the cam comes back as itself
            tool = occ.fuse(occ.copy(tools[:1]), occ.copy(tools[1:]))[0] if len(tools) > 1 else occ.copy(tools)
            want = sum(occ.getMass(*d) for d in tool if d[0] == 3) - shared if op == "fuse" else -shared
            occ.remove(tool, recursive=True)
            res, _ = getattr(occ, op)([cam], tools)
            vols = [d for d in res if d[0] == 3]
            assert len(vols) == 1, (k, [(d, occ.getMass(*d), occ.getBoundingBox(*d)) for d in vols])
            cam = vols[0]
            info["change_mm3"][k] = round(occ.getMass(*cam) - v, 2)
            print("  ", k, info["change_mm3"][k], "" if abs(occ.getMass(*cam) - v - want) < 0.03 else f"EXPECTED {want:.2f}", flush=True)

        # his ramp from the hub's disc up to the old waist sticks out past the new edge
        w = lambda d, r: U(TH_W + 180 + d, r, C_WAIST)  # noqa: E731
        step("old ramp off", _poly(occ, [w(2.0, R_WAIST - 4.5), w(2.0, R_WAIST), (*w(6.5, R_WAIST), *C_WAIST), w(6.5, R_WAIST - 4.5)], 0.1, 4.3), "cut")
        step("window filled", _window_fill(occ))
        body, groove = _waist(occ, s)
        step("waist", body)
        step("waist groove", groove, "cut")
        for k, b in _waist_feet(occ).items():
            step("waist " + k, b)
        step("arm", _arm(occ, s))
        wall, groove, floor, plate = _neck(occ, s)
        step("neck", wall)
        step("neck groove", groove, "cut")
        step("neck plate", floor)
        a, b = U(TH_N, 8.0, H1), U(TH_N + 180, R_POST, POST)
        floor = _poly(occ, [(0.0, 0.0), (0.0, 13.0), plate[1], plate[2], plate[3], (12.0, ARM(12.0)), (12.0, 0.0)], 0.0, 1.0)
        feet = _foot(occ, POST, R_POST, 0.1, TH_N + 180, TH_H + 180, out=-1) + _straight_foot(occ, b, plate[2], U(TH_N))
        step("neck foot", [d for d in occ.intersect(feet, floor)[0] if d[0] == 3])
        if "nose_r" in s:
            step("cable groove filled", _hub_round(occ))
        step("hub", _hub(occ, s, plate, gmsh))
        if "nose_r" in s:
            step("cable groove, cutter passes", _cut_cable(occ, s), "cut")
        step("post foot", _blend(occ, cam))
        occ.synchronize()
        step("window cut", _window(occ, s), "cut")
        occ.synchronize()
        E, box = [], (-10.0, -29.0, 6.7, -11.0)
        for _, k in gmsh.model.getBoundary(gmsh.model.getBoundary([cam], oriented=False), combined=False, oriented=False):
            q = occ.getBoundingBox(1, k)
            if (abs(q[2]) < 1e-3 and abs(q[5]) < 1e-3 or abs(q[2] - 4.2) < 1e-3 and abs(q[5] - 4.2) < 1e-3) and q[0] > box[0] and q[1] > box[1] and q[3] < box[2] and q[4] < box[3] and k not in E:
                E.append(k)
        v = occ.getMass(*cam)
        cam = [d for d in occ.fillet([cam[1]], E, [1.0]) if d[0] == 3][0]
        info["change_mm3"]["window rounds"] = round(occ.getMass(*cam) - v, 2)
        occ.synchronize()
        gmsh.model.occ.remove([d for d in occ.getEntities(3) if d != cam], recursive=True)
        occ.synchronize()
        used = {d for d in gmsh.model.getBoundary([cam], oriented=False)}
        used |= {(1, abs(k)) for _, k in gmsh.model.getBoundary(list(used), combined=False, oriented=False)}
        used |= {(0, k) for _, k in gmsh.model.getBoundary([d for d in used if d[0] == 1], combined=False, oriented=False)}
        for dim in (2, 1, 0):
            occ.remove([d for d in occ.getEntities(dim) if d not in used])
        occ.synchronize()
        I, c, V = occ.getMatrixOfInertia(*cam), occ.getCenterOfMass(*cam), occ.getMass(*cam)
        m = V * RHO
        info.update(volume_mm3=round(V, 2), base_mm3=round(v0, 2), mass_g=round(m, 3), I_axle_gmm2=round(I[8] * RHO + m * (c[0] ** 2 + c[1] ** 2), 1),
                    com_mm=[round(q, 4) for q in c], faces=len(gmsh.model.getEntities(2)), box=[round(q, 3) for q in occ.getBoundingBox(*cam)])
        out = REPO / step_of(tag)
        out.parent.mkdir(exist_ok=True)
        gmsh.write(str(out))
        return info
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    f = Path(__file__).with_name("shape.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for t in sys.argv[1:]:
        res[t] = build(t)
        print(json.dumps(res[t]), flush=True)
        f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
