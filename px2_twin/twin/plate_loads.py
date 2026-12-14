"""Loads on the outer slider plates that no sim reports as a scalar (FE-MOVE3).

The lever pivot reaction: the force ON both outer plates together from the lever-pivot pin, rebuilt from the sample's
own solved forces (carriage_statics): midarm force on the carriage (value, direction), carriage_lever_angle_deg and
carriage_hand_N. The midarm joint J lies on the midarm line at the lever angle, the hand acts normal to the grip radius
(FE-COCK's grip-angle offset), its sign against the midarm's moment about the pivot. Force on the plates = C u + H.
The same code made docs/fe/fe_move/move3.json "cycle" (pivot_N_per_plate, pivot_deg on every sample).

Derived scalars, read by fe_fields like any sample scalar:
  lever_pivot_per_outplate_N   half of |C u + H| (each outer plate carries half, FE-COCK's split)
  lever_pivot_angle_deg_B      its direction ON the plate, deg from +x toward +z in frame B, in [0, 360)
"""

from __future__ import annotations

import math
from typing import Any

PIVOT_XZ = (-229.887, 6.0)                      # lever-pivot bore, frame B (docs/fe/fe_move/move3.py PIVOT)
_CP0 = (-144.1332, -4.5493)                     # FE-COCK: lever joint and grip at stow (frame B x, z)
_G0 = (-13.3514, -4.186)
A_G = (math.atan2(_G0[1] - PIVOT_XZ[1], _G0[0] - PIVOT_XZ[0])
       - math.atan2(_CP0[1] - PIVOT_XZ[1], _CP0[0] - PIVOT_XZ[0]))

DERIVED = ("lever_pivot_per_outplate_N", "lever_pivot_angle_deg_B")


def lever_pivot_on_plates(sample: dict[str, Any] | None) -> tuple[tuple[float, float], dict] | None:
    """(Fx, Fz) in N ON both outer plates together, and the rebuilt joint, or None when the sample has no midarm."""
    if not sample:
        return None
    sc = sample.get("scalars") or {}
    f = {x.get("id"): x for x in sample.get("forces") or []}
    m = f.get("midarm_on_carriage")
    if m is None or "carriage_lever_angle_deg" not in sc or "carriage_hand_N" not in sc:
        return None
    try:
        C = float(m["value_N"])
        Q = (float(m["point_B"][0]), float(m["point_B"][2]))
        u = (-float(m["direction_B"][0]), -float(m["direction_B"][2]))      # u = (Q - J)/|Q - J|
        a = math.radians(float(sc["carriage_lever_angle_deg"]["value"]))
        hand = float(sc["carriage_hand_N"]["value"])
    except (KeyError, TypeError, ValueError, IndexError):
        return None
    P = PIVOT_XZ
    qp = (Q[0] - P[0], Q[1] - P[1])
    best = None
    for sg in (1.0, -1.0):                       # lever angle is |atan2|: both signs, keep J behind Q
        e = (math.cos(a), sg * math.sin(a))
        den = u[0] * e[1] - u[1] * e[0]
        if abs(den) < 1e-12:
            continue
        t = (qp[0] * e[1] - qp[1] * e[0]) / den
        J = (Q[0] - t * u[0], Q[1] - t * u[1])
        if t > 0 and (J[0] - P[0]) * e[0] + (J[1] - P[1]) * e[1] > 0 and (best is None or t < best[0]):
            best = (t, J)
    if best is None:
        return None
    t_mid, J = best
    Cv = (C * u[0], C * u[1])                    # midarm on the lever at J
    jp = (J[0] - P[0], J[1] - P[1])
    ag = math.atan2(jp[1], jp[0]) + A_G
    h_perp = (-math.sin(ag), math.cos(ag))
    mC = jp[0] * Cv[1] - jp[1] * Cv[0]
    hs = -math.copysign(hand, mC)
    F = (Cv[0] + hs * h_perp[0], Cv[1] + hs * h_perp[1])
    return F, {"J": [J[0], J[1]], "midarm_len_mm": t_mid, "C_N": C, "hand_N": hand}


def derived_scalar(sample: dict[str, Any] | None, name: str) -> float | None:
    """Value of one DERIVED scalar for the sample, or None."""
    if name not in DERIVED:
        return None
    r = lever_pivot_on_plates(sample)
    if r is None:
        return None
    (fx, fz), _ = r
    if name == "lever_pivot_per_outplate_N":
        return 0.5 * math.hypot(fx, fz)
    return math.degrees(math.atan2(fz, fx)) % 360.0
