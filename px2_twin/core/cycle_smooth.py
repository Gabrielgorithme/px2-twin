"""TWIN-SMOOTH: the display layer that removes the jumps between stages of the twin's cycle timeline.

Opt-in (``CycleModel(smooth=True)``, POST /api/twin/timeline ``"smooth": true``): without it every answer is as before,
byte for byte. Nothing here is physics. It decides what is DRAWN where two models meet, and marks it:

- release: the sear breaks and the nut opens (latch_contact's frames, unchanged), while the string, cams and limbs stay
  drawn at the latched state (the first release frame, basis held). latch_contact's quasi-static string travel along the
  opening nut is the same travel shot_dynamics plays in time from rest in launch (seam ``replayed_travel``): it is not
  drawn twice. From the frame where latch_contact lets the string go, the drawing is blended from draw_force's static
  latched state to shot_dynamics' state at t = 0 (two models: draw_force static on its kink, shot_dynamics' own latched
  x and nock z). Each sample in that window carries the scalar ``blend_window`` (weight 0..1) and basis ``adapter``.
- the bolt: nocked on the string (nock end at the string point) on the rail from the stow, once the carriage has
  tilted clear of the bolt shaft, through the trigger pull and release; in the ring-down it keeps flying at the
  ring-down run's own bolt_x_B (shot_dynamics), instead of vanishing.
- loop back: the return.rest dwell blends from the last shot sample (bow ringing down, nut open) to the rest state.
- dense shot: the timeline adds shot_dynamics' own samples inside launch / after-shot / ring-down, thinned so that a
  straight line between two kept samples stays within ``DENSE_TOL_MM`` of every native sample (the ring-down is
  otherwise drawn from about 10 samples 17 ms apart: aliased).
  The uniform samples there, and while the latch closes, sit on the sim's nearest stored state: the sim's own numbers.
- hand-over (TWIN-SNAP): from the latch on, the primary string is drawn where the two seats of
  ``px2_twin.core.string_seat`` put it, each carried by its part's pose: the sliders seat at the carriage's string seat
  (frame C ``(hx, zs - zR)``, the point the draw uses), the nut seat at shot_dynamics' latched string point carried by
  the nut pose. The string is pulled forward, so the seat that stops it first (the more rearward one) holds it; while
  the nut holds and the carriage is still close, the cord also wraps the sliders' edge (taut cord over both kink arcs,
  ``taut_half``). latch_contact's own string point, 1.8 mm inside the CAR-W hook notch and 0.2 mm inside the nut
  groove (TWIN-SNAP handoff), stays in the values and notes; draw_force's out-of-range overtravel no longer leaves
  the string undrawn (held) behind the moving carriage.
- the nut's jaws (STRING-JAW): from the break the shot sim's string is a straight V from the nock to the cam, which cuts the
  jaws while the nut is still closed. It is drawn round them (``jaw_half``) until the release model says the nut lets the
  string go, then eased onto the sim's V over ``JAW_EASE_MM`` of string travel. The nock point, the bolt, every force and
  time stay the sim's. Play draws the same (px2_twin/web/3d/toy/shot_live.js ``jawHalf``, ``jawWeight``).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

VERSION = "1.7.0"  # STRING-JAW: the string stays round the nut's jaws until they let it go. 1.6.0 PLAY-SHOT-AGREE: the uniform samples of the shot and of the latch closing sit on the sims' stored states. 1.5.0 BOLT-CARRIAGE: the bolt goes on where the carriage clears it (core/bolt_carriage.py). 1.4.0 TIMELINE-GAPS: the service attaches px2_twin/twin/timeline_gaps.py. 1.3.1 TOY-ACC-PER-QUANTITY: closer cushion on a tangent continuous at the path's vertices. 1.3.0 TWIN-COCK: iglidur cushions posed on their pins along the slot. 1.2.0 STR-HAND: hand-over drawn by px2_twin.core.string_handover (draw included). In the twin service's answer key: a change here serves no stale answer
DENSE_TOL_MM = 1.0  # stated: drawn shot motion within 1 mm of shot_dynamics' native samples (straight-line blend)
DENSE_ARM_MM = 40.0  # lever arm turning the cam and tip angles into mm for the thinning (assumed part size)
DRAW_POSES = ("cam_left", "cam_right", "limb_tip_left", "limb_tip_right")
TRIGGER_POSES = ("nut", "sear", "trigger")
DRAW_SHAPE_PREFIX = ("limb_", "string_primary_", "cable_secondary_")
DRAW_FORCES = ("strings_on_axle_", "string_tension_", "cable_tension_", "pin_load_", "tip_on_limb_", "string_on_nut")
DRAW_SCALARS = ("string_x_B", "string_z_B", "draw_mm", "string_force_N", "Tp_N", "Ts_N", "limb_sigma_MPa",
                "limb_strain_pct", "limb_energy_J", "limb_tip_deg", "cam_phi_deg")
RELEASE_WHY = ("TWIN-SMOOTH display: after the sear breaks, the string, cams and limbs are drawn at the latched state "
               "(first release frame) while the nut opens; latch_contact's quasi-static string travel along the opening "
               "nut is the stroke shot_dynamics plays in time from rest in launch (seam replayed_travel), so it is not "
               "drawn twice")


def smoothstep(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3.0 - 2.0 * x)


def _lerp(a, b, w: float):
    return tuple(float(p) + (float(q) - float(p)) * w for p, q in zip(a, b))


def _arclen(pts) -> list[float]:
    out = [0.0]
    for p, q in zip(pts, pts[1:]):
        out.append(out[-1] + math.dist(p, q))
    L = out[-1]
    return [s / L if L > 0 else (i / max(1, len(pts) - 1)) for i, s in enumerate(out)]


def _at(pts, s_norm: list[float], s: float):
    for k in range(len(pts) - 1):
        if s <= s_norm[k + 1] or k == len(pts) - 2:
            d = s_norm[k + 1] - s_norm[k]
            t = 0.0 if d <= 0 else min(1.0, max(0.0, (s - s_norm[k]) / d))
            return _lerp(pts[k], pts[k + 1], t)
    return tuple(pts[-1])


def blend_polyline(a, b, w: float) -> list[tuple[float, float, float]]:
    """a -> b by weight w. Both are resampled at the union of their normalised arc-length breakpoints, so a (w 0) and b
    (w 1) keep every one of their own vertices: the blend is exact at both ends whatever their point counts.
    The same rule is in px2_twin/web/3d/playback.js (blendFrame) for the drawing between two samples."""
    if w <= 0.0:
        return [tuple(p) for p in a]
    if w >= 1.0:
        return [tuple(p) for p in b]
    sa, sb = _arclen(a), _arclen(b)
    if len(a) == len(b):
        return [_lerp(p, q, w) for p, q in zip(a, b)]
    us = sorted(set(round(x, 12) for x in sa + sb))
    return [_lerp(_at(a, sa, s), _at(b, sb, s), w) for s in us]


def blend_pose(a, b, w: float) -> dict[str, Any]:
    da = float(b.angle_deg) - float(a.angle_deg)
    if da > 180.0:
        da -= 360.0
    elif da < -180.0:
        da += 360.0
    return {"origin_B": _lerp(a.origin_B, b.origin_B, w), "axis_B": tuple(a.axis_B),
            "angle_deg": float(a.angle_deg) + da * w}


def is_draw_shape(k: str) -> bool:
    return k.startswith(DRAW_SHAPE_PREFIX)


def thin_keys(keys: list[float], rows: list[dict[str, Any]], tol: float = DENSE_TOL_MM) -> list[float]:
    """The native shot keys kept so that a straight line between two kept samples stays within ``tol`` mm of every
    native sample in between, on the nock x and z, beta and the cam and limb-tip angles (x DENSE_ARM_MM)."""
    if len(keys) <= 2:
        return list(keys)
    arm = math.radians(1.0) * DENSE_ARM_MM

    def ch(r: dict[str, Any]) -> tuple[float, ...]:
        nb = r["nock_B"]
        return (float(nb[0]), float(nb[2]), float(r["beta_mm"]), float(r["cam_phi_deg"]) * arm,
                float(r["tip_deg"]) * arm)

    Y = [ch(r) for r in rows]
    keep = [0]
    k = 0
    n = len(keys)
    while k < n - 1:
        j = k + 1
        while j + 1 < n:
            jj = j + 1
            span = keys[jj] - keys[k]
            ok = True
            for m in range(k + 1, jj):
                w = (keys[m] - keys[k]) / span
                if any(abs(Y[k][c] + (Y[jj][c] - Y[k][c]) * w - Y[m][c]) > tol for c in range(len(Y[m]))):
                    ok = False
                    break
            if not ok:
                break
            j = jj
        keep.append(j)
        k = j
    return [keys[i] for i in keep]


# ---------------------------------------------------------------------------- TWIN-SNAP: the string's hand-over
HANDOVER_PHASES = ("draw", "latch", "stow", "trigger_pull")  # STR-HAND: draw too (carriage teeth from the start)
HANDOVER_Z_MM = 0.5  # a seat is under the cord only within this of its working z (carriage upright, nut closed; assumed)
ARC_STEP_DEG = 7.5


def rot(axis, deg: float) -> list[list[float]]:
    """Rotation matrix about ``axis`` by ``deg`` (right hand), as animate.js / tools/twin_motion_check.py."""
    n = math.sqrt(sum(float(a) * float(a) for a in axis)) or 1.0
    x, y, z = (float(a) / n for a in axis)
    t = math.radians(float(deg))
    c, s = math.cos(t), math.sin(t)
    return [[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
            [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
            [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]]


def _mv(R, v):
    return tuple(sum(R[i][k] * v[k] for k in range(3)) for i in range(3))


def pose_apply(pose, local) -> tuple[float, float, float]:
    """B point of a point given in the pose's own frame (origin + R local)."""
    o = pose.origin_B
    r = _mv(rot(pose.axis_B, pose.angle_deg), local)
    return (float(o[0]) + r[0], float(o[1]) + r[1], float(o[2]) + r[2])


def pose_move(pose, ref, p) -> tuple[float, float, float]:
    """p (a B point with the part at pose ``ref``) carried to the part at ``pose``: pose o ref^-1."""
    R = rot(ref.axis_B, ref.angle_deg)
    d = [float(p[i]) - float(ref.origin_B[i]) for i in range(3)]
    local = tuple(sum(R[k][i] * d[k] for k in range(3)) for i in range(3))  # R^T d
    return pose_apply(pose, local)


def _hull(points):
    """Andrew's monotone chain: convex hull, counter-clockwise, no collinear points."""
    P = sorted(set(points))
    if len(P) <= 2:
        return P

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lo, hi = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 1e-12:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 1e-12:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def taut_half(x_hold: float, circles, tangent_xy) -> list[tuple[float, float]]:
    """Plan view (x, y >= 0) of one half of the primary string held at x_hold: the centre run along y from (x_hold, 0),
    then taut over the kink arcs ``circles`` [(cx, cy, r)] (each seat's centreline arc, STR-SEAT: centre
    (seat x + kink_r, kink_y)) that lie under it, to the cam tangent point. The string is pulled forward (+x) and the
    seats are in front of it, so the cord is the rear/outer boundary of the convex hull of the start, the arcs and the
    tangent point; an arc inside that hull does not touch the cord (wrap released)."""
    tx, ty = float(tangent_xy[0]), float(tangent_xy[1])
    pts = [(round(x_hold, 9), 0.0), (round(tx, 9), round(ty, 9)), (round(max(tx, x_hold) + 1000.0, 9), 0.0)]
    n = int(round(360.0 / ARC_STEP_DEG))
    for cx, cy, r in circles:
        for k in range(n):
            a = math.pi + math.radians(ARC_STEP_DEG) * k
            pts.append((round(cx + r * math.cos(a), 9), round(cy + r * math.sin(a), 9)))
    H = _hull(pts)
    a = H.index((round(x_hold, 9), 0.0))
    b = H.index((round(tx, 9), round(ty, 9)))
    # counter-clockwise hull: from the start, the rear/outer chain to the tangent point runs clockwise (backwards)
    out = [H[a]]
    k = a
    while k != b:
        k = (k - 1) % len(H)
        out.append(H[k])
    if any(p[1] < -1e-9 for p in out):  # wrong way round: take the other chain
        out = [H[a]]
        k = a
        while k != b:
            k = (k + 1) % len(H)
            out.append(H[k])
    return [(float(x), float(y)) for x, y in out]


# ---------------------------------------------------------------------------- STRING-JAW: the string round the nut's jaws
JAW_EASE_MM = 3.0  # string travel over which the drawn string goes from round the jaws to the sim's line, once let go (assumed)
JAW_ARC_N = 8  # pieces of the drawn arc at each jaw


def jaw_weight(travel_mm: float, clear_mm: float) -> float:
    """1 while the jaws hold the string (its travel from latched up to ``clear_mm``), 0 once it lies on the sim's line."""
    return 1.0 - smoothstep((travel_mm - clear_mm) / JAW_EASE_MM)


def jaw_half(nock, x_jaw: float, tangent, kink_y: float, kink_r: float, k: float) -> list[tuple[float, float, float]]:
    """Half the string (y >= 0) from the nock point (x, 0, z) round the jaw's arc (centreline, string_seat's nut kink, its
    rear point at ``x_jaw``) to the cam's tangent point. k scales the arc and its offset down: 1 round the jaw, towards 0 the
    straight line from the nock to the cam."""
    x, _, z = (float(v) for v in nock)
    tx, ty, tz = (float(v) for v in tangent)
    r, cy = kink_r * k, kink_y * k
    cx = x + (x_jaw - x) * k + r
    dx, dy = tx - cx, ty - cy
    end = math.atan2(dy, dx) - math.asin(r / math.hypot(dx, dy))  # the leg's direction, the arc on its front side
    out = [(x, 0.0, z)]
    for i in range(JAW_ARC_N + 1):
        a = math.pi / 2.0 + (end - math.pi / 2.0) * i / JAW_ARC_N
        out.append((cx - r * math.sin(a), cy + r * math.cos(a), z))
    return [*out, (tx, ty, tz)]


# ---------------------------------------------------------------------------- TWIN-COCK: the iglidur cushions
# Each oblong slider turns freely on its pin and is held by its slot walls, so it lies along the slot where its pin
# is (the real block slides in its slot); it is not carried rigidly with the carriage. Display placement from the
# kinematics the carriage pose already comes from: pin centre = the carriage pin (frames.c_to_b), long axis = the
# tangent of the path that pin runs on, in the direction of forward travel:
#   rear pin: the straight rear slot (+X);
#   front pin: the straight front slot (+X), or on stow_kinematics' front arc the clockwise tangent;
#   closer rod: the straight front slot (+X) while the carriage is upright, else the tangent of stow_kinematics'
#   closer-rod path (its samples) at the nearest point: at a vertex the bisector of its two segments, in between the
#   blend of the segment's two vertex tangents, so the angle has no step at a vertex (TOY-ACC-PER-QUANTITY).
CUSHIONS = {"cushion_rear": "rear pin", "cushion_front": "front pin", "cushion_closer": "closer rod"}
ON_ARC_MM = 0.5  # a front pin within this of the arc radius, ahead of the arc centre, is on the stow curve


def _deg(dx: float, dz: float) -> float:
    """RigidPose XZ angle (axis (0,-1,0): from +X toward +Z) of the direction (dx, dz)."""
    return math.degrees(math.atan2(dz, dx))


def _path_tangent(ux, uz, L2, segs, j: int, t: float) -> tuple[float, float]:
    """Direction of a polyline at fraction ``t`` of its segment ``j``, continuous along the path: at a vertex the
    bisector of the two segments that meet there (at an end, the end segment's own direction), in between the linear
    blend of the segment's two vertex directions. ``segs``: the indices of the segments of non-zero length, ascending."""
    def unit(i):
        n = math.sqrt(float(L2[i]))
        return float(ux[i]) / n, float(uz[i]) / n

    def bisector(a, b):
        x, z = a[0] + b[0], a[1] + b[1]
        n = math.hypot(x, z)
        return (x / n, z / n) if n > 0.0 else b

    m = int(np.searchsorted(segs, j))
    e = unit(j)
    a = bisector(unit(segs[m - 1]), e) if m > 0 else e
    b = bisector(e, unit(segs[m + 1])) if m + 1 < len(segs) else e
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def cushion_poses(rear_xz, tilt_deg: float, front_c, closer_c, arc_c, arc_r: float,
                  closer_path) -> dict[str, tuple[tuple[float, float], float]]:
    """{cushion id: ((pin x, pin z), angle_deg)} for a carriage at rear pin ``rear_xz``, tilt ``tilt_deg``.

    ``front_c`` / ``closer_c``: the pins in carriage frame C (rear pin origin); ``arc_c`` / ``arc_r``: the front pin's
    stow arc; ``closer_path``: the closer rod's (x, z) along the stow, in the order of forward travel."""
    th = math.radians(tilt_deg)
    c, s_ = math.cos(th), math.sin(th)

    def to_b(p):
        return (rear_xz[0] + p[0] * c - p[1] * s_, rear_xz[1] + p[0] * s_ + p[1] * c)

    front, closer = to_b(front_c), to_b(closer_c)
    dx, dz = front[0] - arc_c[0], front[1] - arc_c[1]
    a_front = -math.degrees(math.atan2(dx, dz)) if dx > 0.0 and abs(math.hypot(dx, dz) - arc_r) <= ON_ARC_MM else 0.0
    a_closer = 0.0
    if abs(tilt_deg) > 1e-9 and len(closer_path) >= 2:
        # nearest segment of the path (the first one on a tie; zero-length segments skipped), vectorised (FIX-FETEX:
        # the per-sample Python loop cost ~20 s per smooth timeline); pass an (n, 2) array to skip the conversion
        P = np.asarray(closer_path, dtype=float)
        x0, z0 = P[:-1, 0], P[:-1, 1]
        ux, uz = P[1:, 0] - x0, P[1:, 1] - z0
        L2 = ux * ux + uz * uz
        ok = L2 > 0.0
        if ok.any():
            with np.errstate(divide="ignore", invalid="ignore"):
                t = np.clip(((closer[0] - x0) * ux + (closer[1] - z0) * uz) / L2, 0.0, 1.0)
            d = np.where(ok, np.hypot(x0 + t * ux - closer[0], z0 + t * uz - closer[1]), np.inf)
            j = int(np.argmin(d))
            a_closer = _deg(*_path_tangent(ux, uz, L2, np.flatnonzero(ok), j, float(t[j])))
    return {"cushion_rear": ((float(rear_xz[0]), float(rear_xz[1])), 0.0),
            "cushion_front": (front, a_front), "cushion_closer": (closer, a_closer)}
