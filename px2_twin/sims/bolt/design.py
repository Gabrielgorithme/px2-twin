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
# BOLT-NOCK: the bolt's rest line is BOLT-G's trough floor line + r + this. On the line itself the Ø5 rod overlaps the
# CAD BoltGuide trough at the front of zone A (x -12.8) by 10.49 mm3; the CAD bolt rests 0.053 higher (bisection on the
# interference volume, 0.0525..0.0528; measured, CAD; docs/cad/BOLT-VANES.md, BOLT-VANES D10).
BOLT_REST_DZ = 0.053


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


@dataclass(frozen=True)
class Vanes:
    """BOLT-VANES (BOLT-WING option A): printed vanes on a half-shell saddle, bolt-local xi from the tang's rear face.
    All values assumed (bolts_v1.json ``vanes``). Trailing edges in line at ``xi_te``, leading edge swept; vane height
    ``s`` from the shaft surface (radius ``r0``)."""

    phis: tuple[float, ...]  # deg from straight up (+z), positive towards +y
    xi_te: float
    c_r: float
    c_t: float
    s: float
    t: float
    r0: float
    rho: float  # g/cm^3
    glue_g: float  # per vane
    saddle_bore: float
    saddle_wall: float
    saddle_len: float
    saddle_arc_deg: float
    saddle_flat_z: float | None = None  # BOLT-NOCK: saddle cut flat at this height above the axis (CAD); None = arc

    @classmethod
    def from_doc(cls, v: dict[str, Any]) -> "Vanes":
        return cls(tuple(float(a) for a in v["angles_deg"]), float(v["trailing_edge_xi_mm"]), float(v["root_chord_mm"]),
                   float(v["tip_chord_mm"]), float(v["height_mm"]), float(v["thickness_mm"]), float(v["root_radius_mm"]),
                   float(v["density_g_cm3"]), float(v["glue_g_per_vane"]), float(v["saddle_bore_mm"]),
                   float(v["saddle_wall_mm"]), float(v["saddle_length_mm"]), float(v["saddle_arc_deg"]),
                   float(v["saddle_flat_z_mm"]) if v.get("saddle_flat_z_mm") is not None else None)

    def vane_area(self) -> float:
        """Aerodynamic planform of one vane (root chord at the shaft surface r0): the Barrowman area."""
        return 0.5 * (self.c_r + self.c_t) * self.s

    def saddle_ro(self) -> float:
        return 0.5 * self.saddle_bore + self.saddle_wall

    def _solid_vane(self) -> tuple[float, float, float]:
        """The vane's own solid, outside the saddle (BOLT-NOCK: the CAD solid counts the vane-saddle overlap once):
        root chord at the saddle's outer radius (chord linear in r from c_r at r0), tip c_t at r0 + s, trailing edge
        in line. Returns (root chord there, height, planform area)."""
        rb = self.saddle_ro()
        cb = self.c_r + (self.c_t - self.c_r) * (rb - self.r0) / self.s
        h = self.r0 + self.s - rb
        return cb, h, 0.5 * (cb + self.c_t) * h

    def vane_xi_centroid(self) -> float:
        """Centroid of one vane's solid planform (rectangle c_t x h at the trailing edge + triangle behind it)."""
        cb, h, _ = self._solid_vane()
        a1, x1 = self.c_t * h, 0.5 * self.c_t
        a2, x2 = 0.5 * (cb - self.c_t) * h, self.c_t + (cb - self.c_t) / 3.0
        return self.xi_te + (a1 * x1 + a2 * x2) / (a1 + a2)

    def vane_volume(self) -> float:
        """One vane's solid volume (outside the saddle), mm^3."""
        return self._solid_vane()[2] * self.t

    def saddle_volume(self) -> float:
        ri = 0.5 * self.saddle_bore
        ro = ri + self.saddle_wall
        if self.saddle_flat_z is not None:
            # BOLT-NOCK: the CAD saddle (BOLT-VANES D8): the tube wall above the flat at z = c
            c = self.saddle_flat_z

            def seg(r: float) -> float:
                return r * r * math.acos(c / r) - c * math.sqrt(r * r - c * c)

            return (seg(ro) - seg(ri)) * self.saddle_len
        return (self.saddle_arc_deg / 360.0) * math.pi * (ro ** 2 - ri ** 2) * self.saddle_len

    def vanes_g(self) -> float:
        """The vanes and their glue (no saddle)."""
        return len(self.phis) * (self.vane_volume() * self.rho * 1e-3 + self.glue_g)

    def saddle_g(self) -> float:
        return self.saddle_volume() * self.rho * 1e-3

    def mass_g(self) -> float:
        return self.vanes_g() + self.saddle_g()

    def xi_com(self) -> float:
        """Centre of mass of vanes + glue (at the planform centroid) and saddle (at its mid-length)."""
        mv, ms = self.vanes_g(), self.saddle_g()
        return (mv * self.vane_xi_centroid() + ms * (self.xi_te + 0.5 * self.saddle_len)) / (mv + ms)

    def tip_radius(self) -> float:
        return self.r0 + self.s

    def tips_local(self) -> list[dict[str, Any]]:
        """Tip edge of each vane in the bolt's local frame (xi, y, z): trailing and leading tip corners."""
        out = []
        for ph in self.phis:
            sn, cs = math.sin(math.radians(ph)), math.cos(math.radians(ph))
            R = self.tip_radius()
            out.append({"phi_deg": ph, "tip_te": (self.xi_te, R * sn, R * cs),
                        "tip_le": (self.xi_te + self.c_t, R * sn, R * cs)})
        return out

    def mesh_local(self, n_arc: int = 16) -> dict[str, Any]:
        """Triangle mesh of the fletch (saddle half tube + three vanes 0.8 thick) in the bolt's local frame: +x along
        the bolt from the tang's rear face, axis at y = z = 0, +z up. The vanes are drawn from the saddle's outer
        surface to the tip radius (the part inside the saddle wall is the saddle), chord linear in r from the root
        radius. The twin draws this mesh as is (shot.js buildBolt), so its tip vertices are the drawn tips."""
        P: list[tuple[float, float, float]] = []
        F: list[tuple[int, int, int]] = []

        def quad(a: int, b: int, c: int, d: int) -> None:
            F.extend([(a, b, c), (a, c, d)])

        # saddle: half tube about +z, phi -arc/2 .. +arc/2, xi_te .. xi_te + L
        ri = 0.5 * self.saddle_bore
        ro = ri + self.saddle_wall
        x0, x1 = self.xi_te, self.xi_te + self.saddle_len
        h0 = math.radians(self.saddle_arc_deg) / 2.0
        base = len(P)
        for k in range(n_arc + 1):
            for x in (x0, x1):
                for r in (ro, ri):
                    # BOLT-NOCK: with the flat cut each ring ends where it meets z = saddle_flat_z (the CAD saddle)
                    h = math.acos(self.saddle_flat_z / r) if self.saddle_flat_z is not None else h0
                    ph = -h + 2.0 * h * k / n_arc
                    P.append((x, r * math.sin(ph), r * math.cos(ph)))

        def sv(k: int, j: int, m: int) -> int:  # arc step k, end j (0 rear, 1 front), m (0 outer, 1 inner)
            return base + 4 * k + 2 * j + m

        for k in range(n_arc):
            quad(sv(k, 0, 0), sv(k + 1, 0, 0), sv(k + 1, 1, 0), sv(k, 1, 0))  # outer
            quad(sv(k, 0, 1), sv(k, 1, 1), sv(k + 1, 1, 1), sv(k + 1, 0, 1))  # inner
            quad(sv(k, 0, 0), sv(k, 0, 1), sv(k + 1, 0, 1), sv(k + 1, 0, 0))  # rear end
            quad(sv(k, 1, 0), sv(k + 1, 1, 0), sv(k + 1, 1, 1), sv(k, 1, 1))  # front end
        # the two long edges of the shell
        quad(sv(0, 0, 0), sv(0, 1, 0), sv(0, 1, 1), sv(0, 0, 1))
        quad(sv(n_arc, 0, 0), sv(n_arc, 0, 1), sv(n_arc, 1, 1), sv(n_arc, 1, 0))
        # vanes: prism of the trapezoid (root at the saddle's outer radius), half thickness each side of its plane
        rb, rt = ro, self.tip_radius()
        cb = self.c_r + (self.c_t - self.c_r) * (rb - self.r0) / self.s
        for ph in self.phis:
            sn, cs = math.sin(math.radians(ph)), math.cos(math.radians(ph))
            n = (cs, -sn)  # in-plane (y, z) normal of the vane plane
            outline = [(self.xi_te, rb), (self.xi_te + cb, rb), (self.xi_te + self.c_t, rt), (self.xi_te, rt)]
            b0 = len(P)
            for side in (-0.5, 0.5):
                for x, r in outline:
                    P.append((x, r * sn + side * self.t * n[0], r * cs + side * self.t * n[1]))
            quad(b0, b0 + 1, b0 + 2, b0 + 3)
            quad(b0 + 4, b0 + 7, b0 + 6, b0 + 5)
            for i in range(4):
                j = (i + 1) % 4
                quad(b0 + i, b0 + 4 + i, b0 + 4 + j, b0 + j)
        return {"frame": "bolt local: +x from the tang's rear face along the bolt, axis y = z = 0, +z up (mm)",
                "positions": [round(c, 4) for p in P for c in p], "indices": [i for f in F for i in f],
                "tips": self.tips_local(), "provenance": "assumed (bolts_v1.json vanes, BOLT-WING option A)"}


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
    vanes: Vanes | None = None  # BOLT-VANES: the printed fletch (its own material), part of the complete bolt
    groove: dict[str, float] | None = None  # BOLT-NOCK: tang rear_groove (r_mm, depth_mm, axis_below_bolt_axis_mm)

    def groove_cut(self, n: int = 2001) -> tuple[float, float]:
        """BOLT-NOCK cross groove in the tang's rear face: a cylinder R r, axis along y, (r - depth) behind the rear
        face apex, cut through the full-round end (plan radius t/2). Returns (volume mm^3, centroid xi from the rear
        face). Per y: the circular segment of the groove beyond the end face xi_f(y) = a - sqrt(a^2 - y^2)."""
        if not self.groove:
            return 0.0, 0.0
        R, dep = float(self.groove["r_mm"]), float(self.groove["depth_mm"])
        a = 0.5 * self.t
        y = np.linspace(-a, a, n)
        d = (a - np.sqrt(np.maximum(a * a - y * y, 0.0))) + (R - dep)  # face to groove axis, per y
        d = np.minimum(d, R)
        A = R * R * np.arccos(d / R) - d * np.sqrt(R * R - d * d)
        c = np.where(A > 0, 2.0 * (R * R - d * d) ** 1.5 / (3.0 * np.where(A > 0, A, 1.0)), 0.0)  # from the axis
        V = float(np.trapezoid(A, y))
        xi = float(np.trapezoid(A * (c - (R - dep)), y) / V) if V > 0 else 0.0
        return V, xi

    def tang_end_mesh_local(self, n_theta: int = 33, dz: float = 0.05) -> dict[str, Any]:
        """BOLT-NOCK: triangle mesh of the tang's round rear end (xi 0 .. t/2) with the cross groove, in the bolt's
        local frame (+x from the rear face apex along the bolt, +z up). The rear surface is xi(y, z) = max(round end
        a - sqrt(a^2 - y^2), groove circle xc + sqrt(R^2 - (z - zc)^2)); top and bottom caps at z = +-h/2 close it
        against the box tang drawn from xi = a. The twin draws it as is (shot.js buildBolt)."""
        a, h2 = 0.5 * self.t, 0.5 * self.h
        g = self.groove or {}
        R = float(g.get("r_mm", 0.0))
        xc = -(R - float(g.get("depth_mm", 0.0))) if g else 0.0
        zc = -float(g.get("axis_below_bolt_axis_mm", 0.0))
        th = np.linspace(-0.5 * math.pi, 0.5 * math.pi, n_theta)
        ys = a * np.sin(th)
        zs = np.unique(np.r_[np.arange(-h2, h2 + 1e-9, dz), [-h2, h2]])
        P: list[tuple[float, float, float]] = []
        F: list[tuple[int, int, int]] = []
        for z in zs:
            gz = xc + math.sqrt(R * R - (z - zc) ** 2) if g and abs(z - zc) < R else -math.inf
            for y, t_ in zip(ys, th):
                P.append((max(a - a * math.cos(t_), gz), float(y), float(z)))
        nt = len(ys)
        for i in range(len(zs) - 1):
            for j in range(nt - 1):
                p0, p1, p2, p3 = i * nt + j, i * nt + j + 1, (i + 1) * nt + j + 1, (i + 1) * nt + j
                F.extend([(p0, p2, p1), (p0, p3, p2)])
        for row, z in ((0, -h2), (len(zs) - 1, h2)):  # caps: fan from (a, 0, z)
            c = len(P)
            P.append((a, 0.0, float(z)))
            for j in range(nt - 1):
                F.append((c, row * nt + j, row * nt + j + 1) if z > 0 else (c, row * nt + j + 1, row * nt + j))
        return {"frame": "bolt local: +x from the tang's rear face apex along the bolt, axis y = z = 0, +z up (mm)",
                "positions": [round(c, 4) for p in P for c in p], "indices": [i for f in F for i in f],
                "groove": dict(g) if g else None, "provenance": "assumed (bolts_v1.json tang, rear_groove: NOCK-CHK (b))"}

    @property
    def shaft_len(self) -> float:
        return self.length - self.lt - self.lc

    def rod_volumes(self) -> dict[str, float]:
        a = 0.5 * self.t
        round_off = (self.t * a - 0.5 * math.pi * a * a) * self.h  # full-round end in plan
        return {
            "tang": self.t * self.h * self.lt - round_off - self.groove_cut()[0],
            "shaft": 0.25 * math.pi * self.od ** 2 * self.shaft_len,
            "point": math.pi / 12.0 * self.od ** 2 * self.lc,
        }

    def volumes(self) -> dict[str, float]:
        """Rod volumes (tang, shaft, point; the rod's material) and, with vanes, the vanes and saddle (PLA)."""
        v = self.rod_volumes()
        if self.vanes is not None:
            v["vanes"] = len(self.vanes.phis) * self.vanes.vane_volume()
            v["saddle"] = self.vanes.saddle_volume()
        return v

    def rod_mass_g(self) -> float:
        return sum(self.rod_volumes().values()) * self.rho * 1e-3

    def vane_mass_g(self) -> float:
        return self.vanes.mass_g() if self.vanes is not None else 0.0

    def mass_g(self) -> float:
        """The complete bolt: rod + vanes, glue and saddle (DESIGN_LOCK section 2: the gr targets include the vanes)."""
        return self.rod_mass_g() + self.vane_mass_g()

    def rod_com_from_rear(self) -> float:
        v = self.rod_volumes()
        vg, xg = self.groove_cut()
        xt = (0.5 * self.lt * (v["tang"] + vg) - xg * vg) / v["tang"]  # tang centroid with the groove taken out
        xs = {"tang": xt, "shaft": self.lt + 0.5 * self.shaft_len, "point": self.lt + self.shaft_len + 0.25 * self.lc}
        return sum(v[k] * xs[k] for k in v) / sum(v.values())

    def com_from_rear(self) -> float:
        mr = self.rod_mass_g()
        if self.vanes is None:
            return self.rod_com_from_rear()
        mv = self.vanes.mass_g()
        return (mr * self.rod_com_from_rear() + mv * self.vanes.xi_com()) / (mr + mv)

    def foc_pct(self) -> float:
        return 100.0 * (self.com_from_rear() - 0.5 * self.length) / self.length


def bolts_from(doc: dict[str, Any], with_vanes: bool = True) -> list[Bolt]:
    """The designs of the file; with its ``vanes`` block on each bolt unless ``with_vanes`` is False (bare rods)."""
    out = []
    vn = Vanes.from_doc(doc["vanes"]) if with_vanes and doc.get("vanes") else None
    for d in doc["designs"]:
        m = doc["materials"][d["material"]]
        out.append(Bolt(d["id"], d["material"], m["density_g_cm3"], m["E_GPa"], m["yield_MPa"], doc["shaft"]["od_mm"],
                        d["length_mm"], doc["tang"]["thickness_mm"], doc["tang"]["height_mm"], doc["tang"]["length_mm"],
                        doc["point"]["length_mm"], vn, doc["tang"].get("rear_groove")))
    return out


def length_for_mass(b: Bolt, target_g: float) -> float:
    """Overall length that gives the target mass of the complete bolt (the shaft is the only length that changes;
    the vanes, glue and saddle are netted out, BOLT-VANES)."""
    v = b.rod_volumes()
    fixed = (v["tang"] + v["point"]) * b.rho * 1e-3 + b.vane_mass_g()
    per_mm = 0.25 * math.pi * b.od ** 2 * b.rho * 1e-3
    return b.lt + b.lc + (target_g - fixed) / per_mm


# Static stability (BOLT-WING docs/cad/BOLT-WING/options.py ``barrowman``, moved here): assumed hand calculation.
MARGIN_MIN_CAL = 2.0  # assumed criterion (slender-body rocketry rule of thumb), WARN only
MARGIN_MIN_PCT_L = 10.0


def static_margin(b: Bolt, alpha_body_deg: float | None = None) -> dict[str, Any]:
    """Barrowman static margin of the complete bolt in its weaker plane (J. Barrowman 1967; NAR TIR-33): nose cone
    C_Na 2 at 2/3 of its length; fins with the Barrowman fin term and the body interference factor 1 + r/(s + r),
    a fin at angle phi counting cos^2(phi) in yaw and sin^2(phi) in pitch; optional slender-body crossflow lift
    (Galejs, K 1.5) at ``alpha_body_deg`` at the planform centroid (BOLT-WING's pessimistic case). CG from the
    complete bolt (vanes and saddle at their own centres). Positions from the tip (mm). Assumed."""
    L, d, Ln = b.length, b.od, b.lc
    cg_tip = L - b.com_from_rear()
    terms = [(2.0, (2.0 / 3.0) * Ln)]
    out: dict[str, Any] = {}
    v = b.vanes
    if v is not None:
        r = 0.5 * d
        cr, ct, s = v.c_r, v.c_t, v.s
        xt = cr - ct
        lm = math.hypot(s, xt + ct / 2 - cr / 2)
        k = 1 + r / (s + r)
        units = {"yaw": sum(math.cos(math.radians(p)) ** 2 for p in v.phis),
                 "pitch": sum(math.sin(math.radians(p)) ** 2 for p in v.phis)}
        u = min(units.values())
        cna_f = k * 8.0 * u * (s / d) ** 2 / (1 + math.sqrt(1 + (2 * lm / (cr + ct)) ** 2))
        x_le = L - (v.xi_te + cr)
        xf = x_le + xt * (cr + 2 * ct) / (3 * (cr + ct)) + (cr + ct - cr * ct / (cr + ct)) / 6
        terms.append((cna_f, xf))
        out.update(units=units, cna_fins=cna_f, xf_tip=xf)
    if alpha_body_deg:
        cna_b = 1.5 * d * (L - Ln) / (math.pi * d * d / 4) * math.radians(alpha_body_deg)
        terms.append((cna_b, Ln + (L - Ln) / 2))
        out["cna_body"] = cna_b
    cna = sum(t[0] for t in terms)
    cp = sum(t[0] * t[1] for t in terms) / cna
    out.update(cg_tip=cg_tip, cp_tip=cp, margin_mm=cp - cg_tip, margin_cal=(cp - cg_tip) / d,
               margin_pct_L=100 * (cp - cg_tip) / L)
    return out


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
