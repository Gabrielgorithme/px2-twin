"""AXLE-BEND: bending of the cam axle with the limbs' own out-of-plane stiffness, at rest, full draw, 190 gr shot and dry fire.

One half of the joint (mirror plane z_B 23.4 through the cam's middle):
- axle: Euler beam from the mirror plane (no slope there) into the clamp's bore, on a radial contact bed with the real clearance;
  the bearing's needles push on it over their length;
- clamp: rigid, free to lean and to slide outwards along the axle;
- limb: a 3D geometrically nonlinear rod along the recorded in-plane curve of that state (fe_limb_results.json), 30 x 5 with R2.5 edges,
  twist G J, edgewise E I, held at the root, carrying half the axle force and what the axle's bending hands it.
The limb's in-plane shape is in equilibrium with the same force (its free shape is set so). Everything simulated on assumed G12.

    python -m docs.axle_bend.model      -> docs/axle_bend/results.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
# lengths, mm from the cam's middle plane (his CAD: PX2_2026-12-22_as_saved.STEP bounding boxes, readback.json)
Z_BORE0, Z_BORE1 = 4.6, 12.0          # bore edge at the cam side; end of the axle's straight part (its end 12.5 less the R0.5 round)
Z_LIMB = 21.6                         # limb strip centre
L_NEEDLE = 6.0                        # needles' length in the 8 mm cup, assumed (5.5-6.5)
CLR = 0.025                           # radial clearance axle / bore
OFF_N, OFF_T = 7.85, 10.0             # axle from the limb's centre plane; along the grip from s 212
E_AX, D_AX = 210e3, 6.0
E_LIMB = 37e3
B, T = 30.0, 5.0


def section():
    """Stadium 30 x 5: area, edgewise and flat second moments, torsion constant (strip integral less the usual end loss)."""
    y = np.linspace(-B / 2, B / 2, 60001)
    e = np.clip(np.abs(y) - (B / 2 - T / 2), 0, None)
    t = 2 * np.sqrt(np.clip((T / 2) ** 2 - e**2, 0, None))
    f = lambda q: float(np.trapezoid(q, y))  # noqa: E731
    return dict(A=f(t), I_edge=f(t * y**2), I_flat=f(t**3 / 12), J=f(t**3 / 3) - 2 * 0.105 * T**4)


SEC = section()


# ---------------------------------------------------------------- axle in its bore
def axle(F, m, d=D_AX, E=E_AX, clr=CLR, kbed=47e3, needle=L_NEEDLE, n=120):
    """Half axle: up-force F spread over the needles' half length, clamp rigid with force F down and moment m on the axle about the bore's
    middle. m > 0 relieves the bending. Returns the clamp's lean (rad), the moment at the cam's middle, the slope at the needles' end."""
    I = math.pi * d**4 / 64
    z = np.linspace(0, Z_BORE1, n)
    h = z[1] - z[0]
    K = np.zeros((2 * n + 2, 2 * n + 2))           # w, slope per node; clamp shift, lean
    k = E * I / h**3 * np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h], [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]])
    for i in range(n - 1):
        K[2 * i:2 * i + 4, 2 * i:2 * i + 4] += k
    f = np.zeros(2 * n + 2)
    q = (z <= needle / 2).astype(float)
    f[0:2 * n:2] = F * q / q.sum()
    zc = 0.5 * (Z_BORE0 + Z_BORE1)
    f[-2], f[-1] = -F, m                          # on the clamp: the limb's pull and its moment about zc
    bore = np.where(z >= Z_BORE0)[0]
    free = [i for i in range(2 * n + 2) if i not in (1,)]     # no slope at the mirror plane; the clamp carries the whole force
    u = np.zeros(2 * n + 2)
    K0 = K.copy()
    for b in bore:                                 # a trace of stiffness inside the clearance, so the first steps are not singular
        g = np.zeros(2 * n + 2)
        g[2 * b], g[-2], g[-1] = 1, -1, -(z[b] - zc)
        K0 += 1e-5 * kbed * h * np.outer(g, g)

    free = [i for i in free if i != 0]             # the joint floats: the axle's middle is the zero, the bearing force balances the clamp
    G = np.zeros((len(bore), 2 * n + 2))
    G[np.arange(len(bore)), 2 * bore], G[:, -2], G[:, -1] = 1, -1, -(z[bore] - zc)      # axle relative to the bore's centre line

    def pen(u):
        g = G @ u
        return np.sign(g) * np.clip(np.abs(g) - clr, 0, None)

    def energy(u):                                 # convex, so Newton with a line search ends in a finite number of steps
        return 0.5 * u @ K0 @ u - f @ u + 0.5 * kbed * h * np.sum(pen(u) ** 2)

    for it in range(300):
        p = pen(u)
        r = (K0 @ u - f + kbed * h * G.T @ p)[free]
        if np.linalg.norm(r) < 1e-4 * max(F, abs(m) / 8, 1):
            break
        on = G[p != 0]
        du = np.zeros_like(u)
        du[free] = -np.linalg.solve((K0 + kbed * h * on.T @ on)[np.ix_(free, free)], r)
        a, e0, sl = 1.0, energy(u), r @ du[free]
        while energy(u + a * du) > e0 + 1e-4 * a * sl and a > 1e-9:
            a /= 2
        u = u + a * du
    else:
        raise RuntimeError("axle did not settle")
    mid = float((K0 @ u)[1])                        # reaction moment at the mirror plane
    return dict(lean=float(u[-1]), M_mid=F * (zc - needle / 4) - m, M_mid_check=mid, slope_needle_end=float(np.interp(needle / 2, z, u[1:2 * n:2])),
                its=it)


# ---------------------------------------------------------------- limb rod
def expm(v):
    a = np.linalg.norm(v, axis=-1)[..., None, None]
    K = np.zeros(v.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 2] = -v[..., 2], v[..., 1], -v[..., 0]
    K = K - np.swapaxes(K, -1, -2)
    a2 = np.where(a < 1e-9, 1.0, a)
    return np.eye(3) + np.where(a < 1e-9, 1.0, np.sin(a2) / a2) * K + np.where(a < 1e-9, 0.5, (1 - np.cos(a2)) / a2**2) * (K @ K)


def logm(R):
    v = 0.5 * np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]], -1)
    s = np.linalg.norm(v, axis=-1)[..., None]
    return np.where(s < 1e-9, v, v * np.arcsin(np.clip(s, 0, 1)) / np.where(s < 1e-9, 1, s))


class Limb:
    """Chain of rigid pieces with 3-axis joints from the root to s 212; directors: tangent, in-plane normal, z."""

    def __init__(self, state, F2, ang_deg, G12, E=E_LIMB, s_root=15.0, n=50):
        fd = state["field_full"]                               # curvature of the in-plane solve, integrated back from the recorded tip
        s0, iu = np.unique(np.array(fd["s"]), return_index=True)
        s = np.linspace(s_root, 212.0, 4001)
        kap = np.interp(s, s0, np.array(fd["kappa_per_mm"])[iu])
        cum = lambda q: np.r_[0, np.cumsum(0.5 * (q[1:] + q[:-1]) * np.diff(s))]  # noqa: E731
        ang = cum(kap)
        ang += math.radians(state["tip_deg"]) - ang[-1]
        xy = np.c_[cum(np.cos(ang)), cum(np.sin(ang))]
        xy += np.array(state["tip_free_end_B"]) - xy[-1]
        g = np.linspace(s_root, 212.0, n + 1)
        p = np.c_[np.interp(g, s, xy[:, 0]), np.interp(g, s, xy[:, 1]), np.zeros(n + 1)]
        self.ds = np.diff(g)
        seg = np.diff(p, axis=0)
        self.len = np.linalg.norm(seg, axis=1)
        th = np.r_[np.arctan2(seg[:, 1], seg[:, 0]), math.radians(state["tip_deg"])]
        self.R0 = np.stack([np.stack([np.cos(th), np.sin(th), 0 * th], -1), np.stack([-np.sin(th), np.cos(th), 0 * th], -1), np.tile([0, 0, 1.0], (n + 1, 1))], -1)
        self.p0, self.n = p, n
        self.EI = np.array([G12 * SEC["J"], E * SEC["I_edge"], E * SEC["I_flat"]])
        a = math.radians(ang_deg)
        self.f = F2 * np.array([math.cos(a), math.sin(a), 0.0])
        side = -1.0 if np.cross(self.R0[-1][:, 0], p[-1] - p[0])[2] < 0 else 1.0
        self.side = side
        t, nn = self.R0[-1][:, 0], self.R0[-1][:, 1]
        self.arm = np.array([OFF_T, OFF_N, 0.0])               # axle in the tip's directors (n is towards +normal: checked against the axle)
        ax = np.array(state["axle"] + [0.0])
        self.axle_err = float(np.linalg.norm(p[-1] + OFF_T * t + 7.76 * nn - ax))
        self.k = np.r_[self.ds[0] / 2, 0.5 * (self.ds[1:] + self.ds[:-1]), self.ds[-1] / 2]     # joint lengths
        self.M0 = self.moments(np.zeros((n + 1, 3)), np.zeros(3))[0]

    def shape(self, q):
        R = expm(q) @ self.R0
        x = np.vstack([self.p0[0], self.p0[0] + np.cumsum(R[:-1, :, 0] * self.len[:, None], axis=0)])
        return R, x

    def moments(self, q, m, zc=0.0):
        """Global moment at each joint from the force at the axle point (zc from the limb's centre along z) and the couple m."""
        R, x = self.shape(q)
        pt = x[-1] + R[-1] @ (self.arm + np.array([0, 0, zc]))
        return np.cross(pt - x, self.f) + m, R, x, pt

    def residual(self, q, m, zc):
        M, R, x, _ = self.moments(q, m, zc)
        Rp = np.concatenate([self.R0[:1], R[:-1]])
        R0p = np.concatenate([self.R0[:1], self.R0[:-1]])
        k = logm(np.swapaxes(Rp, 1, 2) @ R) - logm(np.swapaxes(R0p, 1, 2) @ self.R0)      # turn beyond the loaded in-plane shape
        Mb = np.einsum("nji,nj->ni", R, M) - np.einsum("nji,nj->ni", self.R0, self.M0)    # and the moment beyond it, in the piece's own axes
        return k - Mb * self.k[:, None] / self.EI, Mb

    def solve(self, m, zc, q=None, steps=1):
        N = 3 * (self.n + 1)
        q = np.zeros((self.n + 1, 3)) if q is None else q.copy()
        for _ in range(60):
            r = self.residual(q, m, zc)[0].ravel()
            if np.abs(r).max() < 1e-10:
                return q
            J = np.empty((N, N))
            for i in range(N):
                d = q.ravel().copy()
                d[i] += 1e-6
                J[:, i] = (self.residual(d.reshape(-1, 3), m, zc)[0].ravel() - r) / 1e-6
            dq = -np.linalg.solve(J, r)
            q = q + (dq * min(1.0, 0.03 / np.abs(dq).max())).reshape(-1, 3)
        raise RuntimeError("limb did not settle")


# ---------------------------------------------------------------- the joint
ZC = 0.5 * (Z_BORE0 + Z_BORE1)


GAP_END = 0.1                         # axle end to the bore's floor, his CAD
# corners of the clamp's and the cap's inner face, from the axle: along the limb (t) and along its normal (n), CLAMP-BORE's part frame
FACE = [(x - 10.0, y + 7.743) for x in (0.0, 20.0) for y in (-13.5, -2.5)]


def joint(state, F_axle, ang_deg, stop=True, **kw):
    """The clamp slides towards the cam until the axle's end meets the bore's floor (stop), which then pushes along z."""
    if not (stop and kw.get("limb", True)):
        return _joint(state, F_axle, ang_deg, **kw)
    r = _joint(state, F_axle, ang_deg, **kw)
    if r["slide_out_mm"] >= -GAP_END:
        return r
    g = lambda fz: _joint(state, F_axle, ang_deg, fz=fz, start=r["_start"], **kw)  # noqa: E731
    x0, x1, r0 = 0.0, -60.0 * (r["slide_out_mm"] + GAP_END), r
    for _ in range(12):
        r1 = g(x1)
        e0, e1 = r0["slide_out_mm"] + GAP_END, r1["slide_out_mm"] + GAP_END
        if abs(e1) < 5e-3:
            return r1
        x0, x1, r0 = x1, x1 - e1 * (x1 - x0) / (e1 - e0), r1
    raise RuntimeError("axle end stop did not settle")


def _joint(state, F_axle, ang_deg, G12=3800.0, limb=True, tie=0.0, fz=0.0, start=None, **ax):
    """tie: turning stiffness (N mm/rad, per clamp, about the lean axis) of anything that joins the two clamps of a side."""
    lk = {k: ax.pop(k) for k in ("s_root", "E", "n") if k in ax}
    d = ax.get("d", D_AX)
    F2 = F_axle / 2
    a = math.radians(ang_deg)
    f, b = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    L = Limb(state, F2, ang_deg, G12, **lk) if limb else None
    if L is not None:
        L.f = L.f + np.array([0, 0, fz])
    q = [None]

    grid = np.linspace(-16, 16, 65) * F2                # the axle's side, tabulated: lean about b for a couple about b
    tab = np.array([axle(F2, -x, **ax)["lean"] for x in grid])

    def lean(m, full=False):                            # clamp's lean about (b, f) for a couple m on the clamp
        mb, mf = m @ b, m @ f
        c = (np.interp(mb - 0.5 * F2, grid, tab) - np.interp(mb + 0.5 * F2, grid, tab)) / F2
        return np.array([np.interp(mb, grid, tab), -c * mf]), axle(F2, -mb, **ax) if full else None

    def couple(v, p):                                   # what the limb gets: the axle's couple less the tie's share
        return v[0] * b + v[1] * f + tie * (p[0] * b + p[1] * f)

    if L is None:                                       # the clamp's moments balance about the limb's centre
        v = np.array([(Z_LIMB - ZC) * F2, 0.0])
        if tie:
            v[0] = brentq(lambda x: x + tie * lean(np.array(x * b))[0][0] - (Z_LIMB - ZC) * F2, -(Z_LIMB - ZC) * F2, (Z_LIMB - ZC) * F2)
        p, a0 = lean(v[0] * b, True)
    else:
        def turn(c):
            q[0] = L.solve(c[0] * b + c[1] * f, ZC - Z_LIMB, q[0])
            r = q[0][-1]
            return np.array([r @ b, r @ f])

        c = np.array([(Z_LIMB - ZC) * F2, 0.0])
        if start is not None:
            c, q[0] = start
        for _ in range(12):                              # the limb's turn is made linear about the last couple; the axle in its bore is not
            r0, step = turn(c), max(0.02 * F2, 1.0)
            J = np.c_[[(turn(c + step * e) - r0) / step for e in np.eye(2)]].T

            def side(vb):                               # f balance solved for its couple, b balance left over
                pb, pf1 = lean(vb * b + f)[0]
                db = vb + tie * pb - c[0]
                vf = (r0[1] + J[1, 0] * db - J[1, 1] * c[1]) / (pf1 - J[1, 1] * (1 + tie * pf1))
                return pb - r0[0] - J[0, 0] * db - J[0, 1] * (vf * (1 + tie * pf1) - c[1]), vf

            xs = np.linspace(-15, 15, 121) * F2
            ys = np.array([side(x)[0] for x in xs])
            k = np.where(ys[:-1] * ys[1:] <= 0)[0]
            k = k[np.argmin(np.abs(xs[k] - c[0]))]
            vb = brentq(lambda x: side(x)[0], xs[k], xs[k + 1])
            v = np.array([vb, side(vb)[1]])
            p, a0 = lean(v[0] * b + v[1] * f, True)
            c_new = v + tie * p
            done = np.abs(c_new - c).max() < 0.02 * F2
            c = c_new
            if done:
                break
        else:
            raise RuntimeError("joint did not settle")
        turn(c)
    M = np.array([a0["M_mid"], v[1]])
    Mm = float(np.hypot(*M))
    out = dict(F_axle_N=F_axle, G12_MPa=G12, M_mid_Nmm=round(Mm), sigma_MPa=round(Mm / (math.pi * d**3 / 32), 1), M_free_limb_Nmm=round(F2 * (Z_LIMB - ax.get("needle", L_NEEDLE) / 4)),
               lean_mrad=round(1e3 * float(np.hypot(*p)), 2), slope_needle_end_mrad=round(1e3 * abs(a0["slope_needle_end"]), 2))
    if L is not None:
        _, Mb = L.residual(q[0], couple(v, p), ZC - Z_LIMB)
        R, x = L.shape(q[0])
        s = np.r_[np.linspace(lk.get("s_root", 15.0), 212.0, L.n + 1)]
        tau = np.abs(Mb[:, 0]) * T / SEC["J"]
        edge = np.abs(Mb[:, 1]) * (B / 2) / SEC["I_edge"]
        rt = L.R0[-1].T @ q[0][-1]
        out.update(limb_twist_deg=round(math.degrees(abs(rt[0])), 2), limb_side_lean_deg=round(math.degrees(abs(rt[1])), 2), slide_out_mm=round(float((x[-1] + R[-1] @ (L.arm + [0, 0, ZC - Z_LIMB]))[2]) - (ZC - Z_LIMB), 4), end_push_N=round(fz),
                   limb_shear_MPa=round(float(tau.max()), 1), edge_bend_strain_pct=round(float(edge.max()) / E_LIMB * 100, 4), edge_bend_at_s_mm=round(float(s[np.argmax(edge)]), 0),
                   edge_bend_strain_at_root_pct=round(float(edge[0]) / E_LIMB * 100, 4), moment_perp_Nmm=round(v[1]), limb_couple_Nmm=round((Z_LIMB - ZC) * F2 - v[0]))
        out["_start"] = (c, q[0])
        t, nn = L.R0[-1][:, 0], L.R0[-1][:, 1]
        turn_c = p[0] * b + p[1] * f
        out["face_to_cam_mm"] = round(min(float(np.cross(turn_c, i * t + j * -nn)[2]) for i, j in FACE), 3)
    return out
