"""Elastic-string system behind the BAL-02 launch model: fields, the bow-response closure and a
two-degree-of-freedom reference solution.

Why this file exists (audit BAL-02.1, finding 1): the first closure of the energy balance (a
decoupling rule with an order-one constant kappa) switched off for bolts from 250 gr up and did
not follow a solution of the system it stood for. It is replaced by the response of the bow, on
its elastic string, to the string demand of the rigid path (``bow_response``), and that closure is
compared here with a direct solution of the same idealised system (``reference_2dof``).

Idealised system (both sides of the bow together, plan view, frame B):

- Nock at draw s (mm, 0 at brace, + rearward). String the nock asks for, per half:
  G(s) = integral_0^s sigma ds', sigma = H / (2 Tp) = sin of the string angle at the nock (draw_force).
  G is even in s and sigma odd: past brace the string pulls the nock back.
- Bow: one coordinate beta (mm) = string paid out per half. On the rigid path beta = G(s).
  Limbs and cams stay on draw_force's static family: U(beta), with dU/dbeta = 2 Tp(beta) (checked in
  the tests), kinetic energy 1/2 mu(beta) beta_dot^2, mu = [m(s) - m_string_primary(s)] / sigma^2
  from BAL-01's virtual masses. beta < 0 is the bow past brace (Tp extrapolated linearly, mu kept).
- String: each half a spring k = EA / (Lp + (Ts/Tp)^2 Ls) (primary half in series with the cable
  through the cam ratio; limb held; ratio taken at brace), stretch delta = G(s) - beta about the static length, tension
  T = Tp(beta) + k delta (+ c delta_dot), never negative.
  Potential V = U(beta) + 2 Tp(beta) delta + k delta^2: its minimum over delta = 0 is draw_force's
  family, so the energy at the latch is draw_force's and EA -> infinity is the rigid string.
- Nock mass = BAL-01's primary-string term (0.46 g at brace); the bolt rides on the nock while the
  string pushes it and leaves when it would be pulled back.

Left out, as in the rest of BAL-02: limb modes, limb hysteresis, friction, the third direction, and
the second-order change of sigma with the bow's position at a given nock position.
Units inside: mm, N, g -> SI on the fly (kg, m, s). Everything is simulated on assumed inputs.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

MU_FIT_FROM_MM = 3.5  # below this draw the bow's referred mass is a 0/0 of two derivatives: mu is held
STRING_TERM = "string_primary"


class _Table:
    """Uniform-grid linear interpolation of several columns at once (plain floats, fast in a loop)."""

    def __init__(self, x: np.ndarray, cols: list[np.ndarray], n: int):
        self.x0 = float(x[0])
        self.x1 = float(x[-1])
        self.h = (self.x1 - self.x0) / n
        xu = np.linspace(self.x0, self.x1, n + 1)
        self.cols = [np.interp(xu, x, c).tolist() for c in cols]
        self.n = n

    def at(self, x: float) -> list[float]:
        u = (x - self.x0) / self.h
        if u <= 0.0:
            return [c[0] for c in self.cols]
        if u >= self.n:
            return [c[-1] for c in self.cols]
        i = int(u)
        f = u - i
        return [c[i] + f * (c[i + 1] - c[i]) for c in self.cols]


class ElasticFields:
    """Everything the elastic-string system needs, built from a ShotPath (draw_force + BAL-01)."""

    def __init__(self, path: Any):
        s = np.r_[0.0, path.s]
        sig = np.r_[0.0, path.H / (2.0 * path.Tp)]
        tp = np.r_[path.Tp_brace, path.Tp]
        ts = np.r_[path.Ts_brace, path.Ts]
        u = np.r_[path.U_brace, path.U]
        g = np.r_[0.0, np.cumsum(0.5 * (sig[1:] + sig[:-1]) * np.diff(s))]
        m_str = np.r_[path.terms[STRING_TERM][0], path.terms[STRING_TERM]]
        m_tot = np.r_[path.m[0], path.m]  # rigid-path mass at the nock; brace value = first solved point (BAL-01 m_0)
        bow_terms = {k: np.r_[0.0, v] for k, v in path.terms.items() if k != STRING_TERM}
        m_bow = sum(bow_terms.values())
        ok = s >= MU_FIT_FROM_MM
        i0 = int(np.argmax(ok))
        with np.errstate(divide="ignore", invalid="ignore"):
            mu = np.where(ok, m_bow / sig**2, np.nan)
            share = {k: np.where(ok, v / np.where(m_bow > 0, m_bow, 1.0), np.nan) for k, v in bow_terms.items()}
        mu[:i0] = mu[i0]
        for k in share:
            share[k][:i0] = share[k][i0]
        # one spring length for the whole shot: the value at brace, where the bow is stopped (it varies by 2 %
        # along the draw, 482 to 493 mm on the frozen build, far inside the EA band)
        leff = np.full_like(s, path.Lp + (ts[0] / tp[0]) ** 2 * path.Ls)
        self.s, self.sig, self.G, self.Tp, self.U, self.mu, self.leff = s, sig, g, tp, u, mu, leff
        self.m_str, self.m_tot, self.share = m_str, m_tot, share
        self.U_brace = float(path.U_brace)
        self.massless = bool(np.all(m_bow <= 0.0))
        self.s_max = float(s[-1])
        # derivatives along the path
        self.dmu_dbeta = np.gradient(mu, g)
        self.dmu_dbeta[: i0 + 1] = 0.0
        self.dtp_dbeta = np.gradient(tp, g)
        self.dleff_dbeta = np.gradient(leff, g)
        self.dmstr_ds = np.gradient(m_str, s)
        self.dmstr_ds[:2] = 0.0
        n = max(2000, int(round(self.s_max / 0.05)))
        # by nock position
        self.by_s = _Table(s, [sig, g, m_str, self.dmstr_ds, m_tot, u, mu, self.dmu_dbeta, leff, tp, self.dtp_dbeta, path_h(path)], n)
        # by bow coordinate, extended past brace
        b_lo = -0.25 * float(g[-1])
        slope = float(self.dtp_dbeta[0])
        gb = np.r_[b_lo, g]
        tp_b = np.r_[tp[0] + slope * b_lo, tp]
        # bow potential for the reference solution: U_c = U_brace + integral 2 Tp dbeta, so that force and
        # potential agree exactly (draw_force's own U differs from it by its work-energy residual)
        u_c = u[0] + np.r_[0.0, np.cumsum((tp[1:] + tp[:-1]) * np.diff(g))] * 1e-3
        self.U_c = u_c
        u_b = np.r_[u[0] + 2.0 * tp[0] * b_lo * 1e-3 + slope * b_lo**2 * 1e-3, u_c]
        ext = lambda a: np.r_[a[0], a]  # noqa: E731
        # beta ~ s^2 near brace: a fine uniform table (about 1e-3 mm) resolves the brace region
        self.by_b = _Table(gb, [tp_b, np.r_[slope, self.dtp_dbeta], ext(mu), np.r_[0.0, self.dmu_dbeta], ext(leff),
                                np.r_[0.0, self.dleff_dbeta], u_b], 40 * n)
        # make the tabulated G and U the exact integrals of the tabulated sigma and 2 Tp (piecewise linear), so that
        # the reference solution's forces derive from its potential to rounding (G is quadratic near brace)
        ts_, tb_ = self.by_s, self.by_b
        sg = np.asarray(ts_.cols[0])
        ts_.cols[1] = np.r_[0.0, np.cumsum(0.5 * (sg[1:] + sg[:-1]) * ts_.h)].tolist()
        tpc = np.asarray(tb_.cols[0])
        uc = np.r_[0.0, np.cumsum((tpc[1:] + tpc[:-1]) * tb_.h)] * 1e-3
        uc += u[0] - float(np.interp(0.0, np.linspace(tb_.x0, tb_.x1, tb_.n + 1), uc))
        tb_.cols[6] = uc.tolist()

    def s_of_g(self, g: float) -> float:
        return float(np.interp(g, self.G, self.s))


def path_h(path: Any) -> np.ndarray:
    return np.r_[0.0, path.H]


def _sym(tab: _Table, s: float) -> list[float]:
    """Fields by nock position, mirrored past brace (sigma and dm/ds odd, the rest even)."""
    if s >= 0.0:
        return tab.at(s)
    r = tab.at(-s)
    r[0] = -r[0]
    r[3] = -r[3]
    return r


# --------------------------------------------------------------------------- closure of the energy balance

def bow_response(
    f: ElasticFields, m_bolt_g: float, s_l: float, ea_n: float, zeta: float = 0.0, dt_us: float = 2.0,
) -> dict[str, float]:
    """What the bow and its strings still hold when the nock reaches brace on the rigid path.

    On the rigid-string energy path, v(s)^2 = 2 [U(s_L) - U(s)] / (m_b + m(s)), the string must carry
    T_r(s) = Tp + 1/2 (mu g_dd + 1/2 mu' g_d^2), g = G(s(t)) the string demand: that is what makes the
    bow follow. An elastic string carries it only once it has stretched by delta_qs = (T_r - Tp) / k,
    and the stretch delta is the one internal motion of the system, the bow (mu) against the bolt and
    nock referred to the string (m_g = (m_b + m_string) / sigma^2):

        delta_dd + (2 c / mu_r) delta_d + (2 k / mu_r) (delta - delta_qs(t)) = 0,
        mu_r = mu m_g / (mu + m_g),   c = zeta sqrt(2 k mu),   delta = delta_d = 0 at release.

    Near brace sigma -> 0, m_g -> infinity and mu_r -> mu: the bow alone rings on the string. At brace
    (g_d = 0) the bow holds 1/2 mu delta_d^2 (kinetic) and (k - Tp') delta^2 (string stretch less the
    extra limb relaxation); the damper has taken D = integral 2 c delta_d^2 dt.
    First order in the string compliance: the nock path is not corrected for the loss, and the string
    is not allowed to go slack. Returns J, and the peak string tension on the way (N per half).
    """
    zero = {"KE_bow_J": 0.0, "E_stretch_J": 0.0, "D_damp_J": 0.0, "T_peak_N": float("nan"), "T_peak_at_mm": float("nan"),
            "t_exit_ms": float("nan"), "delta_exit_mm": 0.0, "T_exit_N": float("nan"), "T_rigid_peak_N": float("nan")}
    if f.massless or s_l <= 0.0:
        return zero
    mb = m_bolt_g * 1e-3
    kk = int(np.searchsorted(f.s, s_l, side="left"))
    s = np.r_[f.s[:kk], s_l]
    col = lambda a: np.r_[a[:kk], np.interp(s_l, f.s, a)]  # noqa: E731
    sig, u, mu, dmu, leff, tp, m_tot, m_str = (col(a) for a in (f.sig, f.U, f.mu, f.dmu_dbeta, f.leff, f.Tp, f.m_tot, f.m_str))
    v2 = 2.0 * (u[-1] - u) / (mb + m_tot * 1e-3)  # (m/s)^2
    a_fwd = -0.5 * np.gradient(v2, s * 1e-3)  # m/s^2
    if a_fwd[-1] <= 0.0:
        return zero
    dsig = np.gradient(sig, s * 1e-3)  # 1/m
    g_dd = dsig * v2 - sig * a_fwd  # m/s^2
    k = ea_n / leff  # N/mm
    dt_r = 0.5 * (mu * 1e-3 * g_dd + 0.5 * dmu * sig**2 * v2)  # N, T_r - Tp (dmu in g/mm = kg/m)
    with np.errstate(divide="ignore"):
        m_g = np.where(sig > 0, (mb + m_str * 1e-3) / np.where(sig > 0, sig, 1.0) ** 2, np.inf)
    mu_kg = mu * 1e-3
    with np.errstate(invalid="ignore"):
        mu_r = np.where(np.isfinite(m_g), mu_kg * m_g / (mu_kg + m_g), mu_kg)
    c = zeta * np.sqrt(2.0 * k * 1e3 * mu_kg)  # N s/m
    n = max(2000, int(round(s_l / 0.05)))
    tab = _Table(s, [np.sqrt(np.clip(v2, 0.0, None)), dt_r / k, 2.0 * k * 1e3 / mu_r, 2.0 * c / mu_r, c, k, tp], n)
    dt = dt_us * 1e-6
    k_st = float(k[0]) - float(f.dtp_dbeta[0])  # N/mm, stretch energy coefficient at brace

    def rhs(sx: float, d: float, dd: float) -> tuple[float, float, float, float, float]:
        v, d_qs, w2, c2, cc, kx, tpx = tab.at(sx)
        return -v * 1e3, dd * 1e3, -w2 * (d - d_qs) * 1e-3 - c2 * dd, 2.0 * cc * dd * dd, tpx + kx * d + cc * dd

    # first step: s = s_l - 1/2 a0 t^2 (v = 0 is a square-root point of ds/dt = -v(s)); the stretch has not moved
    t = dt
    sx = s_l - 0.5 * float(a_fwd[-1]) * t * t * 1e3
    d = dd = diss = 0.0
    t_peak, s_peak = float(tp[-1]), s_l
    for _ in range(int(0.2 / dt)):
        k1 = rhs(sx, d, dd)
        k2 = rhs(sx + 0.5 * dt * k1[0], d + 0.5 * dt * k1[1], dd + 0.5 * dt * k1[2])
        k3 = rhs(sx + 0.5 * dt * k2[0], d + 0.5 * dt * k2[1], dd + 0.5 * dt * k2[2])
        k4 = rhs(sx + dt * k3[0], d + dt * k3[1], dd + dt * k3[2])
        ds = dt / 6.0 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        frac = 1.0 if sx + ds > 0.0 else sx / -ds
        sx += frac * ds
        d += frac * dt / 6.0 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        dd += frac * dt / 6.0 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        diss += frac * dt / 6.0 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
        t += frac * dt
        if k1[4] > t_peak:
            t_peak, s_peak = k1[4], sx
        if frac < 1.0:
            break
    k0 = float(k[0])
    i_pk = int(np.argmax(tp + dt_r))
    return {
        "KE_bow_J": 0.5 * float(mu_kg[0]) * dd * dd,
        "E_stretch_J": k_st * d * d * 1e-3,
        "D_damp_J": diss,
        "T_peak_N": t_peak,
        "T_peak_at_mm": s_peak,
        "t_exit_ms": t * 1e3,
        "delta_exit_mm": d,
        "T_exit_N": float(tp[0]) + k0 * d + float(c[0]) * dd,
        "T_rigid_peak_N": float((tp + dt_r)[i_pk]),
        "T_rigid_peak_at_mm": float(s[i_pk]),
    }


# --------------------------------------------------------------------------- reference solution

def reference_2dof(
    f: ElasticFields, m_bolt_g: float, s_l: float, ea_n: float, zeta: float = 0.0, dt_us: float = 1.0,
    t_max_ms: float = 40.0,
) -> dict[str, float]:
    """Direct solution of the idealised system of this module: nock (with the bolt while it is pushed)
    and bow, joined by the string springs. Instant release from rest at the latch. Fixed-step RK4.

    Not the BAL-02 result and not BAL-03 (no limb modes): it is the yardstick for ``bow_response``.
    """
    tb_s, tb_b = f.by_s, f.by_b
    mb = m_bolt_g * 1e-3
    dt = dt_us * 1e-6

    def bow(beta: float) -> list[float]:
        return tb_b.at(beta)

    def energy_pot(s: float, beta: float) -> tuple[float, float, bool]:
        sig, g = _sym(tb_s, s)[:2]
        tp, dtp, mu, dmu, leff, dleff, u = bow(beta)
        k = ea_n / leff
        d = g - beta
        if tp + k * d <= 0.0:
            return u - tp * tp / k * 1e-3, 0.0, False
        return u + (2.0 * tp * d + k * d * d) * 1e-3, tp + k * d, True

    def acc(s: float, sd: float, beta: float, bd: float, contact: bool) -> tuple[float, float, float, float]:
        sig, g, ms, dms, *_ = _sym(tb_s, s)
        tp, dtp, mu, dmu, leff, dleff, _u = bow(beta)
        k = ea_n / leff
        dk = -ea_n * dleff / (leff * leff)
        d = g - beta
        t_el = tp + k * d
        mu_kg = mu * 1e-3
        if t_el <= 0.0:
            ten, p_d = 0.0, 0.0
            f_b = -2.0 * tp + 2.0 * tp * dtp / k - tp * tp * dk / (k * k)
        else:
            c = zeta * math.sqrt(2.0 * k * 1e3 * mu_kg)
            dd = sig * sd - bd  # m/s
            ten = t_el + c * dd
            if ten < 0.0:
                ten = 0.0
            p_d = 2.0 * (ten - t_el) * dd  # W taken by the damper (>= 0 when the damper acts)
            f_b = 2.0 * ten - 2.0 * tp - 2.0 * dtp * d - dk * d * d
        m_n = ms * 1e-3 + (mb if contact else 0.0)
        s_dd = (-2.0 * ten * sig - 0.5 * dms * sd * sd) / m_n  # dms g/mm = kg/m
        b_dd = (f_b - 0.5 * dmu * bd * bd) / mu_kg
        return s_dd, b_dd, ten, p_d

    s = float(s_l)
    beta = float(tb_s.at(s)[1])
    sd = bd = 0.0
    contact = mb > 0.0
    p_bolt, v_bolt = s, 0.0  # bolt position (same axis as s, mm) and speed (m/s, along s)
    e0 = energy_pot(s, beta)[0]
    diss = chatter = 0.0
    t = 0.0
    t_peak, t_peak_time, t_peak_before_exit = 0.0, 0.0, 0.0
    exit_state: dict[str, float] = {}
    n_sep = 0
    crossed = False
    for _ in range(int(t_max_ms * 1e-3 / dt)):
        a1 = acc(s, sd, beta, bd, contact)
        if contact and a1[0] > 0.0:
            # the string would pull the bolt back: it leaves
            contact = False
            n_sep += 1
            p_bolt, v_bolt = s, sd
            _, _, ms, *_ = _sym(tb_s, s)
            tpb, _dtp, mu, *_ = bow(beta)
            pot, ten, _ = energy_pot(s, beta)
            exit_state = {"t_exit_ms": t * 1e3, "s_exit_mm": s, "v_bolt_mps": -sd, "KE_string_J": 0.5 * ms * 1e-3 * sd * sd,
                          "KE_bow_J": 0.5 * mu * 1e-3 * bd * bd, "E_pot_above_brace_J": pot - f.U_brace, "T_exit_N": ten,
                          "beta_exit_mm": beta, "D_damp_J": diss, "chatter_J": chatter}
            t_peak_before_exit = t_peak
            a1 = acc(s, sd, beta, bd, contact)
        if a1[2] > t_peak:
            t_peak, t_peak_time = a1[2], t
        # RK4 on (s, sd, beta, bd); mm for positions, m/s for speeds
        def d(st: tuple[float, float, float, float]) -> tuple[float, float, float, float, float]:
            a = acc(st[0], st[1], st[2], st[3], contact)
            return st[1] * 1e3, a[0], st[3] * 1e3, a[1], a[3]
        y = (s, sd, beta, bd)
        k1 = (sd * 1e3, a1[0], bd * 1e3, a1[1], a1[3])
        k2 = d(tuple(y[i] + 0.5 * dt * k1[i] for i in range(4)))
        k3 = d(tuple(y[i] + 0.5 * dt * k2[i] for i in range(4)))
        k4 = d(tuple(y[i] + dt * k3[i] for i in range(4)))
        s, sd, beta, bd = (y[i] + dt / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(4))
        diss += dt / 6.0 * (k1[4] + 2 * k2[4] + 2 * k3[4] + k4[4])
        t += dt
        if not contact and mb > 0.0:
            p_bolt += v_bolt * dt * 1e3
            if s < p_bolt:
                # the nock catches the bolt again: they go on together (momentum kept, the difference is lost)
                ms = _sym(tb_s, s)[2] * 1e-3
                v_new = (ms * sd + mb * v_bolt) / (ms + mb)
                chatter += 0.5 * ms * sd * sd + 0.5 * mb * v_bolt * v_bolt - 0.5 * (ms + mb) * v_new * v_new
                sd = v_new
                s = p_bolt
                contact = True
        if s <= 0.0 and not crossed:
            crossed = True
            if mb == 0.0:
                _, _, ms, *_ = _sym(tb_s, s)
                tpb, _dtp, mu, *_ = bow(beta)
                pot, ten, _ = energy_pot(s, beta)
                exit_state = {"t_exit_ms": t * 1e3, "s_exit_mm": s, "v_bolt_mps": -sd, "KE_string_J": 0.5 * ms * 1e-3 * sd * sd,
                              "KE_bow_J": 0.5 * mu * 1e-3 * bd * bd, "E_pot_above_brace_J": pot - f.U_brace, "T_exit_N": ten,
                              "beta_exit_mm": beta, "D_damp_J": diss, "chatter_J": chatter}
                t_peak_before_exit = t_peak
        if crossed and not contact and sd >= 0.0:
            break  # the nock has turned back; the bolt is gone
    _, _, ms, *_ = _sym(tb_s, s)
    mu = bow(beta)[2]
    e_end = (energy_pot(s, beta)[0] + 0.5 * ms * 1e-3 * sd * sd + 0.5 * mu * 1e-3 * bd * bd
             + (0.5 * mb * (sd if contact else v_bolt) ** 2) + diss + chatter)
    e_shot = e0 - f.U_brace
    ke_bolt = 0.5 * mb * exit_state.get("v_bolt_mps", 0.0) ** 2
    out = dict(exit_state)
    out.update({
        "bolt_g": m_bolt_g, "E_shot_J": e_shot, "KE_bolt_J": ke_bolt, "efficiency": ke_bolt / e_shot if mb > 0 else 0.0,
        "energy_drift_J": e_end - e0, "T_peak_N": t_peak, "T_peak_time_ms": t_peak_time * 1e3,
        "T_peak_before_exit_N": t_peak_before_exit, "separations": n_sep, "t_end_ms": t * 1e3, "ea_N": ea_n, "zeta": zeta,
    })
    return out
