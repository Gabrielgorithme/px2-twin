"""BAL-11: the losses BAL-03's shot lacks, as an option on BAL-03's model (its default is unchanged).

``simulate_losses(f, setup, opts, ...)`` is BAL-03's ``model.simulate`` (same Fields, same nock / bow / stretch /
damping / rail / separation / internal-load equations) with four terms that can be switched on one by one:

1. Limb modes (``opts.n_modes`` > 0). BAL-03 moves each limb through draw_force's static shapes: its one bow
   coordinate beta is the quasi-static mode that carries the tip assembly. What it lacks is the limb's own
   distributed mass vibrating against its ends. Here each side's limb pair is a beam (Euler-Bernoulli, Hermite
   elements, length = draw_force's free length, EI = draw_force's EI of the two limbs of one cam, mass per length
   = BAL-01's limb area x density x limbs per cam), clamped at the root clamp and at the free-length end (the
   rigid limb tip and tip assembly, whose pose BAL-03 slaves to beta). Its fixed-interface normal modes are added
   to the static-shape motion (Craig-Bampton): limb velocity = psi(beta) beta_dot + Phi q_dot, psi = d(static
   shape)/d beta normal to the limb. Kinetic energy 1/2 mu beta_dot^2 + 2 beta_dot c(beta).q_dot + 2 x 1/2 |q_dot|^2
   (both sides), c = Phi^T M psi; potential + 2 x 1/2 q^T K(beta) q, K = Lambda - P(beta) Phi^T Kg Phi with P the
   limb compression at the clamp (draw_force ``axial_clamp_N``). The fixed-interface modes leave the tip and so the
   string geometry and BAL-03's internal loads as they are; they couple through inertia (c) and the axial load.
   Modal damping from the hysteresis loss factor (item 4).
2. String mass distributed (``opts.string_segments`` = N > 0). Each primary half from the nock arc's tangent
   point A(s) to the cam tangent point B(beta) (draw_force ``primary_tangent_xy``) is N segments with N - 1 free
   particles (plan view, x and y). Stretch per half = BAL-03's delta(s, beta) (exact wrap geometry) + (chain length
   - |B - A|); the mean tension is BAL-03's Tp + k delta + c delta_dot; segment j carries that plus
   k_seg (l_j - mean l), k_seg = N EA / l (the string's own axial waves), damped with BAL-03's zeta. Masses: the
   particles carry the free span (rho l / N each), the nock its half shares and the centre and nock arcs, the
   bow's mu gains the cam-end shares and the string wrapped on the cam (as BAL-01's wrap term); BAL-01's lumped
   primary-string term at the nock is then not used. With the particles on the chord at rest this is BAL-03.
3. Axle friction (``opts.axle_mu`` > 0): a torque mu r_pin |F_pin| on each cam against its rotation relative to
   the tip (rate (dphi/dbeta - dtip/dbeta) beta_dot), F_pin = BAL-03's load of the cam on its pin.
   r_pin = 3.0 mm: the 6X25 axle pin of the CAD (BAL-01 masses.md, tip_rest; LimbClamp bore 6.05, asbuilt_2).
4. Limb hysteresis: on the quasi-static deformation BAL-03's ``limb_loss`` (a fraction of the bow's elastic force
   against its motion; dissipates about that fraction of the energy over the stroke); on the modes a viscous
   equivalent of the loss factor at the mode's frequency, 2 zeta_i = eta(f_i), eta from BAL-06's source
   (Jamaludin 1992 eq. 5: 4.86e-3 + 4.92e-5 f, f in Hz; tested to 320 Hz, held above unless ``eta_cap_hz`` None).

Everything else is BAL-03's. Off (n_modes 0, string_segments 0, axle_mu 0, limb_loss 0) the equations are
BAL-03's; ``test_losses.py`` checks the numbers. All results simulated on assumed inputs.

Added after audit BAL-11.1 (none of them changes a run that stops at BAL-03's end):
- ``seg_no_push``: segment tensions clipped at zero (a string cannot push). The clip is not a potential force; its
  work is integrated (``LossResult.seg_clip_J``) and counted in the energy residual. ``seg_tension_min_N`` reports
  how far the bilateral chain goes into compression.
- Runs past BAL-03's end (``t_after_ms``): the energy residual is tracked to the run's end and the run stops,
  flagged, when it leaves ``residual_tol_J`` (0.1 % of E) or when the nock or the bow leaves the stretch table
  (beyond it the table's polynomial extension is meaningless). The reported bolt speed is the one at BAL-03's end.
- ``ringdown``: the run goes on until no limb node has reversed by more than ``ringdown_frac`` of the running peak
  reversed strain for ``ringdown_quiet_ms``, so the strain figures are per shot. It needs a stretch table that
  reaches forward of brace and is computed everywhere (``model.build_wrap_table(s_min=..., band=None,
  keep_mask=True)``): once free, the nock swings forward and the string re-draws the bow.
Added after audit BAL-11.2 (F1): with a table that carries ``computed`` the run flags (``extrapolated_t_ms``) any
state in a grid cell the wrap routine did not compute, and stops there past BAL-03's end (``stop_outside_tables``).
Units: mm, N, J, g in tables; integration in SI.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from scipy.linalg import eigh

from px2_twin.sims.shot_dynamics.model import (G_ACC, RAIL_MU_NOMINAL, ZETA_NOMINAL, Fields, family_beta,
                                               local_quadratic_d1)

PIN_R_MM = 3.0  # 6X25 axle pin (CAD: masses.md tip_rest; LimbClamp split bore dia 6.05, asbuilt_2)
AXLE_MU_NOMINAL = 0.15  # assumed: steel pin in an aluminium bore, greased; BAL-03's band 0.05-0.30
ETA_A, ETA_B = 4.86e-3, 4.92e-5  # Jamaludin 1992 eq. 5 (BAL-06 efficiency_evidence.md section 4), assumed
ETA_CAP_HZ = 320.0  # top of the source's tested range


def eta_loss(f_hz: float, cap_hz: float | None = ETA_CAP_HZ) -> float:
    """Loss factor of pultruded E-glass/epoxy (Jamaludin 1992 eq. 5), held at its value at cap_hz above it."""
    f = f_hz if cap_hz is None else min(f_hz, cap_hz)
    return ETA_A + ETA_B * f


def limb_loss_from_eta(f_hz: float) -> float:
    """BAL-03's limb_loss fraction for a release that is half of a 0 -> max -> 0 cycle: the elastic curve runs
    through the middle of the loop, whose area is (pi/2) eta of the energy at full draw (BAL-06 section 4), so the
    release loses about half of it, (pi/4) eta."""
    return 0.25 * math.pi * eta_loss(f_hz)


@dataclass
class LossOptions:
    n_modes: int = 0
    n_elem: int = 40
    string_segments: int = 0
    axle_mu: float = 0.0
    pin_r_mm: float = PIN_R_MM
    limb_loss: float = 0.0
    modal_eta_cap_hz: float | None = ETA_CAP_HZ
    modal_eta_scale: float = 1.0
    t_after_ms: float = 0.0  # keep integrating this long after BAL-03's end (strain history only); with
    #                          ringdown, the cap on that time
    limb_t_mm: float = 5.0  # strip thickness (design limb_thickness_mm), for the surface strain
    strain_every_us: float = 5.0
    # BAL-11 audit 1, F1: per-shot strain. With ringdown the run goes on after BAL-03's end until no limb node has
    # reversed by more than ringdown_frac of the running peak reversed strain for ringdown_quiet_ms (or t_after_ms).
    ringdown: bool = False
    ringdown_frac: float = 0.25
    ringdown_quiet_ms: float = 15.0
    # the run stops (flagged) when the energy residual leaves this tolerance after BAL-03's end; None: 0.1 % of E
    residual_tol_J: float | None = None
    # BAL-11 audit 1, F3: a segment cannot push. True clips every segment tension at zero; the clip is not a
    # potential force, so its work is integrated (``seg_clip_J``) and counted in the energy balance.
    seg_no_push: bool = False
    # stop when the nock or the bow leaves the wrap table (s < -25 mm, beta < -6 mm); the time is flagged either way. A run
    # that goes on past BAL-03's end (t_after_ms > 0) stops from the shot's exit on (SHOT-SEAM): since DRYFIRE-SIGN the
    # string flies further forward and a 250 gr shot leaves the table 1.2 ms before BAL-03's end; flagged there once, it was
    # not checked again and ran 150 ms on extrapolated geometry (nock at -2606 mm)
    stop_outside_tables: bool = True
    # BAL-11 audit 2 (F1): the string grid's B and mu_add as cubic Hermites through their node values with the
    # centred-difference slopes, and those cubics' derivatives as dB/dbeta, dmu_add/dbeta: force and potential from
    # one C1 function. Default off: the runs to BAL-03's end keep the second submission's grid (linear values,
    # centred slopes; residual <= 4.4 mJ there), so their numbers are unchanged. The ring-down runs use it: with the
    # default grid their residual crept to 0.1 % of E by 80-90 ms, the string segments being the only source.
    seg_hermite: bool = False
    # TWIN-RING: record BAL-03's history columns (model.simulate's ``history`` keys) every 10 us, so that the run can
    # feed shot_dynamics' ``timeline``. Default off: nothing computed changes either way.
    record_history: bool = False
    # TWIN-RING: the guards above (tables, uncomputed cells, energy residual) stop the run from the shot's exit on (the
    # bolt's departure, or the nock's brace crossing in a dry fire), not only from BAL-03's end; a state already
    # flagged before the exit is checked again after it. Default off: every existing run is unchanged.
    guard_from_exit: bool = False
    # TWIN-RING settle test (None: off). Counted from the exit: the limb tip (cam axle) displacement from its brace
    # position and the nock's displacement from brace (|s|) each have a running first swing (their largest value since
    # the exit); the run is settled once both stay below settle_frac of it for settle_quiet_ms, and stops there (past
    # BAL-03's end only).
    settle_frac: float | None = None
    settle_quiet_ms: float = 20.0
    # TWIN-RING: the integration step past BAL-03's end (us); None: the run's dt_us throughout (every earlier run)
    dt_after_us: float | None = None

    def label(self) -> str:
        return (f"modes {self.n_modes} (el {self.n_elem}), string seg {self.string_segments}"
                f"{' no-push' if self.seg_no_push else ''}, axle mu {self.axle_mu}, limb_loss {self.limb_loss:.4f}")


# ---------------------------------------------------------------------------------------------------------- beam

def beam_matrices(n_el: int, L: float, EI: float, rhoA: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Euler-Bernoulli Hermite elements, DOF (w, theta) per node, SI. Returns K_e, M (consistent), K_g (per N of
    axial compression)."""
    h = L / n_el
    ke = EI / h**3 * np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h],
                               [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]])
    me = rhoA * h / 420.0 * np.array([[156, 22 * h, 54, -13 * h], [22 * h, 4 * h * h, 13 * h, -3 * h * h],
                                      [54, 13 * h, 156, -22 * h], [-13 * h, -3 * h * h, -22 * h, 4 * h * h]])
    kg = 1.0 / (30.0 * h) * np.array([[36, 3 * h, -36, 3 * h], [3 * h, 4 * h * h, -3 * h, -h * h],
                                      [-36, -3 * h, 36, -3 * h], [3 * h, -h * h, -3 * h, 4 * h * h]])
    n = 2 * (n_el + 1)
    K, M, G = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
    for e in range(n_el):
        i = slice(2 * e, 2 * e + 4)
        K[i, i] += ke
        M[i, i] += me
        G[i, i] += kg
    return K, M, G


@dataclass
class LimbModes:
    n_modes: int
    n_el: int
    L_m: float
    EI_Nm2: float
    rhoA_kgm: float
    t_m: float
    freq_hz: np.ndarray  # at zero axial load
    Phi: np.ndarray  # (n_free_dof, n_modes), mass-normalised
    x_nodes_m: np.ndarray
    curv_nodes: np.ndarray  # (n_nodes, n_modes): w'' of each mode at every node (1/m per unit q)
    Gr: np.ndarray  # Phi^T Kg Phi
    beta: np.ndarray  # family beta (mm)
    c: np.ndarray  # (n_beta, n_modes) coupling, sqrt(kg)
    P: np.ndarray  # limb compression per side (N), family
    static_strain: np.ndarray  # (n_beta, n_nodes) static surface strain (tension side of the drawn state, +)
    eta: np.ndarray  # loss factor per mode
    mass_frac_captured: np.ndarray  # 2 c.c / (2 int rhoA psi_n^2) at every family point


def _station_normals(xy: np.ndarray) -> np.ndarray:
    t = np.gradient(xy, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return np.c_[-t[:, 1], t[:, 0]]


def limb_modes(setup: Any, n_modes: int, n_el: int = 40, eta_cap_hz: float | None = ETA_CAP_HZ,
               eta_scale: float = 1.0, t_mm: float = 5.0) -> LimbModes:
    """Fixed-interface modes of one side's limb pair and their coupling to BAL-03's bow coordinate on the family."""
    fam = setup.family
    mm = setup.mass_model
    df = setup.df_out
    od = df.model_dump() if hasattr(df, "model_dump") else df
    L = float(np.sum(np.linalg.norm(np.diff(np.asarray(fam.pts[0]["limb_xy"], float), axis=0), axis=1))) * 1e-3
    EI = float(od["EI_2limbs_Nmm2"]) * 1e-6  # N m^2, the two limbs of one cam
    lam = float(mm.v("limb_area")) * float(mm.v("limb_density")) * 1e-3  # g/mm per limb = kg/m
    rhoA = float(mm.v("limb_free_mass_per_side")) * 1e-3 / L  # kg/m, both limbs of one side (BAL-01's mass)
    t_m = float(t_mm) * 1e-3  # strip thickness (design limb_thickness_mm)
    K, M, G = beam_matrices(n_el, L, EI, rhoA)
    free = np.arange(2, 2 * n_el)  # clamped root (node 0) and clamped tip (node n_el)
    Kf, Mf, Gf = K[np.ix_(free, free)], M[np.ix_(free, free)], G[np.ix_(free, free)]
    w2, V = eigh(Kf, Mf)
    nm = int(n_modes)
    Phi = V[:, :nm]
    Phi = Phi / np.sqrt(np.einsum("im,ij,jm->m", Phi, Mf, Phi))[None, :]
    freq = np.sqrt(w2[:nm]) / (2 * math.pi)
    Gr = Phi.T @ Gf @ Phi
    x_nodes = np.linspace(0.0, L, n_el + 1)
    # curvature of each mode at the nodes: average of the two elements' end curvatures (Hermite second derivative)
    h = L / n_el
    full = np.zeros((2 * (n_el + 1), nm))
    full[free] = Phi
    curv = np.zeros((n_el + 1, nm))
    cnt = np.zeros(n_el + 1)
    for e in range(n_el):
        d = full[2 * e:2 * e + 4]
        # w'' at xi = 0 and 1 for Hermite shape functions
        b0 = np.array([-6 / h**2, -4 / h, 6 / h**2, -2 / h])
        b1 = np.array([6 / h**2, 2 / h, -6 / h**2, 4 / h])
        curv[e] += b0 @ d
        curv[e + 1] += b1 @ d
        cnt[e] += 1
        cnt[e + 1] += 1
    curv /= cnt[:, None]
    # static shapes on the family: normal velocity per unit beta at every limb station, mapped to the nodes
    beta = family_beta(fam)
    limb = np.array([p["limb_xy"] for p in fam.pts], float)  # (n_beta, n_st, 2)
    n_st = limb.shape[1]
    dl = local_quadratic_d1(beta, limb, 1.0)  # mm/mm
    x_st = np.linspace(0.0, L, n_st)
    c = np.zeros((len(beta), nm))
    frac = np.zeros(len(beta))
    strain = np.zeros((len(beta), n_el + 1))
    tdraw = t_m if t_m > 0 else 5e-3
    for i in range(len(beta)):
        nrm = _station_normals(limb[i])
        psi_n = (dl[i] * nrm).sum(-1)
        w = np.interp(x_nodes, x_st, psi_n)
        th = np.gradient(w, x_nodes)
        vec = np.zeros(2 * (n_el + 1))
        vec[0::2], vec[1::2] = w, th
        c[i] = Phi.T @ (Mf @ vec[free])
        frac[i] = float(c[i] @ c[i]) / max(float(vec @ M @ vec), 1e-30)
        # static surface strain from the shape's curvature (limb_xy rounded to 0.01 mm: smoothed by a cubic in s)
        ang = np.unwrap(np.arctan2(np.gradient(limb[i][:, 1]), np.gradient(limb[i][:, 0])))
        pc = np.polyfit(x_st, ang, 5)
        kap = np.polyval(np.polyder(pc), x_nodes)  # 1/m (x in m, angle rad)
        strain[i] = kap * 0.5 * tdraw
    # sign: the drawn state is positive at its most strained node
    j = int(np.argmax(np.abs(strain[-1])))
    if strain[-1, j] < 0:
        strain = -strain
        curv = -curv
    P = np.array([float(p.get("axial_clamp_N") or 0.0) for p in fam.pts])
    eta = np.array([eta_scale * eta_loss(f, eta_cap_hz) for f in freq])
    return LimbModes(n_modes=nm, n_el=n_el, L_m=L, EI_Nm2=EI, rhoA_kgm=rhoA, t_m=tdraw, freq_hz=freq, Phi=Phi,
                     x_nodes_m=x_nodes, curv_nodes=curv, Gr=Gr, beta=beta, c=c, P=P, static_strain=strain, eta=eta,
                     mass_frac_captured=frac)


# --------------------------------------------------------------------------------------------------------- string

@dataclass
class StringTables:
    n_seg: int
    rho_kgm: float
    m_particle_kg: float
    m_nock_kg: float  # both halves: nock-end shares + centre piece + arcs on the nock
    l0_mm: float  # chord length at release (particle masses)
    beta: np.ndarray
    B: np.ndarray  # (n_beta, 2) cam tangent point, mm
    dB: np.ndarray  # dB/dbeta
    mu_add_g: np.ndarray  # added to the bow's mu, both sides: cam-end shares + wrap on the cam


def string_tables(setup: Any, f: Fields, n_seg: int, chord_at_release_mm: float) -> StringTables:
    fam = setup.family
    mm = setup.mass_model
    rho = float(mm.v("string_primary_linear_density")) * 1e-3  # g/mm = kg/m
    beta = family_beta(fam)
    B = np.array([p["primary_tangent_xy"] for p in fam.pts], float)
    dB = local_quadratic_d1(beta, B, 1.0)
    axle = np.array([p["axle_xy"] for p in fam.pts], float)
    phi = np.radians([p["phi_deg"] for p in fam.pts])
    v_ax = local_quadratic_d1(beta, axle, 1.0)
    w_cam = local_quadratic_d1(beta, phi, 1.0)
    r = fam.pin_r
    ky = fam.kink_y
    # span on the family: from the nock arc's tangent point to B (nock at draw s on the family)
    A = np.c_[fam.x_brace - fam.s, np.full(len(beta), ky)]
    span = np.linalg.norm(B - A, axis=1)
    wrap = np.clip(fam.Lp - ky - r * math.pi / 2.0 - span, 0.0, None)
    r_wrap = np.linalg.norm(B - axle, axis=1)
    m_p = rho * chord_at_release_mm / n_seg  # g
    mu_add = 2.0 * (rho * wrap * ((v_ax**2).sum(-1) + (r_wrap * w_cam) ** 2) + 0.5 * m_p * (dB**2).sum(-1))
    m_nock = 2.0 * (rho * (ky + r * math.pi / 2.0) + 0.5 * m_p)
    return StringTables(n_seg=n_seg, rho_kgm=rho, m_particle_kg=m_p * 1e-3, m_nock_kg=m_nock * 1e-3,
                        l0_mm=chord_at_release_mm, beta=beta, B=B, dB=dB, mu_add_g=mu_add)


# ------------------------------------------------------------------------------------------------------ the shot

@dataclass
class LossResult:
    bolt_g: float
    E_shot_J: float
    v_bolt_mps: float
    KE_bolt_J: float
    efficiency: float
    t_exit_ms: float
    separations: int
    exit_partition_J: dict[str, float]
    end_partition_J: dict[str, float]
    energy_residual_max_J: float
    peaks: dict[str, float]
    peaks_t_ms: dict[str, float]
    stroke_peaks: dict[str, float]
    stop_peaks: dict[str, float]
    strain: dict[str, Any] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)
    t_end_ms: float = 0.0
    nock_speed_brace_mps: float | None = None
    modes_hz: list[float] = field(default_factory=list)
    seg_clip_J: float = 0.0  # energy the no-push clip took out (to the run's end), counted in the residual
    seg_tension_min_N: float | None = None  # lowest segment tension to BAL-03's end (negative: the segment pushes)
    seg_tension_abs_max_slack_N: float | None = None  # largest |lowest segment tension| while the mean is slack
    residual_after_stop_max_J: float = 0.0
    flags: dict[str, Any] = field(default_factory=dict)
    # TWIN-RING (opts.record_history): model.simulate's history columns, every 10 us, to the run's end
    history: dict[str, list[float]] = field(default_factory=dict)
    t_stop_ms: float | None = None  # BAL-03's end in this run (its stop rule); None when the run ended before it


def _interp_rows(beta_grid: np.ndarray, rows: np.ndarray, b: float, slope_past: bool = False) -> np.ndarray:
    """Linear interpolation in beta of table rows; past brace (b < 0) held, or extrapolated with the slope at brace."""
    if b <= beta_grid[0]:
        if slope_past:
            j1 = int(np.searchsorted(beta_grid, beta_grid[0] + 1.0))  # slope over the first mm of beta (noise)
            sl = (rows[j1] - rows[0]) / (beta_grid[j1] - beta_grid[0])
            return rows[0] + sl * (b - beta_grid[0])
        return rows[0]
    if b >= beta_grid[-1]:
        return rows[-1]
    i = int(np.searchsorted(beta_grid, b)) - 1
    w = (b - beta_grid[i]) / (beta_grid[i + 1] - beta_grid[i])
    return rows[i] + w * (rows[i + 1] - rows[i])


class _Grid:
    """Uniform grid in beta (BAL-03's Fields grid) of extra columns, python lists for speed."""

    def __init__(self, xu: np.ndarray, cols: list[np.ndarray], slopes: dict[int, int] | None = None):
        self.x0, self.h, self.n = float(xu[0]), float(xu[1] - xu[0]), len(xu) - 1
        self.cols = [np.asarray(c, float).tolist() for c in cols]
        # slopes {k: j}: column j is interpolated by the cubic Hermite through its node values with the node
        # slopes of column k, and column k is returned as that cubic's derivative. Value and derivative then come
        # from one C1 function, so that a force taken from k is the exact gradient of a potential (or kinetic
        # term) taken from j, and continuous across the nodes
        self.slopes = dict(slopes or {})

    def at(self, x: float) -> list[float]:
        u = (x - self.x0) / self.h
        i = int(u)
        if i < 0:
            i = 0
        elif i >= self.n:
            i = self.n - 1
        f_ = u - i
        out = [c[i] + f_ * (c[i + 1] - c[i]) for c in self.cols]
        if self.slopes:
            t2 = f_ * f_
            t3 = t2 * f_
            h = self.h
            for k_, j_ in self.slopes.items():
                p0, p1 = self.cols[j_][i], self.cols[j_][i + 1]
                m0, m1 = self.cols[k_][i], self.cols[k_][i + 1]
                out[j_] = ((2 * t3 - 3 * t2 + 1) * p0 + (t3 - 2 * t2 + f_) * h * m0 + (-2 * t3 + 3 * t2) * p1
                           + (t3 - t2) * h * m1)
                out[k_] = ((6 * t2 - 6 * f_) * (p0 - p1) / h + (3 * t2 - 4 * f_ + 1) * m0
                           + (3 * t2 - 2 * f_) * m1)
        return out


def simulate_losses(f: Fields, setup: Any, opts: LossOptions, m_bolt_g: float, e_shot_j: float, x_latched_B: float,
                    zeta: float = ZETA_NOMINAL, rail_mu: float = RAIL_MU_NOMINAL, dt_us: float = 0.5,
                    crossbow_mass_g: float = 1880.79, t_max_ms: float = 40.0, dry_fire_past_brace: bool = False,
                    modes: LimbModes | None = None) -> LossResult:
    """One shot of BAL-03's model with the terms of ``opts`` (module doc). Same start, end and departure rules as
    ``model.simulate``. Dry fire stops at the nock's brace crossing unless dry_fire_past_brace (indication only)."""
    fam = f.fam
    ix = f.ix
    tab, tab_s = f.tab, f.tab_s
    poly3 = f.poly.eval3
    mb = m_bolt_g * 1e-3
    dt = dt_us * 1e-6
    I_TP, I_DTP, I_K, I_DK, I_MU, I_DMU = (ix[k] for k in ("tp", "dtp", "k", "dk", "mu", "dmu"))
    I_DUC, I_UC, I_RATIO, I_UPX, I_UPY = ix["dUc"], ix["Uc"], ix["ratio"], ix["upx"], ix["upy"]
    I_USX, I_USY, I_PHI, I_TIP, I_DP, I_DS = (ix[k] for k in ("usx", "usy", "phi", "tip", "dp", "ds"))
    I_VAXX, I_VAXY, I_VPHI, I_VTIP = (ix[k] for k in ("vaxx", "vaxy", "vphi", "vtip"))
    I_AAXX, I_AAXY, I_APHI, I_ATIP = (ix[k] for k in ("aaxx", "aaxy", "aphi", "atip"))
    f_fric = rail_mu * mb * G_ACC
    v_eta = 0.05
    limb_loss = float(opts.limb_loss)
    d2r = math.pi / 180.0
    bod = fam.bodies
    m_c, i_c = bod["cam_kg"], bod["cam_I_axle_kgm2"]
    ccx, ccy = bod["cam_com_m"]
    m_r, (crx, cry) = bod["tip_rest_kg"], bod["tip_rest_com_m"]
    m_l, (clx, cly) = bod["limb_tip_rigid_kg"], bod["limb_tip_rigid_com_m"]
    xu = np.asarray(tab.xu)

    # ---- limb modes
    nm = int(opts.n_modes)
    if nm > 0:
        lm = modes if (modes is not None and modes.n_modes == nm and modes.n_el == opts.n_elem) else limb_modes(
            setup, nm, opts.n_elem, opts.modal_eta_cap_hz, opts.modal_eta_scale, opts.limb_t_mm)
        bb = lm.beta
        cg = np.array([_interp_rows(bb, lm.c, x) for x in xu])
        pg = np.array([_interp_rows(bb, lm.P, x) for x in xu])
        dcg = np.gradient(cg, tab.h, axis=0)
        dpg = np.gradient(pg, tab.h)
        mgrid = _Grid(xu, [cg[:, i] for i in range(nm)] + [dcg[:, i] for i in range(nm)] + [pg, dpg])
        lam_ = (2 * math.pi * lm.freq_hz) ** 2
        Gr = lm.Gr.tolist()
        dmp = (lm.eta * 2 * math.pi * lm.freq_hz).tolist()  # 2 zeta omega = eta omega
        lam_l = lam_.tolist()
    else:
        lm = None
        mgrid = None

    # ---- string
    ns = int(opts.string_segments)
    s0 = float(fam.x_brace - x_latched_B)
    b_start = f.beta_at_energy(e_shot_j)
    if ns > 0:
        bb_f = family_beta(fam)
        B0 = _interp_rows(bb_f, np.array([p["primary_tangent_xy"] for p in fam.pts], float), b_start)
        A0 = np.array([fam.x_brace - s0, fam.kink_y])
        chord0 = float(np.linalg.norm(B0 - A0))
        stt = string_tables(setup, f, ns, chord0)
        # B on the grid: the family's tangent point, past brace extrapolated with its fitted slope at brace; dB/dbeta
        # is the derivative of that same column (so that the force on beta is the gradient of the potential)
        bcols = []
        for k_ in (0, 1):
            col = np.array([_interp_rows(stt.beta, stt.B[:, k_], x) for x in xu])
            past = xu < stt.beta[0]
            col[past] = stt.B[0, k_] + stt.dB[0, k_] * (xu[past] - stt.beta[0])
            bcols.append(col)
        sgrid = _Grid(xu, bcols + [np.gradient(c_, tab.h) for c_ in bcols]
                      + [np.array([_interp_rows(stt.beta, stt.mu_add_g, x) for x in xu])])
        mu_add = np.asarray(sgrid.cols[4])
        sgrid.cols.append(np.gradient(mu_add, tab.h).tolist())
        if opts.seg_hermite:
            # audit BAL-11.2 F1 (LossOptions.seg_hermite). Tried first: plain cell slopes of the linear columns
            # (exact but discontinuous at the nodes: dry-fire residual 14.7 / 25.2 / 3.6 mJ at dt 0.5 / 0.25 /
            # 0.125 us) and a PCHIP B(beta) (dry fire 1.3 / 21.4 mJ at dt 0.5 / 0.25). Neither kept.
            sgrid.slopes = {2: 0, 3: 1, 5: 4}
        m_p = stt.m_particle_kg
        m_nock_str = stt.m_nock_kg
        k_seg_fac = ns * f.ea  # N*mm: k_seg = N EA / l (N/mm) with l in mm
    else:
        stt = None
        sgrid = None

    seg_no_push = bool(opts.seg_no_push)
    axle_mu = float(opts.axle_mu)
    r_pin = float(opts.pin_r_mm) * 1e-3

    def nock_mass(s: float) -> tuple[float, float]:
        if ns > 0:
            return m_nock_str, 0.0
        ms, dms = tab_s.at(abs(s))
        return ms * 1e-3, (dms if s >= 0 else -dms)

    def loads(row, ten: float, bd: float, bdd: float) -> tuple[float, ...]:
        upx, upy = -row[I_UPX], -row[I_UPY]
        usx, usy = row[I_USX], row[I_USY]
        b2 = bd * bd * 1e3
        a_ax = row[I_VAXX] * bdd + row[I_AAXX] * b2
        a_ay = row[I_VAXY] * bdd + row[I_AAXY] * b2
        w_c = row[I_VPHI] * d2r * 1e3 * bd
        al_c = (row[I_VPHI] * bdd + row[I_APHI] * b2) * d2r * 1e3
        ph = row[I_PHI] * d2r
        c, s_ = math.cos(ph), math.sin(ph)
        rcx, rcy = c * ccx - s_ * ccy, s_ * ccx + c * ccy
        ts = (i_c * al_c + m_c * (rcx * a_ay - rcy * a_ax) - ten * row[I_DP] * 1e-3) / (row[I_DS] * 1e-3)
        fx, fy = ten * upx + ts * usx, ten * upy + ts * usy
        px = fx - m_c * (a_ax - al_c * rcy - w_c * w_c * rcx)
        py = fy - m_c * (a_ay + al_c * rcx - w_c * w_c * rcy)
        th = row[I_TIP] * d2r
        ct, st_ = math.cos(th), math.sin(th)
        w_t = row[I_VTIP] * d2r * 1e3 * bd
        al_t = (row[I_VTIP] * bdd + row[I_ATIP] * b2) * d2r * 1e3
        rrx, rry = ct * crx - st_ * cry, st_ * crx + ct * cry
        qx = px - m_r * (a_ax - al_t * rry - w_t * w_t * rrx)
        qy = py - m_r * (a_ay + al_t * rrx - w_t * w_t * rry)
        rlx, rly = ct * clx - st_ * cly, st_ * clx + ct * cly
        lx = qx - m_l * (a_ax - al_t * rly - w_t * w_t * rlx)
        ly = qy - m_l * (a_ay + al_t * rlx - w_t * w_t * rly)
        return fx, fy, ts, px, py, qx, qy, lx, ly

    # state vector: [s, sd, b, bd, q(nm), qd(nm), (px, py, vx, vy) x (ns-1)]
    n_p = max(ns - 1, 0)
    iq, iqd, ip = 4, 4 + nm, 4 + 2 * nm

    def evaluate(y: list[float], contact: bool, want_parts: bool = False):
        """Accelerations, loss power and (on demand) the energy parts and loads of state y."""
        s, sd, b, bd = y[0], y[1], y[2], y[3]
        row = tab.at(b)
        tp, dtp, k, dk = row[I_TP], row[I_DTP], row[I_K], row[I_DK]
        mu = row[I_MU] * 1e-3
        dmu = row[I_DMU]
        if ns > 0:
            sg = sgrid.at(b)
            mu += sg[4] * 1e-3
            dmu += sg[5]
        delta, ex, dd_db = poly3(b, s)
        dd = ex * sd + dd_db * bd  # m/s
        # ---- string chain
        fAx = fAy = fBx = fBy = 0.0
        p_clip = 0.0
        t_min_seg = math.inf
        v_seg = 0.0
        part_acc: list[float] = []
        ke_part = 0.0
        if ns > 0:
            Ax, Ay = fam.x_brace - s, fam.kink_y
            vAx, vAy = -sd, 0.0
            Bx, By, dBx, dBy = sg[0], sg[1], sg[2], sg[3]
            vBx, vBy = dBx * bd, dBy * bd
            pts = [(Ax, Ay)] + [(y[ip + 4 * j], y[ip + 4 * j + 1]) for j in range(n_p)] + [(Bx, By)]
            vel = [(vAx, vAy)] + [(y[ip + 4 * j + 2], y[ip + 4 * j + 3]) for j in range(n_p)] + [(vBx, vBy)]
            ls, es, lrate = [], [], []
            for j in range(ns):
                dx, dy = pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]
                lj = math.hypot(dx, dy)
                exj, eyj = dx / lj, dy / lj
                ls.append(lj)
                es.append((exj, eyj))
                lrate.append(exj * (vel[j + 1][0] - vel[j][0]) + eyj * (vel[j + 1][1] - vel[j][1]))
            cx_, cy_ = Bx - Ax, By - Ay
            lc = math.hypot(cx_, cy_)
            ecx, ecy = cx_ / lc, cy_ / lc
            lc_rate = ecx * (vBx - vAx) + ecy * (vBy - vAy)
            ext = sum(ls) - lc
            ext_rate = sum(lrate) - lc_rate
            delta += ext
            dd += ext_rate
            lbar = sum(ls) / ns
            lbar_rate = sum(lrate) / ns
            k_seg = k_seg_fac / lc  # N/mm
            c_seg = zeta * 2.0 * math.sqrt(k_seg * 1e3 * m_p)
            dev = [ls[j] - lbar for j in range(ns)]
            devr = [lrate[j] - lbar_rate for j in range(ns)]
            v_seg = 0.5 * k_seg * sum(d_ * d_ for d_ in dev) * 1e-3  # J, one half
        t_el = tp + k * delta
        if t_el <= 0.0:
            ten = 0.0
            p_d = 0.0
            v_pot = row[I_UC] - tp * tp / k * 1e-3
            f_s = 0.0
            f_b = -row[I_DUC] + 2.0 * tp * dtp / k - tp * tp * dk / (k * k)
        else:
            c = zeta * math.sqrt(2.0 * k * 1e3 * (row[I_MU] * 1e-3)) if row[I_MU] > 0 else 0.0
            ten = t_el + c * dd
            if ten < 0.0:
                ten = 0.0
            p_d = 2.0 * (ten - t_el) * dd
            v_pot = row[I_UC] + (2.0 * tp * delta + k * delta * delta) * 1e-3
            f_s = -2.0 * ten * ex
            f_b = -row[I_DUC] - 2.0 * dtp * delta - dk * delta * delta - 2.0 * ten * dd_db
        if ns > 0:
            v_pot += 2.0 * v_seg
            # segment tensions and forces on the ends and particles (one half; the other mirrors in y)
            tj = []
            for j in range(ns):
                tsd = c_seg * devr[j]
                t_j = ten + k_seg * dev[j] + tsd
                p_d += 2.0 * tsd * devr[j]
                if t_j < t_min_seg:
                    t_min_seg = t_j
                if seg_no_push and t_j < 0.0:
                    p_clip += 2.0 * (-t_j) * lrate[j]  # power the clip takes out of the mechanical energy
                    t_j = 0.0
                tj.append(t_j)
            # end A (nock): chain pull minus the chord term already in delta_geom's derivative
            fAx = tj[0] * es[0][0] - ten * ecx
            fAy = tj[0] * es[0][1] - ten * ecy
            fBx = -tj[-1] * es[-1][0] + ten * ecx
            fBy = -tj[-1] * es[-1][1] + ten * ecy
            f_s += 2.0 * (-fAx)  # dA/ds = (-1, 0)
            f_b += 2.0 * (fBx * dBx + fBy * dBy)
            for j in range(n_p):
                fx = tj[j + 1] * es[j + 1][0] - tj[j] * es[j][0]
                fy = tj[j + 1] * es[j + 1][1] - tj[j] * es[j][1]
                part_acc.append(fx / m_p)
                part_acc.append(fy / m_p)
                vx, vy = vel[j + 1]
                ke_part += 0.5 * m_p * (vx * vx + vy * vy)
            ke_part *= 2.0
        p_loss = p_d
        if limb_loss > 0.0:
            fl = limb_loss * abs(row[I_DUC]) * math.tanh(bd / v_eta)
            f_b -= fl
            p_loss += fl * bd
        # ---- modes
        qk = 0.0
        q_r: list[float] = []
        cvec: list[float] = []
        e_modes = 0.0
        if nm > 0:
            mg = mgrid.at(b)
            cvec = mg[:nm]
            dcv = mg[nm:2 * nm]
            P, dP = mg[2 * nm], mg[2 * nm + 1]
            q = y[iq:iq + nm]
            qd = y[iqd:iqd + nm]
            Kq = []
            for i in range(nm):
                gi = Gr[i]
                gq = sum(gi[j] * q[j] for j in range(nm))
                Kq.append(lam_l[i] * q[i] - P * gq)
                qk += q[i] * gq
            # generalized force on beta from the axial load's change: -2 x 1/2 q^T (-dP Gr) q per mm -> N
            f_b += dP * qk * 1e3
            for i in range(nm):
                r_i = -dcv[i] * 1e3 * bd * bd - Kq[i] - dmp[i] * qd[i]
                q_r.append(r_i)
                p_loss += 2.0 * dmp[i] * qd[i] * qd[i]
                e_modes += 0.5 * qd[i] * qd[i] + 0.5 * q[i] * Kq[i] + bd * cvec[i] * qd[i]
            e_modes *= 2.0
            v_pot += 0.0
        # ---- accelerations
        ms, dms = nock_mass(s)
        fr = 0.0
        if contact and mb > 0.0:
            fr = f_fric if sd < 0.0 else (-f_fric if sd > 0.0 else 0.0)
        m_n = ms + (mb if contact else 0.0)
        s_dd = (f_s + fr - 0.5 * dms * sd * sd) / m_n
        rhs_b = f_b - 0.5 * dmu * bd * bd
        mu_eff = mu
        if nm > 0:
            for i in range(nm):
                rhs_b -= 2.0 * cvec[i] * q_r[i]
                mu_eff -= 2.0 * cvec[i] * cvec[i]
        b_dd = rhs_b / mu_eff
        f_ax = 0.0
        ld = None
        if axle_mu > 0.0 or want_parts:
            ld = loads(row, ten, bd, b_dd)
        if axle_mu > 0.0:
            fpin = math.hypot(ld[3], ld[4])
            dth = (row[I_VPHI] - row[I_VTIP]) * d2r  # rad per mm of beta
            w_rel = dth * 1e3 * bd
            torque = axle_mu * r_pin * fpin
            f_ax = -2.0 * torque * math.tanh(w_rel / 1.0) * dth * 1e3
            rhs_b += f_ax
            b_dd = rhs_b / mu_eff
            p_loss += -f_ax * bd
            if want_parts:
                ld = loads(row, ten, bd, b_dd)
        qdd = [q_r[i] - cvec[i] * b_dd for i in range(nm)]
        p_loss += abs(fr * sd) if contact else 0.0
        dy = [sd * 1e3, s_dd, bd * 1e3, b_dd]
        if nm > 0:
            dy += [v * 1e3 for v in y[iqd:iqd + nm]]  # q in sqrt(kg) mm
            dy += qdd
        for j in range(n_p):
            dy += [y[ip + 4 * j + 2] * 1e3, y[ip + 4 * j + 3] * 1e3, part_acc[2 * j], part_acc[2 * j + 1]]
        dy.append(p_clip)
        dy.append(p_loss)
        if not want_parts:
            return dy, None
        info = {"t_min_seg": t_min_seg, "ten": ten, "delta": delta, "v_pot": v_pot, "row": row, "mu": mu, "ld": ld, "ke_part": ke_part,
                "e_modes": e_modes, "ms": ms, "b_dd": b_dd, "string_seg_J": 2.0 * v_seg, "q_pe_ke": e_modes}
        return dy, info

    # q is integrated in sqrt(kg)*mm so that every position is in mm; convert to SI where used
    # (handled by scaling: the y entries for q are mm-based, so divide by 1e3 when used)
    # -> to keep one convention, store q in SI (sqrt(kg) m) and integrate qd * 1 (not 1e3):
    def deriv(y, contact, parts=False):
        dy, info = evaluate(y, contact, parts)
        if nm > 0:
            for i in range(nm):
                dy[4 + i] /= 1e3  # q in sqrt(kg) m, qd in sqrt(kg) m/s
        return dy, info

    # ---- initial state
    y = [s0, 0.0, b_start, 0.0] + [0.0] * (2 * nm)
    if ns > 0:
        sg0 = sgrid.at(b_start)
        Ax, Ay = fam.x_brace - s0, fam.kink_y
        for j in range(1, ns):
            u = j / ns
            y += [Ax + u * (sg0[0] - Ax), Ay + u * (sg0[1] - Ay), 0.0, 0.0]
    if nm > 0:
        # start in static equilibrium of the modes under the release accelerations is not known; start at rest,
        # undeflected: the bow is held still before release (beta_dd = 0), so q = 0 is the held state
        pass
    contact = mb > 0.0
    _, info0 = deriv(y, contact, True)
    e0_pot = info0["v_pot"]

    def total_energy(y_, info_, contact_, vbolt_):
        ms = info_["ms"]
        mu = info_["mu"]
        e = info_["v_pot"] + 0.5 * ms * y_[1] ** 2 + 0.5 * mu * y_[3] ** 2 + info_["ke_part"] + info_["e_modes"]
        e += 0.5 * mb * (y_[1] if contact_ else vbolt_) ** 2
        return e

    e0 = total_energy(y, info0, contact, 0.0)
    loss = chatter = fric_free = clip = 0.0
    t = 0.0
    n_sep = 0
    t_last_sep = None
    xbolt, vbolt = y[0], 0.0
    exit_rec: dict[str, Any] = {}
    exit_part: dict[str, float] = {}
    resid_max = 0.0
    nock_brace_v = None
    n_max = int((t_max_ms + opts.t_after_ms) * 1e-3 / dt)
    strain_n = max(1, int(round(opts.strain_every_us / dt_us)))
    rec_n = max(1, int(round(10.0 / dt_us)))
    step0 = 0  # TWIN-RING (dt_after_us): the step from which rec_n and strain_n count; 0 = every run before it
    strain_hist: list[tuple[float, list[float]]] = []
    t_stop = None
    peaks = {k_: 0.0 for k_ in ("Tp", "Ts", "pin", "clamp")}
    peaks_t = {k_: 0.0 for k_ in peaks}
    stroke = {k_: 0.0 for k_ in peaks}
    stop = {k_: 0.0 for k_ in peaks}
    reached = False
    mterm_names = list(fam.mu_beta_terms.keys())
    mterm_rows = np.array([np.asarray(fam.mu_beta_terms[k_], float) for k_ in mterm_names]).T
    beta_f = family_beta(fam)

    def partition(y_, info_, v_bolt_):
        ms = info_["ms"]
        mu = info_["mu"]
        bd = y_[3]
        terms = _interp_rows(beta_f, mterm_rows, y_[2])
        tot = float(np.sum(terms))
        mu_bow = info_["row"][I_MU] * 1e-3
        ke_bow = 0.5 * mu_bow * bd * bd
        split = {f"bow_KE_{k_}_J": (ke_bow * float(terms[i]) / tot if tot > 0 else 0.0) for i, k_ in enumerate(mterm_names)}
        str_mu = 0.5 * (mu - mu_bow) * bd * bd
        p = {
            "bolt_J": 0.5 * mb * v_bolt_ * v_bolt_,
            "string_KE_J": 0.5 * ms * y_[1] ** 2 + info_["ke_part"] + str_mu,
            **split,
            "limb_vibration_J": info_["e_modes"],
            "bow_PE_above_brace_J": info_["row"][I_UC] - fam.U_brace,
            "string_stretch_J": info_["v_pot"] - info_["row"][I_UC],
            "losses_J": loss,
            "rail_friction_free_J": fric_free,
            "recontact_loss_J": chatter,
            "released_at_release_J": (fam.U_brace + e_shot_j) - e0,
        }
        return p

    # strain history (without modes: the static part only, on a one-mode build of the same beam)
    lms = lm if lm is not None else limb_modes(setup, 1, opts.n_elem, t_mm=opts.limb_t_mm)

    def strain_now(y_):
        st = _interp_rows(lms.beta, lms.static_strain, y_[2], True)
        if lm is None:
            return st
        q = np.asarray(y_[iq:iq + nm])
        return st + 0.5 * lm.t_m * (lm.curv_nodes @ q)

    # guards for runs past BAL-03's end (audit BAL-11.1 F1): the wrap table's domain and the energy residual
    s_min_tab, b_min_tab = float(f.wrap["s"][0]), float(f.wrap["beta"][0])
    tol = float(opts.residual_tol_J) if opts.residual_tol_J is not None else 1e-3 * float(e_shot_j)
    flags: dict[str, Any] = {"left_tables_t_ms": None, "residual_exceeded_t_ms": None, "rung_down_t_ms": None,
                             "residual_tol_J": tol, "extrapolated_t_ms": None,
                             "table_mask": "computed" in f.wrap}
    w_mask = f.wrap["computed"].tolist() if "computed" in f.wrap else None
    w_beta = [float(v) for v in f.wrap["beta"]]
    w_s = [float(v) for v in f.wrap["s"]]
    resid_after = 0.0
    s_lo, b_lo = math.inf, math.inf
    v_stop = None
    t_dep_ring = None  # departure (bolt) or brace crossing (dry fire): ring-down counted from there
    ring_peak = 0.0
    ring_last_big = None
    seg_min = math.inf  # lowest segment tension before t_stop (N), and with the mean tension slack
    seg_abs_slack = 0.0
    guard_exit = bool(opts.guard_from_exit)
    guard_tab = guard_exit or opts.t_after_ms > 0.0  # the two table guards (SHOT-SEAM: every long run, from the exit on)

    def exited() -> bool:
        # the bolt has left (and is not back on the string), or the dry-fire nock has crossed brace
        return (mb > 0.0 and not contact and t_last_sep is not None) or (mb == 0.0 and nock_brace_v is not None)

    settle_on = opts.settle_frac is not None
    I_AXX, I_AXY = ix["axx"], ix["axy"]
    row0 = tab.at(0.0)
    ax0, ay0 = row0[I_AXX], row0[I_AXY]  # the cam axle (limb tip) at brace
    sw_tip = sw_nock = 0.0
    t_sw0 = t_big = None
    hist: dict[str, list[float]] | None = None
    if opts.record_history:
        hist = {k_: [] for k_ in ("t_s", "s_mm", "bolt_s_mm", "v_nock_mps", "v_bolt_mps", "beta_mm", "Tp_N", "Ts_N",
                                  "cam_x_N", "cam_y_N", "pin_x_N", "pin_y_N", "pin_N", "clamp_x_N", "clamp_y_N",
                                  "clamp_N", "delta_mm", "contact", "E_residual_J")}
    step = 0
    while step < n_max:
        k1, info = deriv(y, contact, True)
        if contact and mb > 0.0:
            fr = f_fric if y[1] < 0.0 else 0.0
            if k1[1] > fr / mb + 1e-9:
                contact = False
                n_sep += 1
                t_last_sep = t
                xbolt, vbolt = y[0], y[1]
                k1, info = deriv(y, contact, True)
                exit_part = partition(y, info, vbolt)
        ld = info["ld"]
        q = {"Tp": info["ten"], "Ts": ld[2], "pin": math.hypot(ld[3], ld[4]), "clamp": math.hypot(ld[5], ld[6])}
        if t_stop is None:
            if y[2] <= 0.0:
                reached = True
            for k_, v_ in q.items():
                if v_ > peaks[k_]:
                    peaks[k_], peaks_t[k_] = v_, t
                if reached and y[2] <= 0.0 and v_ > stop[k_]:
                    stop[k_] = v_
                if not reached and v_ > stroke[k_]:
                    stroke[k_] = v_
            if ns > 0:
                seg_min = min(seg_min, info["t_min_seg"])
                if info["ten"] <= 0.0:
                    seg_abs_slack = max(seg_abs_slack, abs(info["t_min_seg"]))
        if (step - step0) % rec_n == 0:
            resid = total_energy(y, info, contact, vbolt) + loss + chatter + fric_free + clip - e0
            if hist is not None:
                for k_, v_ in (("t_s", t), ("s_mm", y[0]), ("bolt_s_mm", y[0] if contact else xbolt),
                               ("v_nock_mps", -y[1]), ("v_bolt_mps", -(y[1] if contact else vbolt)), ("beta_mm", y[2]),
                               ("Tp_N", info["ten"]), ("Ts_N", ld[2]), ("cam_x_N", ld[0]), ("cam_y_N", ld[1]),
                               ("pin_x_N", ld[3]), ("pin_y_N", ld[4]), ("pin_N", q["pin"]), ("clamp_x_N", ld[5]),
                               ("clamp_y_N", ld[6]), ("clamp_N", q["clamp"]), ("delta_mm", info["delta"]),
                               ("contact", 1.0 if contact else 0.0), ("E_residual_J", resid)):
                    hist[k_].append(float(v_))
            if t_stop is None and not (guard_exit and exited()):
                resid_max = max(resid_max, abs(resid))
            else:
                resid_after = max(resid_after, abs(resid))
                if abs(resid) > tol:
                    flags["residual_exceeded_t_ms"] = t * 1e3
                    flags["stop_reason"] = "residual"
                    break
        if y[0] < s_lo:
            s_lo = y[0]
        if y[2] < b_lo:
            b_lo = y[2]
        if (y[0] < s_min_tab or y[2] < b_min_tab) and flags["left_tables_t_ms"] is None:
            flags["left_tables_t_ms"] = t * 1e3
            flags["left_tables_by"] = "s" if y[0] < s_min_tab else "beta"
            if (t_stop is not None or (guard_tab and exited())) and opts.stop_outside_tables:
                flags["stop_reason"] = "left_tables"
                break
        elif guard_tab and opts.stop_outside_tables and (y[0] < s_min_tab or y[2] < b_min_tab) and exited():
            flags["left_tables_after_exit_t_ms"] = t * 1e3
            flags["stop_reason"] = "left_tables"
            break
        # audit BAL-11.2 F1: a state in a grid cell whose corners the wrap routine did not compute (skipped by the
        # band or filled by extrapolation along s) is on extrapolated geometry: flagged, and stopped past BAL-03's end
        if w_mask is not None and (step - step0) % rec_n == 0 and (flags["extrapolated_t_ms"] is None
                                                         or (guard_tab and exited())):
            i_ = min(max(bisect_right(w_beta, y[2]) - 1, 0), len(w_beta) - 2)
            j_ = min(max(bisect_right(w_s, y[0]) - 1, 0), len(w_s) - 2)
            if not (w_mask[i_][j_] and w_mask[i_ + 1][j_] and w_mask[i_][j_ + 1] and w_mask[i_ + 1][j_ + 1]):
                if flags["extrapolated_t_ms"] is None:
                    flags["extrapolated_t_ms"] = t * 1e3
                    flags["extrapolated_at"] = (float(y[0]), float(y[2]))
                if (t_stop is not None or (guard_tab and exited())) and opts.stop_outside_tables:
                    flags["stop_reason"] = "extrapolated"
                    break
        if settle_on and (step - step0) % rec_n == 0:
            if exited():
                row_ = info["row"]
                amp_tip = math.hypot(row_[I_AXX] - ax0, row_[I_AXY] - ay0)
                amp_nock = abs(y[0])
                if amp_tip > sw_tip:
                    sw_tip = amp_tip
                if amp_nock > sw_nock:
                    sw_nock = amp_nock
                if t_sw0 is None:
                    t_sw0 = t
                if amp_tip > opts.settle_frac * sw_tip or amp_nock > opts.settle_frac * sw_nock:
                    t_big = t
                if t_stop is not None and t_big is not None and t - t_big >= opts.settle_quiet_ms * 1e-3:
                    flags["settled_t_ms"] = t_big * 1e3
                    flags["stop_reason"] = "settled"
                    break
        if (step - step0) % strain_n == 0:
            eps_now = strain_now(y)
            strain_hist.append((t, eps_now.tolist(), 1.0 if (contact or mb == 0.0) else 0.0))
            if (mb > 0.0 and (contact or t_last_sep is None)) or (mb == 0.0 and nock_brace_v is None):
                t_dep_ring = None  # not departed (a re-contact restarts the count)
                ring_peak, ring_last_big = 0.0, None
            elif t_dep_ring is None:
                t_dep_ring = t
            if t_dep_ring is not None and opts.ringdown:
                rev_now = float(-eps_now.min())
                if rev_now > ring_peak:
                    ring_peak = rev_now
                if ring_peak > 0.0 and rev_now > opts.ringdown_frac * ring_peak:
                    ring_last_big = t
                if ring_last_big is not None and t - ring_last_big >= opts.ringdown_quiet_ms * 1e-3                         and t_stop is not None:
                    flags["rung_down_t_ms"] = t * 1e3
                    break

        def dv(yy):
            return deriv(yy, contact)[0]

        n = len(y)
        k2 = dv([y[i] + 0.5 * dt * k1[i] for i in range(n)])
        k3 = dv([y[i] + 0.5 * dt * k2[i] for i in range(n)])
        k4 = dv([y[i] + dt * k3[i] for i in range(n)])
        s_prev, sd_prev = y[0], y[1]
        y = [y[i] + dt / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(n)]
        loss += dt / 6.0 * (k1[-1] + 2 * k2[-1] + 2 * k3[-1] + k4[-1])
        clip += dt / 6.0 * (k1[-2] + 2 * k2[-2] + 2 * k3[-2] + k4[-2])
        t += dt
        step += 1
        if not contact and mb > 0.0:
            if vbolt < 0.0:
                v_new = min(0.0, vbolt + f_fric / mb * dt)
                fric_free += 0.5 * mb * (vbolt * vbolt - v_new * v_new)
                xbolt += 0.5 * (vbolt + v_new) * dt * 1e3
                vbolt = v_new
            if y[0] < xbolt and t_stop is None:
                ms, _ = nock_mass(y[0])
                v_new = (ms * y[1] + mb * vbolt) / (ms + mb)
                chatter += 0.5 * ms * y[1] ** 2 + 0.5 * mb * vbolt * vbolt - 0.5 * (ms + mb) * v_new * v_new
                y[1] = v_new
                y[0] = xbolt
                contact = True
        if s_prev > 0.0 >= y[0] and nock_brace_v is None:
            w = s_prev / (s_prev - y[0]) if s_prev > y[0] else 1.0
            nock_brace_v = -(sd_prev + w * (y[1] - sd_prev))
            if mb == 0.0:
                exit_rec = {"t": t - dt + w * dt, "v": nock_brace_v}
                _, info_e = deriv(y, contact, True)
                lde = info_e["ld"]
                q_e = {"Tp": info_e["ten"], "Ts": lde[2], "pin": math.hypot(lde[3], lde[4]),
                       "clamp": math.hypot(lde[5], lde[6])}
                for k_ in peaks:  # the loads at s = 0 exactly, linear over the step (as BAL-03)
                    v_ = q[k_] + w * (q_e[k_] - q[k_])
                    if v_ > peaks[k_]:
                        peaks[k_], peaks_t[k_] = v_, t - dt + w * dt
                    if y[2] <= 0.0 and v_ > stop[k_]:
                        stop[k_] = v_
                exit_part = partition(y, info_e, 0.0)
                if not dry_fire_past_brace:
                    break
        if t_stop is None and (mb == 0.0 and dry_fire_past_brace or (not contact and t_last_sep is not None)):
            if (y[0] < 0.0 and y[1] > 0.0 and y[3] > 0.0) or (mb > 0.0 and (t - t_last_sep) > 3e-3):
                t_stop = t
                v_stop = vbolt
                _, info_s = deriv(y, contact, True)
                end_part = partition(y, info_s, -vbolt if mb > 0 else 0.0)
                resid = total_energy(y, info_s, contact, vbolt) + loss + chatter + fric_free + clip - e0
                resid_max = max(resid_max, abs(resid))
                if opts.t_after_ms <= 0.0:
                    break
                if opts.dt_after_us is not None:
                    # TWIN-RING: a larger step past BAL-03's end; the records stay 10 us apart from here
                    dt = float(opts.dt_after_us) * 1e-6
                    rec_n = max(1, int(round(10.0 / opts.dt_after_us)))
                    strain_n = max(1, int(round(opts.strain_every_us / opts.dt_after_us)))
                    step0 = step
                    n_max = step + int(opts.t_after_ms * 1e-3 / dt) + 2
        if t_stop is not None and t - t_stop >= opts.t_after_ms * 1e-3:
            break
    _, info = deriv(y, contact, True)
    if t_stop is None:
        end_part = partition(y, info, -vbolt if mb > 0 else 0.0)
        resid = total_energy(y, info, contact, vbolt) + loss + chatter + fric_free + clip - e0
        resid_max = max(resid_max, abs(resid))
    else:
        resid = total_energy(y, info, contact, vbolt) + loss + chatter + fric_free + clip - e0
        resid_after = max(resid_after, abs(resid))
    if mb > 0.0:
        # the bolt's speed at BAL-03's end (3 ms after the last separation), not after the strain window's rail
        # friction (audit BAL-11.1: a longer window slowed the reported speed by mu g t)
        if t_stop is None and not contact and flags.get("stop_reason") in ("left_tables", "extrapolated"):
            # stopped between the exit and BAL-03's end: the free bolt has only rail friction left, carried to that end
            v_stop, t_ = vbolt, t
            while t_ - t_last_sep <= 3e-3:
                v_stop = min(0.0, v_stop + f_fric / mb * dt)
                t_ += dt
        v_exit = -(v_stop if v_stop is not None else vbolt)
        t_exit = t_last_sep if t_last_sep is not None else t
    else:
        v_exit = exit_rec.get("v", nock_brace_v or 0.0)
        t_exit = exit_rec.get("t", t)
    ke_bolt = 0.5 * mb * v_exit * v_exit
    # strain: after departure (bolt) or after the brace crossing (dry fire)
    t_dep = t_exit
    ts_ = np.array([h[0] for h in strain_hist])
    ss_ = np.array([h[1] for h in strain_hist])
    strain_out = strain_summary(ts_, ss_, t_dep, lms.x_nodes_m)
    if settle_on:
        flags.update(first_swing_tip_mm=sw_tip, first_swing_nock_mm=sw_nock,
                     settle_count_from_ms=(t_sw0 * 1e3 if t_sw0 is not None else None))
    if "stop_reason" not in flags:
        flags["stop_reason"] = ("rung_down" if flags["rung_down_t_ms"] is not None else
                                "bal03_end" if (t_stop is not None and opts.t_after_ms <= 0.0) else
                                "cap" if t_stop is not None else "before_bal03_end")
    if not (guard_exit or settle_on or opts.record_history):
        flags.pop("stop_reason")  # TWIN-RING's key: the flags of every earlier run stay as they were
    strain_out.update({"run_end_ms": t * 1e3, "rung_down": flags["rung_down_t_ms"] is not None,
                       "left_tables_t_ms": flags["left_tables_t_ms"],
                       "residual_exceeded_t_ms": flags["residual_exceeded_t_ms"],
                       "extrapolated_t_ms": flags["extrapolated_t_ms"],
                       "residual_after_stop_max_J": resid_after})
    return LossResult(
        bolt_g=m_bolt_g, E_shot_J=float(e_shot_j), v_bolt_mps=v_exit, KE_bolt_J=ke_bolt,
        efficiency=ke_bolt / e_shot_j if mb > 0 else 0.0, t_exit_ms=t_exit * 1e3, separations=n_sep,
        exit_partition_J=exit_part or end_part, end_partition_J=end_part, energy_residual_max_J=resid_max,
        peaks=peaks, peaks_t_ms={k_: v_ * 1e3 for k_, v_ in peaks_t.items()}, stroke_peaks=stroke, stop_peaks=stop,
        strain=strain_out, params={"opts": opts.label(), "zeta": zeta, "rail_mu": rail_mu, "dt_us": dt_us,
                                   "ea_N": f.ea},
        seg_clip_J=clip, seg_tension_min_N=(seg_min if ns > 0 else None),
        seg_tension_abs_max_slack_N=(seg_abs_slack if ns > 0 else None), residual_after_stop_max_J=resid_after,
        flags=dict(flags, s_min_mm=s_lo, beta_min_mm=b_lo, s_table_min_mm=s_min_tab, beta_table_min_mm=b_min_tab),
        t_end_ms=t * 1e3, nock_speed_brace_mps=nock_brace_v,
        modes_hz=(lm.freq_hz.tolist() if lm is not None else []),
        history=hist or {}, t_stop_ms=(t_stop * 1e3 if t_stop is not None else None),
    )


def strain_summary(t: np.ndarray, eps: np.ndarray, t_dep: float, x_nodes: np.ndarray | None) -> dict[str, Any]:
    """Limb surface strain after departure. eps (n_t, n_nodes): + is the drawn bending's tension surface. A
    reversal is the opposite sign at that surface. Peak reversed strain = max over nodes and time after departure of
    -eps; reversals above half of it = local minima of eps below -peak/2 at the node of the peak (each a cycle)."""
    if len(t) == 0:
        return {}
    m = t >= t_dep
    out: dict[str, Any] = {"t_dep_ms": float(t_dep * 1e3), "window_ms": float((t[-1] - t_dep) * 1e3) if m.any() else 0.0}
    if not m.any():
        return out
    e = eps[m]
    rev = -e
    j = int(np.unravel_index(np.argmax(rev), rev.shape)[1])
    peak_rev = float(max(rev.max(), 0.0))
    col = e[:, j]
    mins = [i for i in range(1, len(col) - 1) if col[i] <= col[i - 1] and col[i] < col[i + 1]]
    big = [i for i in mins if -col[i] > 0.5 * peak_rev] if peak_rev > 0 else []
    n_half = len(big)
    # audit BAL-11.2 F1: how the count is closed when the run stops before the ring-down test is met. The last
    # reversal above half the peak, and the largest reversal at that node over the run's last 10 ms: if that tail is
    # well under half the peak and the last big reversal is long past, no further reversal above half is coming
    # (the ringing decays; nothing feeds it once the bolt has left).
    te = t[m]
    tail = te >= te[-1] - 10e-3
    out["last_above_half_ms"] = float((te[big[-1]] - t_dep) * 1e3) if big else None
    out["tail10ms_reversed_pct"] = 100.0 * float(max(-col[tail].min(), 0.0))
    jmax = int(np.unravel_index(np.argmax(e), e.shape)[1])
    out.update({
        "peak_reversed_pct": 100.0 * peak_rev,
        "peak_reversed_node": j,
        "peak_reversed_x_mm": float(x_nodes[j] * 1e3) if x_nodes is not None else None,
        "reversals_above_half": int(n_half),
        "max_after_pct": 100.0 * float(e.max()),
        "max_after_x_mm": float(x_nodes[jmax] * 1e3) if x_nodes is not None else None,
        "min_root_pct": 100.0 * float(e[:, 0].min()),
        "range_at_peak_node_pct": 100.0 * float(col.max() - col.min()),
    })
    return out
