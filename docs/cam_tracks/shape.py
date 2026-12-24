"""CAM-TRACKS: the smooth cam f4 with a groove only where a cord lies, its allowance, or the cutter's way in and out (Gabriel 12-23).

Drawn by f4's own steps on the same base (docs/cam_flow/shape.py). Part frame, mm, axle at (0, 0), +z = string side. Every groove f4 has where no cord lies is filled to the
plain outline, then his cutter (D6, edge R1.5 modelled R1.49, 3.0 thick, shank 2.7) is swept along the paths below:
  string line   STRING_END on the cable post's flange (string at brace leaves at 86.5 deg) .. his track .. DEAD_END on the dead end (the tail
                leaves at -3.9 deg); at both ends straight on along the tangent, so the groove fades out where the outline curves away
  string post   in along one leg of the string's eye, round the far side, out along the other; full metal between the legs
  cable line    in along the left leg of the cable's eye, round the cable post, one straight line to the hub, round the hub, out along the tangent
Also here: the thin step on the cable side (z -0.6..0) between hub and cable post gets one hollow edge (SLAB_R) with an R0.5 foot, and the
window beside it one even R1 edge, which removes the three leaning notches of the original cam.
  python -m docs.cam_tracks.shape t1 ...     -> docs/cam_tracks/geom/<tag>.step, shape.json
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

from docs.cam_dryproof.shapes import POST, RHO, _poly
from docs.cam_flow import shape as F
from docs.cam_flow.shape import C_WAIST, DEAD, G_DEAD, G_POST, H1, O, R_POST, R_WAIST, REPO, TH_D, TH_N, U, _foot, _groove, deg, meet

F4 = "docs/cam_flow/geom/f4.step"
HEAD, SHANK, EDGE = 3.0, 1.35, 1.49
STRING_PULL, STRING_LIE = 266.1, 70.9                                   # string eye: pull direction, and the angle from it where each leg leaves the post (cord R 1.4225, throat 12.0)
CABLE_PULL, CABLE_LIE = 262.9, 50.5                                     # cable eye (cord R 1.261, throat 12.2)

SHAPES = {
    "t5": dict(string_end=60.0, dead_end=3.1, spare=12.0, spare_cable=8.0, hub_end=308.5, exit_deg=-60.0, slab_r=25.0, foot_r=1.5, foot_top=1.7),
}


def step_of(tag):
    return F4 if tag == "f4" else f"docs/cam_tracks/geom/{tag}.step"


def paths(s):
    """The three centre lines of the cutter, elements as docs/cam_flow/shape.cable_path: ("arc", centre, axis radius, from, to deg), ("line", from, to)."""
    a, b = STRING_PULL + STRING_LIE - s["spare"], STRING_PULL - STRING_LIE + s["spare"]        # 325, 207.2: the legs' normals
    lead = tuple(np.add(U(a, 2.5 + HEAD, POST), U(a - 90, 4.5)))        # 4.5 along the leg the head is clear of the post's R4
    post = [("line", tuple(np.add(lead, U(a, 14.0))), lead), ("line", lead, U(a, 2.5 + HEAD, POST)), ("arc", POST, 2.5 + HEAD, a - 360, b),      # over the far side: -35 .. 207 deg
            ("line", U(b, 2.5 + HEAD, POST), tuple(np.add(U(b, 2.5 + HEAD, POST), U(b + 90, 16.0))))]
    rp, rh, D, th = 6.5 + HEAD, 9.5 + HEAD, math.hypot(*H1), deg(O, H1)
    t = th + math.degrees(math.acos((rp + rh) / D))                     # the straight line touching both passes: its normal seen from the axle
    left = CABLE_PULL - CABLE_LIE + s["spare_cable"]                          # 220.4
    e = math.sqrt(11.0 ** 2 - 9.5 ** 2)                                 # along the tangent until the floor line is out of the hub's R11
    p, q = U(left, rp, H1), tuple(np.add(U(s["hub_end"], rh), U(s["hub_end"] + 90, e)))
    lead = tuple(np.add(p, U(left + 90, 4.7)))                          # the leg leaves the R8 flange 4.7 along it
    cable = [("line", tuple(np.add(lead, U(left, 14.0))), lead), ("line", lead, p), ("arc", H1, rp, left, t + 180 - 360), ("line", U(t + 180, rp, H1), U(t, rh)),
             ("arc", O, rh, t, s["hub_end"]), ("line", U(s["hub_end"], rh), q), ("line", q, tuple(np.add(q, U(s["exit_deg"], 14.0))))]
    j = HEAD - G_POST
    a0, a1 = U(s["string_end"], 8.0 + j, H1), U(s["dead_end"], 10.0 + HEAD - G_DEAD, DEAD)
    a2 = tuple(np.add(a1, U(s["dead_end"] + 90, 13.0)))                 # there the floor line has left the waist's edge: turn away, short of the string post
    string = [("line", tuple(np.add(a0, U(s["string_end"] - 90, 20.0))), a0), ("arc", H1, 8.0 + j, s["string_end"], TH_RIM)] + F_RIM(j) + [
        ("arc", DEAD, 10.0 + HEAD - G_DEAD, 270.0 - 360, s["dead_end"]), ("line", a1, a2), ("line", a2, tuple(np.add(a2, U(s["dead_end"], 14.0))))]
    return {"string": string, "string post": post, "cable": cable}


C5, LOBE = (-26.5606, 7.372), (DEAD[0], DEAD[1] + 23.0)                 # his track, kept as it is
TH_RIM = deg(H1, C5) % 360 - math.degrees(math.acos(2.0 / math.dist(H1, C5)))
F_RIM = lambda k: [("line", U(TH_RIM, 8.0 + k, H1), U(TH_RIM, 6.0 + k, C5)), ("arc", C5, 6.0 + k, TH_RIM, 180.0),  # noqa: E731
                   ("line", U(180, 6.0 + k, C5), U(180, 33.0 + k, LOBE)), ("arc", LOBE, 33.0 + k, 180.0, 270.0)]


def _section(occ, p, n, side, lo=-3.0, hi=3.0):
    """Cutter section in the plane through the axis point p and direction n; side -1: shank to -z. lo..hi: which part of the width (0 = axis)."""
    q = lambda d, z: occ.addPoint(p[0] + d * n[0], p[1] + d * n[1], side * z)  # noqa: E731
    r, z0, z1, top = EDGE, 0.6, 3.6, 5.0
    out, arcs = [], []
    if hi > 0:
        A = [q(3 - r, z0), q(3, z0 + r), q(3, z1 - r), q(3 - r, z1), q(SHANK, z1), q(SHANK, top)]
        out = [occ.addCircleArc(A[0], q(3 - r, z0 + r), A[1]), occ.addLine(A[1], A[2]), occ.addCircleArc(A[2], q(3 - r, z1 - r), A[3]), occ.addLine(A[3], A[4]), occ.addLine(A[4], A[5])]
    else:
        A = [q(0, z0), q(0, top)]
        out = [occ.addLine(*A)]
    if lo < 0:
        B = [q(-SHANK, top), q(-SHANK, z1), q(r - 3, z1), q(-3, z1 - r), q(-3, z0 + r), q(r - 3, z0)]
        arcs = [occ.addLine(B[0], B[1]), occ.addLine(B[1], B[2]), occ.addCircleArc(B[2], q(r - 3, z1 - r), B[3]), occ.addLine(B[3], B[4]), occ.addCircleArc(B[4], q(r - 3, z0 + r), B[5])]
    else:
        B = [q(0, top), q(0, z0)]
        arcs = [occ.addLine(*B)]
    return occ.addPlaneSurface([occ.addCurveLoop(out + [occ.addLine(A[-1], B[0])] + arcs + [occ.addLine(B[-1], A[0])])])


def _sweep(occ, e, side, outer=False):
    """The cutter moved along one element; outer: only its half away from the arc's centre (his groove already is the other half)."""
    if e[0] == "arc":
        _, c, r, a, b = e
        f = _section(occ, U(a, r, c), U(a), side, lo=0.0 if outer else -3.0)
        t = occ.revolve([(2, f)], *c, 0, 0, 0, 1, math.radians(b - a))
    else:
        _, p, q = e
        f = _section(occ, p, U(deg(p, q) + 90), side)
        t = occ.extrude([(2, f)], q[0] - p[0], q[1] - p[1], 0)
    return [d for d in t if d[0] == 3]


def _end(occ, p, side):
    """The round the head leaves where it stops or turns."""
    return [d for d in occ.revolve([(2, _section(occ, p, (1.0, 0.0), side, lo=0.0))], *p, 0, 0, 0, 1, 2 * math.pi) if d[0] == 3]


def _sector(occ, c, r0, r1, a0, a1, z0, z1):
    m = (a0 + a1) / 2
    return _poly(occ, [(*U(a0, r0, c), *c), U(a0, r1, c), (*U(m, r1, c), *c), (*U(a1, r1, c), *c), U(a1, r0, c), (*U(m, r0, c), *c)], z0, z1)


WIN = [(-20.7517, 11.9431), (-15.2806, 4.7440), (-26.0280, 7.1791)]     # his window by the cable post: corner centres, R2.5


def _window1(occ, r, z0, z1):
    """The window grown by r - 2.5 all round."""
    seg = []
    for i, c in enumerate(WIN):
        n0, n1 = deg(WIN[i - 1], c) + 90, deg(c, WIN[(i + 1) % 3]) + 90
        seg += [U(n0, r, c), (*U(n1, r, c), *c)]
    return _poly(occ, seg, z0, z1)


def _post_foot(occ, cam, r, z1, R=8.0):
    """The string post's foot on the arm (z 0.1): R8, then r, upright on the R4 at height z1 (f4: r 0.2, z1 0.6)."""
    z0, rc = 0.1, 4.0 + r
    ZC = z0 + R
    RC = rc + math.sqrt((R - r) ** 2 - (ZC - z1) ** 2)
    T = (RC + R * (rc - RC) / (R - r), ZC + R * (z1 - ZC) / (R - r))
    q = lambda rr, zz: occ.addPoint(POST[0] + rr, POST[1], zz)  # noqa: E731
    A, B, C, D, E, G = q(RC, z0), q(*T), q(4.0, z1), q(3.6, z1), q(3.6, 0.0), q(RC, 0.0)
    cu = [occ.addCircleArc(A, q(RC, ZC), B), occ.addCircleArc(B, q(rc, z1), C), occ.addLine(C, D), occ.addLine(D, E), occ.addLine(E, G), occ.addLine(G, A)]
    ring = [d for d in occ.revolve([(2, occ.addPlaneSurface([occ.addCurveLoop(cu)]))], *POST, 0, 0, 0, 1, 2 * math.pi) if d[0] == 3]
    sec, _ = occ.intersect([(2, occ.addRectangle(4.5, -4.0, 0.05, 14.0, 18.0))], [cam], removeObject=True, removeTool=False)       # only over the arm
    pr = [d for d in occ.extrude([d for d in sec if d[0] == 2], 0, 0, z1) if d[0] == 3]
    return [d for d in occ.intersect(ring, pr)[0] if d[0] == 3]


def _cable_fill(occ, a0, a1, r=1.5):
    """The cable post's groove filled to its R8 from a0 to a1, standing on the neck plate with an R1.5 foot (ball mill d 3 from the cable side)."""
    q = lambda d, z: occ.addPoint(*U(a0, d, H1), z)  # noqa: E731
    P = [q(6.0, -3.6), q(6.0, -0.6), q(8.0 + r, -0.6), q(8.0, -0.6 - r), q(8.0, -3.6)]
    cu = [occ.addLine(P[0], P[1]), occ.addLine(P[1], P[2]), occ.addCircleArc(P[2], q(8.0 + r, -0.6 - r), P[3]), occ.addLine(P[3], P[4]), occ.addLine(P[4], P[0])]
    return [d for d in occ.revolve([(2, occ.addPlaneSurface([occ.addCurveLoop(cu)]))], *H1, 0, 0, 0, 1, math.radians(a1 - a0)) if d[0] == 3]


def _slab(occ, R, gmsh):
    """The thin step's new edge: one hollow arc touching the hub (R11) and the cable post (R8), R0.5 foot. Returns metal to add (1 mm past the
    edge) and the tool that then cuts the edge and its foot in one."""
    c = meet(O, 11.0 + R, H1, 8.0 + R, right=False)
    h, p = deg(O, c), deg(H1, c) % 360
    a, b, far, mid = U(h, 11.0), U(p, 8.0, H1), U(132.0, 8.0, H1), U((p + 132.0) / 2, 8.0, H1)
    a1, b1 = U(h, 12.0), U(p, 9.0, H1)
    add = _poly(occ, [a, a1, (*b1, *c), U(p, 7.0, H1), (-9.0, 12.0), (-8.5, 8.0), U(h, 9.8)], -0.6, 0.0)
    off = _poly(occ, [a, (*b, *c), (*mid, *H1), (*far, *H1), U(132.0, 14.0, H1), (-34.0, 20.0), (-34.0, 0.3), (-13.0, 0.3), U(h, 11.7)], -0.7, 0.0)
    occ.synchronize()
    E = []
    for _, k in gmsh.model.getBoundary(gmsh.model.getBoundary(off, oriented=False), combined=False, oriented=False):
        q = occ.getBoundingBox(1, k)
        if abs(q[2]) + abs(q[5]) < 2e-3 and gmsh.model.getType(1, k) != "Line" and k not in E:
            E.append(k)
    assert len(E) == 3, E
    return add, [d for d in occ.fillet([off[0][1]], E, [0.5]) if d[0] == 3]


def build(tag):
    import gmsh
    s = SHAPES[tag]
    P = paths(s)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        cam = occ.importShapes(str(REPO / F.BASE))[0]
        info = dict(tag=tag, parameters=s, change_mm3={})

        def step(k, tools, op="fuse"):
            nonlocal cam
            v = occ.getMass(*cam)
            both, _ = occ.intersect([cam], tools, removeObject=False, removeTool=False)
            shared = sum(occ.getMass(*d) for d in both if d[0] == 3)
            occ.remove([d for d in both if d not in tools and d != cam], recursive=True)
            tool = occ.fuse(occ.copy(tools[:1]), occ.copy(tools[1:]))[0] if len(tools) > 1 else occ.copy(tools)
            want = sum(occ.getMass(*d) for d in tool if d[0] == 3) - shared if op == "fuse" else -shared
            if op == "cut" and len(tools) > 1:                          # shared counts an overlap of two tools twice
                b2, _ = occ.intersect([cam], tool, removeObject=False, removeTool=False)
                want = -sum(occ.getMass(*d) for d in b2 if d[0] == 3)
                occ.remove([d for d in b2 if d not in tool and d != cam], recursive=True)
            occ.remove(tool, recursive=True)
            res, _ = getattr(occ, op)([cam], tools)
            vols = sorted((d for d in res if d[0] == 3), key=lambda d: -occ.getMass(*d))
            assert len(vols) == 1, (k, [(d, occ.getMass(*d), occ.getBoundingBox(*d)) for d in vols])
            cam = vols[0]
            got = occ.getMass(*cam) - v
            info["seconds"] = round(time.time() - t0, 1)
            info["change_mm3"][k] = round(got, 2)
            print("  ", info["seconds"], k, info["change_mm3"][k], "" if abs(got - want) < 0.03 else f"EXPECTED {want:.2f}", flush=True)

        t0, fs = time.time(), F.SHAPES["f4"]
        # 1. f4's own steps (docs/cam_flow/shape.build), without its two string runs and its cable run
        w = lambda d, r: U(F.TH_W + 180 + d, r, C_WAIST)  # noqa: E731
        step("f4: old ramp off", _poly(occ, [w(2.0, R_WAIST - 4.5), w(2.0, R_WAIST), (*w(6.5, R_WAIST), *C_WAIST), w(6.5, R_WAIST - 4.5)], 0.1, 4.3), "cut")
        step("f4: window by the dead end filled", F._window_fill(occ))
        body, g = F._waist(occ, fs)
        occ.remove(g, recursive=True)
        step("f4: waist", body)
        for k, b in F._waist_feet(occ).items():
            step("f4: waist " + k, b)
        step("f4: arm", F._arm(occ, fs))
        wall, g, floor, plate = F._neck(occ, fs)
        occ.remove(g, recursive=True)
        step("f4: neck", wall)
        step("f4: neck plate", floor)
        a, b = U(TH_N, 8.0, H1), U(TH_N + 180, R_POST, POST)
        floor = _poly(occ, [(0.0, 0.0), (0.0, 13.0), plate[1], plate[2], plate[3], (12.0, F.ARM(12.0)), (12.0, 0.0)], 0.0, 1.0)
        feet = _foot(occ, POST, R_POST, 0.1, TH_N + 180, F.TH_H + 180, out=-1) + F._straight_foot(occ, b, plate[2], U(TH_N))
        step("f4: neck foot", [d for d in occ.intersect(feet, floor)[0] if d[0] == 3])
        step("f4: cable groove round the hub filled", F._hub_round(occ))
        step("f4: hub", F._hub(occ, fs, plate, gmsh))
        ring = occ.cut([(3, occ.addCylinder(*POST, 0.1, 0, 0, 0.5, 7.0))], [(3, occ.addCylinder(*POST, 0.1, 0, 0, 0.5, 4.0))])[0]
        step("old post foot off", [d for d in ring if d[0] == 3], "cut")
        foot = _post_foot(occ, cam, s["foot_r"], s["foot_top"])
        low = [(3, occ.addCylinder(*POST, 0.0, 0, 0, 0.6, 9.0))]
        step("post foot, all round under the string", [d for d in occ.intersect(foot, low, removeObject=False)[0] if d[0] == 3])
        # 2. his grooves filled where no cord lies
        step("fill: string groove, cable post", _sector(occ, H1, 6.0, 8.0, TH_N, s["string_end"], 0.6, 3.6))
        step("fill: string groove, hub", _sector(occ, O, 5.7, 7.5, F.TH_W, F.TH_H, 0.6, 3.6))
        step("fill: string groove, dead end", _sector(occ, DEAD, 8.0, 10.0, s["dead_end"], TH_D % 360, 0.6, 3.6))
        a, b = STRING_PULL + STRING_LIE - s["spare"], STRING_PULL - STRING_LIE + s["spare"]
        step("fill: string post between the legs", _sector(occ, POST, 2.0, 4.0, b, a, 0.6, 3.6))
        high = _sector(occ, POST, 3.0, 9.0, b, a, 0.6, 3.6)
        step("post foot, between the legs", [d for d in occ.intersect(foot, high)[0] if d[0] == 3])
        step("fill: cable post between the legs, R1.5 foot", _cable_fill(occ, CABLE_PULL - CABLE_LIE + s["spare_cable"], P["cable"][2][4] % 360))
        # 3. the thin step and the window beside it
        add, off = _slab(occ, s["slab_r"], gmsh)
        step("window filled", _window1(occ, 4.4, -0.6, 4.2))
        step("thin step added", add)
        step("thin step taken off", off, "cut")
        step("window cut", _window1(occ, 2.5, -0.1, 4.3), "cut")
        occ.synchronize()
        E = []
        for _, k in gmsh.model.getBoundary(gmsh.model.getBoundary([cam], oriented=False), combined=False, oriented=False):
            q = occ.getBoundingBox(1, k)
            if (abs(q[2]) + abs(q[5]) < 2e-3 or abs(q[2] - 4.2) + abs(q[5] - 4.2) < 2e-3) and q[0] > -28.7 and q[1] > 2.1 and q[3] < -12.6 and q[4] < 14.6 and k not in E:
                E.append(k)
        assert len(E) == 12, [np.round(occ.getBoundingBox(1, k), 2) for k in E]
        v = occ.getMass(*cam)
        cam = [d for d in occ.fillet([cam[1]], E, [1.0]) if d[0] == 3][0]
        info["change_mm3"]["window rounds"] = round(occ.getMass(*cam) - v, 2)
        # 4. the cutter's passes
        n = s["string_end"]
        p = U(n, 8.0, H1)
        step("cut: string run-out, cable post", _groove(occ, [(p, tuple(np.add(p, U(n - 90, 16.0))), n, G_POST, G_POST)]), "cut")
        n = s["dead_end"]
        p = U(n, 10.0, DEAD)
        step("cut: string run-out, dead end", _groove(occ, [(p, tuple(np.add(p, U(n + 90, 13.0))), n, G_DEAD, G_DEAD)]), "cut")
        c = P["string post"]
        step("cut: string post, right leg", _sweep(occ, c[1], 1), "cut")
        step("cut: string post, right leg's end", _end(occ, c[1][1], 1), "cut")
        step("cut: string post, far side", _sweep(occ, c[2], 1, outer=True), "cut")
        step("cut: string post, left leg and out", _sweep(occ, c[3], 1), "cut")
        c = P["cable"]
        step("cut: cable post, left leg", _sweep(occ, c[1], -1), "cut")
        step("cut: cable post, left leg's end", _end(occ, c[1][1], -1), "cut")
        step("cut: cable post, far side", _sweep(occ, c[2], -1, outer=True), "cut")
        step("cut: cable post to hub", _sweep(occ, c[3], -1), "cut")
        step("cut: hub", _sweep(occ, c[4], -1), "cut")
        step("cut: hub, out along the tangent", _sweep(occ, c[5], -1), "cut")
        step("cut: hub, end", _end(occ, c[5][2], -1), "cut")
        step("f4: window by the dead end cut", F._window(occ, fs), "cut")
        occ.synchronize()
        E, box = [], (-10.0, -29.0, 6.7, -11.0)
        for _, k in gmsh.model.getBoundary(gmsh.model.getBoundary([cam], oriented=False), combined=False, oriented=False):
            q = occ.getBoundingBox(1, k)
            if (abs(q[2]) + abs(q[5]) < 2e-3 or abs(q[2] - 4.2) + abs(q[5] - 4.2) < 2e-3) and q[0] > box[0] and q[1] > box[1] and q[3] < box[2] and q[4] < box[3] and k not in E:
                E.append(k)
        v = occ.getMass(*cam)
        cam = [d for d in occ.fillet([cam[1]], E, [1.0]) if d[0] == 3][0]
        info["change_mm3"]["f4: window by the dead end, rounds"] = round(occ.getMass(*cam) - v, 2)
        occ.synchronize()
        occ.remove([d for d in occ.getEntities(3) if d != cam], recursive=True)
        occ.synchronize()
        used = {d for d in gmsh.model.getBoundary([cam], oriented=False)}
        used |= {(1, abs(k)) for _, k in gmsh.model.getBoundary(list(used), combined=False, oriented=False)}
        used |= {(0, k) for _, k in gmsh.model.getBoundary([d for d in used if d[0] == 1], combined=False, oriented=False)}
        for dim in (2, 1, 0):
            occ.remove([d for d in occ.getEntities(dim) if d not in used])
        occ.synchronize()
        I, c, V = occ.getMatrixOfInertia(*cam), occ.getCenterOfMass(*cam), occ.getMass(*cam)
        m = V * RHO
        info.update(volume_mm3=round(V, 2), mass_g=round(m, 3), I_axle_gmm2=round(I[8] * RHO + m * (c[0] ** 2 + c[1] ** 2), 1),
                    com_mm=[round(q, 4) for q in c], faces=len(gmsh.model.getEntities(2)), box=[round(q, 3) for q in occ.getBoundingBox(*cam)])
        gmsh.write(str(REPO / step_of(tag)))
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
