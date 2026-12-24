"""CAM-FEET, studies: what the smooth cam t5 (docs/cam_tracks) gains at the settled dry fire (cable 5050 N, DRYFIRE-SETTLE) from more metal and larger
rounds at its three hottest places. t5 stays the shape: see docs/handoffs/CAM-FEET.md.

Drawn on docs/cam_tracks/geom/t5.step. Part frame, mm, axle at (0, 0), +z = string side.
  hollow   cable side, between hub and cable post: t5 has a flat floor (z -0.6) with an R1.5 foot on each side. Here the hub rises from the floor in a
           hollow of radius hub_r, the post between its cable's legs in hollows of radius post_r (along each leg) and tip_r (square to the pull).
           The groove cutter goes round the post to head_end only and backs out; the hub's pass starts at hub_start, in from the left
  rib      string side: between the legs of the string's eye the post reaches out to rib mm (t5: 4.0), 0.2 off each leg, with a foot of radius rib_foot
  shoulder, window, hole, seat   docs/cam_feet/neck.py: wider neck, smaller window, cable post's hole filled, larger seat for the string's eye
  python -m docs.cam_feet.shape c2 n1     -> docs/cam_feet/geom/<tag>.step, shape.json
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

from docs.cam_dryproof.shapes import RHO, _fil, _poly
from docs.cam_flow import shape as F
from docs.cam_flow.shape import H1, O, POST, REPO, U, deg
from docs.cam_tracks import shape as T

T5 = "docs/cam_tracks/geom/t5.step"
LEG = T.CABLE_PULL + T.CABLE_LIE                                          # 313.4: normal of the cable eye's right leg
LEFT = T.CABLE_PULL - T.CABLE_LIE
R_CORD = 6.5 + 1.261                                                      # cable's centre line round its post
Z_FLOOR = -0.6

# studies only: t5 stays the shape (docs/handoffs/CAM-FEET.md). c2 is the best with t5's outline and tracks, but the cable side looks different.
C = dict(hub_r=5.0, post_r=3.0, post_t=3.6, tip_r=4.0, tip_at=10.4, head_end=318.0, hub_start=128.0)
SHAPES = {
    "c1": dict(C, fill_t=2.0),                                              # c2 with a small notch where the tip's metal starts
    "c2": dict(C, fill_t=1.3),
    "z2": dict(C, fill_t=2.0, rib=5.2, rib_foot=1.5),                       # solved with an earlier start of the tip's metal; the string side is this
    "n1": dict(C, fill_t=2.0, rib=5.2, rib_foot=1.5, shoulder=9.35, shoulder_deg=33.0, window=3.0, hole=True, seat=3.25),     # also changes the look and the string's seat
}


def step_of(tag):
    return T.step_of(tag) if tag in ("t5", "f4") else f"docs/cam_feet/geom/{tag}.step"


def leg(side="right"):
    """Tangent point on the post, unit vector along the leg (post to throat), unit normal away from the post."""
    a, w = (LEG, -90) if side == "right" else (LEFT, 90)
    return np.array(U(a, R_CORD, H1)), np.array(U(a + w)), np.array(U(a))


def at(side, t, s):
    p, d, n = leg(side)
    return tuple(p + t * d + s * n)


AXIS = ((7.0, 0.2), (-1.0, 3.2))                                          # hub's hollow: its line on the floor through these (t, s) of the right leg


def _hub_axis():
    a, b = (np.array(at("right", *q)) for q in AXIS)
    d = (b - a) / np.hypot(*(b - a))
    return a, d, np.array([d[1], -d[0]])                                  # start (left), unit vector to the right, unit normal toward the hub


def _hub_hollow(occ, r):
    a, d, n = _hub_axis()
    p, zc = a - 7.0 * d, Z_FLOOR - r
    q = lambda s, z: occ.addPoint(*(p + s * n), z)  # noqa: E731
    A, B, C, D = q(0, Z_FLOOR), q(r, zc), q(r, -6.0), q(0, -6.0)
    f = occ.addPlaneSurface([occ.addCurveLoop([occ.addCircleArc(A, q(0, zc), B), *([occ.addLine(B, C)] if zc > -6.0 else []), occ.addLine(C, D), occ.addLine(D, A)])])
    return [k for k in occ.extrude([(2, f)], *(24.0 * d), 0) if k[0] == 3]


def _hollow(occ, side, r, t0, t1, sgn, deep=4.9):
    """What a ball mill of radius r leaves open along a leg, one half of it: section from the cord's own line (s 0) to s = sgn r; round at t0."""
    zc = Z_FLOOR - r
    q = lambda s, z: occ.addPoint(*at(side, t0, sgn * s), z)  # noqa: E731
    A, B, C, D, c = q(0, Z_FLOOR), q(r, zc), q(r, min(zc, -deep) - 0.1), q(0, min(zc, -deep) - 0.1), q(0, zc)
    f = occ.addPlaneSurface([occ.addCurveLoop([occ.addCircleArc(A, c, B), occ.addLine(B, C), occ.addLine(C, D), occ.addLine(D, A)])])
    _, d, _ = leg(side)
    out = [k for k in occ.extrude([(2, f)], *(d * (t1 - t0)), 0) if k[0] == 3]
    g = occ.copy([(2, f)])
    return out + [k for k in occ.revolve(g, *at(side, t0, 0), 0, 0, 0, 1, math.radians(180 if side == "right" else 180) * (sgn if side == "right" else -sgn)) if k[0] == 3]


def edge(s):
    """The neck plate's right edge: a straight run touching the cable post's R8, then the round into the arm's top edge: its end, and (end, centre) of the round."""
    a, b = U(F.TH_N, 8.0, H1), U(F.TH_N + 180, F.R_POST, POST)
    x = 3.0
    for _ in range(40):
        x = a[0] + (b[0] - a[0]) * (F.ARM(x) - a[1]) / (b[1] - a[1])
    return _fil(a, (x, F.ARM(x)), (x + 8, F.ARM(x + 8)), 5.0)


def on_edge(s, off):
    """Where the line at off from the cable's right leg meets that straight run."""
    a, b = np.array(U(F.TH_N, 8.0, H1)), np.array(edge(s)[0])
    p, d, n = leg("right")
    k = np.linalg.solve(np.c_[b - a, -d], p + off * n - a)
    return tuple(a + k[0] * (b - a))


def _rib(occ, cam, s):
    """Between the legs of the string's eye the post reaches out to rib mm from its axis (t5: 4.0), on a round foot of radius rib_foot; under the
    cords the foot is cut off flat at z 0.6, as t5's. The groove cutter then goes along each leg, 0.2 closer to the middle than the leg."""
    w, r, top, big = s["rib"], s["rib_foot"], 1.7, 7.0                    # t5's own kind of foot (R7 on the arm, t5 R8; r upright at z 1.7), moved out from 4.0 to w
    seat = s.get("seat", 2.5)
    h = math.degrees(math.acos((seat + 1.4225) / 12.0))                  # each leg's normal from the pull
    rc, zc = w + r, 0.1 + big
    x0 = rc + math.sqrt((big - r) ** 2 - (zc - top) ** 2)
    t = (x0 + big * (rc - x0) / (big - r), zc + big * (top - zc) / (big - r))
    q = lambda d, z: occ.addPoint(POST[0] + d, POST[1], z)  # noqa: E731
    P = [q(1.0, 0.0), q(x0, 0.0), q(x0, 0.1), q(*t), q(w, top), q(w, 4.2), q(1.0, 4.2)]
    L = [occ.addLine(P[0], P[1]), occ.addLine(P[1], P[2]), occ.addCircleArc(P[2], q(x0, zc), P[3]), occ.addCircleArc(P[3], q(rc, top), P[4]),
         occ.addLine(P[4], P[5]), occ.addLine(P[5], P[6]), occ.addLine(P[6], P[0])]
    body = [d for d in occ.revolve([(2, occ.addPlaneSurface([occ.addCurveLoop(L)]))], *POST, 0, 0, 0, 1, 2 * math.pi) if d[0] == 3]
    sec, _ = occ.intersect([(2, occ.addRectangle(4.5, -4.0, 0.05, 14.0, 18.0))], [cam], removeObject=True, removeTool=False)       # only over the arm
    over = [d for d in occ.extrude([d for d in sec if d[0] == 2], 0, 0, 4.15) if d[0] == 3]
    xe = rc - math.sqrt(r * r - (top - 0.6) ** 2)                         # the foot at z 0.6, where it is cut off flat under the cords
    P = [q(1.0, 0.0), q(x0, 0.0), q(x0, 0.1), q(*t), q(xe, 0.6), q(1.0, 0.6)]
    L = [occ.addLine(P[0], P[1]), occ.addLine(P[1], P[2]), occ.addCircleArc(P[2], q(x0, zc), P[3]), occ.addCircleArc(P[3], q(rc, top), P[4]), occ.addLine(P[4], P[5]), occ.addLine(P[5], P[0])]
    low = [d for d in occ.revolve([(2, occ.addPlaneSurface([occ.addCurveLoop(L)]))], *POST, 0, 0, 0, 1, 2 * math.pi) if d[0] == 3]
    low = [d for d in occ.intersect(low, over, removeTool=False)[0] if d[0] == 3]
    body = [d for d in occ.intersect(body, over)[0] if d[0] == 3]
    a, b, m, k = T.STRING_PULL + h, T.STRING_PULL - h, seat + 1.3, 3.0   # sides m off the axis along each leg, out of the post's flange over a hollow R3
    g = seat + 1.5                                                        # the flange (t5: R4)
    y = math.sqrt((g + k) ** 2 - (m + k) ** 2)

    def side(ang, w):
        n, d = np.array(U(ang)), np.array(U(ang + w))
        c = np.array(POST) + (m + k) * n + y * d
        return tuple(np.array(POST) + g / (g + k) * (c - POST)), tuple(c - k * n), tuple(c), tuple(np.array(POST) + m * n + 14.0 * d)
    (p1, p2, pc, p3), (q1, q2, qc, q3) = side(b, 90), side(a, -90)
    wedge = _poly(occ, [POST, U(b, seat + 1.1, POST), p1, (*p2, *pc), p3, q3, q2, (*q1, *qc), U(a, seat + 1.1, POST)], 0.1, 4.2)      # the two sides cross beyond the tip
    high = [d for d in occ.intersect(occ.copy(body), wedge)[0] if d[0] == 3]
    occ.remove(body, recursive=True)
    e = seat - 0.2 + 3.0                                                  # cutter axis along a leg; it joins the pass round the seat where the two lines cross
    w = math.degrees(math.acos(e / (seat + 3.0)))
    cuts = []
    for k, u in ((a, -1), (b, 1)):
        j = U(k + u * w, seat + 3.0, POST)
        k0 = T.STRING_PULL - u * (h + 4.0)                              # from where the leg leaves the seat: no sliver of the new metal stays
        cuts.append(("arc", POST, seat + 3.0, k0, k + u * w))              # ends where the straight run starts
        cuts.append(("line", j, tuple(np.add(j, U(k + u * 90, 5.0)))))       # past the tip; then out along t5's own open way
    return low, high, cuts


def build(tag):
    import gmsh
    s = SHAPES[tag]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("Geometry.OCCUnionUnify", 0)                    # merging faces after a union stalls on the imported t5
    try:
        occ = gmsh.model.occ
        cam = occ.importShapes(str(REPO / T5))[0]
        info, t0 = dict(tag=tag, parameters=s, change_mm3={}), time.time()

        def step(k, tools, op="fuse"):
            nonlocal cam
            v = occ.getMass(*cam)
            both, _ = occ.intersect([cam], tools, removeObject=False, removeTool=False)
            shared = sum(occ.getMass(*d) for d in both if d[0] == 3)
            occ.remove([d for d in both if d not in tools and d != cam], recursive=True)
            tool = occ.fuse(occ.copy(tools[:1]), occ.copy(tools[1:]))[0] if len(tools) > 1 else occ.copy(tools)
            want = sum(occ.getMass(*d) for d in tool if d[0] == 3) - shared if op == "fuse" else -shared
            if len(tools) > 1:                                            # shared counts an overlap of two tools twice
                b2, _ = occ.intersect([cam], tool, removeObject=False, removeTool=False)
                one = sum(occ.getMass(*d) for d in b2 if d[0] == 3)
                want = sum(occ.getMass(*d) for d in tool if d[0] == 3) - one if op == "fuse" else -one
                occ.remove([d for d in b2 if d not in tool and d != cam], recursive=True)
            occ.remove(tool, recursive=True)
            res, _ = getattr(occ, op)([cam], tools)
            vols = sorted((d for d in res if d[0] == 3), key=lambda d: -occ.getMass(*d))
            small = [(round(occ.getMass(*d), 4), np.round(occ.getBoundingBox(*d), 2).tolist()) for d in vols[1:]]
            assert all(q[0] < 0.05 for q in small), (k, small)
            occ.remove(vols[1:], recursive=True)
            cam = vols[0]
            got = occ.getMass(*cam) - v
            info["change_mm3"][k] = round(got, 2)
            print("  ", round(time.time() - t0, 1), k, info["change_mm3"][k], small or "", "" if abs(got - want) < 0.05 else f"EXPECTED {want:.2f}", flush=True)

        if s.get("hole"):
            step("cable post's hole filled", [(3, occ.addCylinder(*H1, -4.2, 0, 0, 8.4, 5.0))])
        if s.get("shoulder") or s.get("window") or s.get("seat"):
            from docs.cam_feet import neck
            neck.steps(occ, gmsh, s, step, lambda: cam)
        if s.get("hub_r"):
            # hub's side: full metal from the hollow's line back into the hub, its right face flush with the neck plate's edge
            a, d, n = _hub_axis()
            if s.get("shoulder"):
                from docs.cam_feet.neck import shoulder_edge
                _, _, c, b = shoulder_edge(s)
                right, near = [(*b, *c), (9.0, F.ARM(9.0)), (9.0, 9.0)], 1     # leaves the round's metal: far crossing
            else:
                _, f = edge(s)
                right, c, near = [f, (f[0], f[1] - 2.0)], f[2:], -1       # enters the round's hollow: near crossing
                b = f[:2]
            v = a - c
            top = a + (-(v @ d) + near * math.sqrt((v @ d) ** 2 - v @ v + math.dist(b, c) ** 2)) * d       # where the line crosses the round
            info["hollow_line"] = dict(left=np.round(a, 3).tolist(), right=np.round(top, 3).tolist(), angle_deg=round(math.degrees(math.atan2(d[1], d[0])), 2))
            step("hub's side filled", _poly(occ, [tuple(top)] + right + [(3.0, 6.5), (-3.0, 6.5), tuple(a + 5.5 * n), tuple(a)], -4.2, -0.35))
            step("hub's side hollowed", _hub_hollow(occ, s["hub_r"]), "cut")
            P = T.paths(T.SHAPES["t5"])["cable"]
            arc = ("arc", H1, P[2][2], P[2][3], s["head_end"] - 360.0)
            step("head round the cable post", T._sweep(occ, arc, -1, outer=True), "cut")
            step("head's end", T._end(occ, U(s["head_end"], P[2][2], H1), -1), "cut")
            a = s["hub_start"]
            step("head on the hub", T._sweep(occ, ("arc", O, 12.5, a, 170.0), -1), "cut")
            step("head's way in", T._sweep(occ, ("line", tuple(np.add(U(a, 12.5), (-8.0, 2.0))), U(a, 12.5)), -1), "cut")
            step("head at the start", T._end(occ, U(a, 12.5), -1), "cut")
        if s.get("tip_r"):
            # the post's tip between the legs: metal out to under both legs, then its own hollow square to the pull; the legs' hollows trim the sides
            d, n = np.array(U(T.CABLE_PULL)), np.array(U(T.CABLE_PULL + 90))
            c = np.array(H1)
            apex = tuple(c + 12.0 * d)
            g = s["fill_t"]
            step("post's tip filled", _poly(occ, [at("right", g, -1.3), at("right", g, 0.0), apex, at("left", g, 0.0), at("left", g, -1.3), at("left", 3.6, -1.3), tuple(c + 5.0 * d),
                                                 at("right", 3.6, -1.3)], -4.2, -0.35))
            for side in ("right", "left"):                                # ball mill d 3 on the cord's own line: joins the groove cutter's floor to the tip
                step(f"small ball along the {side} leg", _hollow(occ, side, 1.5, 1.2, 9.0, -1), "cut")
            r, zc = s["tip_r"], Z_FLOOR - s["tip_r"]
            q = lambda e, z: occ.addPoint(*(c + (s["tip_at"] - e) * d - 9.0 * n), z)  # noqa: E731
            f = occ.addPlaneSurface([occ.addCurveLoop([occ.addCircleArc(q0 := q(0, Z_FLOOR), q(0, zc), q1 := q(r, zc)), occ.addLine(q1, q2 := q(r, -6.0)), occ.addLine(q2, q3 := q(-4.0, -6.0)),
                                                       occ.addLine(q3, q4 := q(-4.0, Z_FLOOR)), occ.addLine(q4, q0)])])
            tool = [k for k in occ.extrude([(2, f)], *(18.0 * n), 0) if k[0] == 3]
            reach = [(3, occ.addCylinder(*H1, -7.0, 0, 0, 7.0, 12.1))]      # only the tip: not the hub, not what lies beyond the legs
            keep = _poly(occ, [at("right", 2.2, 0.0), tuple(c + 12.2 * d), at("left", 2.2, 0.0), tuple(c + 5.0 * d)], -7.0, 0.0)
            tool = [k for k in occ.intersect(tool, reach)[0] if k[0] == 3]
            step("post's tip hollowed", [k for k in occ.intersect(tool, keep)[0] if k[0] == 3], "cut")
        if s.get("post_r"):
            for side in ("right", "left"):
                step(f"post's side hollowed, {side} leg", _hollow(occ, side, s["post_r"], s.get("post_t", 3.0), 9.0, -1), "cut")
        if s.get("rib"):
            low, high, cuts = _rib(occ, cam, s)
            step("string post's foot, wider under the cords", low)
            step("string post, longer between the legs", high)
            for k, c in enumerate(cuts):
                step(f"groove cutter, move {k + 1}", T._sweep(occ, c, 1), "cut")
                if c[0] == "line":                                        # the head turns away from the post here: the round it leaves, from one side wall to the other
                    a0, a1 = cuts[k - 1][4] + 180.0, deg(c[1], c[2]) + (-90.0 if k == 1 else 90.0)
                    turn = (a1 - a0 + 180.0) % 360.0 - 180.0
                    f = T._section(occ, c[1], U(a0), 1, lo=0.0)
                    step(f"head turning, {turn:.1f} deg", [d for d in occ.revolve([(2, f)], *c[1], 0, 0, 0, 1, math.radians(turn)) if d[0] == 3], "cut")
                    step(f"head at the end of move {k + 1}", T._end(occ, c[2], 1), "cut")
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
