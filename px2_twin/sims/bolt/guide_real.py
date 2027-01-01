"""BOLT-GUIDE-REAL: the BoltGuide as his CAD has it today, and whether it still holds a lifted, pitched bolt sideways.

Frame B (x forward, z up), mm, N, deg. The guide is cut from the CAD export the twin draws (``MESH_SET``, node
``NODE``; its CAD hash is in data/cad_sync/derived.json): floor from the section at y = 0, wall top from
``cad_outline``'s side outline of the part, trough radius from cross sections. Nothing here is typed by hand.
``rail_study.Chain`` takes its trough and its walls from this module; `guide_real_study.py` runs the shot.

The roll-out check. BOLT-G's rule (``guide_g.GuideProfile.lateral_escape``) says a wall stops the shaft from rolling
out when the trough at the wall's top is at least as wide as the shaft: ``need_wall``, 1.34 mm in the R3 trough for
the 5 mm shaft, used as 1.35. It is a guideline of BOLT-G, not one of Gabriel's limits and not a row of
run2/lock/0_rules_and_sources.md. For a lifted bolt the wall that counts is what stands beside the shaft: wall top
minus the gap under the shaft at the same x and the same instant. ``hold_ratio`` gives the physics beside the rule:
the sideways force over the downward force that climbs the shaft over the wall's edge. It falls smoothly with the wall;
nothing special happens at 1.35.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from px2_twin import cad_outline

from .design import GuideClearance, _section_segments

MESH_SET = "px2_2027-01-01_rear"
WALL_178_SET = "px2_2026-12-22"  # the guide before the wall was raised from 1.78 to 1.98 mm: the study sized the raise on it
FOOT_R2_SET = "px2_2026-12-25"  # the 1.98 mm wall with the R2 round at the slope's foot; GUIDE-LUG made it R20 on 12-27
FOOT_X = (-29.0, -22.1)  # where that R20 round runs (docs/cad/GUIDE-LUG/CHANGE_LOG.md); metal only added
# Farthest forward the string's centre comes in a shot with the 190 gr design bolt, whole ring-down: p2_sized, EA 222.5 kN,
# simulated with no guide in its way (docs/cad/CAD-RESYNC-MOUNT/string_front.json; -32.65 before the strings stretched).
# Other bolts go further, onto the round or the slope: 154 gr -28.76, 400 gr -25.63, 250 gr -14.31. Whether the string
# touches there, and how hard, is task STRING-FRONT.
SHOT_STRING_X = -29.50
NODE = "BoltGuide#1"
WALL_NEED = 1.35  # mm, BOLT-G's rule rounded up (guideline; need_wall gives 1.342)
WALL_Y = 3.1  # |y| on the wall's flat top (trough edge 2.74, side face 3.40)
SHAFT_R = 2.5


def _top_at(seg: np.ndarray, y: float) -> float:
    """Highest z of a cross section's segments (n, 2, (y, z)) at y; nan outside."""
    a, b = seg[:, 0], seg[:, 1]
    m = ((a[:, 0] - y) * (b[:, 0] - y) <= 0) & (np.abs(a[:, 0] - b[:, 0]) > 1e-9)
    if not m.any():
        return math.nan
    a, b = a[m], b[m]
    return float(np.max(a[:, 1] + (b[:, 1] - a[:, 1]) * (y - a[:, 0]) / (b[:, 0] - a[:, 0])))


def _upper(outline: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Upper boundary of a closed (x, z) outline at x."""
    p, q = outline, np.roll(outline, -1, axis=0)
    z = np.full(len(x), -np.inf)
    for (x0, z0), (x1, z1) in zip(p, q):
        if abs(x1 - x0) > 1e-9:
            m = (x >= min(x0, x1)) & (x <= max(x0, x1))
            z[m] = np.maximum(z[m], z0 + (z1 - z0) * (x[m] - x0) / (x1 - x0))
    return z


@dataclass
class RealGuide:
    """The guide along x: floor line of the trough, wall top above that line, trough radius."""

    tri: np.ndarray
    outline: np.ndarray  # side outline (x, z), cad_outline.silhouette
    z0: float
    slope: float
    x_rear: float  # rear end of the straight floor (the ends are rounded)
    x_front: float  # floor's front end (where it leaves the line)
    R: float
    floor_dev: float  # largest distance of the cut floor from the line, mm

    def floor(self, x):
        return self.z0 + self.slope * np.asarray(x, float)

    def wall(self, x) -> np.ndarray:
        """Wall top above the floor line, mm (0 where the outline is below the floor)."""
        x = np.atleast_1d(np.asarray(x, float))
        return np.maximum(_upper(self.outline, x) - self.floor(x), 0.0)

    def as_read_guide(self) -> dict[str, float]:
        """The keys of ``design.read_guide`` that the rail chain uses."""
        return {"rear_x": self.x_rear, "front_x": self.x_front, "bottom_z0": self.z0, "bottom_slope": self.slope,
                "trough_R": self.R}


@lru_cache(maxsize=2)
def load(mesh_set: str = MESH_SET, node: str = NODE) -> RealGuide:
    import trimesh

    sc = trimesh.load(cad_outline.REPO / "data" / "meshes" / mesh_set / "px2.glb", force="scene")
    T, g = sc.graph[node]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    tri = np.asarray(m.triangles, float)
    xs = np.arange(tri[:, :, 0].min() + 0.013, tri[:, :, 0].max(), 0.05)  # off the mesh's own vertices
    zf = np.array([_top_at(_section_segments(tri, x), 1e-4) for x in xs])
    mid = (xs > -165.0) & (xs < -20.0)
    slope, z0 = np.polyfit(xs[mid], zf[mid], 1)
    on = np.abs(zf - (z0 + slope * xs)) < 0.005
    rows = []
    for x in (-19.9, -19.2, -18.5):  # full-height wall: the trough's arc is longest there
        p = _section_segments(tri, x).reshape(-1, 2)
        f = z0 + slope * x
        p = p[(np.abs(p[:, 0]) < 2.6) & (p[:, 1] > f - 0.02)]
        A = np.c_[2.0 * p[:, 1], np.ones(len(p))]
        zc, c = np.linalg.lstsq(A, (p ** 2).sum(1), rcond=None)[0]
        rows.append(math.sqrt(c + zc * zc))
    return RealGuide(tri, cad_outline.silhouette(mesh_set, [node]), float(z0), float(slope), float(xs[on][0]),
                     float(xs[on][-1]), float(np.mean(rows)), float(np.abs(zf - z0 - slope * xs)[on].max()))


class RealClearance(GuideClearance):
    """``design.GuideClearance`` (lowest string z over the guide) on today's mesh."""

    def __init__(self, guide: RealGuide, dx: float = 0.05):
        self.tri, self.dx, self._cache = guide.tri, dx, {}
        v = guide.tri.reshape(-1, 3)
        self.x_min, self.x_max = float(v[:, 0].min()), float(v[:, 0].max())
        self.y_max = float(np.abs(v[:, 1]).max())


# ---------------------------------------------------------------- the hold

def need_wall(R: float, r: float = SHAFT_R) -> float:
    """BOLT-G's rule: lowest wall at whose top the trough (radius R) is as wide as the shaft (radius r)."""
    return R - math.sqrt(R * R - r * r)


def hold_ratio(wall, lift, R: float, r: float = SHAFT_R):
    """Sideways over downward force that takes a shaft lifted by ``lift`` over a wall ``wall`` high (frictionless).
    The shaft is pushed across until it leans on the trough's side (then it rolls to the edge) or on the edge itself;
    either way the last hold is at the edge: tan of the contact normal's angle from vertical there."""
    d, h = np.broadcast_arrays(np.asarray(wall, float), np.asarray(lift, float))
    edge = np.arccos(np.clip((R - d) / R, -1, 1))  # shaft in full contact with the trough, at its edge
    lifted = np.arccos(np.clip((r + h - d) / r, -1, 1))  # shaft held at its lift, side on the edge
    seated = R - (R - r) * np.cos(edge) - r  # height the shaft has already climbed when it rolls to the edge
    return np.where(d <= 0, 0.0, np.tan(np.where(h <= seated, edge, lifted)))


def shaft_gap(xs: np.ndarray, x_rear_face: np.ndarray, z_c: np.ndarray, theta: np.ndarray, xg: float, r: float,
              xi: tuple[float, float], guide: RealGuide) -> tuple[np.ndarray, np.ndarray]:
    """(gap, covered), both (time, x): gap under the shaft above the floor line at xs, for a bolt whose mass centre
    (xg ahead of the tang's rear face) is at z_c, pitched theta (rad, absolute). covered: the shaft (xi from .. to) is
    over that x."""
    xc = x_rear_face + xg
    gap = (z_c[:, None] + (xs[None, :] - xc[:, None]) * np.tan(theta)[:, None] - r / np.cos(theta)[:, None]
           - guide.floor(xs)[None, :])
    cov = (xs[None, :] >= (x_rear_face + xi[0])[:, None]) & (xs[None, :] <= (x_rear_face + xi[1])[:, None])
    return gap, cov


def roll_out(guide_wall: np.ndarray, xs: np.ndarray, gap: np.ndarray, cov: np.ndarray, x_held: float,
             need: float = WALL_NEED) -> dict[str, float | int]:
    """Smallest wall left beside the shaft over the shot. The bolt is stiff, so at each instant it is held by the best
    place it still covers; the worst instant decides. Instants count until the shaft's rear end reaches ``x_held``
    (the start of the full-height wall): past it the bolt is off the string and leaving the guide."""
    lift = np.maximum(gap, 0.0)
    left = np.where(cov, guide_wall[None, :] - lift, -np.inf)
    k = np.nonzero(cov[:, int(np.argmin(np.abs(xs - x_held)))])[0]
    best = left[k].max(1)
    i = int(k[int(np.argmin(best))])
    j = int(np.argmax(left[i]))
    dx = float(xs[1] - xs[0])
    return {"instant": i, "x": float(xs[j]), "wall": float(guide_wall[j]), "lift": float(lift[i, j]),
            "left": float(left[i, j]), "margin": float(left[i, j] - need),
            "length_over_need": float((left[k] >= need).sum(1).min() * dx)}


# ---------------------------------------------------------------- a higher wall

def raised(guide: RealGuide, dz: float, xs: np.ndarray, slope_deg: float = 20.0, r: float = 5.0) -> np.ndarray:
    """Wall top above the floor with the bar's top raised by dz: both end slopes carried on at their angle up to the
    new top, and the same R5 rounds at their tops. The slopes stay where they are."""
    base = guide.wall(xs)
    top = float(base.max())
    f = math.tan(math.radians(slope_deg))
    up = xs[(base > 0.45) & (base < 1.2) & (xs < -19.0)]  # straight part of each slope
    dn = xs[(base > 0.45) & (base < 1.2) & (xs > -19.0)]
    a = float(np.mean(guide.wall(up) - f * up))
    b = float(np.mean(guide.wall(dn) + f * dn))
    h = top + dz
    x1, x2 = (h - a) / f, (b - h) / f  # sharp corners
    t = r * math.tan(math.radians(slope_deg) / 2.0)  # tangent length of the round
    if x2 - x1 < 2 * t:
        raise ValueError("the two rounds meet: no flat left")
    z = np.minimum(np.minimum(a + f * xs, b - f * xs), h)
    for xc, s in ((x1 + t, 1.0), (x2 - t, -1.0)):  # round: centre under the flat, r below it
        m = (s * (xc - xs) >= 0) & (s * (xc - xs) <= t + t * math.cos(math.radians(slope_deg)))
        z[m] = h - r + np.sqrt(r * r - (xs[m] - xc) ** 2)
    return np.where((xs < x1 - t) | (xs > x2 + t), np.where(base < 0.45, base, z), z)
