"""CAD-A3: numeric string paths (frame B, mm) for PX2's Load (full draw) and Preload (brace) poses.

Reproduces, from numbers only (no SolidWorks reference), the string construction CAD-A3 drew in SolidWorks:
- primary half: centre plane -> nut kink (Load: virtual corner at the NutV2 side face + 1.5, R2.0 bend; Preload: free
  string straight along y) -> tangent onto the cam's primary lobe pitch outline (cord centre on the outline: 3.0 x 1.5
  groove, R1.49 bottom) -> wrap R8 (H1 hub), line, R6, line, R33 to the fixed point (R33/R10 junction) -> R10 to the
  leave point -> 19.82 tail -> eye throat 12.0 from the R4.0 post centre, legs tangent to R4.0, wrap round the post;
- cable (each side, to its own CableKnob): knob centre -> line tangent to the R11 cable disc (throat 14.0 from the knob
  centre on that line) -> R11 wrap to the fixed point (tangent from the H1 centre) -> lead -> throat 12.0 from H1 ->
  legs tangent to the R8 pitch -> wrap; the knob end is an eye 14.0 from the knob centre, legs tangent to R7.5.
Every segment is a true line or arc. The poses (cam axle, cam angle) and knob positions are inputs: rerun after any
cam, limb, pose or anchor change. Cam geometry is in the LeftCam part frame (STR-03's cam frame); the -y side is the
cam mirrored about y 0 with its own knob.

    python docs/cad/CAD-A3/string_paths.py   -> docs/cad/CAD-A3/string_paths.json (segments + lengths)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# LeftCam pitch geometry, cam frame (mm), read from the CAD (CAD-A3, PX2 Load, converted back to the cam frame)
R33_C, R10_C, R6_C, R8_C = (0.4394, -32.5068 + 33.0), (0.4394, -22.5068), None, (-8.1149, 21.3320)
POST_C, POST_R = (12.5805, 8.5594), 4.0
R11 = 11.0
TAIL, THROAT_POST, THROAT_H1, THROAT_KNOB, KNOB_R = 19.82, 12.0, 12.0, 14.0, 7.5

# poses read from the CAD after CAD-A2 (axle B x, y; cam x-axis angle phi deg; groove planes z)
POSES = {
    "Load": dict(axle=(-65.0865, 84.9630), phi=174.60854, z_primary=25.4172, z_cable=21.2172, z_knob=20.0,
                 string_x=-183.643, kink_y=3.3125 + 1.5, bend_r=2.0),
    "Preload": dict(axle=(-70.5048, 125.4277), phi=278.74137, z_primary=25.4499, z_cable=21.2499, z_knob=20.0),
}
KNOBS = {"a": ((-188.187, 27.677), (-188.187, -27.777)), "b": ((-190.496, 38.499), (-190.496, -38.599))}

# primary lobe outline in the Load pose (B), CAD-read; converted to the cam frame below
_LOAD_OUTLINE = [  # (kind, radius, centre, start, end) in wrap order, cord travelling from the nut to the dead end
    ("A", 8.0, (-59.0119, 62.9629), None, (-54.2323, 56.5477)),
    ("L", None, None, (-54.2323, 56.5477), (-35.7514, 70.3166)),
    ("A", 6.0, (-39.3361, 75.1280), (-35.7514, 70.3166), (-33.3627, 74.5643)),
    ("L", None, None, (-33.3627, 74.5643), (-32.7163, 81.4126)),
    ("A", 33.0, (-65.5704, 84.5133), (-32.7163, 81.4126), (-62.4697, 117.3673)),
    ("A", 10.0, (-63.4093, 107.4115), (-62.4697, 117.3673), None),
]


def rot(p, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (c * p[0] - s * p[1], s * p[0] + c * p[1])


def to_b(p, pose, sgn=1):
    q = rot(p, pose["phi"]); q = (pose["axle"][0] + q[0], pose["axle"][1] + q[1])
    return (q[0], sgn * q[1])


def to_cam(p, pose):
    q = (p[0] - pose["axle"][0], p[1] - pose["axle"][1]); return rot(q, -pose["phi"])


OUTLINE = [(k, r, c and to_cam(c, POSES["Load"]), s and to_cam(s, POSES["Load"]), e and to_cam(e, POSES["Load"]))
           for k, r, c, s, e in _LOAD_OUTLINE]
ang = lambda c, p: math.atan2(p[1] - c[1], p[0] - c[0])


def arc_len(r, a0, a1, ccw):
    d = (a1 - a0) % (2 * math.pi) if ccw else (a0 - a1) % (2 * math.pi)
    return r * d


def tangent_from_point(P, C, r, ccw):
    """Tangent point on circle (C, r) of a line from P that then wraps the circle counter-clockwise (ccw) or not."""
    d = math.dist(P, C); a = math.atan2(P[1] - C[1], P[0] - C[0]); b = math.acos(r / d)
    return (C[0] + r * math.cos(a - b), C[1] + r * math.sin(a - b)) if ccw else (C[0] + r * math.cos(a + b), C[1] + r * math.sin(a + b))


def primary(pose_name):
    pose = POSES[pose_name]; segs = []
    out = [(k, r, c and to_b(c, pose), s and to_b(s, pose), e and to_b(e, pose)) for k, r, c, s, e in OUTLINE]
    c8 = out[0][2]
    if pose_name == "Load":
        K = (pose["string_x"], pose["kink_y"])
        T = min((tangent_from_point(K, c8, 8.0, True), tangent_from_point(K, c8, 8.0, False)), key=lambda q: q[1])
        d1 = (0.0, 1.0); d2 = ((T[0] - K[0]) / math.dist(K, T), (T[1] - K[1]) / math.dist(K, T))
        th = math.acos(d1[0] * d2[0] + d1[1] * d2[1]); rb = pose["bend_r"]; tcut = rb * math.tan(th / 2)
        P1 = (K[0], K[1] - tcut); P2 = (K[0] + tcut * d2[0], K[1] + tcut * d2[1])
        segs += [("L", (K[0], 0.0), P1), ("A_bend", rb, th), ("L", P2, T)]
        sharp = K[1] + math.dist(K, T)
        drawn = (K[1] - tcut) + rb * th + (math.dist(K, T) - tcut)
    else:  # brace: straight along y, tangent at the R8 hub's extreme x
        T = (c8[0] + 8.0, c8[1]); segs += [("L", (T[0], 0.0), T)]
        sharp = drawn = T[1]
    wrap = arc_len(8.0, ang(c8, T), ang(c8, out[0][4]), True)
    for k, r, c, s, e in out[1:5]:
        wrap += math.dist(s, e) if k == "L" else arc_len(r, ang(c, s), ang(c, e), True)
    J = out[4][4]; c10 = out[5][2]
    # leave point on R10: tail tangent, throat at 12.0 from the post centre, tail 19.82 (solved by bisection on angle)
    post = to_b(POST_C, pose)
    def f(a):
        L = (c10[0] + 10 * math.cos(a), c10[1] + 10 * math.sin(a)); t = (-math.sin(a), math.cos(a))
        Th = (L[0] + TAIL * t[0], L[1] + TAIL * t[1]); return math.dist(Th, post) - THROAT_POST, L, Th
    a0 = ang(c10, J); lo, hi = a0 + 1.2, a0 + 1.8  # the leave point lies 69-103 deg past the fixed point
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if f(lo)[0] * f(mid)[0] <= 0: hi = mid
        else: lo = mid
    _, Lv, Th = f(0.5 * (lo + hi))
    r10 = arc_len(10.0, a0, ang(c10, Lv), True)
    legs = 2 * math.sqrt(THROAT_POST ** 2 - POST_R ** 2)
    eye = legs + POST_R * (math.pi + 2 * math.asin(POST_R / THROAT_POST))
    return dict(Lp_sharp=sharp + wrap, Lp_drawn=drawn + wrap, fixed_to_throat=r10 + TAIL, eye_loop=eye,
                tangent_point=T, fixed_point=J, leave_point=Lv, throat=Th)


def cable(pose_name, knob, side):
    pose = POSES[pose_name]; s = 1 if side == "+y" else -1
    A = (pose["axle"][0], s * pose["axle"][1]); H = to_b(R8_C, pose, s)
    fang = math.radians({"Load": -13.4, "Preload": 90.7}[pose_name] * s)
    sang = math.radians({"Load": 115.7, "Preload": 134.4}[pose_name] * s)
    pick = lambda pts, a0: min(pts, key=lambda p: abs((ang(A, p) - a0 + math.pi) % (2 * math.pi) - math.pi))
    tp = lambda P: [(A[0] + R11 * math.cos(math.atan2(P[1] - A[1], P[0] - A[0]) + k * math.acos(R11 / math.dist(P, A))),
                     A[1] + R11 * math.sin(math.atan2(P[1] - A[1], P[0] - A[0]) + k * math.acos(R11 / math.dist(P, A)))) for k in (1, -1)]
    F = pick(tp(H), fang); S = pick(tp(knob), sang)
    t = math.dist(knob, S); w = R11 * abs((ang(A, F) - ang(A, S) + math.pi) % (2 * math.pi) - math.pi)
    lead = math.dist(F, H) - THROAT_H1
    cam_eye = 2 * math.sqrt(THROAT_H1 ** 2 - 64) + 8 * (math.pi + 2 * math.asin(8 / THROAT_H1))
    knob_eye = 2 * math.sqrt(THROAT_KNOB ** 2 - KNOB_R ** 2) + KNOB_R * (math.pi + 2 * math.asin(KNOB_R / THROAT_KNOB))
    return dict(knobcentre_to_fixedpoint=t + w, knobcentre_to_cam_throat=t + w + lead, R11_wrap=w, lead=lead,
                span_throat_to_R11=t - THROAT_KNOB, cam_eye_loop=cam_eye, knob_eye_loop=knob_eye, fixed_point=F, tangent=S)


if __name__ == "__main__":
    res = {}
    for p in POSES:
        res[f"primary {p}"] = primary(p)
        for k, (kp, km) in KNOBS.items():
            res[f"cable {p} knob {k} +y"] = cable(p, kp, "+y"); res[f"cable {p} knob {k} -y"] = cable(p, km, "-y")
    (HERE / "string_paths.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    for k, v in res.items():
        print(k, {a: round(b, 3) for a, b in v.items() if isinstance(b, float)})
