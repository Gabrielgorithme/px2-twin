"""BAL-02 energy-balance launch model.

From sear release (string on the nut at the latched position) to bolt departure, as an
energy balance on the quasi-static draw_force path.

Notation: s = draw (mm, 0 at brace, positive rearward), U(s) = limb energy (draw_force U_J; limbs + strings where the strings stretch),
m(s) = bow mass referred to the nock (BAL-01 ``virtual_mass``, both sides), m_b = bolt.

1. Energy for the shot: E = U(s_L) - U(brace), s_L the latched string position.
2. Rigid-string path (string and cable inextensible): energy conservation gives the nock speed
   at every draw, v(s)^2 = 2 [U(s_L) - U(s)] / (m_b + m(s)). On this path the bow hands all its
   kinetic energy back to the nock, because m(s) falls to the string's share m_0 at brace (cam
   ratio -> 0, masses.md section 3). That is the upper bound: efficiency = m_b / (m_b + m_0).
3. What the bow keeps (the closure; ``elastic.bow_response``). Stopping the bow in the last 20 mm
   asks the string for several times its static tension. An elastic string gives it only by
   stretching, and the stretch is a mass on a spring (bow against bolt, through the string): it
   lags the demand and is still loaded when the nock reaches brace. At that point the bow holds
   L = kinetic energy of the bow + string stretch energy, and the string damping has taken D.
   Balance: 1/2 (m_b + m_0) v_f^2 = E - L - D.
   The closure is first order in the string compliance (the nock path is the rigid one). It is
   compared with a direct solution of the same elastic system, ``elastic.reference_2dof``
   (docs/ballistics/shot_energy.md section 3).
   Limits: EA -> infinity gives the rigid bound; a massless bow gives L = D = 0 and 100 %.
4. Domain of the closure (audit BAL-02.2 finding 1; limit and band reset after audit BAL-02.3 finding 1). Being first
   order, the closure is only good while the bow keeps a small part of E. Dense scan against the reference
   (``domain_scan``, frozen build, latched x -183.126: EA 100-1200 kN x 12, zeta 0.02-0.2 x 10, bolts 2-30 g x 19,
   2280 points): with zeta >= 0.05 and L + D <= 0.15 E it is between 3.5 and 0.1 points of efficiency below the
   reference (873 points; never above it). Below zeta 0.05 the ringing is not settled at brace and the band widens
   (zeta >= 0.02: -5.7 to +0.7 points), so those rows go to the reference. Past the kept limit the error grows to
   tens of points and, for a light enough bolt, L + D exceeds E (2.2 E at 1e-4 g). The band was scanned on the
   frozen build only (docs/ballistics/shot_energy.md section 1 item 5 for other builds).
   Outside the domain, and at zero bolt mass, ``launch`` returns the direct solution of the same
   elastic system (``reference_2dof``) and says so in ``method``; it never rescales. So the zero-bolt
   limit is the elastic system's dry fire (nock speed at brace, 147 m/s on the frozen build at EA 300 kN),
   reached continuously. sqrt(2 E / m_0) (283 m/s) is the rigid-string dry fire: a bound, not a result.

EA and the string damping ratio zeta are assumed. Limb hysteresis, rail friction, air and limb
modes beyond the static shape are not in this model: BAL-03 (time domain) carries the limb modes.
Frame B; mm, N, J; masses in g, speeds in m/s.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from px2_twin.sims.draw_force.stretch import stored_J
from px2_twin.sims.shot_energy.elastic import ElasticFields, bow_response, reference_2dof
from px2_twin.sims.shot_energy.masses import GRAIN_G

# String axial stiffness EA (N), Dyneema-class cord, assumed. 5 g/m at 0.975 g/cm^3 = 5.13 mm^2 of
# fibre; SK75 fibre modulus about 110 GPa; cord construction keeps 30-100 % of it.
EA_NOMINAL_N = 300e3
EA_BAND_N = (150e3, 600e3)
# String damping ratio (of critical, for the bow on its string at brace), assumed. A Dyneema cord under
# cyclic load loses a few per cent per cycle; 0 (none) and 0.2 are the band shown.
ZETA_NOMINAL = 0.05
ZETA_BAND = (0.0, 0.2)

# Domain of the first-order closure (section 4 of the docstring). Model limits of this file, not design rules:
# kept fraction (L + D) / E, and the string damping ratio below which the ringing is not settled at brace.
CLOSURE_KEPT_MAX = 0.15
CLOSURE_ZETA_MIN = 0.05  # 0.02 until audit BAL-02.3: the stated band did not hold at zeta 0.02-0.04
METHODS = ("auto", "closure", "reference")
REFERENCE_DT_US = 1.0


class ClosureDomainError(ValueError):
    """The first-order closure was asked for outside its domain (use="closure")."""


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
        # STRETCH-ON: limbs + strings where the strings stretch in the draw (the limbs' U_J alone otherwise), so that
        # dU = H ds holds on the path either way
        self.U = np.array([stored_J(draw_out, p) for p in pts], float)
        self.H = np.array([p["hook_N"] for p in pts], float)
        self.Tp = np.array([p["Tp_N"] for p in pts], float)
        self.Ts = np.array([p["Ts_N"] for p in pts], float)
        self.U_brace = stored_J(draw_out, draw_out["brace"])
        self.x_brace = float(draw_out["brace"]["x_B"])
        self.Tp_brace = float(draw_out["brace"]["Tp_N"])
        self.Ts_brace = float(draw_out["brace"]["Ts_N"])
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
    zeta: float = ZETA_NOMINAL,
    e_shot_j: float | None = None,
    fields: ElasticFields | None = None,
    dt_us: float = 2.0,
    use: str = "auto",
) -> dict[str, Any]:
    """Bolt speed and energy partition for one bolt mass.

    s_l: draw at release (mm). e_shot_j: energy for the shot; None = U(s_l) - U(brace).
    If e_shot_j is given, the start is moved along the curve to the draw where U - U_brace equals it
    (a lower energy at the latch is read as a shorter effective draw, dU/ds about 0.51 J/mm there).
    ea_n None = rigid string (upper bound). fields: ElasticFields(path) if the caller already has it.
    use: "auto" = the closure inside its domain, the reference solution outside it and at zero bolt
    mass; "closure" = the closure, ClosureDomainError outside its domain; "reference" = always the
    reference solution. The row's ``method`` says which one gave it.
    """
    if m_bolt_g < 0:
        raise ValueError("bolt mass must be >= 0")
    if use not in METHODS:
        raise ValueError(f"use must be one of {METHODS}")
    if e_shot_j is not None:
        s_l = path.s_at_energy(e_shot_j)
    s, U, terms, _idx = _path_to(path, s_l)
    E = float(U[-1] - path.U_brace)
    m = sum(terms.values())
    mb = m_bolt_g * 1e-3
    M = mb + m * 1e-3
    W = U[-1] - U  # J released at each draw
    v2 = np.where(M > 0, 2.0 * W / np.where(M > 0, M, 1.0), np.inf)
    m0 = float(m[0])  # bow mass at the first solved point (2.1 mm behind brace): string share
    if mb + m0 * 1e-3 <= 0:
        raise ValueError("no mass at the nock")
    resp: dict[str, float] = {}
    ke_bow = e_str = damp = 0.0
    shares: dict[str, float] = {n: 0.0 for n in terms}
    method = "rigid"
    frac: float | None = None
    if ea_n is not None:
        f = fields if fields is not None else ElasticFields(path)
        shares.update({n: float(v[0]) for n, v in f.share.items()})
        if f.massless:
            frac, in_domain, why = 0.0, True, ""  # nothing to keep: the closure is exact
        elif mb > 0 and use != "reference":
            resp = bow_response(f, m_bolt_g, s_l, ea_n, zeta, dt_us)
            ke_bow, e_str, damp = resp["KE_bow_J"], resp["E_stretch_J"], resp["D_damp_J"]
            frac = (ke_bow + e_str + damp) / E if E > 0 else float("inf")
            in_domain = frac <= CLOSURE_KEPT_MAX and zeta >= CLOSURE_ZETA_MIN
            why = f"kept fraction {frac:.3f} (max {CLOSURE_KEPT_MAX}), zeta {zeta} (min {CLOSURE_ZETA_MIN})"
        else:
            in_domain = False
            why = "zero bolt mass" if mb <= 0 else "reference asked for"
        if not in_domain:
            if use == "closure":
                raise ClosureDomainError(f"closure outside its domain at {m_bolt_g:g} g: {why}")
            return _from_reference(f, m_bolt_g, s_l, E, ea_n, zeta, shares, frac)
        method = "closure"
    kept = ke_bow + e_str + damp
    vf = math.sqrt(max(2.0 * (E - kept) / (mb + m0 * 1e-3), 0.0))
    ke_bolt = 0.5 * mb * vf**2
    ke_str_exit = 0.5 * m0 * 1e-3 * vf**2
    nan = float("nan")
    return {
        "bolt_g": m_bolt_g,
        "bolt_gr": m_bolt_g / GRAIN_G,
        "s_release_mm": float(s_l),
        "E_shot_J": E,
        "v_mps": vf,
        "v_fps": vf / GW_PER_FPS,
        "KE_bolt_J": ke_bolt,
        "efficiency": ke_bolt / E if E > 0 else nan,
        "KE_string_exit_J": ke_str_exit,
        "KE_bow_retained_J": ke_bow,
        "KE_bow_retained_by_term_J": {n: ke_bow * sh for n, sh in shares.items()},
        "E_string_stretch_J": e_str,
        "E_string_damping_J": damp,
        "E_left_in_bow_J": ke_bow + e_str + ke_str_exit,
        "balance_residual_J": E - ke_bolt - ke_str_exit - ke_bow - e_str - damp,
        "m0_g": m0,
        "T_peak_N": resp.get("T_peak_N"),
        "T_peak_at_mm": resp.get("T_peak_at_mm"),
        "T_rigid_peak_N": resp.get("T_rigid_peak_N"),
        "T_exit_N": resp.get("T_exit_N"),
        "time_to_brace_ms": _time_ms(s, v2, float(s[0])) if mb > 0 else nan,
        "ea_N": ea_n,
        "zeta": zeta,
        "method": method,
        "closure_kept_fraction": frac,
    }


def _from_reference(
    f: ElasticFields, m_bolt_g: float, s_l: float, E: float, ea_n: float, zeta: float,
    shares: dict[str, float], frac: float | None,
) -> dict[str, Any]:
    """A launch row from the direct solution of the elastic system (outside the closure's domain).

    The bolt leaves when the string would pull it back; with no bolt, the values are taken when the
    nock crosses brace (the dry fire). The row's terms are the state at that instant: bolt and string
    kinetic energy, bow kinetic energy, potential above brace (string stretch and limbs, in
    E_string_stretch_J), and the losses (string damping plus any re-contact of nock and bolt, in
    E_string_damping_J). Their sum differs from E by the solution's energy drift: the residual.
    """
    q = reference_2dof(f, m_bolt_g, s_l, ea_n, zeta, dt_us=REFERENCE_DT_US)
    v = float(q["v_bolt_mps"])
    mb = m_bolt_g * 1e-3
    ke_bolt = 0.5 * mb * v * v
    ke_str, ke_bow, e_pot = float(q["KE_string_J"]), float(q["KE_bow_J"]), float(q["E_pot_above_brace_J"])
    loss = float(q["D_damp_J"]) + float(q["chatter_J"])
    nan = float("nan")
    return {
        "bolt_g": m_bolt_g,
        "bolt_gr": m_bolt_g / GRAIN_G,
        "s_release_mm": float(s_l),
        "E_shot_J": E,
        "v_mps": v,
        "v_fps": v / GW_PER_FPS,
        "KE_bolt_J": ke_bolt,
        "efficiency": ke_bolt / E if E > 0 else nan,
        "KE_string_exit_J": ke_str,
        "KE_bow_retained_J": ke_bow,
        "KE_bow_retained_by_term_J": {n: ke_bow * sh for n, sh in shares.items()},
        "E_string_stretch_J": e_pot,
        "E_string_damping_J": loss,
        "E_left_in_bow_J": ke_bow + e_pot + ke_str,
        "balance_residual_J": E - ke_bolt - ke_str - ke_bow - e_pot - loss,
        "m0_g": float(f.m_tot[0]),
        "T_peak_N": float(q["T_peak_before_exit_N"]),
        "T_peak_at_mm": nan,
        "T_rigid_peak_N": None,
        "T_exit_N": float(q["T_exit_N"]),
        "time_to_brace_ms": float(q["t_exit_ms"]),
        "ea_N": ea_n,
        "zeta": zeta,
        "method": "reference_2dof",
        "closure_kept_fraction": frac,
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
    zeta: float = ZETA_NOMINAL, e_shot_j: float | None = None,
) -> list[dict[str, Any]]:
    f = ElasticFields(path)
    return [launch(path, b, s_l, ea_n, zeta, e_shot_j, fields=f) for b in bolts_g]


def dry_fire_speed(
    path: ShotPath, s_l: float, e_shot_j: float | None = None, ea_n: float | None = EA_NOMINAL_N,
    zeta: float = ZETA_NOMINAL, fields: ElasticFields | None = None,
) -> float:
    """Dry fire: nock speed when it crosses brace with no bolt (m/s).

    On the elastic string this is the reference solution of the elastic system, the limit of ``launch``
    as the bolt mass goes to zero. ea_n None: the rigid-string value sqrt(2 E / m_0), an upper bound.
    """
    return float(launch(path, 0.0, s_l, ea_n, zeta, e_shot_j, fields)["v_mps"])


def dry_fire_rigid_bound(path: ShotPath, s_l: float, e_shot_j: float | None = None) -> float:
    """Rigid-string dry fire, sqrt(2 E / m_0) (m/s): the bound, not a result."""
    return dry_fire_speed(path, s_l, e_shot_j, None)
