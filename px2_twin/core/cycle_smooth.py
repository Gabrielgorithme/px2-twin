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
"""

from __future__ import annotations

import math
from typing import Any

VERSION = "1.0.0"  # in the twin service's answer key: a change here serves no stale answer
DENSE_TOL_MM = 1.0  # stated: drawn shot motion within 1 mm of shot_dynamics' native samples (straight-line blend)
DENSE_ARM_MM = 40.0  # lever arm turning the cam and tip angles into mm for the thinning (assumed part size)
BOLT_SHAFT_R_MM = 2.5  # BAL-08 Ø5 shaft (px2_twin/sims/bolt/bolts_v1.json shaft.od_mm), assumed design value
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
