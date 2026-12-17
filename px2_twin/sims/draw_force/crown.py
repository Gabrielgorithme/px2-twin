"""LIMB-TWIN: the CylLimbRetainer crown f_R300e (LIMB-CROWN2, in the CAD since LIMB-PATH) as a draw_force root geometry.

A symmetric rocker of tangent arcs, walked from the apex (slope 0) outward on each side: R 10 to 2.0 deg, R 300 to
4.0 deg, R 15 to 5.938 deg, R 0.6 to 30 deg, then the straight side line for 0.6 mm. Apex on the post axis, s 15.3429,
4.85 above the post axis (n -7.00). Same numbers as docs/fe/limb_crown/crowns.py OPTIONS["f_R300e"] (the profile the
LIMB-CROWN2 FE, STR-REPOSE and FE-LIMB's crown + TPU solve used); test_crown.py checks the two agree.

Provenance: nominal CAD geometry (LIMB-CROWN2 / LIMB-PATH); everything computed with it is simulated.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from px2_twin.sims.draw_force.root import RootGeometry

APEX_S, APEX_H, POST_N = 15.3429, 4.85, -7.0
F_R300E_PIECES = ((10.0, 2.0), (300.0, 4.0), (15.0, 5.938), (0.6, 30.0))


def _segments(pieces):
    segs, ds, h, th = [], 0.0, APEX_H, 0.0
    for r, deg in pieces:
        th1 = math.radians(deg)
        segs.append((ds, h, th, th1, r))
        ds, h, th = ds + r * (math.sin(th1) - math.sin(th)), h - r * (math.cos(th) - math.cos(th1)), th1
    return tuple(segs), ds


_SEGS, _FRONT_END = _segments(F_R300E_PIECES)
HALF = _FRONT_END + 0.6  # a short run of the side line beyond the arcs
EDGE_S = (APEX_S - HALF, APEX_S + HALF)


def _half_profile(ds: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Height above the post axis and slope dh/d(ds) at ds >= 0 from the apex."""
    h = np.empty_like(ds)
    sl = np.empty_like(ds)
    done = np.zeros(ds.shape, dtype=bool)
    for s0, h0, t0, t1, r in _SEGS:
        s1 = s0 + r * (math.sin(t1) - math.sin(t0))
        k = (~done) & (ds <= s1 + 1e-12)
        cx, cy = s0 - r * math.sin(t0), h0 - r * math.cos(t0)
        yy = np.sqrt(np.maximum(r * r - (ds[k] - cx) ** 2, 1e-18))
        h[k], sl[k] = cy + yy, -(ds[k] - cx) / yy
        done |= k
    s0, h0, t0, t1, r = _SEGS[-1]
    s1 = s0 + r * (math.sin(t1) - math.sin(t0))
    h1 = h0 - r * (math.cos(t0) - math.cos(t1))
    k = ~done
    h[k], sl[k] = h1 - math.tan(t1) * (ds[k] - s1), -math.tan(t1)
    return h, sl


@dataclass(frozen=True)
class CrownR300e(RootGeometry):
    """RootGeometry with the crown f_R300e; rear holder, cushion and screw head as RootGeometry has them."""

    crown_edge_s: tuple[float, float] = EDGE_S

    def crown_n(self, s):
        s = np.asarray(s, dtype=float)
        ds = s - APEX_S
        h, sl = _half_profile(np.clip(np.abs(ds), 0.0, HALF))
        n = POST_N + h
        dn = np.where(ds < 0, -sl, sl)
        out = (s < EDGE_S[0]) | (s > EDGE_S[1])
        return np.where(out, -np.inf, n), np.where(out, 0.0, dn)

    def crown_face_s(self):
        return EDGE_S
