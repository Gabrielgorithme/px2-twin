"""Independent re-derivation of the stow_kinematics outputs (STOW-01).

Does NOT import px2_twin.sims.stow_kinematics.sim. Inputs are read from the preset (DesignSpec), the
draw_force brace (upstream sim) and the CAD snapshot JSON files directly.

Routes that differ from the sim:
- pose: front pin on its arc, rear pin found as the intersection of the circle |F - R| = pitch with the
  line z = zR (closed form), tilt from the cross/dot product of (F - R) with the upright pin vector;
- placement: explicit 2x2 rotation written here (not frames.c_to_b);
- clearance: exact point-to-segment distances over every ring of the plate polygon minus the string
  radius (no shapely buffer, so the string is a true circle, not a 64-gon); ray-cast point-in-polygon;
- minimum over the stow: a continuous bounded minimisation in progress (step-free), not a sample minimum.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SNAP_BASE = ROOT / "data" / "cad_snapshots" / "2026-11-29_baseline.json"
SNAP_ASBUILT = ROOT / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json"
SNAP_ASBUILT_2 = ROOT / "data" / "cad_snapshots" / "2026-12-01_asbuilt_2.json"


@dataclass
class StowInputs:
    brace_x: float
    zR: float
    zF: float
    dx: float
    hx: float
    zs: float
    qx: float
    qz: float
    closer_C: tuple[float, float]
    Rc: float
    arc_deg: float
    zmax: float
    overshoot_zone: float
    lever_pivot: tuple[float, float]
    crank_r: float
    midarm_L: float
    slot_w: float
    lever_tip_x: float
    string_r: float
    arc_centre_x: float | None = None  # None: x_catch + dx (the sim's rule); else forced (CAD value)
    rear_offset_z: float = 0.0  # slot play: rear pin centre offset normal to its path
    front_offset_r: float = 0.0  # slot play: front pin radial offset on the arc
    extra: dict = field(default_factory=dict)

    @property
    def x_catch(self) -> float:
        return self.brace_x - self.hx

    @property
    def pitch(self) -> float:
        return math.hypot(self.dx, self.zF - self.zR)

    @property
    def arc_c(self) -> tuple[float, float]:
        xc = self.x_catch + self.dx if self.arc_centre_x is None else self.arc_centre_x
        return xc, self.zF - self.Rc


def inputs_from(design, brace_x: float, string_r: float = 1.5) -> StowInputs:
    cg, sw, lv, ps = design.carriage, design.stow, design.lever, design.plates_sliders
    return StowInputs(
        brace_x=float(brace_x), zR=cg.zR, zF=cg.zF, dx=cg.dx, hx=cg.hx, zs=cg.zs, qx=cg.qx, qz=cg.qz,
        closer_C=tuple(cg.closer_rod_C), Rc=sw.Rc_mm, arc_deg=sw.arc_deg, zmax=sw.zmax_mm,
        overshoot_zone=sw.overshoot_zone_mm, lever_pivot=tuple(lv.pivot_B), crank_r=lv.crank_radius_mm,
        midarm_L=lv.midarm_length_mm, slot_w=ps.slot_width_mm, lever_tip_x=sw.lever_tip_x_B, string_r=string_r,
    )


def rot(theta_rad: float) -> np.ndarray:
    c, s = math.cos(theta_rad), math.sin(theta_rad)
    return np.array([[c, -s], [s, c]])


@dataclass
class Pose:
    progress: float
    phi_deg: float
    front: np.ndarray
    rear: np.ndarray
    tilt_deg: float

    def to_B(self, pts_C) -> np.ndarray:
        a = np.asarray(pts_C, dtype=float)
        return (rot(math.radians(self.tilt_deg)) @ a.T).T + self.rear


def pose_at_phi(inp: StowInputs, phi_deg: float, progress: float | None = None) -> Pose:
    xc, zc = inp.arc_c
    r = inp.Rc + inp.front_offset_r
    ph = math.radians(phi_deg)
    F = np.array([xc + r * math.sin(ph), zc + r * math.cos(ph)])
    zr = inp.zR + inp.rear_offset_z
    h = F[1] - zr
    if abs(h) > inp.pitch:
        raise ValueError("front pin out of reach of the rear line")
    R = np.array([F[0] - math.sqrt(inp.pitch ** 2 - h * h), zr])
    v = F - R
    u = np.array([inp.dx, inp.zF - inp.zR])
    tilt = math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], float(u @ v)))
    if progress is None:
        progress = phi_deg / inp.arc_deg
    return Pose(progress=progress, phi_deg=phi_deg, front=F, rear=R, tilt_deg=tilt)


def pose(inp: StowInputs, progress: float) -> Pose:
    return pose_at_phi(inp, inp.arc_deg * progress, progress)


def phi_for_rear_x(inp: StowInputs, rear_x: float) -> float:
    """Front-pin arc angle (deg) at which the rear pin reaches rear_x (bisection on the closed form)."""
    lo, hi = 0.0, 130.0
    f = lambda a: pose_at_phi(inp, a).rear[0] - rear_x  # noqa: E731
    if f(lo) * f(hi) > 0:
        raise ValueError("rear_x not reached on the arc")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


# ---------------- geometry helpers (no shapely) ----------------

def _rings(poly) -> list[np.ndarray]:
    """Rings of a shapely Polygon (or a list of rings) as closed (N,2) arrays."""
    if isinstance(poly, (list, tuple)):
        rings = [np.asarray(r, dtype=float) for r in poly]
    else:
        rings = [np.asarray(poly.exterior.coords, dtype=float)] + [np.asarray(i.coords, dtype=float) for i in poly.interiors]
    out = []
    for r in rings:
        if not np.allclose(r[0], r[-1]):
            r = np.vstack([r, r[:1]])
        out.append(r)
    return out


def seg_dist(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    ab = b - a
    L2 = np.einsum("ij,ij->i", ab, ab)
    t = np.clip(np.einsum("ij,ij->i", p - a, ab) / np.where(L2 > 0, L2, 1.0), 0.0, 1.0)
    q = a + ab * t[:, None]
    return np.linalg.norm(p - q, axis=1), q


def point_in_rings(p: np.ndarray, rings: list[np.ndarray]) -> bool:
    inside = False
    x, y = p
    for r in rings:  # even-odd over exterior + holes
        xa, ya, xb, yb = r[:-1, 0], r[:-1, 1], r[1:, 0], r[1:, 1]
        cond = (ya > y) != (yb > y)
        with np.errstate(divide="ignore", invalid="ignore"):
            xi = xa + (y - ya) * (xb - xa) / (yb - ya)
        inside ^= bool(np.count_nonzero(cond & (x < xi)) % 2)
    return inside


def signed_clearance(rings_B: list[np.ndarray], centre: np.ndarray, r: float) -> tuple[float, np.ndarray]:
    """Distance from a circle (centre, r) to the plate region; negative = penetration depth (centre distance - r)."""
    best, bq = math.inf, None
    for ring in rings_B:
        d, q = seg_dist(centre, ring[:-1], ring[1:])
        i = int(np.argmin(d))
        if d[i] < best:
            best, bq = float(d[i]), q[i]
    if point_in_rings(centre, rings_B):
        return -best - r, bq
    return best - r, bq


def place_rings(rings_C: list[np.ndarray], ps: Pose) -> list[np.ndarray]:
    return [ps.to_B(r) for r in rings_C]


def clearance_at(inp: StowInputs, rings_C, progress: float, string_xz: tuple[float, float], r: float | None = None, phi_deg: float | None = None):
    ps = pose(inp, progress) if phi_deg is None else pose_at_phi(inp, phi_deg, progress)
    c, q = signed_clearance(place_rings(rings_C, ps), np.asarray(string_xz, dtype=float), inp.string_r if r is None else r)
    return c, q, ps


def min_clearance_continuous(inp: StowInputs, rings_C, string_xz, tilt_excl_deg: float = 2.0, n_coarse: int = 2001):
    """Step-free minimum over progress in [0,1] restricted to |tilt| > tilt_excl_deg: dense scan + golden refinement."""
    ps_grid = np.linspace(0.0, 1.0, n_coarse)
    vals = []
    for p in ps_grid:
        ps = pose(inp, float(p))
        if abs(ps.tilt_deg) <= tilt_excl_deg:
            vals.append(math.inf)
            continue
        vals.append(signed_clearance(place_rings(rings_C, ps), np.asarray(string_xz, float), inp.string_r)[0])
    vals = np.asarray(vals)
    i = int(np.argmin(vals))
    lo = ps_grid[max(i - 1, 0)]
    hi = ps_grid[min(i + 1, len(ps_grid) - 1)]
    # boundary of the exclusion: find progress where |tilt| = tilt_excl exactly
    p_excl = None
    if abs(pose(inp, 0.0).tilt_deg) <= tilt_excl_deg:
        a, b = 0.0, 1.0
        for _ in range(100):
            m = 0.5 * (a + b)
            if abs(pose(inp, m).tilt_deg) <= tilt_excl_deg:
                a = m
            else:
                b = m
        p_excl = b
        lo = max(lo, p_excl)
    g = (math.sqrt(5) - 1) / 2
    f = lambda p: signed_clearance(place_rings(rings_C, pose(inp, p)), np.asarray(string_xz, float), inp.string_r)[0]  # noqa: E731
    a, b = lo, hi
    c1, c2 = b - g * (b - a), a + g * (b - a)
    f1, f2 = f(c1), f(c2)
    for _ in range(80):
        if f1 < f2:
            b, c2, f2 = c2, c1, f1
            c1 = b - g * (b - a)
            f1 = f(c1)
        else:
            a, c1, f1 = c1, c2, f2
            c2 = a + g * (b - a)
            f2 = f(c2)
    cands = [(f1, c1), (f2, c2), (f(lo), lo), (f(hi), hi)]
    val, p = min(cands)
    return float(val), float(p), p_excl


def crank_margin(inp: StowInputs, ps: Pose) -> float:
    q = ps.to_B([[inp.qx, inp.qz]])[0]
    d = float(np.linalg.norm(q - np.asarray(inp.lever_pivot)))
    return inp.crank_r + inp.midarm_L - d


def stowed_top(inp: StowInputs, rings_C, ps: Pose) -> float:
    ext = ps.to_B(rings_C[0])
    x_lim = inp.brace_x + inp.overshoot_zone
    sel = ext[ext[:, 0] <= x_lim]
    return float(sel[:, 1].max())


def lever_floor_exact(inp: StowInputs) -> tuple[float, float]:
    """Front-slot bottom (pin z - slot/2 - 1.5) minimum where the front pin x <= lever tip x, continuous.

    The arc z falls monotonically with phi on [0, 180) deg, so the minimum sits at the largest phi with x <= tip.
    Returns (value, phi_deg)."""
    xc, zc = inp.arc_c
    s = (inp.lever_tip_x - xc) / inp.Rc
    phis = [0.0]
    if s >= 1.0:
        phis.append(inp.arc_deg)
    else:
        a = math.degrees(math.asin(max(-1.0, s)))
        if a <= inp.arc_deg:
            phis.append(min(a, inp.arc_deg))
        # second branch (phi >= 180 - a) only if the arc goes that far
        if 180.0 - a <= inp.arc_deg:
            phis.append(inp.arc_deg)
    best = min(phis, key=lambda p: zc + inp.Rc * math.cos(math.radians(p)))
    z = zc + inp.Rc * math.cos(math.radians(best))
    return z - inp.slot_w / 2.0 - 1.5, best


# ---------------- plate inputs ----------------

def sim_plate_rings_C(dx: float, dz: float) -> list[np.ndarray]:
    """The plate the sim uses: baseline 2026-11-29 plate_outer_C (exterior only, holes ignored by the sim's
    Polygon(plate_outer_C)) united with a 9.0 mm wide bar from the closer rod to the front pin.
    Rebuilt here from the snapshot so the comparison does not import the sim."""
    from shapely.geometry import LineString, Polygon
    from shapely.ops import unary_union

    b = json.loads(SNAP_BASE.read_text(encoding="utf-8"))
    p0 = Polygon(b["plate_outer_C"]).buffer(0)
    if math.hypot(dx - 5.32, dz - 11.0) > 0.3:
        q = unary_union([p0, LineString([(5.32, 11.0), (dx, dz)]).buffer(4.5)])
    else:
        q = p0
    if hasattr(q, "geoms"):
        q = max(q.geoms, key=lambda g: g.area)
    return [np.asarray(q.exterior.coords, dtype=float)]


def asbuilt_plate_rings_C(with_holes: bool = False) -> tuple[list[np.ndarray], dict]:
    from px2_twin.sims.stow_kinematics.asbuilt_plate import load_asbuilt_plate_C

    poly, meta = load_asbuilt_plate_C()
    rings = _rings(poly)
    return (rings if with_holes else rings[:1]), meta


# ---------------- strings ----------------

def cad_strings() -> dict:
    """String positions read from the as-built snapshots (B, mm)."""
    a2 = json.loads(SNAP_ASBUILT_2.read_text(encoding="utf-8"))
    a1 = json.loads(SNAP_ASBUILT.read_text(encoding="utf-8"))
    pre = a2["strings"]["Preload"]["primary_Sketch2"]
    line10 = next(s for s in pre if s["name"] == "Line10")
    load_lines = a1["strings"]["Load"]["primary"]["sketch"]["Sketch2"]["lines"]
    span = next(l for l in load_lines if abs(l["p0_B"][0] + 66.8367) < 1e-3 and abs(l["p1_B"][0] + 182.2721) < 1e-3)
    zb = a1["cam_and_string_z"]["string_z_band"]
    return {
        "preload_brace_x": float(line10["p0_B"][0]),
        "preload_brace_y": [float(line10["p1_B"][1]), float(line10["p0_B"][1])],
        "preload_z_band": list(zb["Preload_primary"]),
        "load_z_band": list(zb["Load_primary"]),
        "load_span_p0": span["p0_B"],
        "load_span_p1": span["p1_B"],
    }


def load_string_xz_at_y(y: float, s: dict) -> tuple[float, float]:
    p0, p1 = np.asarray(s["load_span_p0"]), np.asarray(s["load_span_p1"])
    t = (y - p0[1]) / (p1[1] - p0[1])
    p = p0 + t * (p1 - p0)
    return float(p[0]), float(p[2])


# ---------------- seat / non-seat split of the plate outline ----------------

SEAT_AXIS_C = ((-2.6559, 18.6693), (-3.0253, 20.7268))  # CAD-09 string_seat: centres of Arc13 / Arc14 (R 1.5)


def non_seat_segments(ring_C: np.ndarray, tol: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Segments of the outline that are not the string seat (wall Line14 + the two R 1.5 arcs).

    Seat outline points lie 1.5 mm from the seat axis segment; a segment is 'seat' when both of its
    end points lie within 1.5 + tol of that axis."""
    a0, a1 = (np.asarray(SEAT_AXIS_C[0]), np.asarray(SEAT_AXIS_C[1]))
    d, _ = seg_dist(ring_C, np.repeat(a0[None], len(ring_C), 0), np.repeat(a1[None], len(ring_C), 0))
    near = d <= 1.5 + tol
    seat = near[:-1] & near[1:]
    return ring_C[:-1][~seat], ring_C[1:][~seat]


def non_seat_clearance(inp: StowInputs, ring_C: np.ndarray, progress: float, string_xz, r: float | None = None) -> tuple[float, np.ndarray]:
    ps = pose(inp, progress)
    a, b = non_seat_segments(ring_C)
    A, Bp = ps.to_B(a), ps.to_B(b)
    c = np.asarray(string_xz, float)
    d, q = seg_dist(c, A, Bp)
    i = int(np.argmin(d))
    rr = inp.string_r if r is None else r
    qC = np.linalg.solve(rot(math.radians(ps.tilt_deg)), q[i] - ps.rear)
    return float(d[i] - rr), qC


# ---------------- lever / midarm ----------------

def lever_joint(pivot, r: float, L: float, q) -> np.ndarray:
    """Crank pin: intersection of the circle (pivot, r) and the circle (q, L), lower-z branch (law of cosines)."""
    P, Q = np.asarray(pivot, float), np.asarray(q, float)
    d = float(np.linalg.norm(Q - P))
    cosA = (r * r + d * d - L * L) / (2 * r * d)
    A = math.acos(max(-1.0, min(1.0, cosA)))
    base = math.atan2(Q[1] - P[1], Q[0] - P[0])
    cands = [P + r * np.array([math.cos(base + s * A), math.sin(base + s * A)]) for s in (1, -1)]
    return min(cands, key=lambda c: c[1])


def midarm_frame(inp: StowInputs, ps: Pose) -> tuple[np.ndarray, float]:
    """Midarm placement: origin at the rear pin, angle of the rear-pin -> crank-pin line."""
    q = ps.to_B([[inp.qx, inp.qz]])[0]
    j = lever_joint(inp.lever_pivot, inp.crank_r, inp.midarm_L, q)
    return q, math.atan2(j[1] - q[1], j[0] - q[0])


# ---------------- report-only row: geometric minimum over the whole stow motion ----------------

NAMED_FEATURES_C = {
    "hook lower tip": (-2.515, 17.153),
    "hook upper lip": (-4.062, 22.481),
    "plate rear-top corner": (-4.109, 23.479),
}


def feature_name(qC) -> str:
    """Nearest named plate feature to a point in C (within 0.6 mm), else 'outline'."""
    q = np.asarray(qC, float)
    name, d = min(((k, float(np.linalg.norm(q - np.asarray(v)))) for k, v in NAMED_FEATURES_C.items()), key=lambda t: t[1])
    return name if d < 0.6 else "outline"


def non_seat_min_continuous(inp: StowInputs, ring_C: np.ndarray, string_xz, n_coarse: int = 801, r: float | None = None) -> dict:
    """Smallest distance from the string to any plate outline segment that is not the string seat, over the
    whole stow motion (progress 0..1, no tilt window): dense scan then golden-section refinement.
    Report-only: no limit is attached to it."""
    f = lambda p: non_seat_clearance(inp, ring_C, p, string_xz, r)[0]  # noqa: E731
    grid = np.linspace(0.0, 1.0, n_coarse)
    vals = np.array([f(float(p)) for p in grid])
    i = int(np.argmin(vals))
    a, b = grid[max(i - 1, 0)], grid[min(i + 1, n_coarse - 1)]
    g = (math.sqrt(5) - 1) / 2
    c1, c2 = b - g * (b - a), a + g * (b - a)
    f1, f2 = f(c1), f(c2)
    for _ in range(60):
        if f1 < f2:
            b, c2, f2 = c2, c1, f1
            c1 = b - g * (b - a)
            f1 = f(c1)
        else:
            a, c1, f1 = c1, c2, f2
            c2 = a + g * (b - a)
            f2 = f(c2)
    val, p = min([(f1, c1), (f2, c2), (vals[i], grid[i])])
    _, qC = non_seat_clearance(inp, ring_C, float(p), string_xz, r)
    ps = pose(inp, float(p))
    return {"value_mm": float(val), "progress": float(p), "tilt_deg": float(ps.tilt_deg), "rear_pin_x_B": float(ps.rear[0]),
            "plate_point_C": [float(qC[0]), float(qC[1])], "feature": feature_name(qC)}
