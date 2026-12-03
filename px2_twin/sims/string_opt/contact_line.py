"""STR-08: 2D (plane strain) line contact between the limb face and a rigid-profile part, discretised.

The limb and the part are two elastic half-spaces (combined modulus E*), optionally with a thin compliant
liner (Winkler layer, compliance c_l = thickness / M_l, mm/MPa) on the part. The initial gap h(x) along the
limb comes from the solved beam (draw_force root model) and the part's CAD surface, so the contact may sit on
a crown, a blend, or across the tangent point between them (non-Hertzian). Unknowns: the pressure p_j
(constant on each of N strips of width dx) and the approach delta. Conditions (Johnson, Contact Mechanics
eq. 2.25 and 9.1): inside the contact  sum_j C_ij p_j + c_l p_i = delta - h_i, p_i >= 0; outside the gap
h_i - delta + u_i >= 0; sum p_j dx = q (line load, N/mm). Active-set iteration.

Provenance: the method is exact for linear elastic half-spaces; using it for a 5 mm orthotropic limb is an
assumption (valid while the contact width is small against the thickness; checked and reported). E*, the
liner modulus and thickness are assumed.
"""

from __future__ import annotations

import math

import numpy as np


def estar(e1_mpa: float, nu1: float, e2_mpa: float, nu2: float) -> float:
    return 1.0 / ((1.0 - nu1**2) / e1_mpa + (1.0 - nu2**2) / e2_mpa)


def _xlnx(x: np.ndarray) -> np.ndarray:
    ax = np.abs(x)
    return np.where(ax > 0, x * np.log(np.where(ax > 0, ax, 1.0)), 0.0)


def influence(xc: np.ndarray, dx: float, e_star: float) -> np.ndarray:
    """C_ij: compression (approach) at x_i per unit pressure on strip j [x_j - dx/2, x_j + dx/2], up to a constant."""
    d = xc[:, None] - xc[None, :]
    return -(2.0 / (math.pi * e_star)) * (_xlnx(d + dx / 2.0) - _xlnx(d - dx / 2.0))


def solve_line_contact(x: np.ndarray, h: np.ndarray, q: float, e_star: float, liner_c: float = 0.0,
                       max_iter: int = 200) -> dict:
    """x: strip centres (uniform), h: initial gap (mm, >= 0 somewhere ~0), q: line load (N/mm).
    Returns p (MPa), delta, the contact extent and the peak."""
    x = np.asarray(x, float)
    h = np.asarray(h, float) - float(np.min(h))
    n = len(x)
    dx = float(x[1] - x[0])
    c = influence(x, dx, e_star) + liner_c * np.eye(n)
    act = np.ones(n, dtype=bool)  # start with every strip in contact; tensile strips leave in batches
    p = np.zeros(n)
    delta = 0.0
    for _ in range(max_iter):
        ia = np.where(act)[0]
        m = len(ia)
        a = np.zeros((m + 1, m + 1))
        a[:m, :m] = c[np.ix_(ia, ia)]
        a[:m, m] = -1.0
        a[m, :m] = dx
        rhs = np.r_[-h[ia], q]
        sol = np.linalg.solve(a, rhs)
        p = np.zeros(n)
        p[ia] = sol[:m]
        delta = float(sol[m])
        neg = p < 0.0
        gap = h - delta + c @ p
        pen = (~act) & (gap < -1e-12 * max(1.0, float(np.abs(h).max())))
        if not neg.any() and not pen.any():
            break
        if neg.any():  # drop every tensile strip; strips that then penetrate come back next pass
            act[neg] = False
        elif pen.any():
            act[pen] = True
    else:
        raise RuntimeError("line contact: active set did not converge")
    k = np.where(p > 0)[0]
    lo, hi = float(x[k[0]] - dx / 2), float(x[k[-1]] + dx / 2)
    i = int(np.argmax(p))
    return dict(p=p, x=x, delta=delta, x_lo=lo, x_hi=hi, width=hi - lo, p_max=float(p[i]), x_pmax=float(x[i]),
                x_centroid=float((p * x).sum() / p.sum()), q_check=float(p.sum() * dx), n=n, dx=dx)


def hertz_line(q: float, r_star: float, e_star: float) -> dict:
    """Cylinder on flat (or conformal pair with 1/R* = 1/R1 - 1/R2): half-width b and peak p0."""
    b = math.sqrt(4.0 * q * r_star / (math.pi * e_star))
    return dict(b=b, p0=2.0 * q / (math.pi * b))


def solve_adaptive(gap_fn, s_c: float, q: float, e_star: float, liner_c: float = 0.0, n: int = 240,
                   window: float = 3.0, lo_lim: float = -np.inf, hi_lim: float = np.inf) -> dict:
    """Two stages: a coarse window +-window around s_c finds the contact; a second window of one contact width
    either side of it, n strips, gives the result. gap_fn(s) -> initial gap (mm), inf where the part is absent."""
    a, b = max(s_c - window, lo_lim), min(s_c + window, hi_lim)
    xs = np.linspace(a, b, 241)
    g = gap_fn(xs)
    ok = np.isfinite(g)
    xs, g = xs[ok], g[ok]
    r1 = solve_line_contact(xs, g, q, e_star, liner_c)
    w = max(r1["width"], 4 * (xs[1] - xs[0]))
    a2, b2 = max(r1["x_lo"] - 1.0 * w, xs[0]), min(r1["x_hi"] + 1.0 * w, xs[-1])
    x2 = np.linspace(a2, b2, n)
    g2 = gap_fn(x2)
    ok = np.isfinite(g2)
    r = solve_line_contact(x2[ok], g2[ok], q, e_star, liner_c)
    r["window"] = (float(x2[ok][0]), float(x2[ok][-1]))
    r["edge_hit"] = bool(r["x_lo"] <= x2[ok][0] + 1.5 * r["dx"] or r["x_hi"] >= x2[ok][-1] - 1.5 * r["dx"])
    return r
