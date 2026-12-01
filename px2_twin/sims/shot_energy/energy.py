"""BAL-02 energy-balance launch model.

From sear release (string on the nut at the latched position) to bolt departure, as an
energy balance on the quasi-static draw_force path. No time integration: BAL-03 does that.

Notation: s = draw (mm, 0 at brace, positive rearward), U(s) = limb energy (draw_force U_J),
m(s) = bow mass referred to the nock (BAL-01 ``virtual_mass``, both sides), m_b = bolt.

1. Energy for the shot: E = U(s_L) - U(brace), s_L the latched string position.
2. Rigid-string path (both string and cable inextensible): energy conservation gives the
   nock speed at every draw, v(s)^2 = 2 [U(s_L) - U(s)] / (m_b + m(s)).
   On this path the bow hands all its kinetic energy back to the nock, because m(s) goes to
   the string's share only at brace (cam ratio -> 0, masses.md section 3). That is the
   upper bound: efficiency = m_b / (m_b + m_0), m_0 = m at brace.
3. String compliance. The force the string must put on the nock to drive the bolt along that
   path is H_dyn = m_b * a(s), a = -1/2 d(v^2)/ds. The string and cable tensions that carry it
   are H_dyn times the static ratios Tp/H and Ts/H of draw_force, and they store
   E_s = 1/2 C(s) H_dyn^2, with C(s) = [2 (Tp/H)^2 Lp + 2 (Ts/H)^2 Ls] / EA (force method: limbs held,
   cam free, both halves). Near brace Tp/H grows without bound (H -> 0, Tp -> preload), so the string
   cannot keep enforcing the rigid path: it would have to store more energy than the bow has to give.
   Decoupling point s_d: the first point on the path, in the return phase (H_dyn > H static,
   i.e. the bow is giving its kinetic energy back), where E_s >= kappa * KE_bow(s).
   From s_d on, the bow keeps the kinetic energy it has above its brace share,
   L = 1/2 [m(s_d) - m_0] v(s_d)^2, and the rest reaches the nock:
   1/2 (m_b + m_0) v_f^2 = E - L.
   Limits: EA -> infinity gives the rigid bound; m -> 0 (massless bow) gives L = 0 and
   100 %; m_b -> 0 gives H_dyn -> 0, s_d -> brace, v_f -> sqrt(2 E / m_0), the dry-fire nock speed.

kappa (order one) and EA are assumed. Limb hysteresis, rail friction, air and limb modes beyond
the static shape are not in this model. Frame B; mm, N, J; masses in g, speeds in m/s.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from px2_twin.sims.shot_energy.masses import GRAIN_G

# String axial stiffness EA (N), Dyneema-class cord, assumed. 5 g/m at 0.975 g/cm^3 = 5.13 mm^2 of
# fibre; SK75 fibre modulus about 110 GPa; cord construction keeps 30-100 % of it.
EA_NOMINAL_N = 300e3
EA_BAND_N = (150e3, 600e3)
# Decoupling criterion: string stretch energy against bow kinetic energy, order one, assumed.
KAPPA_NOMINAL = 1.0
KAPPA_BAND = (0.5, 2.0)

# Latched string x (B, mm): latch_contact via CORE-04 (docs/core/cycle_contract.md section 7),
# frozen preset, simulated. The string rests on the nut there; the shot starts from it.
LATCHED_X_CORE04 = -183.126

GW_PER_FPS = 0.3048


class ShotPath:
    """draw_force + virtual-mass quantities along the draw, brace first (arrays over the solved points)."""

    def __init__(self, draw_out: Any, vm: Any):
        if hasattr(draw_out, "model_dump"):
            draw_out = draw_out.model_dump()
        if hasattr(vm, "model_dump"):
            vm = vm.model_dump()
        pts = draw_out["points"]
        self.s = np.array([p["draw_mm"] for p in pts], float)
        self.x = np.array([p["string_x_B"] for p in pts], float)
        self.U = np.array([p["U_J"] for p in pts], float)
        self.H = np.array([p["hook_N"] for p in pts], float)
        self.Tp = np.array([p["Tp_N"] for p in pts], float)
        self.Ts = np.array([p["Ts_N"] for p in pts], float)
        self.U_brace = float(draw_out["brace"]["U_J"])
        self.x_brace = float(draw_out["brace"]["x_B"])
        self.Lp = float(draw_out["Lp_mm"])
        self.Ls = float(draw_out["Ls_mm"])
        if not np.allclose(vm["draw_mm"], self.s):
            raise ValueError("virtual mass and draw_force points differ")
        self.terms = {k: np.asarray(v, float) for k, v in vm["terms_g"].items()}
        self.m = np.asarray(vm["bow_total_g"], float)

    def s_at_x(self, x_B: float) -> float:
        """Draw (mm) at a string x (B). Raises outside the solved range."""
        if not (self.x.min() - 1e-9 <= x_B <= self.x.max() + 1e-9):
            raise ValueError(f"string x {x_B} outside draw_force's range {self.x.min():.3f}..{self.x.max():.3f}")
        return float(np.interp(-x_B, -self.x, self.s))

    def s_at_energy(self, e_j: float) -> float:
        """Draw at which U - U_brace = e_j (U is monotonic in draw)."""
        e = self.U - self.U_brace
        if not (e[0] <= e_j <= e[-1]):
            raise ValueError(f"energy {e_j} J outside {e[0]:.3f}..{e[-1]:.3f}")
        return float(np.interp(e_j, e, self.s))

    def energy_above_brace(self, s_l: float) -> float:
        return float(np.interp(s_l, self.s, self.U)) - self.U_brace

    def compliance_mm_per_N(self, ea_n: float) -> np.ndarray:
        """Nock-referred compliance of 2 string halves + 2 cables, limbs held, cam free (mm/N)."""
        with np.errstate(divide="ignore"):
            rp = self.Tp / self.H
            rs = self.Ts / self.H
        return (2 * rp**2 * self.Lp + 2 * rs**2 * self.Ls) / ea_n


def _path_to(path: ShotPath, s_l: float) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray], np.ndarray]:
    """Points from brace up to s_l, the last one at s_l exactly (interpolated)."""
    k = int(np.searchsorted(path.s, s_l, side="left"))
    s = np.r_[path.s[:k], s_l]
    U = np.r_[path.U[:k], np.interp(s_l, path.s, path.U)]
    terms = {n: np.r_[v[:k], np.interp(s_l, path.s, v)] for n, v in path.terms.items()}
    idx = np.r_[np.arange(k), -1]
    return s, U, terms, idx


def launch(
    path: ShotPath,
    m_bolt_g: float,
    s_l: float,
    ea_n: float | None = EA_NOMINAL_N,
    kappa: float = KAPPA_NOMINAL,
    e_shot_j: float | None = None,
) -> dict[str, Any]:
    """Bolt speed and energy partition for one bolt mass.

    s_l: draw at release (mm). e_shot_j: energy for the shot; None = U(s_l) - U(brace).
    If e_shot_j is given, the start is moved along the curve to the draw where U - U_brace equals it
    (a lower energy at the latch is read as a shorter effective draw, dU/ds about 0.51 J/mm there).
    ea_n None = rigid string (upper bound).
    """
    if m_bolt_g < 0:
        raise ValueError("bolt mass must be >= 0")
    if e_shot_j is not None:
        s_l = path.s_at_energy(e_shot_j)
    s, U, terms, idx = _path_to(path, s_l)
    E = float(U[-1] - path.U_brace)
    m = sum(terms.values())
    mb = m_bolt_g * 1e-3
    M = mb + m * 1e-3
    W = U[-1] - U  # J released at each draw
    v2 = np.where(M > 0, 2.0 * W / np.where(M > 0, M, 1.0), np.inf)
    m0 = float(m[0])  # bow mass at the first solved point (2.1 mm behind brace): string share
    # nock acceleration (forward +) and the force the string puts on the bolt
    a = -0.5 * np.gradient(v2, s * 1e-3) if mb > 0 else np.zeros_like(s)
    h_dyn = mb * a
    H = np.r_[path.H[idx[:-1]], np.interp(s_l, path.s, path.H)]
    Tp = np.r_[path.Tp[idx[:-1]], np.interp(s_l, path.s, path.Tp)]
    Ts = np.r_[path.Ts[idx[:-1]], np.interp(s_l, path.s, path.Ts)]
    ke_bow = 0.5 * (m * 1e-3) * v2
    i_d = 0
    frac = 0.0  # decoupling point between i_d and i_d + 1 (linear in the ratio E_s / KE_bow)
    e_s = np.zeros_like(s)
    with np.errstate(divide="ignore", invalid="ignore"):
        tp_dyn = np.where(H > 0, h_dyn * Tp / H, np.nan)
    if ea_n is not None and mb > 0:
        with np.errstate(divide="ignore", invalid="ignore"):
            c = (2 * (Tp / H) ** 2 * path.Lp + 2 * (Ts / H) ** 2 * path.Ls) / ea_n  # mm/N
            e_s = 0.5 * c * h_dyn**2 * 1e-3  # J
            ret = (h_dyn > H) & (ke_bow > 0)
            ratio = np.where(ke_bow > 0, e_s / ke_bow, np.inf)
            hit = np.where(ret & (ratio >= kappa))[0]
        hit = hit[hit < len(s) - 1]
        if len(hit):
            i_d = int(hit.max())
            r0, r1 = float(ratio[i_d]), float(ratio[i_d + 1])
            if ret[i_d + 1] and np.isfinite(r0) and r0 > r1:
                frac = (r0 - kappa) / (r0 - r1)
    def at_d(arr: np.ndarray) -> float:
        if frac == 0.0:
            return float(arr[i_d])
        return float(arr[i_d] + frac * (arr[i_d + 1] - arr[i_d]))
    v2d = at_d(v2) if np.isfinite(v2[i_d]) else 0.0
    lost_terms = {n: 0.5 * (at_d(v) - float(v[0])) * 1e-3 * v2d for n, v in terms.items()}
    lost = sum(lost_terms.values())
    if mb + m0 * 1e-3 <= 0:
        raise ValueError("no mass at the nock")
    vf = math.sqrt(max(2.0 * (E - lost) / (mb + m0 * 1e-3), 0.0))
    ke_bolt = 0.5 * mb * vf**2
    ke_str_exit = 0.5 * m0 * 1e-3 * vf**2
    # rigid-path launch time from s_l to s_d (integrand 1/v, sqrt singularity at the start removed by u = sqrt(s_l - s))
    s_d = at_d(s)
    t_ms = _time_ms(s, v2, s_d)
    on_path = s >= s_d - 1e-12
    return {
        "bolt_g": m_bolt_g,
        "bolt_gr": m_bolt_g / GRAIN_G,
        "s_release_mm": float(s_l),
        "E_shot_J": E,
        "v_mps": vf,
        "v_fps": vf / GW_PER_FPS,
        "KE_bolt_J": ke_bolt,
        "efficiency": ke_bolt / E if E > 0 else float("nan"),
        "s_decouple_mm": s_d,
        "v_decouple_mps": math.sqrt(v2d),
        "KE_string_exit_J": ke_str_exit,
        "KE_bow_retained_J": lost,
        "KE_bow_retained_by_term_J": lost_terms,
        "balance_residual_J": E - ke_bolt - ke_str_exit - lost,
        "m0_g": m0,
        "m_bow_at_decouple_g": at_d(m),
        "H_dyn_at_decouple_N": at_d(h_dyn),
        "Tp_dyn_at_decouple_N": at_d(tp_dyn),
        "string_energy_at_decouple_J": at_d(e_s),
        "peak_H_dyn_N": float(np.max(h_dyn[on_path])) if mb > 0 else 0.0,
        "peak_Tp_dyn_on_path_N": max(float(np.nanmax(tp_dyn[on_path])), at_d(tp_dyn)) if mb > 0 else 0.0,
        "peak_Tp_dyn_at_mm": float(s[on_path][np.nanargmax(tp_dyn[on_path])]) if mb > 0 else float("nan"),
        "time_to_decouple_ms": t_ms,
        "ea_N": ea_n,
        "kappa": kappa,
    }


def _time_ms(s: np.ndarray, v2: np.ndarray, s_d: float) -> float:
    """Time along the rigid path from s[-1] (release) to s_d, ms."""
    sl = s[-1]
    u = np.sqrt(np.clip(sl - s, 0.0, None))  # decreasing with index
    uu = np.linspace(0.0, math.sqrt(max(sl - s_d, 0.0)), 4001)
    order = np.argsort(u)
    vv = np.interp(uu, u[order], np.sqrt(v2[order]))  # v ~ u near the start: interpolate v, not v^2
    # dt = ds / v = 2 u du / v (mm / (m/s) = ms); at u = 0 the ratio u / v is finite: take the next sample's
    with np.errstate(divide="ignore", invalid="ignore"):
        f = np.where(vv > 0, 2.0 * uu / vv, np.nan)
    f[0] = f[1]
    trap = getattr(np, "trapezoid", None) or np.trapz
    return float(trap(f, uu))


def sweep(
    path: ShotPath, bolts_g: list[float], s_l: float, ea_n: float | None = EA_NOMINAL_N,
    kappa: float = KAPPA_NOMINAL, e_shot_j: float | None = None,
) -> list[dict[str, Any]]:
    return [launch(path, b, s_l, ea_n, kappa, e_shot_j) for b in bolts_g]


def dry_fire_speed(path: ShotPath, s_l: float, e_shot_j: float | None = None) -> float:
    """Nock speed at brace with no bolt: sqrt(2 E / m_0) (m/s)."""
    if e_shot_j is not None:
        s_l = path.s_at_energy(e_shot_j)
    e = path.energy_above_brace(s_l)
    return math.sqrt(2.0 * e / (path.m[0] * 1e-3))
