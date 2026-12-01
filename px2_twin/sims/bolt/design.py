"""BAL-08 bolt design: geometry, mass, nock fit in the NutV2 groove, and the bolt's interfaces.

Frame B (mm, N, MPa, deg, g). The bolt lies in the BoltGuide trough; its nock is a flat tang that
reaches back between the two NutV2 claws, through the 3.0 mm groove (CAD_CHANGES_2026-11-29 section 10),
and its rear end touches the string where the claws hold it at the latch.

Provenance:
- CAD reads (``read_nut``, ``read_guide``, ``read_spring``): geometry from the CAD snapshot
  2026-12-01_asbuilt (NutV2 faces and outline, CAD-02 merged) and the CAD-01 export meshes (BoltGuide,
  BoltSpring; display tessellation, chordal error about 0.01 mm on these flat parts). Read, not measured.
- Bolt dimensions, materials, tolerance bands: ``bolts_v1.json``, all ``assumed`` (BAL-08 design).
- String position at the latch and the cam tangent points along the stroke: ``simulated``
  (latch_contact, draw_force, STR-11).
- Hand formulas (shaft and tang buckling, tang stress): ``assumed`` constants, shown as numbers for
  BAL-05, not as checks.
"""

from __future__ import annotations

import json
import math
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
DESIGN_FILE = HERE / "bolts_v1.json"
NUT_SNAPSHOT = REPO / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json"
STR11_METRICS = REPO / "docs" / "strings" / "cad_string_path_metrics.json"

STRING_R = 1.5  # Ø3 cord, CAD (HANDOFF section 2; groove 3 x 1.5)
# String centre z at the latch: latch_contact's latched state (STR-11 metrics key
# latch_contact_positions.latched_string_z_B) and the CAD string sketch plane (strings.anchors.primary).
STRING_Z_LATCH_SIM = 24.928
STRING_Z_CAD_SKETCH = 25.3888
GRAIN_G = 0.06479891


# ---------------------------------------------------------------- CAD reads

def read_nut(path: Path = NUT_SNAPSHOT) -> dict[str, Any]:
    """NutV2 groove, claws and string cup from the as-built snapshot (saved Load pose = latched; the
    snapshot gives the nut-sear gap 0.095 mm there)."""
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    nut = d["latch_polygons"]["parts"]["NutV2-1"]
    yl = sorted(float(y) for y in nut["y_levels"])
    if len(yl) != 4:
        raise ValueError(f"NutV2: expected 4 y levels (claws and groove walls), got {yl}")
    claw_lo, wall_lo, wall_hi, claw_hi = yl
    width = wall_hi - wall_lo
    wall = [L for L in nut["layers"] if abs(float(L["y"]) - wall_hi) < 1e-6][0]
    wall_bottom_z = float(wall["lowest_z_B"])  # where the flat wall meets the R (width/2) floor
    segs = [s for lp in wall["loops"] for s in lp["segments"]]
    # the string cup: the arc of the wall face whose centre lies behind the groove (string side)
    cups = [s for s in segs if s["type"] == "arc" and s["r"] > 2.0 and s["r"] < 3.0]
    if not cups:
        raise ValueError("NutV2: string cup arc not found on the groove wall")
    cup = cups[0]
    pts = [p for s in nut["outer_loop"] if "p0" in s for p in (s["p0"], s["p1"], s.get("pm", s["p0"]))]
    return {
        "groove_width": width,
        "groove_centre_y": 0.5 * (wall_hi + wall_lo),
        "claw_face_y": claw_hi,
        "claw_width": claw_hi - wall_hi,
        "groove_wall_bottom_z": wall_bottom_z,
        "groove_floor_r": 0.5 * width,
        "groove_floor_z": wall_bottom_z - 0.5 * width,
        "cup_centre_xz": tuple(float(v) for v in cup["c"]),
        "cup_r": float(cup["r"]),
        "nut_front_x": max(float(p[0]) for p in pts),
        "nut_top_z": max(float(p[1]) for p in pts),
        "pivot_xz": tuple(float(v) for v in nut["pivot_B"]),
        "sear_gap_saved_pose": float(d["nut_sear_contact"]["min_gap_mm_in_saved_pose"]),
        "source": "data/cad_snapshots/2026-12-01_asbuilt.json latch_polygons.parts.NutV2-1 (y_levels, layer at the "
                  "groove wall: lowest_z_B and its string-cup arc; outer loop); CAD_CHANGES section 10: slot R 1.5, floor "
                  "z 22.5 latched",
    }


def _stl_triangles(path: Path) -> np.ndarray:
    b = path.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


def _part_B(export_dir: Path, suffix: str) -> np.ndarray:
    tr = json.loads((export_dir / "transforms.json").read_text(encoding="utf-8"))["components"]
    name = [k for k in tr if k.endswith(suffix)]
    if len(name) != 1:
        raise ValueError(f"{suffix}: {len(name)} components in {export_dir.name}")
    c = tr[name[0]]
    R = np.array(c["Load"]["R_rowvec"]).reshape(3, 3)
    T = np.array(c["Load"]["T_mm"])
    return _stl_triangles(export_dir / c["mesh"]) @ R + T


def _section_x(tri: np.ndarray, x: float) -> np.ndarray:
    """(y, z) points where the mesh crosses the plane x = const."""
    d = tri[:, :, 0] - x
    out = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = tri[:, i], tri[:, j]
        da, db = d[:, i], d[:, j]
        m = da * db < 0
        t = (da[m] / (da[m] - db[m]))[:, None]
        out.append(a[m] + (b[m] - a[m]) * t)
    p = np.concatenate(out) if out else np.zeros((0, 3))
    return p[:, 1:]


def read_guide(export_dir: Path, xs: tuple[float, ...] = (-165.0, -140.0, -110.0, -80.0, -50.0, -25.0)) -> dict[str, Any]:
    """BoltGuide trough: a circle fitted to the section points of the trough at several x, its bottom
    line z_b(x) = z0 + slope * x, and the wall top at the outer edge."""
    tri = _part_B(export_dir, "/BoltGuide-1")
    v = tri.reshape(-1, 3)
    rows = []
    for x in xs:
        p = _section_x(tri, x)
        half = float(np.abs(p[:, 0]).max())
        q = p[(np.abs(p[:, 0]) < half - 0.6) & (p[:, 1] > np.median(p[:, 1]))]  # the trough surface
        # y^2 + z^2 = 2 zc z + c  (circle centred on y = 0)
        A = np.c_[2.0 * q[:, 1], np.ones(len(q))]
        zc, c = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]
        r = math.sqrt(c + zc * zc)
        rows.append({"x": x, "R": r, "z_bottom": zc - r, "wall_top": float(p[:, 1].max()), "half_width": half,
                     "fit_rms": float(np.sqrt(np.mean((np.hypot(q[:, 0], q[:, 1] - zc) - r) ** 2)))})
    X = np.array([r["x"] for r in rows])
    Zb = np.array([r["z_bottom"] for r in rows])
    slope, z0 = np.polyfit(X, Zb, 1)
    return {
        "rear_x": float(v[:, 0].min()), "front_x": float(v[:, 0].max()),
        "half_width": float(np.abs(v[:, 1]).max()),
        "trough_R": float(np.mean([r["R"] for r in rows])),
        "bottom_z0": float(z0), "bottom_slope": float(slope),
        "wall_top_min": float(min(r["wall_top"] for r in rows)), "wall_top_max": float(max(r["wall_top"] for r in rows)),
        "sections": rows,
        "source": f"data/cad_exports/{export_dir.name} BoltGuide mesh (display tessellation), Load pose; circle fitted "
                  "to the trough section points",
    }


def read_spring(export_dir: Path, x_from: float | None = None, step: float = 0.25) -> dict[str, Any]:
    """BoltSpring underside over the bolt: the lowest z of the part's section at each x from ``x_from`` (the
    nock's rear face at the latch) to the spring's front end, where the section spans the bolt (|y| <= 1.25).
    The part is a bent sheet, flat across y, so the section's lowest point is its underside at that x.

    BAL-08 audit #1 F2: the first version read only the front 2.5 mm, which is the upturned lead-in lip
    (``lip_bottom_z``, kept for reference). The contact hump is 2 mm lower and further back, over the tang."""
    tri = _part_B(export_dir, "/BoltSpring-1")
    v = tri.reshape(-1, 3)
    xf = float(v[:, 0].max())
    m = (v[:, 0] >= xf - 2.5) & (np.abs(v[:, 1]) <= 3.0)
    lip = float(v[m, 2].min())
    x0 = float(v[:, 0].min()) if x_from is None else max(float(x_from), float(v[:, 0].min()))
    prof = []
    for x in np.arange(x0, xf - 1e-6, step):
        p = _section_x(tri, float(x))
        if len(p) == 0 or p[:, 0].min() > -1.25 or p[:, 0].max() < 1.25:
            continue
        prof.append((float(x), float(p[:, 1].min())))
    P = np.array(prof)
    i = int(np.argmin(P[:, 1]))
    return {"front_x": xf, "nose_x": (xf - 2.5, xf), "lip_bottom_z": lip, "nose_bottom_z": lip,
            "profile_x": P[:, 0].tolist(), "profile_z": P[:, 1].tolist(),
            "hump_x": float(P[i, 0]), "hump_z": float(P[i, 1]),
            "source": f"data/cad_exports/{export_dir.name} BoltSpring mesh (A. Handles; hidden in Load), Load pose; "
                      f"lowest point of each x-section, every {step} mm from the nock to the front end"}


def underside_at(spring: dict[str, Any], x: float) -> float:
    """BoltSpring underside z at x (linear between the profile stations; +inf outside the part)."""
    X, Z = spring["profile_x"], spring["profile_z"]
    if x < X[0] or x > X[-1]:
        return math.inf
    return float(np.interp(x, X, Z))


def _section_segments(tri: np.ndarray, x: float) -> np.ndarray:
    """Segments (n, 2, 2) of (y, z) where the mesh crosses the plane x = const (two crossing edges per triangle)."""
    d = tri[:, :, 0] - x
    s = np.sign(d)
    m = (s.min(1) < 0) & (s.max(1) > 0)
    T, D = tri[m], d[m]
    pts = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = T[:, i], T[:, j]
        da, db = D[:, i], D[:, j]
        c = da * db < 0
        t = np.where(c, da / np.where(c, da - db, 1.0), np.nan)[:, None]
        pts.append(a + (b - a) * t)
    P = np.stack(pts, 1)[:, :, 1:]  # (n, 3 edges, (y, z)); the edge that does not cross is nan
    ok = ~np.isnan(P[:, :, 0])
    keep = ok.sum(1) == 2
    P, ok = P[keep], ok[keep]
    return np.stack([P[k][ok[k]] for k in range(len(P))]) if len(P) else np.zeros((0, 2, 2))


class GuideClearance:
    """Lowest centre z of the Ø3 string that clears the BoltGuide at a point (x, y) of its plan path.

    The BoltGuide's x-sections (CAD-01 mesh, Load pose) are cut every ``dx`` mm and cached; each section segment
    is sampled at 9 points and the cord circle (r 1.5, in the y-z plane) is lifted until it clears all of them."""

    def __init__(self, export_dir: Path, dx: float = 0.05):
        self.tri = _part_B(export_dir, "/BoltGuide-1")
        v = self.tri.reshape(-1, 3)
        self.x_min, self.x_max = float(v[:, 0].min()), float(v[:, 0].max())
        self.y_max = float(np.abs(v[:, 1]).max())
        self.dx = dx
        self._cache: dict[int, np.ndarray] = {}

    def _pts(self, x: float) -> np.ndarray | None:
        k = int(round(x / self.dx))
        if k not in self._cache:
            xs = k * self.dx
            if xs <= self.x_min + 1e-6 or xs >= self.x_max - 1e-6:
                self._cache[k] = None
            else:
                seg = _section_segments(self.tri, xs)
                f = np.linspace(0.0, 1.0, 9)[None, :, None]
                self._cache[k] = (seg[:, :1] + (seg[:, 1:] - seg[:, :1]) * f).reshape(-1, 2)
        return self._cache[k]

    def z_needed(self, x: float, y: float) -> float:
        if abs(y) >= self.y_max + STRING_R or x <= self.x_min or x >= self.x_max:
            return -math.inf
        p = self._pts(x)
        if p is None:
            return -math.inf
        dy = p[:, 0] - y
        m = np.abs(dy) < STRING_R
        if not m.any():
            return -math.inf
        return float(np.max(p[m, 1] + np.sqrt(STRING_R ** 2 - dy[m] ** 2)))


def string_samples(x_r: float, a: float, target: np.ndarray, r_c: float | None = None, straight_mm: float = 30.0,
                   n_wrap: int = 30, ds: float = 0.1) -> np.ndarray:
    """Points (x, y) of the string centre's plan path, +y half: the wrap round the nock end and the first
    ``straight_mm`` of the line towards the cam tangent point (the -y half is the mirror)."""
    r_c = a if r_c is None else r_c
    sp = string_path_round(x_r, a, target, r_c)
    c = np.array([x_r + r_c, a - r_c])
    rho = r_c + STRING_R
    t, u = sp["leave"], sp["dir"]
    phi1 = math.atan2(t[1] - c[1], t[0] - c[0])
    ph = np.linspace(math.pi, phi1, n_wrap)
    wrap = c + rho * np.c_[np.cos(ph), np.sin(ph)]
    s = np.arange(0.0, straight_mm + 1e-9, ds)
    flat = np.c_[np.full(2, x_r - STRING_R), [0.0, a - r_c]] if a - r_c > 1e-9 else np.zeros((0, 2))
    return np.vstack([flat, wrap, t + s[:, None] * u])


def string_z_at_nock(gc: GuideClearance, x_r: float, a: float, target: np.ndarray, r_c: float | None = None
                     ) -> tuple[float, tuple[float, float] | None]:
    """Lowest string-centre z at the nock that clears the BoltGuide along the string's path near the nock.
    The tang's rear face is flat in z, so nothing else sets the string's height there: the string lies straight
    across the nock between the points where it bears on the guide, on both sides. Returns (z, (x, y) of the
    binding point) or (-inf, None) when the guide is nowhere under the string."""
    best, at = -math.inf, None
    for q in string_samples(x_r, a, target, r_c):
        z = gc.z_needed(float(q[0]), float(q[1]))
        if z > best:
            best, at = z, (float(q[0]), float(q[1]))
    return best, at


# ---------------------------------------------------------------- bolt design

def load_designs(path: Path = DESIGN_FILE) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


@dataclass
class Bolt:
    id: str
    material: str
    rho: float  # g/cm^3
    E_GPa: float
    yield_MPa: float
    od: float
    length: float  # rear face of the tang to the tip
    t: float  # tang thickness (y)
    h: float  # tang height (z)
    lt: float  # tang length (x)
    lc: float  # point (cone) length

    @property
    def shaft_len(self) -> float:
        return self.length - self.lt - self.lc

    def volumes(self) -> dict[str, float]:
        a = 0.5 * self.t
        round_off = (self.t * a - 0.5 * math.pi * a * a) * self.h  # full-round end in plan
        return {
            "tang": self.t * self.h * self.lt - round_off,
            "shaft": 0.25 * math.pi * self.od ** 2 * self.shaft_len,
            "point": math.pi / 12.0 * self.od ** 2 * self.lc,
        }

    def mass_g(self) -> float:
        return sum(self.volumes().values()) * self.rho * 1e-3

    def com_from_rear(self) -> float:
        v = self.volumes()
        xs = {"tang": 0.5 * self.lt, "shaft": self.lt + 0.5 * self.shaft_len, "point": self.lt + self.shaft_len + 0.25 * self.lc}
        return sum(v[k] * xs[k] for k in v) / sum(v.values())

    def foc_pct(self) -> float:
        return 100.0 * (self.com_from_rear() - 0.5 * self.length) / self.length


def bolts_from(doc: dict[str, Any]) -> list[Bolt]:
    out = []
    for d in doc["designs"]:
        m = doc["materials"][d["material"]]
        out.append(Bolt(d["id"], d["material"], m["density_g_cm3"], m["E_GPa"], m["yield_MPa"], doc["shaft"]["od_mm"],
                        d["length_mm"], doc["tang"]["thickness_mm"], doc["tang"]["height_mm"], doc["tang"]["length_mm"],
                        doc["point"]["length_mm"]))
    return out


def length_for_mass(b: Bolt, target_g: float) -> float:
    """Overall length that gives the target mass (the shaft is the only length that changes)."""
    v = b.volumes()
    fixed = (v["tang"] + v["point"]) * b.rho * 1e-3
    per_mm = 0.25 * math.pi * b.od ** 2 * b.rho * 1e-3
    return b.lt + b.lc + (target_g - fixed) / per_mm


# ---------------------------------------------------------------- geometry of the fit

def tangent_line_from_point(c: np.ndarray, r: float, p: np.ndarray, side: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Line tangent to the circle (c, r) through p, on the side of +side*y of the line c->p.
    Returns (point of tangency, unit direction from it towards p)."""
    d = p - c
    L = float(np.hypot(*d))
    if L <= r:
        raise ValueError("point inside the circle")
    ang = math.atan2(d[1], d[0])
    alpha = math.acos(r / L)
    phi = ang + side * alpha
    t = c + r * np.array([math.cos(phi), math.sin(phi)])
    u = (p - t) / float(np.hypot(*(p - t)))
    return t, u


def string_path_round(x_r: float, a: float, target: np.ndarray, r_c: float | None = None) -> dict[str, float]:
    """String centre path (plan, one half) from the centreline (y = 0) round the nock's rear end to the
    cam tangent point. The end is a flat of half width a with corner radius r_c (r_c = a, the default:
    full round, apex at x_r; r_c = 0: a square end, the same as ``string_path_sharp`` with k = a).
    Returns the half length, the wrap and the line the string leaves on."""
    r_c = a if r_c is None else r_c
    c = np.array([x_r + r_c, a - r_c])
    rho = r_c + STRING_R
    t, u = tangent_line_from_point(c, rho, np.asarray(target, float), side=+1.0)
    phi1 = math.atan2(t[1] - c[1], t[0] - c[0])
    wrap = math.pi - phi1  # from behind the end (along -x) to the line
    return {"half_length": (a - r_c) + rho * wrap + float(np.hypot(*(target - t))), "wrap_deg": math.degrees(wrap),
            "leave": t, "dir": u}


def string_path_sharp(x_r: float, k: float, target: np.ndarray) -> dict[str, float]:
    """Same with draw_force's construction: straight along y at x_r - 1.5 up to y = k, then an R 1.5
    arc about the corner (x_r, k), then the line to the cam tangent point."""
    c = np.array([x_r, k])
    t, u = tangent_line_from_point(c, STRING_R, np.asarray(target, float), side=+1.0)
    phi1 = math.atan2(t[1] - c[1], t[0] - c[0])
    wrap = math.pi - phi1
    return {"half_length": k + STRING_R * wrap + float(np.hypot(*(target - t))), "wrap_deg": math.degrees(wrap),
            "leave": t, "dir": u}


def equivalent_kink_y(x_r: float, a: float, target: np.ndarray, r_c: float | None = None) -> float:
    """y of the sharp corner (draw_force's kink_y) that gives the same half length as the nock end."""
    want = string_path_round(x_r, a, target, r_c)["half_length"]
    lo, hi = 0.0, 3.0 * a + 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if string_path_sharp(x_r, mid, target)["half_length"] < want:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def string_shaft_clearance(x_r: float, a: float, lt: float, od: float, target: np.ndarray,
                           r_c: float | None = None) -> float:
    """Plan-view gap between the string (Ø3) leaving the round nock end and the corner of the shaft's
    rear end (x_r + lt, od/2). Negative = the string crosses the shaft. Ignores z (the string centre is
    0.1 to 0.6 mm below the bolt axis), so it is the smaller of the two."""
    sp = string_path_round(x_r, a, target, r_c)
    t, u = sp["leave"], sp["dir"]
    p = np.array([x_r + lt, 0.5 * od])
    w = p - t
    cross = u[0] * w[1] - u[1] * w[0]  # > 0: p is on the +y (outer) side of the centre line
    return float(-cross - STRING_R)


def slack_at_release(x_r: float, a: float, target: np.ndarray, nut_kink_y: float, r_c: float | None = None) -> float:
    """String length per half that the nock path does not need when the nut lets go: the half length
    bent round the nut's claws (draw_force's construction at nut_kink_y) minus the half length round the
    nock end, same latched x and cam tangent point. Geometric; the bow and string response is BAL-03's."""
    return (string_path_sharp(x_r, nut_kink_y, target)["half_length"]
            - string_path_round(x_r, a, target, r_c)["half_length"])


def floor_z_at(nut: dict[str, Any], y: float) -> float:
    """Groove floor (R = width/2, centre at the wall bottom) at lateral position y from the groove centre."""
    r = nut["groove_floor_r"]
    yy = min(abs(y), r)
    return nut["groove_wall_bottom_z"] - math.sqrt(r * r - yy * yy)


def euler_pinned(E_GPa: float, d: float, L: float) -> float:
    """Euler load of a pinned-pinned solid round column under a constant axial load (N). Hand formula."""
    return math.pi ** 2 * E_GPa * 1e3 * math.pi * d ** 4 / 64.0 / L ** 2


def euler_linear(E_GPa: float, d: float, L: float) -> float:
    """Same column with the axial load falling linearly to zero along it (a uniform rod pushed at one end
    and carried by its own inertia; Timoshenko's self-weight column, 18.6 EI/L^2). Hand formula."""
    return 18.6 * E_GPa * 1e3 * math.pi * d ** 4 / 64.0 / L ** 2
