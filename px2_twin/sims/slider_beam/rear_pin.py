"""TRIG-22: the rear carriage pin (D2, 3x33 Dowel-2) as a beam along y, in both planes.

Why: slider_beam's D2 model (sim.py, unchanged) applies only the z component of the midarm pull and the slot normal
N2. The x component of the midarm pull, -C*u_x (the string force plus slot friction, 450-1000 N), also crosses the
pin: from the midarm pair at y -2.0..3.0 to the carriage plates at |y| 8.1..10.0. Between them only the 4.3x0
sliders lie, and they slide in straight slots, so they take no x load (audit STR-12.2 O1).

Model (Euler-Bernoulli, Hermite elements on a uniform grid along y, nodal (lumped) loads, exact nodal moments from
the element end forces):

* x plane (bending about z): midarm -C*u_x spread uniformly over the CAD midarm bands; slot friction mu*|N2| (+x
  while cocking, carriage_statics' total) split between the four sliders by their net z load and spread uniformly
  over each slider's flank; the carriage
  plates are the only x supports. Bounds on their fixity (`SUPPORTS`): "stiff" = clamped at both plate inner faces
  (rigid plate, line-to-line 3.0 bore on the 3.0 pin: the most the CAD allows); "loose" = pinned at both plate
  outer faces, where the string bears (plate free to yaw: the least the CAD allows). Optional: an end-cap reaction
  at the rear stop (hand overshoot), which adds to the midarm pull and is reacted at the sliders' end caps.
* z plane (bending about x): slider_beam's own D2 model (Winkler foundation on the slider flanks, k = E_slider *
  flat / wall), but with the CAD midarm bands; loads -C*u_z on the midarm, -N2 + C*u_z on the plates.
* Resultant: sigma(y) = sqrt(Mx^2 + Mz^2) * (d/2) / I, max over y. Same pin, same section, both planes.

Inputs: carriage_statics points (C, u, N1, N2, F), the preset (plates_sliders: plate band, slider flank bands,
dowel d and E, E_slider, mu; solver.beam_dy_mm) and the CAD midarm bands below, which DesignSpec cannot hold
(request TRIG-1796098757). Provenance: simulated; E, mu, the plate fixity bounds and the pin's material are assumed.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.linalg import cho_solve_banded, cholesky_banded

from px2_twin.core.schema import DesignSpec
from px2_twin.sims.slider_beam.pathmax import Basis, path_max, row_max

# CAD, data/cad_snapshots/2026-12-01_asbuilt.json (CAD-02) y_extents: PlateMidarmV2_M-1 face y -2.0 (rear-pin end cut
# to 2.5, midarm_and_handles_offsets.midarm_pair.per_plate) and PlateMidarmV2-2 0.5..3.0; face to face at y 0.5.
# Each plate's bore is d3.1 on the d3.0 pin (2026-12-01_asbuilt.json linkage.pins_at_stow_B.rear_pin.source).
CAD_MIDARM_BANDS: tuple[tuple[float, float], ...] = ((-2.0, 0.5), (0.5, 3.0))
CAD_MIDARM_BORE_MM = 3.1
# CAD, data/cad_snapshots/2026-12-01_asbuilt_2.json (CAD-09) carriage_pins: rear pin = 3x33 Dowel-2, shank d3.0,
# y -18.5..14.5 (head 14.5..15.5, clip at -18.5); bores: 2x2 slider 10.5..14.5, PlateSliderV3-4 d3.0 8.1..10.0,
# 4.3x0 slider 3.2..7.5, midarm, mirror side, M3 spacer -18.5..-14.5. No material is assigned to the dowel in any
# snapshot (CAD-02 materials.assigned lists 13 parts, no dowel); fix list #12 "Dowel hardness" is open.
CAD_PIN_SHANK_Y = (-18.5, 14.5)
CAD_PLATE_BORE_MM = 3.0

SUPPORTS = {
    # name: (y of the support on each side, fixed rotation?)
    "stiff": ("inner", True),     # clamped at |y| = plate inner face (8.1): rigid plate, no bore clearance
    "loose": ("outer", False),    # pinned at |y| = plate outer face (10.0): plate free to yaw, load at the string
    "pin_inner": ("inner", False),  # table only: bore clearance, contact at the inner edge, plate free to yaw
    "pin_centre": ("centre", False),  # table only: the audit's upper-bound hand estimate (STR-12.2 O1)
}
BOUNDS = ("stiff", "loose")


@dataclass
class Grid:
    y: np.ndarray
    h: float
    ei: float
    i_pin: float
    d: float


def _grid(design: DesignSpec, dy: float) -> Grid:
    ps = design.plates_sliders
    d = ps.dowel_d_mm
    i_pin = math.pi * d**4 / 64.0
    y_out = max(ps.out_bore_outer_y_mm, ps.out_inner_y_mm + ps.t_out_mm, ps.plate_y_band[1])
    n = int(round(2.0 * y_out / dy))
    y = np.linspace(-y_out, y_out, n + 1)
    return Grid(y=y, h=float(y[1] - y[0]), ei=ps.dowel_E_MPa * i_pin, i_pin=i_pin, d=d)


def _ke(ei: float, h: float) -> np.ndarray:
    return (ei / h**3) * np.array(
        [
            [12.0, 6.0 * h, -12.0, 6.0 * h],
            [6.0 * h, 4.0 * h * h, -6.0 * h, 2.0 * h * h],
            [-12.0, -6.0 * h, 12.0, -6.0 * h],
            [6.0 * h, 2.0 * h * h, -6.0 * h, 4.0 * h * h],
        ]
    )


def _mask(y: np.ndarray, a: float, b: float) -> np.ndarray:
    return (y >= a - 1e-9) & (y <= b + 1e-9)


def band_load(y: np.ndarray, bands: list[tuple[float, float, float]]) -> np.ndarray:
    """Nodal forces: each (a, b, total) spread evenly over the nodes in [a, b] (the lumping slider_beam uses)."""
    f = np.zeros(len(y))
    for a, b, tot in bands:
        m = _mask(y, a, b)
        c = int(m.sum())
        if c:
            f[m] += tot / c
    return f


class BeamSystem:
    """K u = f for one support set and one foundation, banded Cholesky factorised once; solves many loads.

    Fixed dofs are eliminated by replacing their row and column with the identity. Moments are evaluated at both
    ends of every element (exact for nodal loads), so a clamp's jump in moment is seen on both sides."""

    def __init__(self, g: Grid, kn: np.ndarray, fix_w: list[int], fix_t: list[int]):
        n = len(g.y)
        nd = 2 * n
        ke = _ke(g.ei, g.h)
        ab = np.zeros((4, nd))  # upper banded storage, bandwidth 3: ab[3 + r - c, c] = K[r, c]
        e_idx = np.arange(n - 1)
        for r in range(4):
            for c in range(r, 4):
                ab[3 + r - c, 2 * e_idx + c] += ke[r, c]
        ab[3, 0::2] += kn
        fixed = np.zeros(nd, dtype=bool)
        fixed[[2 * i for i in fix_w]] = True
        fixed[[2 * i + 1 for i in fix_t]] = True
        for j in np.where(fixed)[0]:
            for k in range(1, 4):
                if j + k < nd:
                    ab[3 - k, j + k] = 0.0   # K[j, j+k]
                if j - k >= 0:
                    ab[3 - k, j] = 0.0       # K[j-k, j]
            ab[3, j] = 1.0
        self.g, self.kn, self.ke, self.fixed = g, kn, ke, fixed
        self.cb = cholesky_banded(ab, lower=False)

    def solve(self, f_nodal: np.ndarray) -> dict:
        g = self.g
        n = len(g.y)
        fv = np.zeros(2 * n)
        fv[0::2] = f_nodal
        fv[self.fixed] = 0.0
        u = cho_solve_banded((self.cb, False), fv)
        u[self.fixed] = 0.0
        w = u[0::2]
        ue = np.stack([u[0:-2:2], u[1:-2:2], u[2::2], u[3::2]], axis=1)  # (n-1, 4)
        fe = ue @ self.ke.T
        # internal moment at the left and right end of each element (sagging positive)
        m_ends = np.concatenate([-fe[:, 1], fe[:, 3]])
        q = self.kn * w  # nodal foundation reaction (N)
        return dict(w=w, M=m_ends, q=q)

    def y_ends(self) -> np.ndarray:
        return np.concatenate([self.g.y[:-1], self.g.y[1:]])


def _support_nodes(g: Grid, design: DesignSpec, kind: str, support_y: float | None = None) -> list[int]:
    p0, p1 = design.plates_sliders.plate_y_band
    ys = {"inner": p0, "outer": p1, "centre": 0.5 * (p0 + p1)}[kind] if support_y is None else support_y
    return [int(np.argmin(np.abs(g.y - s))) for s in (-ys, ys)]


def flank_bands(design: DesignSpec) -> dict[str, tuple[float, float]]:
    """Slider flanks along y (where a slider bears on its slot wall), from the preset, as slider_beam builds them."""
    ps = design.plates_sliders
    mid_in = ps.mid_outer_y_mm - ps.t_mid_mm
    return {
        "4.3x0_neg (MidPlate)": (-ps.mid_outer_y_mm, -mid_in),
        "4.3x0_pos (MidPlate)": (mid_in, ps.mid_outer_y_mm),
        "2x2_neg (OutPlate)": (-(ps.out_inner_y_mm + ps.t_out_mm), -ps.out_inner_y_mm),
        "2x2_pos (OutPlate)": (ps.out_inner_y_mm, ps.out_inner_y_mm + ps.t_out_mm),
    }


class RearPinModel:
    """Factorised once per design and grid step; `point()` evaluates one carriage pose."""

    def __init__(self, design: DesignSpec, dy: float | None = None,
                 midarm_bands: tuple[tuple[float, float], ...] = CAD_MIDARM_BANDS,
                 supports: tuple[str, ...] = tuple(SUPPORTS), support_y: float | None = None):
        """support_y: put every x support at |y| = support_y instead of the plate faces (study alternatives
        only, e.g. a carriage-fixed sleeve reaching to the midarm)."""
        self.design = design
        ps = design.plates_sliders
        self.dy = float(design.solver.beam_dy_mm if dy is None else dy)
        self.g = g = _grid(design, self.dy)
        self.midarm_bands = midarm_bands
        p0, p1 = ps.plate_y_band
        self.plate_bands = ((-p1, -p0), (p0, p1))
        self.flanks = flank_bands(design)
        t_wall = (ps.slider_across_flats_mm - ps.slider_bore_mm) / 2.0
        k_found = ps.E_slider_MPa * ps.slider_flat_mm / t_wall
        kn = np.zeros(len(g.y))
        for a, b in self.flanks.values():
            kn[_mask(g.y, a, b)] += k_found * g.h
        self.k_found = k_found
        # z plane: foundation on the flanks, no other support (as slider_beam)
        self.z_sys = BeamSystem(g, kn, [], [])
        self.y_ends = self.z_sys.y_ends()
        self.flank_mask = kn > 0.0
        span = sum(b - a for a, b in midarm_bands)
        self.mid_unit = band_load(g.y, [(a, b, (b - a) / span) for a, b in midarm_bands])
        self.plate_unit = band_load(g.y, [(a, b, 0.5) for a, b in self.plate_bands])
        zm = self.z_sys.solve(self.mid_unit)
        zp = self.z_sys.solve(self.plate_unit)
        self._z_unit = (zm, zp)
        # slot friction: one slider per flank band; its friction is mu * |net z load the slider passes|, spread
        # uniformly over the flank where it bears on the pin
        self.flank_masks = [_mask(g.y, a, b) for a, b in self.flanks.values()]
        self.flank_unit = [band_load(g.y, [(a, b, 1.0)]) for a, b in self.flanks.values()]
        self._Rm = np.array([zm["q"][m].sum() for m in self.flank_masks])
        self._Rp = np.array([zp["q"][m].sum() for m in self.flank_masks])
        self.x_sys = {}
        self._x_mid = {}
        self._x_fl = {}
        for name in supports:
            kind, clamp = SUPPORTS[name]
            nodes = _support_nodes(g, design, kind, support_y)
            sys_ = self.x_sys[name] = BeamSystem(g, np.zeros(len(g.y)), nodes, nodes if clamp else [])
            self._x_mid[name] = sys_.solve(self.mid_unit)["M"]
            self._x_fl[name] = [sys_.solve(f)["M"] for f in self.flank_unit]
        self._Bz = np.stack([zm["M"], zp["M"]])
        self._basis_z = Basis(self._Bz)
        self._basis_x = {name: Basis(self.x_basis(name)) for name in supports}

    def friction(self, C, uz, N2, mu):
        """Per-slider friction (N, +x while cocking), total mu*|N2| as carriage_statics, split in proportion to
        |net z load| on each slider. Works on scalars or arrays (last axis = slider)."""
        fm = -np.asarray(C) * np.asarray(uz)
        fp = -np.asarray(N2) - fm
        r = np.abs(np.multiply.outer(fm, self._Rm) + np.multiply.outer(fp, self._Rp))
        tot = r.sum(axis=-1, keepdims=True)
        return mu * np.abs(np.asarray(N2))[..., None] * r / np.where(tot > 0, tot, 1.0)

    def coefficients(self, C, ux, uz, N2, mu) -> tuple[np.ndarray, np.ndarray]:
        """Per point: Ax = (px_midarm, friction per slider) on the x bases, Az = (fm, fp) on the z bases."""
        C, ux, uz, N2 = (np.atleast_1d(np.asarray(v, dtype=float)) for v in (C, ux, uz, N2))
        fm = -C * uz
        Ax = np.column_stack([-C * ux, self.friction(C, uz, N2, mu)])
        Az = np.column_stack([fm, -N2 - fm])
        return Ax, Az

    def x_basis(self, support: str) -> np.ndarray:
        return np.stack([self._x_mid[support], *self._x_fl[support]])

    def z_solve(self, fm: float, fp: float) -> dict:
        zm, zp = self._z_unit
        return dict(M=fm * zm["M"] + fp * zp["M"], q=fm * zm["q"] + fp * zp["q"], w=fm * zm["w"] + fp * zp["w"])

    def cap_load(self, R: float, where: str) -> np.ndarray:
        """End-cap reaction R (N, > 0 = +x on the pin) at the rear stop, on the 4.3x0 ('mid') or 2x2 ('out')
        slider flanks, split equally between the two sides. The same R is added to the midarm pull."""
        keys = [k for k in self.flanks if k.startswith("4.3x0" if where == "mid" else "2x2")]
        return band_load(self.g.y, [(*self.flanks[k], R / len(keys)) for k in keys]) - R * self.mid_unit

    def point(self, C: float, u: tuple[float, float], N2: float, mu: float,
              supports: tuple[str, ...] = BOUNDS, extra_x: np.ndarray | None = None) -> dict:
        """One pose. Returns, per support case, the x-only and the resultant bending stress maxima and where."""
        g = self.g
        Ax, Az = self.coefficients(C, u[0], u[1], N2, mu)
        ax, az = Ax[0], Az[0]
        Mz = az @ self._Bz
        c = g.d / 2.0 / g.i_pin
        out: dict = dict(px_midarm_N=float(ax[0]), friction_N=float(ax[1:].sum()), fz_midarm_N=float(az[0]),
                         friction_per_slider_N=dict(zip(self.flanks, map(float, ax[1:]))),
                         sigma_z_MPa=float(np.max(np.abs(Mz)) * c))
        for s in supports:
            mx = ax @ self.x_basis(s)
            if extra_x is not None and np.any(extra_x):
                mx = mx + self.x_sys[s].solve(extra_x)["M"]
            sig_x = np.abs(mx) * c
            sig_r = np.hypot(mx, Mz) * c
            ix, ir = int(np.argmax(sig_x)), int(np.argmax(sig_r))
            out[s] = dict(sigma_x_MPa=float(sig_x[ix]), y_x=float(self.y_ends[ix]),
                          sigma_MPa=float(sig_r[ir]), y=float(self.y_ends[ir]))
        return out

    def path(self, C, ux, uz, N2, mu: float, supports: tuple[str, ...] = BOUNDS) -> dict:
        """Maximum over a whole path (arrays of points), exact (pathmax.path_max), per support, and z alone."""
        Ax, Az = self.coefficients(C, ux, uz, N2, mu)
        c = self.g.d / 2.0 / self.g.i_pin
        vz, pz, _ = path_max([(Az, self._basis_z)])
        out: dict = dict(sigma_z_MPa=vz * c, i_z=pz)
        for s in supports:
            bx = self._basis_x[s]
            v, p, col = path_max([(Ax, bx), (Az, self._basis_z)])
            vx, _ = row_max([(Ax[p], bx.B)])
            out[s] = dict(sigma_MPa=v * c, i=p, y=float(self.y_ends[col]), sigma_x_MPa=vx * c)
        return out


def plate_reactions_pinned(C: float, u: tuple[float, float], N2: float, mu: float, design: DesignSpec,
                           kind: str = "outer") -> float:
    """Closed form for the independent check: x reaction sum at the plates = -(midarm + friction)."""
    return C * u[0] - mu * abs(N2)
