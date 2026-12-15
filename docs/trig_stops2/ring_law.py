"""TRIG-STOPS2: stop law of a printed sleeve on a dowel against any sear face (2D, Winkler layer).

The sleeve (outer radius R_o, wall t on a rigid dowel) is a layer of independent radial springs: where the sear's
outline enters the sleeve's outer circle by d along the radius at angle psi, the layer pushes back with the pressure
p = E_c d / t. Force on the sear: sum of p w R_o dpsi along the outward radius, applied where the outline crosses that
radius; torque about the sear pivot; the dowel bends under the opposite force (k_bend, TRIG-STOPS' stop_designs, the
sleeve's whole loaded length) and the sleeve centre moves with it (solved by fixed point).
For a flat face this gives exactly TRIG-STOPS' law F = 4/3 E_c w sqrt(d_o) delta^1.5 / t (stop_designs.solve_sleeve;
checked in stops2.validate), so the bench test 0b modulus means the same thing here. The local strain is d / t.
Each y band of the sear (the -y cheek, the centre plate with its tooth) has its own outline and its own width w.
Labels: geometry simulated (2D, frame B); the layer law and E_c assumed (TRIG-STOPS' law and bench window).
"""
import math

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Point

E_STEEL = 210000.0


def k_bend(d, a, w):
    """N/mm, simply supported dowel of span 2a, centred partial uniform load over w (stop_designs.k_bend)."""
    I = math.pi * d ** 4 / 64
    L = 2 * a
    return 384 * E_STEEL * I / (8 * L ** 3 - 4 * L * w ** 2 + w ** 3)


class Ring:
    def __init__(self, c, R_o, t, n_psi=720, n_r=176, ecc=0.0, ecc_deg=0.0):
        """c: centre of the sleeve's OUTER circle (frame B). t: the wall of a centred sleeve (R_o - bore radius). ecc:
        the bore (dowel) sits ecc mm off the outer centre, away from the direction ecc_deg (deg, frame B), so the wall
        facing ecc_deg is t + ecc (an eccentric sleeve; ecc 0 = TRIG-STOPS' sleeve)."""
        self.c = np.array(c, float)
        self.R_o = R_o
        self.psi = np.linspace(0.0, 2 * math.pi, n_psi, endpoint=False)
        self.dpsi = 2 * math.pi / n_psi
        self.cos, self.sin = np.cos(self.psi), np.sin(self.psi)
        r_i = R_o - t
        ph = self.psi - math.radians(ecc_deg + 180.0)          # angle from the bore's offset direction
        # distance from the outer centre to the bore circle along psi (bore centre at ecc toward ecc_deg + 180)
        rb = ecc * np.cos(ph) + np.sqrt(r_i ** 2 - (ecc * np.sin(ph)) ** 2)
        self.tw = R_o - rb                                     # local wall along each radius
        self.t = float(self.tw.max())
        self.r = np.linspace(R_o - self.t, R_o, n_r)          # inner to outer

    def interference(self, poly, c):
        """d(psi) (mm): how far the outline is inside the outer circle along each radius (0 where it is not)."""
        X = c[0] + np.outer(self.cos, self.r)
        Z = c[1] + np.outer(self.sin, self.r)
        clip = poly.intersection(Point(c[0], c[1]).buffer(self.R_o + 0.02, 64))
        if clip.is_empty:
            return np.zeros(len(self.psi))
        x0, z0, x1, z1 = clip.bounds
        m = (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1)
        ins = np.zeros(X.shape, bool)
        if m.any():
            shapely.prepare(clip)
            ins[m] = shapely.contains_xy(clip, X[m], Z[m])
        # first radius (from the outside in) that is not inside the sear: the sear occupies r > r_b along the radius
        out = np.zeros(len(self.psi))
        anyin = ins[:, -1]
        if not anyin.any():
            return out
        # number of consecutive inside samples counted from the outer edge
        rev = ins[:, ::-1]
        k = np.where(rev.all(axis=1), rev.shape[1], np.argmin(rev, axis=1))
        dr = self.r[1] - self.r[0]
        out = np.where(anyin, np.maximum(k - 0.5, 0.0) * dr, 0.0)
        return np.minimum(out, self.tw)


def load(ring, bands, pivot, E_c, kb, iters=15):
    """bands: [(polygon placed in frame B, w)]. Returns closing torque on the sear (N mm), force on the sear (N, vector),
    peak strain, dowel deflection (mm), the force's arm about the pivot (mm)."""
    u = np.zeros(2)
    for _ in range(iters):
        c = ring.c + u
        F = np.zeros(2)
        Tq = 0.0
        eps = 0.0
        for poly, w in bands:
            d = ring.interference(poly, c)
            if not d.any():
                continue
            p = E_c * d / ring.tw
            dF = p * w * ring.R_o * ring.dpsi
            fx, fz = dF * ring.cos, dF * ring.sin
            px = c[0] + (ring.R_o - d) * ring.cos - pivot[0]
            pz = c[1] + (ring.R_o - d) * ring.sin - pivot[1]
            F += [fx.sum(), fz.sum()]
            Tq += float((px * fz - pz * fx).sum())
            eps = max(eps, float((d / ring.tw).max()))
        u_new = -F / kb
        if np.linalg.norm(u_new - u) < 2e-4:
            u = u_new
            break
        u = 0.7 * u_new + 0.3 * u
    Fn = float(np.hypot(*F))
    return {"T_close_Nmm": -Tq, "F_vec_N": F.tolist(), "F_N": Fn, "strain": eps, "dowel_defl_mm": float(np.hypot(*u)),
            "arm_mm": (-Tq / Fn) if Fn > 0 else None}


def place(geom, pivot, twin_deg):
    return affinity.rotate(geom, -twin_deg, origin=pivot, use_radians=False)
