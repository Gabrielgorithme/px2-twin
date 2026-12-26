"""GUIDE-GLUE: what the glue between the bolt guide's long sides and the two MidPlateV2 strips takes in a dry fire, and whether it tears.

Two beams side by side (guide; both strips as one), each with stretch, bending and shear, 0.95 mm pieces, sections from his CAD's export (hold.py `sections`).
Glue: springs up/down and along the bow, spread over the glued height, at every place; a place whose stress passes `strength` lets go for good (no
softening: hard on the glue). The lugs' floors push up only. Strips' ends: held behind, hold.py's front spring ahead. Implicit 1 us steps.
Not in it: twist, and a hit on one side only (local.py has the stress across the guide). Units m, N, s inside. Simulated load on assumed inputs, hand beams."""
from __future__ import annotations

from dataclasses import dataclass

from docs.dryfire.guide_glue.branch import REPO  # noqa: F401
from docs.dryfire.settle import study as _S  # noqa: F401  puts numba on the path

import numba as nb
import numpy as np

from docs.dryfire.guide_hold import hold
from docs.dryfire.hits import behind, parts

LUG = ((-168.3, -164.9), (-36.9, -33.5))  # mm, where the lugs stand in their pockets, relief included
RELIEF = ((-169.6, -168.6), (-165.3, -163.9), (-38.2, -37.2), (-33.9, -32.5))
TOP = 23.0  # the plates' top


@dataclass(frozen=True)
class Glue:
    E: float = 1718.0  # MPa, Loctite EA 9466's data sheet
    nu: float = 0.4  # assumed
    gap: float = 0.10  # mm, each side, CAD
    x0: float = -171.0  # mm, glued from here
    x1: float = -23.0  # to here; ahead of it the plates' groove for the carriage begins
    sides: int = 2
    strength: float = 1e9  # MPa
    floors: bool = True
    gaps: tuple = ()  # mm: stretches (from, to) left without glue
    axial_front: float = 2e8  # N/m, what holds the strips' front end along the bow (assumed as stiff as up and down)
    deeper: float = 0.0


def geometry():
    c = hold.sections()
    g = behind.part(behind.scene(), "BoltGuide#1")
    p = behind.part(behind.scene(), "SliderBody_MidPlateV2#1")
    import shapely

    def mid(m, x, width):
        s = m.section([1, 0, 0], [x + 0.013, 0, 0])
        a = shapely.Polygon()
        for loop in s.discrete:
            if len(loop) > 3:
                a = a.symmetric_difference(shapely.Polygon(loop[:, [1, 2]]).buffer(0))
        a = max(shapely.get_parts(a), key=lambda q: q.bounds[3])
        return a.centroid.y, a.bounds[1]
    xg, xs = (c["xg"][1:] + c["xg"][:-1]) / 2, (c["xs"][1:] + c["xs"][:-1]) / 2
    G = np.array([mid(g, float(x), 6.8) for x in xg])
    P = np.array([mid(p, float(min(x, hold.X1 - 1)), 4) for x in xs])
    return G, P


_G: list = []


def beam(A, I, h, E, rho):
    """Stiffness (u, w, t at both ends; w' = t without shear) and lumped mass of one piece with shear."""
    Gs = E / 2 / 1.33 * 5 / 6 * A
    f = 12 * E * I / (Gs * h * h)
    k = E * I / (h**3 * (1 + f))
    K = np.zeros((6, 6))
    K[np.ix_((0, 3), (0, 3))] = E * A / h * np.array([[1, -1], [-1, 1]])
    K[np.ix_((1, 2, 4, 5), (1, 2, 4, 5))] = k * np.array([[12, 6 * h, -12, 6 * h], [6 * h, (4 + f) * h * h, -6 * h, (2 - f) * h * h], [-12, -6 * h, 12, -6 * h], [6 * h, (2 - f) * h * h, -6 * h, (4 + f) * h * h]])
    m = rho * A * h / 2
    return K, np.array([m, m, rho * I * h / 2 + m * h * h / 40] * 2)


class Bond:
    def __init__(self, g: Glue):
        if not _G:
            _G.extend(geometry())
        c, (GG, PP) = hold.sections(), _G
        self.g = g
        n0 = c["n0"]
        ne = len(c["p"])
        self.h = h = float(c["xg"][1] - c["xg"][0]) / 2 * 1e-3
        N = 2 * ne + 1  # nodes along the bow, both beams on the same places
        self.x = c["xs"][0] * 1e-3 + h * np.arange(N)
        ng0, ng1 = 2 * n0, 2 * (n0 + hold.NB)
        self.ng = (ng0, ng1)
        K, M = np.zeros((6 * N, 12)), np.zeros(6 * N)  # lower band: K[i, d] couples i and i - d
        sg, sp = hold.guide_section(g.deeper), c["p"] * 2.0
        sp[-hold.N_WEB:, 1:] *= hold.FRONT[2]
        self.zg, self.zs = np.full(N, np.nan), np.zeros(N)
        self.Wg, self.Wp, self.EIg, self.EIp = sg[:, 2], sp[:, 2], sg[:, 1] * parts.AL6["E"], sp[:, 1] * parts.AL7["E"]

        def add(ke, idx):
            for a, i in enumerate(idx):
                for b, j in enumerate(idx):
                    if i >= j:
                        K[i, i - j] += ke[a, b]
        # the beams' reference line is a common height, so that a jump of the middle of the cut is right: axial force has an arm
        self.z0 = z0 = 21.8

        def shift(e):
            T = np.eye(6)
            T[0, 2] = T[3, 5] = -e * 1e-3  # u at the cut's middle = u0 - e t   (e: middle above z0)
            return T
        for e in range(2 * ne):
            q = e // 2
            T = shift(PP[q, 0] - z0)
            k, m = beam(sp[q, 0], sp[q, 1], h, parts.AL7["E"], parts.AL7["rho"])
            i = [6 * (e + a) + 3 + b for a in (0, 1) for b in range(3)]
            add(T.T @ k @ T, i)
            M[i] += m
            if ng0 <= e < ng1:
                q = q - n0
                T = shift(GG[q, 0] - g.deeper / 2 - z0)
                k, m = beam(sg[q, 0], sg[q, 1], h, parts.AL6["E"], parts.AL6["rho"])
                i = [6 * (e + a) + b for a in (0, 1) for b in range(3)]
                add(T.T @ k @ T, i)
                M[i] += m
        for n in range(N):
            if not ng0 <= n <= ng1:
                K[6 * n:6 * n + 3, 0] += 1e9
                M[6 * n:6 * n + 3] = 1.0
        K[3:6, 0] += 1e13  # held behind
        i = 6 * (N - 1) + 3
        K[i, 0] += g.axial_front
        K[i + 1, 0] += hold.FRONT[0]
        K[i + 2, 0] += hold.FRONT[1]
        # glue per place: kz, kx N/m, half height m, middle above z0 m, area m2
        G = g.E / 2 / (1 + g.nu)
        B = np.zeros((N, 5))
        xmm = self.x * 1e3
        for n in range(ng0, ng1 + 1):
            x = xmm[n]
            if not g.x0 - 1e-6 <= x <= g.x1 + 1e-6 or any(a <= x <= b for a, b in RELIEF + g.gaps):
                continue
            lo = max(GG[min((n - ng0) // 2, len(GG) - 1), 1] - g.deeper, 19.1)
            t = g.gap + (0.1 if any(a <= x <= b for a, b in LUG) else 0.0)
            A = g.sides * (TOP - lo) * h * 1e3  # mm2
            k = G * A / t * 1e3  # N/m
            B[n] = k, k, (TOP - lo) / 2e3, ((TOP + lo) / 2 - z0) * 1e-3, A * 1e-6
        self.B, self.K, self.M = B, K, M
        self.floor = np.array([int(np.abs(xmm - q).argmin()) for q in (-166.1, -34.7)]) if g.floors else np.zeros(0, int)
        self.area_mm2 = B[:, 4].sum() * 1e6

    def run(self, groups, dt=1e-6, tail=2000, keep=False):
        """One dry fire's pushes (hold.pushes), group after group. The glue's highest stress before anything lets go, what is left, how far the guide lifts."""
        B = self.B.copy()
        q, v = np.zeros(len(self.M)), np.zeros(len(self.M))
        out = dict(peak=0.0, peak_x=np.nan, lift=0.0, guide=0.0, strip=0.0, hold_up=0.0, floor=0.0, web_f=0.0, web_m=0.0)
        n0 = (B[:, 0] > 0).sum()
        top = np.zeros(len(B))
        for t0, p in groups:
            n = len(p[0][1])
            f = np.zeros((n + tail, 2))
            at = np.zeros((n + tail, 2), np.int64)
            for s in (0, 1):
                f[:n, s] = p[s][1]
                at[:n, s] = np.clip(np.round((p[s][0] - self.x[0]) / self.h), 0, len(self.x) - 1)
            r = march(self.K, self.M, B, q, v, f, at, self.floor, dt, self.g.strength * 1e6, hold.K_TIE, 9.81, self.EIg / self.Wg, self.EIp / self.Wp, self.ng[0], self.ng[1], self.h, top)
            if r[0] > out["peak"]:
                out["peak"], out["peak_x"] = r[0], self.x[int(r[1])] * 1e3
            for k, a in zip(("lift", "guide", "strip", "hold_up", "floor", "web_f", "web_m"), r[2:]):
                out[k] = max(out[k], a)
        left = B[:, 0] > 0
        res = dict(glue_MPa=out["peak"] * 1e-6, glue_at_x=out["peak_x"], left_percent=100.0 * left.sum() / n0, lift_mm=out["lift"] * 1e3, guide_MPa=out["guide"] * 1e-6, strip_MPa=out["strip"] * 1e-6,
                   glue_pulls_down_N=out["hold_up"], lug_floor_N=out["floor"], web_N=out["web_f"], web_Nm=out["web_m"])
        if keep:
            res["top"], res["left"] = top * 1e-6, left
        return res


@nb.njit(cache=True)
def factor(A, n, bw):
    for i in range(n):
        for d in range(min(bw - 1, i), -1, -1):
            j = i - d
            s = A[i, d]
            for k in range(max(0, i - bw + 1, j - bw + 1), j):
                s -= A[i, i - k] * A[j, j - k]
            A[i, d] = np.sqrt(s) if d == 0 else s / A[j, 0]


@nb.njit(cache=True)
def solve(A, b, n, bw):
    for i in range(n):
        s = b[i]
        for d in range(1, min(bw - 1, i) + 1):
            s -= A[i, d] * b[i - d]
        b[i] = s / A[i, 0]
    for i in range(n - 1, -1, -1):
        b[i] /= A[i, 0]
        for d in range(1, min(bw - 1, i) + 1):
            b[i - d] -= A[i, d] * b[i]


@nb.njit(cache=True)
def tie(K, B):
    """The glue's stiffness into the band. Slip along the bow at height z above the glue's middle: (ug - zb tg) - (us - zb ts), less z (tg - ts)."""
    for n in range(len(B)):
        kz, kx, a, zb = B[n, 0], B[n, 1], B[n, 2], B[n, 3]
        if kz <= 0:
            continue
        g = 6 * n
        r = np.zeros((3, 6))
        r[0, 1], r[0, 4] = 1.0, -1.0
        r[1, 0], r[1, 2], r[1, 3], r[1, 5] = 1.0, -zb, -1.0, zb
        r[2, 2], r[2, 5] = 1.0, -1.0
        k = (kz, kx, kx * a * a / 3)
        for q in range(3):
            for i in range(6):
                for j in range(i + 1):
                    K[g + i, i - j] += k[q] * r[q, i] * r[q, j]


@nb.njit(cache=True)
def times(K, x, bw):
    y = np.zeros(len(x))
    for i in range(len(x)):
        y[i] += K[i, 0] * x[i]
        for d in range(1, min(bw - 1, i) + 1):
            y[i] += K[i, d] * x[i - d]
            y[i - d] += K[i, d] * x[i]
    return y


@nb.njit(cache=True)
def march(K0, M, B, q, v, f, at, floor, dt, smax, kf, grav, cg, cp, g0, g1, h, top):
    n, bw = len(M), 12
    damp_m, damp_k = 28.0, 3e-7  # 1 % at 450 Hz (half of it) and about 1 % at 10 kHz
    on = np.zeros(len(floor), np.bool_)
    new = True
    K = K0.copy()
    A = K0.copy()
    acc = np.zeros(n)
    r = np.zeros(9)
    c0 = 4 / dt**2 + 2 / dt * damp_m
    for s in range(len(f)):
        if new:
            K = K0.copy()
            tie(K, B)
            for i in range(len(floor)):
                if on[i]:
                    g = 6 * floor[i]
                    K[g + 1, 0] += kf
                    K[g + 4, 0] += kf
                    K[g + 4, 3] -= kf
            A = K * (1 + 2 / dt * damp_k)
            A[:, 0] += M * c0
            factor(A, n, bw)
            new = False
        b = M * (4 / dt**2 * q + 4 / dt * v + acc) + damp_m * M * (2 / dt * q + v) + damp_k * times(K, 2 / dt * q + v, bw)
        b[6 * g0 + 1:6 * g1 + 6:6] -= grav * M[6 * g0 + 1:6 * g1 + 6:6]
        if f[s, 0] != 0:
            b[6 * at[s, 0] + 1] += f[s, 0]
        if f[s, 1] != 0:
            b[6 * at[s, 1] + 4] += f[s, 1]
        solve(A, b, n, bw)
        vn = 2 / dt * (b - q) - v
        acc = 2 / dt * (vn - v) - acc
        q[:] = b
        v[:] = vn
        pull = 0.0
        for i in range(len(B)):
            kz = B[i, 0]
            if kz <= 0:
                continue
            g = 6 * i
            dw = q[g + 1] - q[g + 4]
            du = q[g] - q[g + 3] - B[i, 3] * (q[g + 2] - q[g + 5])
            dt_ = abs(q[g + 2] - q[g + 5]) * B[i, 2]
            t = kz * np.sqrt(dw * dw + (abs(du) + dt_)**2) / B[i, 4]
            if t > top[i]:
                top[i] = t
            if t > r[0]:
                r[0], r[1] = t, i
            pull += kz * dw
            if t > smax:
                B[i, 0] = 0.0
                new = True
        r[5] = max(r[5], pull)
        for i in range(len(floor)):
            g = 6 * floor[i]
            u = q[g + 1] - q[g + 4]
            if u < 0:
                r[6] = max(r[6], -kf * u)
            if (u < 0) != on[i]:
                on[i] = u < 0
                new = True
        for i in range(g0, g1 + 1):
            r[2] = max(r[2], q[6 * i + 1] - q[6 * i + 4])
        r[7], r[8] = max(r[7], abs(K0[n - 2, 0] * 0 + 2e8 * q[n - 2]) / 2), max(r[8], abs(450.92 * q[n - 1]) / 2)
        if s % 2 == 0:
            for e in range(g0, g1):
                r[3] = max(r[3], abs(q[6 * e + 8] - q[6 * e + 2]) / h * cg[(e - g0) // 2])
            for e in range(len(B) - 9):
                r[4] = max(r[4], abs(q[6 * e + 11] - q[6 * e + 5]) / h * cp[e // 2])
    return r
