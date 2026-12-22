"""BOLT-G: the BoltGuide redesigned from its functions, and the BoltHold arm that replaces the BoltSpring.

Frame B (x forward, z up), mm, N. Geometry only: the guide profiles of today's part and of the two options, the
string's clearance to them along the shot, and the hold-down as a `rail.Spring`. The study is `guide_g_study.py`;
the design is docs/cad/BOLT-G_design.md; the summary docs/handoffs/BOLT-G.md.

Provenance:
- floor line, envelope, tabs, wall height: read from the CAD export mesh (`design.read_guide`, 2026-11-30_v1).
- the two options' dimensions (zone A top law, zone B start, trough radius) and the hold-down (foot place, gap,
  preload, rate): BOLT-G design choices, `assumed`.
- everything computed from them: `simulated`.

Two zones along the guide (both options):
- zone A, x from the rear end to ZONE_B_X: the string's path in the shot. The top is cut to D_REAR above the floor at
  the rear end, falling linearly to D_FRONT at ZONE_B_X (one straight line in the part's own frame). Only the bottom
  of the trough is left: it carries the bolt in z and holds it lightly in y.
- zone B, ZONE_B_X to the front end: forward of where the string can go (dry fire, DRY-PAST), behind the carriage's
  stow swing (CAR-W): the walls keep today's height and hold the shaft in y.
Option S keeps today's trough radius (3.568); option R cuts it with a Ø6 ball-nose (R 3.0).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from .design import STRING_R, string_samples

# ---------------------------------------------------------------- design values (assumed, BOLT-G)
ZONE_B_X = -24.0  # start of the full-height front cradle (dry-fire string front -25.64 at the nock; DRY-PAST case C)
# 12-22 (BOLTGUIDE-WALLS): in his CAD both ends of zone B now slope 20 deg; walls of 1.35 or more over 6.0 mm, middle x -19.2. Not in this profile.
D_REAR = 0.30  # zone A top above the trough floor at the rear end, mm
D_FRONT = 0.15  # ... at ZONE_B_X, mm (straight line between)
WALL_H = 1.84  # zone B top above the floor: today's wall height (CAD 1.81-1.84), kept for the stow-swing clearance
HALF_W = 3.40  # guide half width above z 23.0 (CAD; CAR-W keeps 0.50 to the carriage heads at |y| 3.90)
R_TROUGH = {"today": 3.568, "S": 3.568, "R": 3.0}

# BoltHold (replaces the BoltSpring; both options)
FOOT_DX = 19.0  # foot contact from the tang's rear face at the latch: 1 mm ahead of the tang-shaft step (tang 18)
FOOT_GAP = 0.15  # foot on its stop, above the tang top (set on assembly with a feeler); shaft top lifts it 0.35
FOOT_P0_N = 1.5  # preload at the foot on its stop
FOOT_K_N_PER_MM = 0.11  # rate at the foot: torsion spring 3.75 N mm/deg on a 43.4 mm arm
PIVOT_B = (-206.0, 35.5)  # arm pivot (x, z)
ARM_UNDERSIDE_Z = 33.30  # arm body underside when the foot is on its stop (spacer top 32.88 + 0.42)


@dataclass
class GuideProfile:
    """Top surface of the guide in a section x = const: min(lid, trough surface) for |y| <= HALF_W."""
    option: str
    z0: float
    slope: float
    x_rear: float
    x_front: float

    @property
    def R(self) -> float:
        return R_TROUGH[self.option]

    def floor(self, x: float) -> float:
        return self.z0 + self.slope * x

    def lid(self, x: float) -> float:
        """Height of the top face above the floor line at x (mm)."""
        if self.option == "today" or x >= ZONE_B_X:
            return WALL_H
        f = (x - self.x_rear) / (ZONE_B_X - self.x_rear)
        return D_REAR + (D_FRONT - D_REAR) * min(max(f, 0.0), 1.0)

    def top_z(self, x: float, y: np.ndarray | float) -> np.ndarray:
        y = np.abs(np.asarray(y, float))
        R = self.R
        trough = np.where(y < R, R - np.sqrt(np.maximum(R * R - y * y, 0.0)), np.inf)
        z = self.floor(x) + np.minimum(self.lid(x), trough)
        return np.where((y <= HALF_W) & (self.x_rear < x) & (x < self.x_front), z, -np.inf)

    def z_needed(self, x: float, y: float, n: int = 61) -> float:
        """Lowest centre z of the Ø3 string (circle r 1.5 in the y-z plane) that clears the guide at (x, y)."""
        if not (self.x_rear < x < self.x_front) or abs(y) >= HALF_W + STRING_R:
            return -math.inf
        yy = np.linspace(y - STRING_R, y + STRING_R, n)
        z = self.top_z(x, yy) + np.sqrt(np.maximum(STRING_R ** 2 - (yy - y) ** 2, 0.0))
        return float(np.max(z))

    def lateral_escape(self) -> dict[str, float]:
        """Ø5 shaft on the floor in zone A: how far it must rise to pass over the trough edge, and the side force
        over weight that starts it (cylinder over a step of that height, at the lowest lid)."""
        d = min(D_FRONT, D_REAR) if self.option != "today" else WALL_H
        r = 2.5
        R = self.R
        y_edge = math.sqrt(max(R * R - (R - d) ** 2, 0.0))
        if y_edge >= r:  # the shaft is inside the trough up to its side
            return {"lid_mm": d, "edge_y_mm": y_edge, "F_over_W": math.inf}
        h = d if d < r else r
        a = math.acos((r - h) / r)
        return {"lid_mm": d, "edge_y_mm": y_edge, "F_over_W": math.tan(a)}


def profile(option: str, guide: dict[str, Any]) -> GuideProfile:
    return GuideProfile(option, guide["bottom_z0"], guide["bottom_slope"], guide["rear_x"], guide["front_x"])


def string_clearance(prof: Any, x_l: float, st_tr: np.ndarray, zs: np.ndarray, a: float, r_c: float,
                     tgt) -> dict[str, Any]:
    """Smallest clearance (string centre z minus the lowest centre z that clears the guide) along the shot: at each
    station the plan path of the string (wrap round the nock end and 30 mm of each leg, `design.string_samples`)
    at the string's free z at the nock. prof: a GuideProfile or design.GuideClearance (today's mesh)."""
    worst = (math.inf, None, None)
    for tr, z in zip(st_tr, zs):
        x = x_l + float(tr)
        for px, py in string_samples(x + STRING_R, a, tgt(x), r_c):
            zn = prof.z_needed(float(px), float(py))
            if math.isfinite(zn) and z - zn < worst[0]:
                worst = (float(z - zn), float(tr), (float(px), float(py)))
    return {"min_clearance_mm": worst[0], "at_travel_mm": worst[1], "at_xy_B": worst[2]}


def carriage_string_clearance(prof: Any, z_cord: float, xs: np.ndarray, y_half: float = 4.4) -> dict[str, Any]:
    """The string on the carriage seats while cocking: straight across y (|y| <= y_half, the seat round centres) at
    the carriage cord z, at every x of the guide."""
    worst = (math.inf, None)
    for x in xs:
        for y in np.linspace(-y_half, y_half, 89):
            zn = prof.z_needed(float(x), float(y))
            if math.isfinite(zn) and z_cord - zn < worst[0]:
                worst = (float(z_cord - zn), (float(x), float(y)))
    return {"min_clearance_mm": worst[0], "at_xy_B": worst[1]}


def section_inertia(prof: GuideProfile, x: float, bottom_below_floor: float = 2.61, n: int = 681) -> dict[str, float]:
    """Area and second moment (bending in x-z, about the section's own centroid) of the guide bar at x: the solid
    from the bar bottom (floor - bottom_below_floor, CAD) to top_z, |y| <= HALF_W (tabs ignored)."""
    y = np.linspace(-HALF_W, HALF_W, n)
    dy = y[1] - y[0]
    zb = prof.floor(x) - bottom_below_floor
    zt = prof.top_z(x, y)
    h = np.maximum(zt - zb, 0.0)
    A = float(np.sum(h) * dy)
    zc = float(np.sum(h * (zb + 0.5 * h)) * dy / A)
    I = float(np.sum(h ** 3 / 12.0 + h * (zb + 0.5 * h - zc) ** 2) * dy)
    return {"A_mm2": A, "I_mm4": I, "z_centroid": zc, "c_top_mm": float(np.max(zt) - zc), "c_bottom_mm": zc - zb}


def hold_down(trough: Any, x_r0: float, od: float, h: float, mu: float, p0: float = FOOT_P0_N,
              k: float = FOOT_K_N_PER_MM, dx: float = FOOT_DX, gap: float = FOOT_GAP):
    """The BoltHold foot as a `rail.Spring` with preload: contact at x_r0 + dx, stop gap above the tang top of the
    seated bolt (shaft bottom on the floor line). Over the shaft it bears with p0 + k ((od - h) / 2 - gap); once the
    tang-shaft step has passed under it (dx - 18 mm of travel) it rests on its stop, gap over the tang top."""
    from .rail import Spring
    xh = x_r0 + dx
    th = math.atan(trough.slope)
    axis = trough.z(xh) + 0.5 * od / math.cos(th)
    return Spring(xh, axis + 0.5 * h + gap, k, mu, preload_N=p0)
