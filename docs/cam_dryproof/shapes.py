"""CAM-DRYPROOF: study cams, built with OpenCASCADE (gmsh) on the export of Gabriel's current LeftCam (nothing in his CAD changes).

Base: docs/fe/inputs/LeftCam_2026-12-23_r02.step (CAM-STRONGER-CAD's export of the saved cam). Part frame, mm, axle (0, 0),
+z = string side. The cam is two layers: the string lobe (z 0..4.2) and the hub with the string post's arm (z -4.2..0.1). Between
z -4.4 and 4.4, inside r 30, only the axle and the cords pass, in both CAD poses. So metal may go wherever no cord and no cutter goes:
  arm   the string post's arm made wider on the string's pull side (z -4.2..0.1), the post's foot blend carried round with it
  neck  the 1.2 mm plate between hub and cable post made wider (z -0.6..0.6)
  wall  the string-side window over that neck filled to full height (z 0..4.2), clear of the post's groove cutter
  low   the string-side notch under the hub filled (z 0..4.2), clear of the string's tail by over 1 mm
  rib   the unused arc of the hub's cable groove, and the corner between hub and cable eye, filled (z -4.2..-0.6)
  prop  a rib inside the string eye, against the post's foot (z 0.1..3.6)
  python -m docs.cam_dryproof.shapes c1 c2 ...      -> docs/cam_dryproof/geom/<tag>.brep + shapes.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BASE = "docs/fe/inputs/LeftCam_2026-12-23_r02.step"
POST, H1 = (12.5805, 8.5594), (-8.1149, 21.3320)
RHO = 2.81e-3

SHAPES: dict[str, dict] = {
    "c1": dict(arm=True),
    "c2": dict(arm=True, neck=True, wall=True),
    "c3": dict(arm=True, neck=True, wall=True, low=True, rib=True),
    "c4": dict(arm=True, neck=True, wall=True, low=True, rib=True, prop=True),
    "d8": dict(arm=True, neckwall=True, low2=True, rib2=True, rib_deg=246.0, rib_tip=1.5, window=0.8),
    "m1": dict(arm=True, neckwall=True, rib2=True, rib_deg=250.0, rib_tip=2.0, rib_gap=0.7, rib_r=1.5),
    "d9": dict(arm=True, neckwall=True, low2=True, rib2=True, rib_deg=250.0, rib_tip=2.0, rib_gap=0.7, rib_r=1.5, window=0.8),
    "d10": dict(arm=True, neckwall=True, low2=True, rib2=True, rib_deg=250.0, rib_tip=2.0, rib_gap=0.7, rib_r=1.5, window=0.8, clear_leg=True),
    "d11": dict(arm=True, neckwall=True, low2=True, rib2=True, rib_deg=250.0, rib_tip=2.0, rib_gap=1.25, rib_r=2.5, window=0.8, clear_leg=True),
    "d12": dict(arm=True, neckwall=True, low2=True, rib2=True, rib_deg=250.0, rib_tip=2.0, rib_gap=0.75, rib_r=2.0, rib_arc=3.47, window=0.8, clear_leg=True),
    # CAM-DRYPROOF-CAD: d12 with the rib tip and its R2.0 round further off the groove cutter's head: 0.07 mm to the side all round (d12: -0.10 at 284 deg)
    # holes: the outlines' overlap points moved into solid metal; d12's cross the axle bore (0.4 mm in at z 0..4.2, a 0.05 mm film at
    # z -0.6) and the cable post's hole
    "d13": dict(arm=True, neckwall=True, low2=True, rib2=True, rib_deg=250.0, rib_tip=2.0, rib_gap=0.75, rib_r=2.0, rib_arc=3.57, rib_tan=True, holes=True, window=0.8, clear_leg=True),
}


def step_of(tag: str) -> str:
    if tag == "cad":                                                   # CAM-DRYPROOF-CAD: SolidWorks' own export of the edited cam
        return "docs/fe/inputs/LeftCam_2026-12-23_dp4.step"
    return BASE if tag == "today" else f"docs/cam_dryproof/geom/{tag}.brep"


def _mid(a, s):
    """Middle of the short arc from a to s about (s[2], s[3])."""
    ux, uy = a[0] + s[0] - 2 * s[2], a[1] + s[1] - 2 * s[3]
    r, u = math.hypot(s[0] - s[2], s[1] - s[3]), math.hypot(ux, uy)
    return s[2] + r * ux / u, s[3] + r * uy / u


def _poly(occ, segs, z0, z1):
    """Prism of a closed outline; segs = [(x, y)] points, or (x, y, cx, cy) = arc from the last point to (x, y)."""
    P = [occ.addPoint(s[0], s[1], z0) for s in segs]
    cu = []
    for i, s in enumerate(segs):
        a, b = P[i - 1], P[i]
        cu.append(occ.addLine(a, b) if len(s) == 2 else occ.addCircleArc(a, occ.addPoint(*_mid(segs[i - 1], s), z0), b, center=False))
    f = occ.addPlaneSurface([occ.addCurveLoop(cu)])
    return [d for d in occ.extrude([(2, f)], 0, 0, z1 - z0) if d[0] == 3]


def _arm(occ, s):
    # from the lug's corner beside the cable groove's end, clear of the latched cable by 1.5 mm, tangent to the post's R4
    x = s.get("arm_x", 14.9)
    a = math.atan2(-1.5, 3.7)                                        # touches the post's circle at this angle
    q = (POST[0] + 4 * math.cos(a), POST[1] + 4 * math.sin(a))
    return _poly(occ, [(8.0, 0.0), *([(10.0, -1.9), (10.4, -2.2)] if s.get("neckwall") else [(10.0, -1.9), (10.95, -1.9)]), (x, 1.0), q, (POST[0], POST[1]), (8.0, 8.0)], -4.2, 0.1)


def _blend(occ, cam, R=8.0, r=0.2):
    """CAM-STRONGER's post foot (R8 + r0.2, z 0.1..0.6) all round, on the wider arm."""
    z0, z1 = 0.1, 0.6
    rc, ZC = 4.0 + r, z0 + R
    RC = rc + math.sqrt((R - r) ** 2 - (ZC - z1) ** 2)
    T = (RC + R * (rc - RC) / (R - r), ZC + R * (z1 - ZC) / (R - r))
    q = lambda rr, zz: occ.addPoint(POST[0] + rr, POST[1], zz)  # noqa: E731
    A, B, C, D, E, F = q(RC, z0), q(*T), q(4.0, z1), q(3.6, z1), q(3.6, 0.0), q(RC, 0.0)
    cu = [occ.addCircleArc(A, q(RC, ZC), B), occ.addCircleArc(B, q(rc, z1), C), occ.addLine(C, D), occ.addLine(D, E), occ.addLine(E, F), occ.addLine(F, A)]
    f = occ.addPlaneSurface([occ.addCurveLoop(cu)])
    ring = [d for d in occ.revolve([(2, f)], *POST, 0, 0, 0, 1, 2 * math.pi) if d[0] == 3]
    rec = occ.addRectangle(4.5, -4.0, 0.05, 14.0, 18.0)
    sec, _ = occ.intersect([(2, rec)], [cam], removeObject=True, removeTool=False)
    pr = [d for d in occ.extrude([d for d in sec if d[0] == 2], 0, 0, 0.55) if d[0] == 3]
    out, _ = occ.intersect(ring, pr)
    return [d for d in out if d[0] == 3]


def _neck(occ, s):
    # right edge: from the arm's top edge over an R4 inside corner up to the cable post's outline
    return _poly(occ, [(-3.0, 9.0), (3.0, 9.0), (4.6, 11.665), (0.121, 15.637, 4.121, 15.637), (-0.115, 21.332), (-4.0, 21.0), (-6.0, 14.0)], -0.6, 0.6)


def _wall(occ, s):
    # string-side window: up to R 9.1 round the string post (its groove cutter needs 8.5), below y 14.6 (the groove end's cutter)
    R = s.get("wall_R", 9.1)
    p = lambda a: (POST[0] + R * math.cos(math.radians(a)), POST[1] + R * math.sin(math.radians(a)))  # noqa: E731
    a0, a1 = p(202.0), p(164.0)
    return _poly(occ, [(0.0, 5.3), a0, (*a1, *POST), (2.2, 13.6), (0.6, 14.6), (-2.0, 14.6), (-5.0, 14.0), (-5.0, 9.0)], 0.0, 4.2)


def _fil(p0, p1, p2, r):
    """Corner p1 of the outline p0-p1-p2 rounded at r: the two outline points that replace it."""
    n = lambda a, b: ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))  # noqa: E731
    u, v = n(p1, p0), n(p1, p2)
    h = math.acos(u[0] * v[0] + u[1] * v[1]) / 2
    a, b = [(p1[0] + r / math.tan(h) * q[0], p1[1] + r / math.tan(h) * q[1]) for q in (u, v)]
    w = (u[0] + v[0], u[1] + v[1])
    k = r / math.sin(h) / math.hypot(*w)
    return a, (*b, p1[0] + k * w[0], p1[1] + k * w[1])


def _neckwall(occ, s, gmsh):
    """Second pass (d shapes): neck plate with a straight outer edge tangent to the cable post, R3 into the arm, and the window wall
    standing on it with an R0.7 foot; on the arm's side an R1.5 foot turned round the string post's axis."""
    th = math.radians(s.get("neck_deg", 25.0))
    P = (H1[0] + 7.9 * math.cos(th), H1[1] + 7.9 * math.sin(th))         # 0.1 inside its outline: a clean crossing, not a sliver
    d = (math.sin(th), -math.cos(th))
    arm = lambda x: 11.275 + math.tan(0.119248) * (x - 1.636)  # noqa: E731
    x = 3.0
    for _ in range(30):
        x = P[0] + d[0] * (arm(x) - P[1]) / d[1]
    c = (x, arm(x))
    a, b = _fil((c[0] + 6, arm(c[0] + 6)), c, P, s.get("neck_r", 3.0))
    NECK = [(-6.0, 14.0), (-3.0, 8.0), (4.0, 8.0), (a[0], a[1] - 2.0), a, b, P, *([(-2.1, 21.3), (-5.1, 16.1)] if s.get("holes") else [(-6.0, 22.0)])]
    neck = _poly(occ, NECK, -0.6, 0.6)
    R, cx = s.get("wall_R", 9.0), 1.0
    p = lambda q: (POST[0] + R * math.cos(math.radians(q)), POST[1] + R * math.sin(math.radians(q)))  # noqa: E731
    a0, a1 = p(214.0), p(164.0)
    lobe = lambda y: -2.3 + 0.4 * (y - 14.6)  # noqa: E731       # the lobe's wall
    for _ in range(60):                                                # the end's corner round runs straight into the R2.5 against the lobe
        r = a1[0] - cx
        e, g = _fil((cx + 1, a1[1] + r), (lobe(a1[1] + r), a1[1] + r), (lobe(18.3), 18.3), 2.5)
        cx += 0.5 * (e[0] - cx)
    foot = [(2.0, 3.0), (a0[0] + 1.0, a0[1] - 0.8)] if not s.get("clear_leg") else [(5.2, 5.55)]      # clear_leg: off the groove cutter's run along the eye's leg
    wall = _poly(occ, [(0.0, 5.3), *foot, (a1[0] + 1.6, 8.0), (a1[0], a1[1]), (*e, cx, a1[1]), g, (-3.4, 17.0), (-5.0, 14.0), (-5.0, 9.0)], 0.0, 4.2)
    bodies, _ = occ.fuse(neck, wall)
    occ.synchronize()
    E = []
    for _, k in gmsh.model.getBoundary(gmsh.model.getBoundary([bodies[0]], oriented=False), combined=False, oriented=False):
        q = gmsh.model.getBoundingBox(1, k)
        if abs(q[2] - 0.6) < 1e-3 and abs(q[5] - 0.6) < 1e-3 and q[1] > a1[1] - 0.05 and q[4] < 17.6 and q[0] > -2.0 and k not in E:
            if abs(q[4] - b[1]) > 1e-3 and abs(q[1] - a[1]) > 1e-3 and not (q[3] > c[0] - 0.3):       # not the neck's own outline
                E.append(k)
    print("   foot edges", [[round(v, 2) for v in gmsh.model.getBoundingBox(1, k)] for k in E], "neck", [round(v, 2) for v in (*a, *b, *P)], flush=True)
    bodies = [d for d in occ.fillet([bodies[0][1]], E, [s.get("foot_r", 0.7)]) if d[0] == 3]
    # what the arm's floor keeps free round the string post: a turned pocket R 9.1 with an R1.5 foot, z 0.1 up
    rf = 1.5
    q = lambda rr, z: occ.addPoint(POST[0] - rr, POST[1], z)  # noqa: E731
    A, C, D, F, G = q(0, 0.1), q(R - rf, 0.1), q(R, 0.1 + rf), q(R, 5.0), q(0, 5.0)
    cu = [occ.addLine(A, C), occ.addCircleArc(C, q(R - rf, 0.1 + rf), D), occ.addLine(D, F), occ.addLine(F, G), occ.addLine(G, A)]
    tool = [d for d in occ.revolve([(2, occ.addPlaneSurface([occ.addCurveLoop(cu)]))], *POST, 0, 0, 0, 1, 2 * math.pi) if d[0] == 3]
    out, _ = occ.cut(bodies, tool)
    return [d for d in out if d[0] == 3]


def _low2(occ, s):
    # full height to x 7.75 (string's tail 1.7 mm away), the thin shelf under it straight from the hub's corner to the string's dead end
    hub = [(2.2875, -6.2), (4.6, -3.2), (5.55, -0.1)] if s.get("holes") else [(5.0, 0.0)]
    return (_poly(occ, [*hub, (7.2, -0.4), (7.75, -4.0), (7.75, -8.0), (7.2, -14.6), (5.0, -14.0), (1.5, -8.0)], 0.0, 4.2)
            + _poly(occ, [(5.0, -3.0), (9.0, -5.0), (9.55, -5.4), (9.35, -18.3), (7.0, -18.0), (5.0, -14.0)], 0.0, 0.6))


def _low(occ, s):
    return _poly(occ, [(5.0, -2.0), (7.0, -2.9), (7.6, -5.5), (7.9, -14.0), (5.0, -14.0), (1.5, -8.0)], 0.0, 4.2)


def _rib(occ, s):
    # right of the cable eye's leg (cord centre line (-2.76, 15.79) - (-9.6, 9.2)) by the cord's radius + 0.4 mm
    g = 1.261 + 0.4
    n = (0.694, -0.720)
    a, b = (-3.45 + g * n[0], 15.13 + g * n[1]), (-9.0 + g * n[0], 9.78 + g * n[1])
    c = 14.5 - 3.25                                                  # head of the cable groove's cutter at the leg's tangent point, (-1.5, 14.5)
    t = lambda y: (a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]), y)  # noqa: E731
    th = math.radians(217.0)
    e = (-1.5 + 3.25 * math.cos(th), 14.5 + 3.25 * math.sin(th))
    return _poly(occ, [(2.6, 10.6), (2.6, 11.42), (1.4, 11.28), (-1.5, c), (*e, -1.5, 14.5), t(e[1] - 0.6), b, (-6.3, 6.0), (0.0, 8.0)], -4.2, -0.6)


def _window(occ, s):
    """The lightening window nearest the string's dead end made smaller: metal to add, new opening to cut (square edges)."""
    k, c = s["window"], (0.44, -22.5)                                      # how much thicker the rim gets; the dead end's R10 centre
    u = lambda q, r: (c[0] + r * math.cos(math.radians(q)), c[1] + r * math.sin(math.radians(q)))  # noqa: E731
    fill = _poly(occ, [(-8.2, -29.75), (c[0], -29.75), (*u(-45, 7.25), *c), (*u(45, 7.25), *c), (-2.2, -11.0), (-6.9, -13.4), (-10.8, -25.3), (-10.4, -28.4)], 0.0, 4.2)
    R = 6.0 - k
    q, d, left = u(51.7, R), (-0.7848, 0.6198), lambda y: -5.1 + 0.39 * (y + 15.0)
    m = (left(q[1]) - q[0]) / (d[0] - 0.39 * d[1])
    A, C = (q[0] + d[0] * m, q[1] + d[1] * m), (left(c[1] - R), c[1] - R)
    a, b = _fil(q, A, C, 2.3)
    e, g = _fil(A, C, (c[0], c[1] - R), 2.5)
    return fill, _poly(occ, [(c[0], c[1] - R), (*u(0, R), *c), (*q, *c), a, b, e, g], -1.0, 5.0)


def _rib2(occ, s, gmsh):
    """The rib with its corner rounded and an R1 round where it meets the plate over it (z -0.6), carried along the arm's top edge."""
    g = 1.261 + s.get("rib_gap", 0.4)
    n = (0.694, -0.720)
    a, b = (-3.45 + g * n[0], 15.13 + g * n[1]), (-9.0 + g * n[0], 9.78 + g * n[1])
    t = lambda y: (a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]), y)  # noqa: E731
    arm = lambda x: 11.275 + math.tan(0.119248) * (x - 1.636)  # noqa: E731
    th = math.radians(s.get("rib_deg", 238.0))
    e = (-1.5 + 3.25 * math.cos(th), 14.5 + 3.25 * math.sin(th))        # the groove cutter's head at the leg's tangent point, + 0.25 mm
    q, o = (-1.5, 11.25), (-1.5, 14.5)
    if s.get("rib_arc"):                                                # d12: the wall stands off the cutter's true last axis position, far enough for the round
        o = (H1[0] + 9.5 * math.cos(math.radians(313.0)), H1[1] + 9.5 * math.sin(math.radians(313.0)))
        w0 = math.radians(272.0)
        if s.get("rib_tan"):                                            # the wall on to the arm leaves that arc tangent, so nothing of it comes nearer
            w0 = math.atan2(11.55 - o[1], 1.4 - o[0]) - math.acos(s["rib_arc"] / math.hypot(1.4 - o[0], 11.55 - o[1]))
        q, e = [(o[0] + s["rib_arc"] * math.cos(w), o[1] + s["rib_arc"] * math.sin(w)) for w in (w0, th)]
    u, v = _fil(e, t(e[1] - 0.1), b, s.get("rib_tip", 0.7))
    low = _poly(occ, [(-6.0, 5.5), (0.0, 8.0), (10.0, 8.0), (10.0, arm(10.0) - 0.05), (1.4, 11.55), q, (*e, *o), u, v, b], -4.2, -0.6)
    slab = _poly(occ, [(-12.0, 4.0), (12.0, 4.0), (12.0, 17.0), (-12.0, 17.0)], -0.6, 0.0)
    body, _ = occ.fuse(low, slab)
    occ.synchronize()
    E = []
    for _, k in gmsh.model.getBoundary(gmsh.model.getBoundary([body[0]], oriented=False), combined=False, oriented=False):
        q = gmsh.model.getBoundingBox(1, k)
        if abs(q[2] + 0.6) < 1e-3 and abs(q[5] + 0.6) < 1e-3 and q[1] > 8.4 and q[0] > -8.0 and q[3] < 10.1 and k not in E:
            E.append(k)
    body = [d for d in occ.fillet([body[0][1]], E, [s.get("rib_r", 1.0)]) if d[0] == 3]
    # keep the rib and its round only: below z -0.6, and where the neck plate is above it
    box = occ.addBox(-13, 3, -4.3, 26, 15, 3.7 + 0.05)
    out, _ = occ.intersect(body, [(3, box)])
    if s.get("neckwall"):
        y0 = 6.2 if s.get("holes") else 4.0
        plate = _poly(occ, [(-12.0, y0), (12.0, y0), (12.0, 11.9), (6.0, 11.9), (4.3, 12.3), (3.9, 12.9), (3.0, 15.5), (-12.0, 15.5)], -4.3, 0.0)
        out, _ = occ.intersect(out, plate)
    return [d for d in out if d[0] == 3]


def _prop(occ, s):
    # inside the eye's legs, 0.3 mm off the served cord
    return _poly(occ, [(11.05, 5.4), (11.75, 2.2), (12.45, 2.2), (13.7, 5.4), (12.5, 7.0)], 0.05, 3.6)


def _edges(gmsh, vol, pick):
    out = []
    for _, c in gmsh.model.getBoundary(gmsh.model.getBoundary([vol], oriented=False), combined=False, oriented=False):
        b = gmsh.model.getBoundingBox(1, c)
        if pick(b) and c not in out:
            out.append(c)
    return out


def build(tag: str) -> dict:
    import gmsh
    s = SHAPES[tag]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("Geometry.OCCBoundsUseStl", 1)
    try:
        occ = gmsh.model.occ
        cam = occ.importShapes(str(REPO / BASE))[0]
        v0, info = occ.getMass(*cam), dict(tag=tag, features=s, added_mm3={})

        def add(k, tools):
            nonlocal cam
            v = occ.getMass(*cam)
            res, _ = occ.fuse([cam], tools)
            vols = [d for d in res if d[0] == 3]
            assert len(vols) == 1, (k, vols)
            cam = vols[0]
            info["added_mm3"][k] = round(occ.getMass(*cam) - v, 2)
            print("  ", k, info["added_mm3"][k], flush=True)

        if s.get("neckwall"):
            add("neckwall", _neckwall(occ, s, gmsh))
        for k, fn in (("arm", _arm), ("low2", _low2), ("neck", _neck), ("wall", _wall), ("low", _low), ("rib", _rib)):
            if s.get(k):
                add(k, fn(occ, s))
        if s.get("window"):
            fill, hole = _window(occ, s)
            add("window", fill)
            v = occ.getMass(*cam)
            cam = [d for d in occ.cut([cam], hole)[0] if d[0] == 3][0]
            info["added_mm3"]["window"] = round(info["added_mm3"]["window"] + occ.getMass(*cam) - v, 2)
        if s.get("rib2"):
            add("rib2", _rib2(occ, s, gmsh))
        if s.get("arm"):
            add("blend", _blend(occ, cam))
        if s.get("prop"):
            add("prop", _prop(occ, s))
        occ.synchronize()
        for name, r, pick in s.get("fillets", []):
            occ.synchronize()
            E = _edges(gmsh, cam, PICK[pick])
            v = occ.getMass(*cam)
            out = occ.fillet([cam[1]], E, [r])
            cam = [d for d in out if d[0] == 3][0]
            info["added_mm3"][name] = round(occ.getMass(*cam) - v, 2)
        occ.synchronize()
        keep = {cam}
        for k in (2, 1, 0):
            keep |= {(d, abs(t)) for d, t in gmsh.model.getBoundary([cam], combined=False, oriented=False, recursive=False)} if k == 2 else set()
        faces = [d for d in keep if d[0] == 2]
        ed = {(d, abs(t)) for d, t in gmsh.model.getBoundary(faces, combined=False, oriented=False)}
        pt = {(d, abs(t)) for d, t in gmsh.model.getBoundary(list(ed), combined=False, oriented=False)}
        for dim, ok in ((3, {cam}), (2, set(faces)), (1, ed), (0, pt)):
            rm = [d for d in gmsh.model.getEntities(dim) if d not in ok]
            if rm:
                occ.remove(rm)
        occ.synchronize()
        I, c, V = occ.getMatrixOfInertia(*cam), occ.getCenterOfMass(*cam), occ.getMass(*cam)
        m = V * RHO
        info.update(volume_mm3=round(V, 2), base_mm3=round(v0, 2), mass_g=round(m, 3), I_axle_gmm2=round(I[8] * RHO + m * (c[0] ** 2 + c[1] ** 2), 1),
                    com_mm=[round(q, 4) for q in c], faces=len(faces))
        out = REPO / step_of(tag)
        out.parent.mkdir(exist_ok=True)
        gmsh.write(str(out))
        return info
    finally:
        gmsh.finalize()


PICK: dict = {}


def build_core_B(gmsh, step: str, d: float = 4.0) -> None:
    """A shape in frame B with a bonded steel core of diameter d right through the string post and the arm under it (one conformal
    mesh, two bodies): Gabriel's pin idea, same construction as DRY-FIX's core4 (docs/dryfire/dry_fix_variants_geom.py)."""
    from docs.fe.cam.cam_geom import R_PART_TO_B, T_PART_TO_B
    occ = gmsh.model.occ
    cam = [v for v in occ.importShapes(str(REPO / step)) if v[0] == 3]
    core, _ = occ.intersect(cam, [(3, occ.addCylinder(*POST, -5, 0, 0, 10, d / 2))], removeObject=False, removeTool=True)
    occ.fragment(cam, core)
    occ.synchronize()
    vols = gmsh.model.getEntities(3)
    assert len(vols) == 2, vols
    occ.rotate(vols, 0, 0, 0, 0, 0, 1, math.atan2(R_PART_TO_B[0, 1], R_PART_TO_B[0, 0]))
    occ.translate(vols, *[float(t) for t in T_PART_TO_B])
    occ.synchronize()

if __name__ == "__main__":
    f = Path(__file__).with_name("shapes.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for t in sys.argv[1:]:
        res[t] = build(t)
        print(json.dumps(res[t]), flush=True)
        f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
