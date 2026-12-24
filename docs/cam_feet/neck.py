"""CAM-FEET, what the cam would need beyond t5's outline (studies): wider neck, smaller window beside the cable post, larger seat on the string post."""
import math

import numpy as np

from docs.cam_dryproof.shapes import _poly
from docs.cam_flow.shape import ARM, H1, POST, U, deg
from docs.cam_tracks.shape import WIN, _window1


def shoulder_edge(s):
    """New right edge of the neck: line touching the cable post's R8 at normal angle shoulder_deg, R3 round, hollow arc of radius shoulder about the string post."""
    a, R, r = s["shoulder_deg"], s["shoulder"], 3.0
    n, d = np.array(U(a)), np.array(U(a - 90))
    p = np.array(U(a, 8.0, H1))
    v = np.array(POST) - p                                                # round's centre: r inside the line, R + r from the post
    q = v @ n + r
    c = p - r * n + (v @ d - math.sqrt((R + r) ** 2 - q * q)) * d
    return tuple(p), tuple(c + r * n), tuple(c), U(deg(POST, c), R, POST)


def shoulder(occ, s):
    p, a, c, b = shoulder_edge(s)
    end = 196.0                                                           # down the string post's side, into the present edge
    return _poly(occ, [p, a, (*b, *c), (*U(end, s["shoulder"], POST), *POST), (2.5, 6.4), (-2.0, 14.0), (-4.0, 22.0)], 0.0, 4.2)


def plate(occ, s):
    p, a, c, b = shoulder_edge(s)
    return _poly(occ, [p, a, (*b, *c), (9.0, ARM(9.0)), (9.0, 9.0), (4.0, 9.0), (-2.0, 12.0), (-4.0, 21.0)], -0.6, 0.05)


def window(occ, gmsh, s, step, cam):
    """Its edge toward the neck moved by s["window"]; R2.5 corners and R1 edge rounds as his."""
    import docs.cam_tracks.shape as T
    C = [np.array(q) for q in WIN]
    e = C[1] - C[0]
    n = np.array([-e[1], e[0]]) / np.hypot(*e)
    if n @ (C[2] - C[0]) < 0:
        n = -n
    new = [tuple(C[0] + (C[2] - C[0]) * s["window"] / (n @ (C[2] - C[0]))), tuple(C[1] + (C[2] - C[1]) * s["window"] / (n @ (C[2] - C[1]))), WIN[2]]
    old, T.WIN[:] = list(T.WIN), T.WIN
    step("window filled", _window1(occ, 3.6, 0.0, 4.2))
    T.WIN[:] = new
    try:
        step("window cut again", _window1(occ, 2.5, -0.7, 4.3), "cut")
    finally:
        T.WIN[:] = old
    return new


def seat(occ, R):
    """String post with a seat of radius R: groove 3.0 wide, 1.47 deep, R1.46 rounds, all round (the rib joins between the legs)."""
    r, g, z0, z1, x = 1.46, R + 1.47, 0.6, 3.6, POST[0]
    q = lambda d, z: occ.addPoint(x + d, POST[1], z)  # noqa: E731
    P = [q(0, z0 - 0.1), q(g, z0 - 0.1), q(g, z0), q(R + r, z0), q(R, z0 + r), q(R, z1 - r), q(R + r, z1), q(g, z1), q(g, 4.2), q(0, 4.2)]
    L = [occ.addLine(P[0], P[1]), occ.addLine(P[1], P[2]), occ.addLine(P[2], P[3]), occ.addCircleArc(P[3], q(R + r, z0 + r), P[4]), occ.addLine(P[4], P[5]),
         occ.addCircleArc(P[5], q(R + r, z1 - r), P[6]), occ.addLine(P[6], P[7]), occ.addLine(P[7], P[8]), occ.addLine(P[8], P[9]), occ.addLine(P[9], P[0])]
    return [d for d in occ.revolve([(2, occ.addPlaneSurface([occ.addCurveLoop(L)]))], *POST, 0, 0, 0, 1, 2 * math.pi) if d[0] == 3]


def steps(occ, gmsh, s, step, cam):
    if s.get("window"):
        window(occ, gmsh, s, step, cam)
    if s.get("shoulder"):
        step("neck wider, string side", shoulder(occ, s))
        step("neck plate wider", plate(occ, s))
    if s.get("seat", 2.5) > 2.5:
        step("larger seat on the string post", seat(occ, s["seat"]))
