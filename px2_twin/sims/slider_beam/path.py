"""TRIG-22: slider_beam's existing D1/D2 quantities evaluated at EVERY point of a carriage path.

slider_beam.run (unchanged) evaluates one point: the one of carriage_statics `points` with the largest |N1|, |N2|.
That under-reports (requests TRIG-1796142341, TRIG-1796143254): flank pressure and dowel bending peak elsewhere,
and the cocking path on the hooks (hook_points + overtravel_points) reaches higher. This module gives the same
numbers as `_solve_beam_on_springs` at any point, for a whole path, cheaply: the model is linear in its loads
(Winkler foundation, fixed load bands), so it is solved once per unit load and combined per point:

* D1: loads -N1/2 on each plate band            -> w = N1 * w_1
* D2: fm/2 on each midarm band, fp/2 on each plate band, fm = -C*u_z, fp = -N2 - fm  -> w = fm*w_m + fp*w_p

The unit solves use the same assembly, stations, foundation and moment recovery (np.gradient twice) as
`_solve_beam_on_springs`; test_rear_pin.py checks the two agree point by point.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.linalg import solveh_banded

from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.sims.slider_beam.pathmax import Basis, path_max
from px2_twin.sims.slider_beam.sim import _build_y_stations


def _unit_solve(st_pin: dict, load_regions: list[tuple[float, float, float]], design: DesignSpec, dy: float):
    """The assembly and solve of `_solve_beam_on_springs`, returning the full arrays (no downsampling)."""
    ps = design.plates_sliders
    d = ps.dowel_d_mm
    i_pin = math.pi * d**4 / 64.0
    ei = ps.dowel_E_MPa * i_pin
    t_wall = (ps.slider_across_flats_mm - ps.slider_bore_mm) / 2.0
    k_found = ps.E_slider_MPa * ps.slider_flat_mm / t_wall
    sliders = {k: v for k, v in st_pin.items() if k.startswith("slider")}
    y0 = min(v["bore"][0] for v in sliders.values())
    y1 = max(v["bore"][1] for v in sliders.values())
    y = np.arange(y0, y1 + 1e-9, dy)
    n = len(y)
    ne = n - 1
    h = dy
    ab = np.zeros((4, 2 * n), dtype=float)
    fv = np.zeros(2 * n, dtype=float)
    ke = (ei / h**3) * np.array(
        [
            [12.0, 6.0 * h, -12.0, 6.0 * h],
            [6.0 * h, 4.0 * h * h, -6.0 * h, 2.0 * h * h],
            [-12.0, -6.0 * h, 12.0, -6.0 * h],
            [6.0 * h, 2.0 * h * h, -6.0 * h, 4.0 * h * h],
        ],
        dtype=float,
    )
    e_idx = np.arange(ne)
    for r in range(4):
        for c in range(r, 4):
            ab[3 + r - c, 2 * e_idx + c] += ke[r, c]
    kn = np.zeros(n, dtype=float)
    for v in sliders.values():
        a, b = v["flank"]
        m = (y >= a - 1e-9) & (y <= b + 1e-9)
        kn[m] += k_found * h
    kn[0] *= 0.5
    kn[-1] *= 0.5
    ab[3, 0::2] += kn + 1e-12
    ab[3, 1::2] += 1e-12
    for a, b, ftot in load_regions:
        m = (y >= a - 1e-9) & (y <= b + 1e-9)
        cnt = int(m.sum())
        if cnt == 0:
            continue
        fv[2 * np.where(m)[0]] += ftot / cnt
    w = solveh_banded(ab, fv, lower=False)[0::2]
    q = (kn / h) * w
    m_arr = ei * np.gradient(np.gradient(w, h), h)
    masks = []
    for v in sliders.values():
        a, b = float(v["flank"][0]), float(v["flank"][1])
        masks.append((y >= a - 1e-9) & (y <= b + 1e-9))
    return dict(y=y, q=q, M=m_arr, masks=masks, flat=ps.slider_flat_mm, c=(d / 2.0) / i_pin)


class ExistingBeamPath:
    """slider_beam's D1/D2 flank peak and dowel bending at any carriage point (C, u, N1, N2)."""

    def __init__(self, design: DesignSpec, cad: CadSnapshot):
        stations, _ = _build_y_stations(design, cad)
        s1, s2 = stations["D1"], stations["D2"]
        dy = float(design.solver.beam_dy_mm)
        self.d1 = _unit_solve(s1, [(s1["plate_M"][0], s1["plate_M"][1], -0.5),
                                   (s1["plate"][0], s1["plate"][1], -0.5)], design, dy)
        self.d2m = _unit_solve(s2, [(s2["midarm_M"][0], s2["midarm_M"][1], 0.5),
                                    (s2["midarm"][0], s2["midarm"][1], 0.5)], design, dy)
        self.d2p = _unit_solve(s2, [(s2["plate_M"][0], s2["plate_M"][1], 0.5),
                                    (s2["plate"][0], s2["plate"][1], 0.5)], design, dy)
        self._basis = {}
        for key in ("q", "M"):
            for tag, units in (("D1", (self.d1,)), ("D2", (self.d2m, self.d2p))):
                cols = np.nonzero(np.any(units[0]["masks"], axis=0))[0] if key == "q" else None
                self._basis[key, tag] = Basis(np.stack([u[key] for u in units]), cols)

    @staticmethod
    def _peaks(q: np.ndarray, m: np.ndarray, u: dict) -> tuple[float, float]:
        flank = max(float(np.max(np.abs(q[k]))) for k in u["masks"]) / u["flat"]
        return flank, float(np.max(np.abs(m))) * u["c"]

    def point(self, C: float, u: tuple[float, float], N1: float, N2: float) -> dict:
        f1, b1 = self._peaks(N1 * self.d1["q"], N1 * self.d1["M"], self.d1)
        fm = -C * u[1]
        fp = -N2 - fm
        f2, b2 = self._peaks(fm * self.d2m["q"] + fp * self.d2p["q"], fm * self.d2m["M"] + fp * self.d2p["M"],
                             self.d2m)
        return dict(worst_flank_peak_MPa=max(f1, f2), worst_bend_MPa=max(b1, b2), D1_bend_MPa=b1, D2_bend_MPa=b2)

    def path(self, C: np.ndarray, uz: np.ndarray, N1: np.ndarray, N2: np.ndarray) -> dict:
        """Maximum of `point()`'s worst_flank_peak_MPa and worst_bend_MPa over a path (arrays), exact by
        pathmax.path_max. Returns {quantity: (value, index of the point)}."""
        C, uz, N1, N2 = (np.atleast_1d(np.asarray(v, dtype=float)) for v in (C, uz, N1, N2))
        fm = -C * uz
        a1 = N1[:, None]
        a2 = np.column_stack([fm, -N2 - fm])
        res = {}
        for q, key, scale in (("worst_flank_peak_MPa", "q", None), ("worst_bend_MPa", "M", "c")):
            cands = []
            for A, tag, u0 in ((a1, "D1", self.d1), (a2, "D2", self.d2m)):
                v, i, _ = path_max([(A, self._basis[key, tag])])
                cands.append((v / u0["flat"] if scale is None else v * u0["c"], i))
            res[q] = max(cands, key=lambda t: t[0])
        return res
