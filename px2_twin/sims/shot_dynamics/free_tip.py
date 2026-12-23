"""SHOT-FREE-TIP: one shot with the limb tip and the cam free to move, string and cable as chains (study only).

BAL-03 (``model.py``) and BAL-11 (``losses.py``) slave the cam and the limb tip to draw_force's static path: one bow
coordinate beta. Here one side of the bow (the other mirrors it) is

- limb: ``n_limb`` pieces of a planar beam from the root junction (s 22) to the end of the free limb: lumped masses,
  bending EI, axial EA, large rotations. Not a table: under a fast load the limb's own mass resists bowing.
  Root: draw_force's crown + TPU table reduced to one rotation theta_j (junction position and moment follow it).
- tip body: rigid (limb tip + clamps, spacer, pin, BAL-01 masses) on the limb's end: x, y, theta.
- cam: rigid, pinned on the tip body's axle, free angle phi; needle bearing friction mu r F_pin.
- primary half (nock arc to cam) and cable (knob to cam): chains of lumped masses with a fixed rest length per piece.
  The last piece ends at the tangent point on the cam's pitch curve and holds the wrapped string. The free spans change
  by under 10 mm of 140 in a shot, so no node reaches the cam (checked: ``last_free_min_mm``).
- nock with half the bolt; contact, separation, rail friction as BAL-03; release instantaneous from the nut.

``Locked`` is the same string chain, cam contact, nock and time loop with the tip and cam held on the static path
(BAL-03's potential, mass and series cable compliance), for the two limit checks. Its cable load comes from the cam's
moment balance; ``recover`` chooses the string force put in it: 'mean' (BAL-11's choice, the mean chain tension) or
'end' (the tension of the piece that is really on the cam). ``end`` 'family' takes the string geometry of the two older
models instead of the cam contact: BAL-03's stretch table and, with more than one piece, BAL-11's chain from the nock to
the static family's tangent point B(beta), its equal pieces and its damping. With it the loop here must give their loads.

Damping: BAL-03's zeta on the stretch of the whole string (same time constant), a small fixed time constant on the waves
(zeta_wave at the first axial mode, the same for every piece count), limb loss factor of the glass at 320 Hz.
Everything is simulated on assumed inputs. Frame B; SI inside, mm and N at the interface.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Any

import numpy as np

from px2_twin.sims.shot_dynamics.model import G_ACC, RAIL_MU_NOMINAL, ZETA_NOMINAL

BEARING_MU = 0.0025  # assumed: needle bearing (HK0608), usual catalogue value
BEARING_R_M = 3.0e-3  # the needles run on the 6 mm pin
STRANDS_P, STRANDS_S = 170.2 / 222.5, 238.3 / 222.5  # data/string_spec.json: 10 and 14 strands
_NONE = np.empty((0, 2))


class CamTrack:
    """Pitch curve of the cam as p(alpha), s(alpha), alpha the direction of the string going into the cam (cam frame).

    draw_force's polyline: points, arc length from the fixed end, tau pointing to the fixed end. A free string leaving
    a circle (q, r) lies along tau(alpha) where cross(p(alpha) - q, tau) + r = 0 (r 0: a point)."""

    def __init__(self, poly: tuple, n: int = 20000):
        p, s, tau = (np.asarray(a, float) for a in poly)
        a = np.unwrap(np.arctan2(tau[:, 1], tau[:, 0]))
        self.sgn = 1.0 if a[-1] > a[0] else -1.0
        sm = 0.5 * (s[1:] + s[:-1])
        x = np.maximum.accumulate(self.sgn * a) + 1e-10 * np.arange(len(a))  # flats: a jump over one grid cell
        g = np.linspace(x[0], x[-1], n + 1)
        sg = np.interp(g, x, sm)
        self.x0, self.h, self.n = float(g[0]), float(g[1] - g[0]), n
        self.s = (sg * 1e-3).tolist()
        self.px = (np.interp(sg, s, p[:, 0]) * 1e-3).tolist()
        self.py = (np.interp(sg, s, p[:, 1]) * 1e-3).tolist()

    def at(self, al: float) -> tuple[float, float, float, bool]:
        u = (self.sgn * al - self.x0) / self.h
        off = u < 0.0 or u > self.n
        u = min(max(u, 0.0), float(self.n))
        i = min(int(u), self.n - 1)
        f = u - i
        s, px, py = self.s, self.px, self.py
        return s[i] + f * (s[i + 1] - s[i]), px[i] + f * (px[i + 1] - px[i]), py[i] + f * (py[i + 1] - py[i]), off

    def tangent(self, qx: float, qy: float, r: float, al: float) -> tuple[float, float, float, float, float, bool]:
        """(alpha, s_wrap, px, py, span, off the track) by Newton from the last alpha."""
        for _ in range(30):
            s, px, py, off = self.at(al)
            tx, ty = math.cos(al), math.sin(al)
            dx, dy = px - qx, py - qy
            sp = dx * tx + dy * ty
            d = (dx * ty - dy * tx + r) / sp
            al -= d
            if abs(d) < 1e-11:
                break
        return al, s, px, py, sp, off


@dataclass
class FreeTipOptions:
    n_primary: int = 8  # pieces of the primary half
    n_cable: int = 8
    n_limb: int = 12
    dt_us: float = 0.25
    zeta: float = ZETA_NOMINAL
    zeta_wave: float = 0.05  # assumed: of the first axial mode of each cord
    limb_eta: float = 0.0206  # loss factor at 320 Hz (losses.eta_loss), assumed
    bearing_mu: float = BEARING_MU
    rail_mu: float = RAIL_MU_NOMINAL
    split_ea: bool = True  # 10-strand primary, 14-strand cable (same series stiffness); False: EA on both
    t_max_ms: float = 9.0
    recover: str = "end"
    end: str = "cam"  # Locked only: 'cam' (the last piece ends on the cam), 'family' (BAL-03's stretch table and BAL-11's
    #                   end: the static family's tangent point as a function of beta; module doc)
    record_us: float = 5.0


@dataclass
class FreeTipResult:
    v_bolt_mps: float
    KE_bolt_J: float
    t_exit_ms: float
    separations: int
    peaks: dict[str, float]
    peaks_t_ms: dict[str, float]
    residual_max_J: float
    E_start_J: float
    history: dict[str, list[float]] = field(default_factory=dict)
    info: dict[str, Any] = field(default_factory=dict)


def _nock_leg(cx: float, cy: float, px: float, py: float, r: float) -> tuple[float, float, float]:
    """model.leg_geometry: arc + leg from the nock circle to a point, and its unit direction."""
    dx, dy = px - cx, py - cy
    d = math.hypot(dx, dy)
    if d <= 1.001 * r:  # a slack string's node inside the arc: no pull (its piece is shorter than its rest length)
        return d, dx / d, dy / d
    th = math.atan2(dy, dx) - math.asin(r / d)
    arc = r * (0.5 * math.pi - th) if r > 0.0 else 0.0
    return math.sqrt(d * d - r * r) + arc, math.cos(th), math.sin(th)


class _Cord:
    """A chain: rest lengths and tension law. Lengths in m."""

    def __init__(self, n: int, rho: float, ea: float, l0: float, free_min: float, zeta_wave: float, tau_mean: float):
        self.n, self.rho, self.ea, self.l0 = n, rho, ea, l0
        a = free_min / (n - 0.5) if n > 1 else l0
        self.a = np.full(n, a)
        self.a[-1] = l0 - (n - 1) * a
        self.m = rho * a if n > 1 else 0.0  # each free node
        self.tau_w = 2.0 * zeta_wave / (math.pi * math.sqrt(ea / rho) / free_min)
        self.tau_m = tau_mean

    def tension(self, ln: np.ndarray, lr: np.ndarray) -> tuple[np.ndarray, float, float]:
        """(tensions >= 0, potential J, dissipated W) from piece lengths and rates."""
        eps = ln / self.a - 1.0
        el = self.ea * eps
        t = el + self.ea * self.tau_w * lr / self.a + self.ea * (self.tau_m - self.tau_w) * float(lr.sum()) / self.l0
        t = np.maximum(t, 0.0)
        pos = np.maximum(el, 0.0)
        return t, float(0.5 * (pos * pos / self.ea * self.a).sum()), float(((t - pos) * lr).sum())


def _chain(start: tuple, vstart: tuple, r0: float, P: np.ndarray, V: np.ndarray, cam: CamTrack, axle: tuple, vax: tuple,
           phi: float, w: float, al: float):
    """Chain from a fixed point or the nock arc to the cam: piece lengths, rates, unit directions (toward the cam),
    contact point from the axle, alpha, free span and wrapped length of the last piece, off-track flag."""
    c, s = math.cos(phi), math.sin(phi)
    n = len(P) + 1
    ln, lr, ex, ey = np.empty(n), np.empty(n), np.empty(n), np.empty(n)
    if n > 1:
        ln[0], ex[0], ey[0] = _nock_leg(start[0], start[1], float(P[0, 0]), float(P[0, 1]), r0)
        lr[0] = ex[0] * (V[0, 0] - vstart[0]) + ey[0] * (V[0, 1] - vstart[1])
        if n > 2:
            d = P[1:] - P[:-1]
            l_ = np.hypot(d[:, 0], d[:, 1])
            ln[1:-1] = l_
            ex[1:-1], ey[1:-1] = d[:, 0] / l_, d[:, 1] / l_
            dv = V[1:] - V[:-1]
            lr[1:-1] = ex[1:-1] * dv[:, 0] + ey[1:-1] * dv[:, 1]
        qx, qy, vqx, vqy, r = float(P[-1, 0]), float(P[-1, 1]), float(V[-1, 0]), float(V[-1, 1]), 0.0
    else:
        (qx, qy), (vqx, vqy), r = start, vstart, r0
    dx, dy = qx - axle[0], qy - axle[1]
    al, sw, px, py, sp, off = cam.tangent(dx * c + dy * s, -dx * s + dy * c, r, al)
    ux, uy = math.cos(al + phi), math.sin(al + phi)
    rx, ry = c * px - s * py, s * px + c * py
    ln[-1] = sp + sw
    if n == 1 and r > 0.0:
        ln[-1] += r * (0.5 * math.pi - math.atan2(uy, ux))
    ex[-1], ey[-1] = ux, uy
    lr[-1] = ux * (vax[0] - w * ry - vqx) + uy * (vax[1] + w * rx - vqy)
    return ln, lr, ex, ey, rx, ry, al, sp, sw, off


def first_alpha(poly: tuple, trk: CamTrack, primary: bool, q: tuple, r: float, axle: tuple, phi: float) -> float:
    """Tangent direction from scratch, by draw_force's own search on the polyline."""
    from px2_twin.sims.draw_force.sim import _primary_wrap, _secondary_wrap

    a, ph = np.array(axle) * 1e3, math.degrees(phi)
    if primary:
        u = _primary_wrap(*poly, q[1] * 1e3, r * 1e3, a, ph, q[0] * 1e3)["u"]
    else:
        u = _secondary_wrap(*poly, np.array(q) * 1e3, a, ph)["u"]
    x = trk.sgn * (math.atan2(-u[1], -u[0]) - phi)
    lo, hi = trk.x0, trk.x0 + trk.h * trk.n
    while x < lo - 1e-3:
        x += 2 * math.pi
    while x > hi + 1e-3:
        x -= 2 * math.pi
    return trk.sgn * x


def _on_chord(cord: _Cord, ch: tuple, start: tuple, r: float, ky: float) -> np.ndarray:
    """Nodes on the straight string (``ch``: the one-piece chain), every piece at the cord's mean strain."""
    ux, uy = float(ch[2][0]), float(ch[3][0])
    arc = r * (0.5 * math.pi - math.atan2(uy, ux)) if r > 0 else 0.0
    d = np.cumsum(cord.a[:-1]) * (float(ch[0][0]) + ky) / cord.l0 - arc - ky
    return np.c_[start[0] - r * uy + d * ux, start[1] + r * ux + d * uy].ravel()


class FreeTip:
    """One side with free tip and cam. ``case``: see ``make_case``. The cords' rest lengths come from the latched state
    on the nut: draw_force's lengths are read as loaded lengths there, as BAL-03 does."""

    def __init__(self, case: dict, ea_n: float, opt: FreeTipOptions):
        self.c, self.o, self.ea = case, opt, float(ea_n)
        fam = self.fam = case["setup"].family
        self.xb, self.nock_ky, self.nock_r = fam.x_brace * 1e-3, fam.kink_y * 1e-3, fam.pin_r * 1e-3
        self.post = (fam.secondary_post[0] * 1e-3, fam.secondary_post[1] * 1e-3)
        self.trk_p, self.trk_s = CamTrack(case["polys"][0]), CamTrack(case["polys"][1])
        mm = case["setup"].mass_model
        self.rho_p = float(mm.v("string_primary_linear_density")) * 1e-3
        self.rho_s = float(mm.v("string_secondary_linear_density")) * 1e-3
        b = fam.bodies
        lim = case["limb"]
        self.ei, self.eal = lim["ei"] * 1e-6, float(lim["ea"])
        self.aoff = (lim["ax_off"][0] * 1e-3, lim["ax_off"][1] * 1e-3)
        s_j = float(lim["s_arr"][0])
        self.nl = opt.n_limb
        self.hl = (lim["lfree"] - s_j) * 1e-3 / self.nl
        self.rho_l = float(mm.v("limb_free_mass_per_side")) * 1e-3 / (lim["lfree"] * 1e-3)
        self.m_ln = self.rho_l * self.hl
        self.th0 = float(lim["th0"])
        self.clamp = (lim["clamp"][0] * 1e-3, lim["clamp"][1] * 1e-3)
        self.sj = s_j * 1e-3
        self.root_th, self.root_m, self.root_dt, self.root_w = lim["root"]
        self.root_u = np.r_[0.0, np.cumsum(0.5 * (self.root_m[1:] + self.root_m[:-1]) * np.diff(self.root_th))]
        self.i_root = self.rho_l * max(self.sj, 5e-3)**3 / 3.0 + 0.5 * self.m_ln * 0.006**2
        # rigid tip body (tip rest + rigid limb tip) in the limb-end frame
        ax, ay = self.aoff
        k_r = float(mm.v("tip_rest_radius_of_gyration")) * 1e-3
        lc = float(mm.v("limb_tip_rigid_length")) * 1e-3
        m_r, m_l = b["tip_rest_kg"], b["limb_tip_rigid_kg"]
        pr = (b["tip_rest_com_m"][0] + ax, b["tip_rest_com_m"][1] + ay)
        pl = (b["limb_tip_rigid_com_m"][0] + ax, b["limb_tip_rigid_com_m"][1] + ay)
        self.m_r, self.pr, self.m_b = m_r, pr, m_r + m_l
        self.pb = ((m_r * pr[0] + m_l * pl[0]) / self.m_b, (m_r * pr[1] + m_l * pl[1]) / self.m_b)
        self.i_b = (m_r * k_r**2 + m_l * lc**2 / 12.0 + m_r * math.dist(pr, self.pb)**2 + m_l * math.dist(pl, self.pb)**2)
        # cords: free spans, and the wrapped cord + last half piece as a ring on the cam (brace values)
        br = fam.pts[0]
        rp = math.dist(br["primary_tangent_xy"], br["axle_xy"]) * 1e-3
        rs = math.dist(br["secondary_tangent_xy"], br["axle_xy"]) * 1e-3
        sp = math.dist(br["primary_tangent_xy"], (fam.x_brace, fam.kink_y)) * 1e-3
        ss = math.dist(br["secondary_tangent_xy"], fam.secondary_post) * 1e-3
        self.free_p = min(math.dist(p["primary_tangent_xy"], (fam.x_brace - s, fam.kink_y))
                          for p, s in zip(fam.pts, fam.s)) * 1e-3 - 6e-3
        self.free_s = min(math.dist(p["secondary_tangent_xy"], fam.secondary_post) for p in fam.pts) * 1e-3 - 4e-3
        n_p, n_s = opt.n_primary, opt.n_cable
        hp = 0.5 * self.free_p / (n_p - 0.5) if n_p > 1 else sp / 3.0  # one piece: a straight bar's share, as BAL-01
        hs = 0.5 * self.free_s / (n_s - 0.5) if n_s > 1 else ss / 3.0
        m_wp, m_ws = self.rho_p * (fam.Lp * 1e-3 - sp + hp), self.rho_s * (fam.Ls * 1e-3 - ss + hs)
        self.m_nock_str = self.rho_p * hp
        ring = m_wp + m_ws
        self.m_c = b["cam_kg"] + ring
        self.rc = (b["cam_com_m"][0] * b["cam_kg"] / self.m_c, b["cam_com_m"][1] * b["cam_kg"] / self.m_c)
        self.i_axle = b["cam_I_axle_kgm2"] + m_wp * rp**2 + m_ws * rs**2
        ratio = float(fam.Ts[0] / fam.Tp[0])
        k0 = self.ea / (fam.Lp + ratio**2 * fam.Ls) * 1e3  # N/m
        mu0 = float(sum(np.asarray(v, float)[0] for v in fam.mu_beta_terms.values())) * 1e-3
        self.tau_m = opt.zeta * math.sqrt(2.0 * mu0 / k0)  # BAL-03's c / k at brace
        self.ea_p = self.ea * (STRANDS_P if opt.split_ea else 1.0)
        self.ea_s = self.ea * (STRANDS_S if opt.split_ea else 1.0)
        lat = case["latched"]
        self._mk_cords(fam.Lp * 1e-3 / (1.0 + lat["Tp"] / self.ea_p), fam.Ls * 1e-3 / (1.0 + lat["Ts"] / self.ea_s))
        self.al: list = [None, None]
        self.f_pin = 0.0
        self.tau_lb = opt.limb_eta / (2 * math.pi * 320.0)
        self.last_free_min = 1.0
        self.off_track = [0, 0]
        self.static_info: dict = {}

    def _mk_cords(self, lp: float, ls: float) -> None:
        o = self.o
        self.cp = _Cord(o.n_primary, self.rho_p, self.ea_p, lp, self.free_p, o.zeta_wave, self.tau_m)
        self.cs = _Cord(o.n_cable, self.rho_s, self.ea_s, ls, self.free_s, o.zeta_wave, self.tau_m)
        self.ip = slice(6, 6 + 2 * (o.n_primary - 1))
        self.is_ = slice(self.ip.stop, self.ip.stop + 2 * (o.n_cable - 1))
        self.il = slice(self.is_.stop, self.is_.stop + 2 * (self.nl - 1))
        self.nq = self.il.stop

    def root(self, th: float) -> tuple:
        """Junction position, its derivative with theta_j, moment and energy of the root at the junction's rotation."""
        g = self.root_th
        i = min(max(int(np.searchsorted(g, th)) - 1, 0), len(g) - 2)
        dg = g[i + 1] - g[i]
        f = (th - g[i]) / dg  # the end slopes go on outside the table
        m = self.root_m[i] + f * (self.root_m[i + 1] - self.root_m[i])
        da, dw = (self.root_dt[i + 1] - self.root_dt[i]) / dg, (self.root_w[i + 1] - self.root_w[i]) / dg
        a, w = self.root_dt[i] + (th - g[i]) * da, self.root_w[i] + (th - g[i]) * dw
        u = self.root_u[i] + 0.5 * (self.root_m[i] + m) * (th - g[i])
        c, s = math.cos(self.th0), math.sin(self.th0)
        return (self.clamp[0] + c * (self.sj - a) - s * w, self.clamp[1] + s * (self.sj - a) + c * w,
                -c * da - s * dw, -s * da + c * dw, m, u)

    def _place(self, q: np.ndarray, kink: tuple | None) -> tuple:
        ky, r = kink if kink is not None else (self.nock_ky, self.nock_r)
        c, s = math.cos(q[4]), math.sin(q[4])
        ra = (c * self.aoff[0] - s * self.aoff[1], s * self.aoff[0] + c * self.aoff[1])
        return ky, r, ra, (float(q[2]) + ra[0], float(q[3]) + ra[1]), (self.xb - float(q[0]) + r, ky)

    def _first(self, cen: tuple, r: float, axle: tuple, phi: float) -> list:
        return [first_alpha(self.c["polys"][0], self.trk_p, True, cen, r, axle, phi),
                first_alpha(self.c["polys"][1], self.trk_s, False, self.post, 0.0, axle, phi)]

    def forces(self, q: np.ndarray, v: np.ndarray, kink: tuple | None = None) -> dict:
        """Every generalised force (not inertia) of the side at a state."""
        ky, r, (rax, ray), axle, cen = self._place(q, kink)
        thj, the, phi = float(q[1]), float(q[4]), float(q[5])
        sd, wj, vxe, vye, we, wc = (float(z) for z in v[:6])
        vax = (vxe - we * ray, vye + we * rax)
        if self.al[0] is None:
            self.al = self._first(cen, r, axle, phi)
        lp = _chain(cen, (-sd, 0.0), r, q[self.ip].reshape(-1, 2), v[self.ip].reshape(-1, 2), self.trk_p, axle, vax,
                    phi, wc, self.al[0])
        ls = _chain(self.post, (0.0, 0.0), 0.0, q[self.is_].reshape(-1, 2), v[self.is_].reshape(-1, 2), self.trk_s, axle,
                    vax, phi, wc, self.al[1])
        self.al = [lp[6], ls[6]]
        lp[0][0] += ky
        tp, up, dp = self.cp.tension(lp[0], lp[1])
        ts, us, ds = self.cs.tension(ls[0], ls[1])
        Q = np.zeros(self.nq)
        Q[0] = -tp[0] * lp[2][0]  # the nock is at xb - s
        for sl, t, ch in ((self.ip, tp, lp), (self.is_, ts, ls)):
            if len(t) > 1:
                fx, fy = t * ch[2], t * ch[3]
                Q[sl] = np.c_[fx[1:] - fx[:-1], fy[1:] - fy[:-1]].ravel()
        fpx, fpy = -tp[-1] * lp[2][-1], -tp[-1] * lp[3][-1]  # on the cam
        fsx, fsy = -ts[-1] * ls[2][-1], -ts[-1] * ls[3][-1]
        Fx, Fy = float(fpx + fsx), float(fpy + fsy)
        Mc = float(lp[4] * fpy - lp[5] * fpx + ls[4] * fsy - ls[5] * fsx)
        # limb
        xj, yj, dxj, dyj, mj, uj = self.root(thj)
        X, W = np.empty((self.nl + 1, 2)), np.empty((self.nl + 1, 2))
        X[0], X[1:-1], X[-1] = (xj, yj), q[self.il].reshape(-1, 2), (q[2], q[3])
        W[0], W[1:-1], W[-1] = (dxj * wj, dyj * wj), v[self.il].reshape(-1, 2), (vxe, vye)
        d, dv = X[1:] - X[:-1], W[1:] - W[:-1]
        le = np.hypot(d[:, 0], d[:, 1])
        ex, ey = d[:, 0] / le, d[:, 1] / le
        ang = np.arctan2(ey, ex)
        om = (ex * dv[:, 1] - ey * dv[:, 0]) / le
        rate = ex * dv[:, 0] + ey * dv[:, 1]
        h = self.hl
        N = self.eal * (le / h - 1.0)
        Nd = self.eal * 1e-6 * rate / h  # small axial loss (time constant 1 us)
        da = np.empty(self.nl + 1)
        dom = np.empty(self.nl + 1)
        da[0], da[1:-1], da[-1] = ang[0] - (self.th0 + thj), ang[1:] - ang[:-1], the - ang[-1]
        dom[0], dom[1:-1], dom[-1] = om[0] - wj, om[1:] - om[:-1], we - om[-1]
        kb = np.full(self.nl + 1, self.ei / h)
        kb[0] = kb[-1] = 2.0 * self.ei / h
        Me = kb * da
        Md = kb * self.tau_lb * dom
        Mt = Me + Md
        tq = (Mt[1:] - Mt[:-1]) / le  # torque on each piece, as a couple at its ends
        Nt = N + Nd
        fx, fy = Nt * ex + tq * ey, Nt * ey - tq * ex  # on the piece's first end; its second end gets the opposite
        FL = np.zeros((self.nl + 1, 2))
        FL[:-1, 0] += fx
        FL[:-1, 1] += fy
        FL[1:, 0] -= fx
        FL[1:, 1] -= fy
        Q[self.il] = FL[1:-1].ravel()
        Q[1] = Mt[0] - mj + FL[0, 0] * dxj + FL[0, 1] * dyj
        ulimb = float(0.5 * (N * (le - h)).sum() + 0.5 * (Me * da).sum()) + uj
        w_rel = wc - we
        mbr = -self.o.bearing_mu * BEARING_R_M * self.f_pin * math.tanh(w_rel / 5.0)  # on the cam
        ploss = float((Nd * rate).sum() + (Md * dom).sum()) + dp + ds - mbr * w_rel
        Q[2] = FL[-1, 0] + Fx
        Q[3] = FL[-1, 1] + Fy
        Q[4] = -Mt[-1] + rax * Fy - ray * Fx - mbr
        Q[5] = Mc + mbr
        self.last_free_min = min(self.last_free_min, lp[7], ls[7])
        self.off_track[0] += int(lp[9])
        self.off_track[1] += int(ls[9])
        return dict(Q=Q, tp=tp, ts=ts, U=up + us + ulimb, Ulimb=ulimb, ploss=ploss, F=(Fx, Fy), ra=(rax, ray), root_M=mj,
                    wrap=(lp[8], ls[8]), span=(lp[7], ls[7]), P=float(-N[0]))

    def accel(self, q: np.ndarray, v: np.ndarray, m_half: float, fr: float, contact: bool) -> tuple[np.ndarray, dict]:
        f = self.forces(q, v)
        Q = f["Q"]
        a = np.empty(self.nq)
        a[0] = (Q[0] + 0.5 * fr) / (self.m_nock_str + (m_half if contact else 0.0))
        a[1] = Q[1] / self.i_root
        if self.cp.n > 1:
            a[self.ip] = Q[self.ip] / self.cp.m
        if self.cs.n > 1:
            a[self.is_] = Q[self.is_] / self.cs.m
        a[self.il] = Q[self.il] / self.m_ln
        the, phi, we, wc = float(q[4]), float(q[5]), float(v[4]), float(v[5])
        c, s = math.cos(the), math.sin(the)
        bx, by = c * self.pb[0] - s * self.pb[1], s * self.pb[0] + c * self.pb[1]
        rax, ray = f["ra"]
        cc, sc = math.cos(phi), math.sin(phi)
        gx, gy = cc * self.rc[0] - sc * self.rc[1], sc * self.rc[0] + cc * self.rc[1]
        mb, mc, me = self.m_b, self.m_c, 0.5 * self.m_ln
        mt = me + mb + mc
        m02, m12 = -mb * by - mc * ray, mb * bx + mc * rax
        m03, m13, m23 = -mc * gy, mc * gx, mc * (rax * gx + ray * gy)
        M = np.array([[mt, 0.0, m02, m03], [0.0, mt, m12, m13],
                      [m02, m12, self.i_b + mb * (bx * bx + by * by) + mc * (rax * rax + ray * ray), m23],
                      [m03, m13, m23, self.i_axle]])
        w2, g2 = we * we, wc * wc
        abx, aby = -w2 * bx, -w2 * by  # accelerations of the CoMs with zero second derivatives
        acx, acy = -w2 * rax - g2 * gx, -w2 * ray - g2 * gy
        a4 = np.linalg.solve(M, np.array([
            Q[2] - mb * abx - mc * acx, Q[3] - mb * aby - mc * acy,
            Q[4] - mb * (bx * aby - by * abx) - mc * (rax * acy - ray * acx), Q[5] - mc * (gx * acy - gy * acx)]))
        a[2:6] = a4
        ax, ay, alp, alc = (float(z) for z in a4)
        f["pin"] = (f["F"][0] - mc * (ax - alp * ray - alc * gy + acx), f["F"][1] - mc * (ay + alp * rax + alc * gx + acy))
        prx, pry = c * self.pr[0] - s * self.pr[1], s * self.pr[0] + c * self.pr[1]
        f["clamp"] = (f["pin"][0] - self.m_r * (ax - alp * pry - w2 * prx), f["pin"][1] - self.m_r * (ay + alp * prx - w2 * pry))
        vv = v[2:6]
        f["KE"] = (0.5 * float(vv @ M @ vv) + 0.5 * self.i_root * float(v[1])**2 + 0.5 * self.m_nock_str * float(v[0])**2
                   + 0.5 * self.m_ln * float(v[self.il] @ v[self.il]) + 0.5 * self.cp.m * float(v[self.ip] @ v[self.ip])
                   + 0.5 * self.cs.m * float(v[self.is_] @ v[self.is_]))
        return a, f

    def static(self, s_mm: float, kink_mm: tuple | None, guess: dict, nock_free: bool = False) -> np.ndarray:
        """Equilibrium with the nock held at draw s, or free (brace). guess: a draw_force point (axle, phi, tip, limb)."""
        from scipy.optimize import least_squares

        kink = None if kink_mm is None else (kink_mm[0] * 1e-3, kink_mm[1] * 1e-3)
        q = self._guess(s_mm, guess)
        sub = object.__new__(FreeTip)  # the same side with one-piece cords: at rest a chain is straight
        sub.__dict__.update(self.__dict__)
        sub.o = replace(self.o, n_primary=1, n_cable=1)
        sub._mk_cords(self.cp.l0, self.cs.l0)
        sub.al = [None, None]
        idx = np.arange(0 if nock_free else 1, sub.nq)
        z0 = np.r_[q[:6], q[self.il]]
        scl = np.ones(sub.nq)
        scl[[1, 4, 5]] = 0.01  # moments in N per cm
        xs = np.full(sub.nq, 1e-3)
        xs[[1, 4, 5]] = 1e-2
        zero = np.zeros(sub.nq)

        def full(z):
            y = z0.copy()
            y[idx] = z * xs[idx]
            return y

        worst = math.inf
        for dphi in (0.0, -0.01, 0.01, -0.02):  # a guess with a slack cord can run to the unstrung bow: turn the cam a little
            z0[5] = q[5] + dphi
            sub.al = [None, None]
            try:
                r = least_squares(lambda z: (sub.forces(full(z), zero, kink)["Q"] / scl)[idx], z0[idx] / xs[idx],
                                  x_scale="jac", xtol=1e-14, ftol=1e-14, gtol=1e-12, max_nfev=400)
            except ValueError:  # no tangent
                continue
            z = full(r.x)
            st = sub.forces(z, zero, kink)
            worst = float(np.abs(r.fun).max())
            if worst <= 0.05 and st["tp"][0] > 0.0 and st["ts"][0] > 0.0:
                break
        else:
            raise ValueError(f"static state not found: worst residual {worst:.3g} N, or a slack cord")
        q[:6], q[self.il] = z[:6], z[6:]
        self.static_info = dict(Tp=float(st["tp"][0]), Ts=float(st["ts"][0]), U_J=2 * st["U"], Ulimb_J=2 * st["Ulimb"],
                                hook_N=float(-2 * st["Q"][0]), root_M_Nm=float(st["root_M"]), P_N=st["P"], res_N=worst)
        ky, rk, _, axle, cen = self._place(q, kink)
        self.al = [None, None]
        al = self._first(cen, rk, axle, q[5])
        for sl, cord, trk, a0, start, r0, k in ((self.ip, self.cp, self.trk_p, al[0], cen, rk, ky),
                                                (self.is_, self.cs, self.trk_s, al[1], self.post, 0.0, 0.0)):
            ch = _chain(start, (0, 0), r0, _NONE, _NONE, trk, axle, (0, 0), float(q[5]), 0.0, a0)
            q[sl] = _on_chord(cord, ch, start, r0, k)
        return q

    def _guess(self, s_mm: float, p: dict) -> np.ndarray:
        q = np.zeros(self.nq)
        th = math.radians(p["tip_deg"])
        c, s = math.cos(th), math.sin(th)
        ax = np.array(p["axle_xy"], float) * 1e-3
        q[0] = s_mm * 1e-3
        q[2:4] = ax - np.array([c * self.aoff[0] - s * self.aoff[1], s * self.aoff[0] + c * self.aoff[1]])
        q[4], q[5] = th, math.radians(p["phi_deg"])
        limb = np.array(p["limb_xy"], float)[-31:] * 1e-3
        u, ui = np.linspace(0, 1, len(limb)), np.linspace(0, 1, self.nl + 1)
        q[self.il] = np.c_[np.interp(ui, u, limb[:, 0]), np.interp(ui, u, limb[:, 1])][1:-1].ravel()
        q[1] = math.atan2(limb[2, 1] - limb[0, 1], limb[2, 0] - limb[0, 0]) - self.th0
        return q


def make_case(setup: Any, design: Any, cad: Any, polys: tuple, probe: Any, x_l: float, e_shot: float,
              nut_kink: tuple[float, float]) -> dict:
    """Inputs of ``FreeTip`` from a build's family setup: the limb (EI, EA, grip) and its root law from draw_force's
    own table, and the latched state on the nut (``probe``: draw_force's point there)."""
    from px2_twin.sims.shot_dynamics.past_brace import _shooter

    _, lim = _shooter(design, cad)
    lim = {k: v for k, v in lim.items() if k != "root_diag"}
    p = probe.model_dump() if hasattr(probe, "model_dump") else dict(probe)
    if lim["crown"]:
        from px2_twin.sims.draw_force.root_table import get_table
        from px2_twin.sims.draw_force.sim import twin_root_option

        tab = get_table(twin_root_option(), lim["ei"], design.limbs_strings.limb_thickness_mm)
        rows = [(r[2], float(m) * 1e-3, r[0] * 1e-3, r[1] * 1e-3) for m in np.arange(-130e3, 0.0, 4e3)
                if (r := tab.eval(float(m), 0.0, 300.0)) is not None]
        lim["root"] = tuple(np.array(sorted(rows)).T)
    else:  # rigid clamp: a very stiff hinge
        g = np.array([-1.0, 0.0, 1.0])
        lim["root"] = (g, 2e4 * g, 0.0 * g, 0.0 * g)
    return dict(setup=setup, design=design, cad=cad, polys=polys, limb=lim, latched=dict(Tp=p["Tp_N"], Ts=p["Ts_N"]),
                probe=p, x_l=float(x_l), e_shot=float(e_shot), nut_kink=nut_kink)


class Locked:
    """The same chain, cam contact and nock with the tip and cam held on the static path (module doc)."""

    def __init__(self, case: dict, fields: Any, opt: FreeTipOptions):
        from px2_twin.sims.shot_dynamics.losses import string_tables

        self.f, self.o = fields, opt
        fam = self.fam = case["setup"].family
        self.xb, self.nock_ky, self.nock_r = fam.x_brace * 1e-3, fam.kink_y * 1e-3, fam.pin_r * 1e-3
        self.trk = CamTrack(case["polys"][0])
        n = opt.n_primary
        self.b0 = fields.beta_at_energy(case["e_shot"]) * 1e-3
        self.s0 = (fam.x_brace - case["x_l"]) * 1e-3
        row, ix = fields.bow(self.b0 * 1e3), fields.ix
        ax, ph = (row[ix["axx"]] * 1e-3, row[ix["axy"]] * 1e-3), math.radians(row[ix["phi"]])
        cen = (self.xb - self.s0 + self.nock_r, self.nock_ky)
        self.al = first_alpha(case["polys"][0], self.trk, True, cen, self.nock_r, ax, ph)
        ch = _chain(cen, (0, 0), self.nock_r, _NONE, _NONE, self.trk, ax, (0, 0), ph, 0.0, self.al)
        st = string_tables(case["setup"], fields, n, ch[7] * 1e3)
        self.mu_add = (st.beta, st.mu_add_g)
        self.m_nock_str = 0.5 * st.m_nock_kg
        free = min(math.dist(p["primary_tangent_xy"], (fam.x_brace - s, fam.kink_y)) for p, s in zip(fam.pts, fam.s))
        self.cord = _Cord(n, st.rho_kgm, fields.ea, fam.Lp * 1e-3, free * 1e-3 - 6e-3, opt.zeta_wave, 0.0)
        self.nq = 2 + 2 * (n - 1)
        self.ip = slice(2, self.nq)
        self.q0 = np.r_[self.s0, self.b0, _on_chord(self.cord, ch, cen, self.nock_r, self.nock_ky)]
        if opt.end == "family":
            b, xu = st.beta, np.asarray(fields.tab.xu)
            cols = []
            for j in (0, 1):  # as simulate_losses: past brace on the fitted slope
                c = np.interp(xu, b, st.B[:, j])
                c[xu < b[0]] = st.B[0, j] + st.dB[0, j] * (xu[xu < b[0]] - b[0])
                cols.append(c)
            mu = np.interp(xu, b, st.mu_add_g)
            h = fields.tab.h
            self.fam_cols = (float(xu[0]), h, [c.tolist() for c in (*cols, *(np.gradient(c, h) for c in cols), mu, np.gradient(mu, h))])
            self.m_p = st.m_particle_kg
            if n > 1:
                b0 = self._fam(self.b0 * 1e3)
                a = np.array([fam.x_brace * 1e-3 - self.s0, self.nock_ky])
                u = np.arange(1, n)[:, None] / n
                self.q0 = np.r_[self.s0, self.b0, (a + u * (np.array(b0[:2]) * 1e-3 - a)).ravel()]

    def _fam(self, b: float) -> list[float]:
        x0, h, cols = self.fam_cols
        u = (b - x0) / h
        i = min(max(int(u), 0), len(cols[0]) - 2)
        return [c[i] + (u - i) * (c[i + 1] - c[i]) for c in cols]

    def accel(self, q, v, m_half, fr, contact):
        f, ix, co = self.f, self.f.ix, self.cord
        b, bd, s, sd = float(q[1]) * 1e3, float(v[1]), float(q[0]), float(v[0])
        row = f.bow(b)
        d2r = math.pi / 180.0
        ax, phi = (row[ix["axx"]] * 1e-3, row[ix["axy"]] * 1e-3), row[ix["phi"]] * d2r
        jx, jy, jp = row[ix["vaxx"]], row[ix["vaxy"]], row[ix["vphi"]] * d2r * 1e3
        fam_end = self.o.end == "family"
        if fam_end:
            delta, gx, gb = f.poly.eval3(b, s * 1e3)  # mm, per mm
            delta *= 1e-3
            dd = gx * sd + gb * bd
            if co.n > 1:
                bx, by, dbx, dby, mua, dmua = self._fam(b)
                X = np.vstack([(self.xb - s, self.nock_ky), q[self.ip].reshape(-1, 2), (bx * 1e-3, by * 1e-3)])
                W = np.vstack([(-sd, 0.0), v[self.ip].reshape(-1, 2), (dbx * bd, dby * bd)])
                d, dv = X[1:] - X[:-1], W[1:] - W[:-1]
                ln = np.hypot(d[:, 0], d[:, 1])
                ex, ey = d[:, 0] / ln, d[:, 1] / ln
                lr = ex * dv[:, 0] + ey * dv[:, 1]
                cd = X[-1] - X[0]
                lc = math.hypot(*cd)
                cx_, cy_ = cd[0] / lc, cd[1] / lc
                delta += float(ln.sum()) - lc
                dd += float(lr.sum()) - (cx_ * (W[-1, 0] - W[0, 0]) + cy_ * (W[-1, 1] - W[0, 1]))
        else:
            cen = (self.xb - s + self.nock_r, self.nock_ky)
            ch = _chain(cen, (-sd, 0.0), self.nock_r, q[self.ip].reshape(-1, 2), v[self.ip].reshape(-1, 2), self.trk, ax,
                        (jx * bd, jy * bd), phi, jp * bd, self.al)
            ln, lr, ex, ey, rx, ry, self.al = ch[:7]
            ln[0] += self.nock_ky
            delta, dd = float(ln.sum()) - co.l0, float(lr.sum())
        tp, k, mu = row[ix["tp"]], row[ix["k"]] * 1e3, row[ix["mu"]] * 1e-3
        duc, dtp, dk = row[ix["dUc"]], row[ix["dtp"]] * 1e3, row[ix["dk"]] * 1e6
        te, uc = tp + k * delta, row[ix["Uc"]]
        if te > 0.0:
            tm = max(te + self.o.zeta * math.sqrt(2.0 * k * mu) * dd, 0.0)
            um = 0.5 * uc + tp * delta + 0.5 * k * delta**2
            fb = -0.5 * duc - dtp * delta - 0.5 * dk * delta**2
        else:
            tm, um = 0.0, 0.5 * uc - 0.5 * tp**2 / k
            fb = -0.5 * duc + tp * dtp / k - 0.5 * tp**2 * dk / k**2
        ploss = (tm - max(te, 0.0)) * dd
        t = np.full(co.n, tm)
        ke_p = 0.0
        a = np.empty(self.nq)
        if co.n > 1:
            if fam_end:
                ks = co.n * co.ea / lc
                dl_, cs_ = ln - ln.mean(), self.o.zeta * 2.0 * math.sqrt(ks * self.m_p)
                dev, er = ks * dl_, cs_ * (lr - lr.mean())
                um += 0.5 * ks * float((dl_ * dl_).sum())
                m_node = self.m_p
            else:
                dev = co.ea * (ln / co.a - float(ln.sum()) / co.l0)
                er = co.ea * co.tau_w * (lr / co.a - dd / co.l0)
                um += 0.5 * float((dev * dev / co.ea * co.a).sum())
                m_node = co.m
            t = tm + dev + er
            ploss += float((er * lr).sum())
            fx, fy = t * ex, t * ey
            a[self.ip] = (np.c_[fx[1:] - fx[:-1], fy[1:] - fy[:-1]] / m_node).ravel()
            ke_p = 0.5 * m_node * float(v[self.ip] @ v[self.ip])
            bg, mg = self.mu_add
            mb, dmu = mu + float(np.interp(b, bg, mg)) * 1e-3, row[ix["dmu"]]
            if fam_end:
                mb, dmu = mu + mua * 1e-3, row[ix["dmu"]] + dmua
            elif 0.0 < b < bg[-1]:
                j = int(np.searchsorted(bg, b))
                dmu += (mg[j] - mg[j - 1]) / (bg[j] - bg[j - 1])
            ms, dms = self.m_nock_str, 0.0
        else:  # one piece: BAL-03's own nock mass
            mb, dmu = mu, row[ix["dmu"]]
            g, dg = f.tab_s.at(abs(s * 1e3))
            ms, dms = 0.5e-3 * g, 0.5 * (dg if s >= 0 else -dg)
        t_end = float(t[-1])
        if fam_end:
            fs, fc = tm * gx, tm * gb
            if co.n > 1:  # the chain's pull at its ends in place of the chord's
                fs += t[0] * ex[0] - tm * cx_
                fc += (t_end * ex[-1] - tm * cx_) * dbx + (t_end * ey[-1] - tm * cy_) * dby
            ux, uy = -row[ix["upx"]], -row[ix["upy"]]
        else:
            fs = float(t[0]) * ex[0]
            fc = t_end * (ex[-1] * (jx - jp * ry) + ey[-1] * (jy + jp * rx))  # path length per beta at the cam
            ux, uy = -ex[-1], -ey[-1]
        a[0] = (-fs + 0.5 * fr - 0.5 * dms * sd * sd) / (ms + (m_half if contact else 0.0))
        a[1] = (fb - fc - 0.25 * dmu * bd * bd) / (0.5 * mb)
        # internal loads: BAL-03's Newton-Euler on the cam and the tip rest
        bdd, b2 = float(a[1]), bd * bd * 1e3
        aax, aay = jx * bdd + row[ix["aaxx"]] * b2, jy * bdd + row[ix["aaxy"]] * b2
        alc = (row[ix["vphi"]] * bdd + row[ix["aphi"]] * b2) * d2r * 1e3
        bod = self.fam.bodies
        mc, (cx, cy) = bod["cam_kg"], bod["cam_com_m"]
        gx, gy = math.cos(phi) * cx - math.sin(phi) * cy, math.sin(phi) * cx + math.cos(phi) * cy
        tc = tm if self.o.recover == "mean" else t_end
        ts = (bod["cam_I_axle_kgm2"] * alc + mc * (gx * aay - gy * aax) - tc * row[ix["dp"]] * 1e-3) / (row[ix["ds"]] * 1e-3)
        Fx, Fy = tc * ux + ts * row[ix["usx"]], tc * uy + ts * row[ix["usy"]]
        w = jp * bd
        pin = (Fx - mc * (aax - alc * gy - w * w * gx), Fy - mc * (aay + alc * gx - w * w * gy))
        th = row[ix["tip"]] * d2r
        wt, alt = row[ix["vtip"]] * d2r * 1e3 * bd, (row[ix["vtip"]] * bdd + row[ix["atip"]] * b2) * d2r * 1e3
        m_r, (crx, cry) = bod["tip_rest_kg"], bod["tip_rest_com_m"]
        qx, qy = math.cos(th) * crx - math.sin(th) * cry, math.sin(th) * crx + math.cos(th) * cry
        cl = (pin[0] - m_r * (aax - alt * qy - wt * wt * qx), pin[1] - m_r * (aay + alt * qx - wt * wt * qy))
        ke = 0.25 * mb * bd * bd + 0.5 * ms * sd * sd + ke_p
        return a, dict(tp=t, ts=np.array([ts]), U=um, KE=ke, ploss=ploss, pin=pin, clamp=cl, Tm=tm, ms=ms)


def run(m: Any, q: np.ndarray, m_bolt_g: float) -> FreeTipResult:
    """Integrate one shot (RK4, fixed step) from rest at ``q`` to ``t_max_ms``; the bolt leaves as in BAL-03. Energies
    are for both sides. Residual: kinetic + potential + losses against the start."""
    o = m.o
    mb = m_bolt_g * 1e-3
    dt = o.dt_us * 1e-6
    f_fr = o.rail_mu * mb * G_ACC
    q, v = q.copy(), np.zeros(m.nq)
    contact, n_sep, t_sep = mb > 0.0, 0, 0.0
    vb, xb = 0.0, float(q[0])
    loss, e0, res = 0.0, None, 0.0
    pk: dict[str, float] = {}
    pt: dict[str, float] = {}
    free = isinstance(m, FreeTip)
    names = ("t_ms", "s_mm", "v_mps", "Tp_cam", "Tp_nock", "Ts_cam", "Ts_knob", "pin", "clamp", "x_e", "y_e", "th_e_deg",
             "phi_deg", "residual_J")
    hist: dict[str, list[float]] = {k: [] for k in names}
    rec = max(1, int(round(o.record_us / o.dt_us)))

    def fr_of(sd: float, on: bool) -> float:
        return 0.0 if not on else (f_fr if sd < 0.0 else (-f_fr if sd > 0.0 else 0.0))

    for step in range(int(round(o.t_max_ms * 1e-3 / dt)) + 1):
        t = step * dt
        fr = fr_of(float(v[0]), contact)
        k1, f = m.accel(q, v, 0.5 * mb, fr, contact)
        if contact and step > 0 and k1[0] > f_fr / mb + 1e-9:
            contact, n_sep, t_sep, fr = False, n_sep + 1, t, 0.0
            xb, vb = float(q[0]), float(v[0])
            k1, f = m.accel(q, v, 0.5 * mb, 0.0, False)
        pin = math.hypot(*f["pin"])
        if free:
            m.f_pin = pin
        tp, ts = f["tp"], f["ts"]
        val = {"Tp": float(tp.max()), "Tp_cam": float(tp[-1]), "Tp_nock": float(tp[0]), "Tp_mean": f.get("Tm", float(tp.mean())),
               "Ts": float(ts.max()), "Ts_cam": float(ts[-1]), "Ts_knob": float(ts[0]), "pin": pin,
               "clamp": math.hypot(*f["clamp"])}
        for k, x in val.items():
            if x > pk.get(k, 0.0):
                pk[k], pt[k] = x, t * 1e3
        if step % rec == 0:
            e = 2.0 * (f["U"] + f["KE"]) + 0.5 * mb * (float(v[0]) if contact else vb)**2 + loss
            e0 = e if e0 is None else e0
            res = max(res, abs(e - e0))
            tail = (q[2] * 1e3, q[3] * 1e3, math.degrees(q[4]), math.degrees(q[5])) if free else (0.0, 0.0, 0.0, q[1] * 1e3)
            for k, x in zip(names, (t * 1e3, q[0] * 1e3, -v[0], val["Tp_cam"], val["Tp_nock"], val["Ts_cam"], val["Ts_knob"],
                                    pin, val["clamp"], *tail, e - e0)):
                hist[k].append(float(x))
        v2 = v + 0.5 * dt * k1
        k2, f2 = m.accel(q + 0.5 * dt * v, v2, 0.5 * mb, fr, contact)
        v3 = v + 0.5 * dt * k2
        k3, f3 = m.accel(q + 0.5 * dt * v2, v3, 0.5 * mb, fr, contact)
        v4 = v + dt * k3
        k4, f4 = m.accel(q + dt * v3, v4, 0.5 * mb, fr, contact)
        loss += dt / 6.0 * sum(w * (2.0 * g["ploss"] - fr * float(u[0])) for w, g, u in
                               ((1, f, v), (2, f2, v2), (2, f3, v3), (1, f4, v4)))
        q = q + dt / 6.0 * (v + 2 * v2 + 2 * v3 + v4)
        v = v + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        if not math.isfinite(float(v[0])) or abs(float(v[0])) > 1e4:
            raise FloatingPointError(f"unstable at {t * 1e3:.3f} ms: step {o.dt_us} us too long, or pieces so short that a slack "
                                     "node falls on the nock arc (32 pieces of 4.1 mm do, 24 of 5.6 mm do not)")
        if not contact and mb > 0.0:
            if vb < 0.0:
                vn = min(0.0, vb + f_fr / mb * dt)
                loss += 0.5 * mb * (vb * vb - vn * vn)
                xb += 0.5 * (vb + vn) * dt
                vb = vn
            if q[0] < xb:  # re-contact, momentum kept
                ms = 2.0 * f.get("ms", m.m_nock_str)
                vn = (ms * float(v[0]) + mb * vb) / (ms + mb)
                loss += 0.5 * ms * float(v[0])**2 + 0.5 * mb * vb * vb - 0.5 * (ms + mb) * vn * vn
                v[0], q[0] = vn, xb
                contact = True
    ve = -(float(v[0]) if contact else vb)
    info = dict(last_free_min_mm=m.last_free_min * 1e3, off_track=list(m.off_track)) if free else {}
    return FreeTipResult(v_bolt_mps=ve, KE_bolt_J=0.5 * mb * ve * ve, t_exit_ms=t_sep * 1e3, separations=n_sep, peaks=pk,
                         peaks_t_ms=pt, residual_max_J=res, E_start_J=float(e0 or 0.0), history=hist, info=info)


def shoot(case: dict, ea_n: float, m_bolt_g: float, opt: FreeTipOptions) -> FreeTipResult:
    """One free-tip shot of a case: static state on the nut, release onto the nock, run."""
    m = FreeTip(case, ea_n, opt)
    q = m.static(case["setup"].family.x_brace - case["x_l"], case["nut_kink"], case["probe"])
    r = run(m, q, m_bolt_g)
    r.info["latched"] = dict(m.static_info)
    return r


def shoot_locked(case: dict, fields: Any, m_bolt_g: float, opt: FreeTipOptions) -> FreeTipResult:
    """One shot of the chain with tip and cam on the static path."""
    m = Locked(case, fields, opt)
    return run(m, m.q0, m_bolt_g)
