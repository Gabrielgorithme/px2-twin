"""BAL-05: the bolt on the rail, from sear release to the bolt leaving the BoltGuide.

Three parts, all in frame B (x forward, z up; mm, N, MPa, deg in the outputs; SI inside the integrators):

1. ``wall_support``: the string lifted onto the BoltGuide wall tops. A taut cord pushed up from below takes the
   least concave shape over its supports; by symmetry about the nock it crosses the nock level, and the leg from
   the outermost support to the cam tangent point (string plane z) carries the whole slope. The guide pushes the
   string up with 2 T sin(theta) (both halves), theta the leg's slope; the string slides over the wall tops by
   about the nock's travel, so the friction drag on the string is mu 2 T sin(theta).
2. ``BoltBody`` / ``flex``: the bolt as a beam (tang, shaft, cone) for its mass properties, its first free-free
   bending frequency, its buckling factor under the launch force with the axial force falling along the bolt as
   the bolt's own inertia takes it (pinned at the nock and at the shaft's front end, both planes), and the bending
   stress at the tang under the eccentric string force, amplified by 1 / (1 - 1/lambda).
3. ``pitch_run``: the bolt as a rigid body in the x-z plane on the trough floor. x(t) and the string force F(t)
   come from BAL-03's time-domain shot; z and pitch are integrated. Loads: the string at the tang's rear face at
   the string's own z (from the guide geometry, so the moment arm follows the bolt's pose), vertical friction
   between the string and the tang face, weight, the trough floor (penalty contact at the ends of each body
   segment over the floor, with Coulomb friction), the BoltSpring hump on the tang top (as drawn, or lowered to a
   preload as a proposal). Gives the lift at each end, the pitch at string exit and at guide exit, the floor
   normal force (for rail friction) and the moment sign through the stroke.

Every input that is not read from the CAD or computed by an upstream simulation is `assumed`; every output is
`simulated`. Nothing is measured.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np
from scipy.linalg import eigh

from .design import STRING_R, Bolt, GuideClearance, string_path_round, string_samples

G_ACC = 9.80665


# ------------------------------------------------------------------ 1. string over the wall tops

def wall_support(gc: GuideClearance, x_r: float, a: float, tgt: np.ndarray, r_c: float, z_plane: float) -> dict[str, Any]:
    """Where the string rests on the BoltGuide at one nock position (rear apex of the tang at x_r).

    Returns z_nock (string centre z across the nock), slope (tan theta of the leg from the outermost support to
    the cam tangent point, >= 0), n_per_T (total upward force of the guide on the string over the string tension of
    one half: 2 sin theta), the support point (x, y) and its distance along the plan path from the nock (u) and to
    the cam (U - u)."""
    pts = string_samples(x_r, a, tgt, r_c)
    d = np.r_[0.0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    U = float(d[-1] + np.hypot(*(np.asarray(tgt, float) - pts[-1])))
    z = np.array([gc.z_needed(float(x), float(y)) for x, y in pts])
    fin = np.isfinite(z)
    out = {"z_nock": z_plane, "slope": 0.0, "n_per_T": 0.0, "support_xy": None, "u_support": None, "leg_mm": U}
    if not fin.any():
        return out
    zmax = float(z[fin].max())
    if zmax <= z_plane:
        return out
    sl = np.where(fin, (z - z_plane) / np.maximum(U - d, 1e-9), -np.inf)
    i = int(np.argmax(sl))
    th = math.atan(float(sl[i]))
    out.update(z_nock=zmax, slope=float(sl[i]), n_per_T=2.0 * math.sin(th), support_xy=(float(pts[i, 0]), float(pts[i, 1])),
               u_support=float(d[i]), leg_mm=float(U - d[i]))
    return out


# ------------------------------------------------------------------ 2. the bolt as a beam

@dataclass
class BoltBody:
    """Bolt discretised along its axis, xi from the tang's rear face (0) to the tip (L). SI-free: mm, g, N."""

    bolt: Bolt
    xi: np.ndarray  # nodes, mm
    A: np.ndarray  # per element, mm^2
    I_z: np.ndarray  # bending in the x-z plane (pitch), mm^4
    I_y: np.ndarray  # bending in the x-y plane (yaw), mm^4
    c_z: np.ndarray  # half height (outer fibre) for x-z bending, mm
    m_el: np.ndarray  # element masses, g
    mass_g: float
    xi_g: float  # centre of mass from the rear face, mm
    I_g: float  # pitch inertia about the centre of mass, g mm^2

    @property
    def shaft_xi(self) -> tuple[float, float]:
        b = self.bolt
        return b.lt, b.lt + b.shaft_len


def bolt_body(b: Bolt, n_tang: int = 12, n_shaft: int = 60, n_cone: int = 10) -> BoltBody:
    """Tang: t (y) x h (z) rectangle (four flats on the shaft stock; its plan round end is ignored for stiffness,
    kept in the mass). Shaft: round od. Cone: round, od to 0. Element properties at element mid-points."""
    ls = b.shaft_len
    xi = np.unique(np.r_[np.linspace(0.0, b.lt, n_tang + 1), np.linspace(b.lt, b.lt + ls, n_shaft + 1),
                         np.linspace(b.lt + ls, b.length, n_cone + 1)])
    mid = 0.5 * (xi[1:] + xi[:-1])
    le = np.diff(xi)
    A = np.empty_like(mid); Iz = np.empty_like(mid); Iy = np.empty_like(mid); cz = np.empty_like(mid)
    for k, s in enumerate(mid):
        if s < b.lt:
            A[k], Iz[k], Iy[k], cz[k] = b.t * b.h, b.t * b.h ** 3 / 12.0, b.h * b.t ** 3 / 12.0, 0.5 * b.h
        else:
            d = b.od if s < b.lt + ls else b.od * (b.length - s) / b.lc
            A[k] = 0.25 * math.pi * d * d
            Iz[k] = Iy[k] = math.pi * d ** 4 / 64.0
            cz[k] = 0.5 * d
    rho = b.rho * 1e-3  # g/mm^3
    m_el = rho * A * le
    # mass from the design's own volumes (tang round end, exact cone); distribute the difference on the tang
    m_true = b.rod_mass_g()
    tang = mid < b.lt
    if tang.any():
        m_el[tang] += (m_true - m_el.sum()) * m_el[tang] / m_el[tang].sum()
    v = b.vanes
    if v is not None:
        # BOLT-VANES: the PLA fletch rides on the shaft over xi_te .. xi_te + c_r; its mass goes on those elements by
        # the vane planform's height at each xi (full s over the tip chord, falling to 0 at the root leading edge)
        # plus the saddle, uniform over its length; stiffness is the rod's (the printed saddle adds none)
        rel = mid - v.xi_te
        hgt = np.where((rel >= 0) & (rel <= v.c_t), v.s,
                       np.where((rel > v.c_t) & (rel <= v.c_r), v.s * (v.c_r - rel) / (v.c_r - v.c_t), 0.0))
        sad = ((rel >= 0) & (rel <= v.saddle_len)).astype(float)
        if (hgt * le).sum() > 0 and (sad * le).sum() > 0:
            m_el = m_el + v.vanes_g() * hgt * le / (hgt * le).sum() + v.saddle_g() * sad * le / (sad * le).sum()
    xg = float((m_el * mid).sum() / m_el.sum())
    Ig = float((m_el * ((mid - xg) ** 2 + le ** 2 / 12.0)).sum())
    return BoltBody(b, xi, A, Iz, Iy, cz, m_el, float(m_el.sum()), xg, Ig)


def _beam_mats(body: BoltBody, I: np.ndarray, E_MPa: float, N: np.ndarray | None = None):
    """Euler-Bernoulli stiffness, consistent mass and geometric stiffness (compression N > 0 per element).
    DOF per node (w, w'). Units N, mm, g -> mass in g; K in N/mm."""
    n = len(body.xi)
    K = np.zeros((2 * n, 2 * n)); M = np.zeros_like(K); KG = np.zeros_like(K)
    for e in range(n - 1):
        l = body.xi[e + 1] - body.xi[e]
        EI = E_MPa * I[e]
        k = EI / l ** 3 * np.array([[12, 6 * l, -12, 6 * l], [6 * l, 4 * l * l, -6 * l, 2 * l * l],
                                     [-12, -6 * l, 12, -6 * l], [6 * l, 2 * l * l, -6 * l, 4 * l * l]])
        m = body.m_el[e] / 420.0 * np.array([[156, 22 * l, 54, -13 * l], [22 * l, 4 * l * l, 13 * l, -3 * l * l],
                                             [54, 13 * l, 156, -22 * l], [-13 * l, -3 * l * l, -22 * l, 4 * l * l]])
        g = np.array([[36, 3 * l, -36, 3 * l], [3 * l, 4 * l * l, -3 * l, -l * l],
                      [-36, -3 * l, 36, -3 * l], [3 * l, -l * l, -3 * l, 4 * l * l]]) / (30.0 * l)
        ix = np.r_[2 * e:2 * e + 4]
        K[np.ix_(ix, ix)] += k
        M[np.ix_(ix, ix)] += m
        if N is not None:
            KG[np.ix_(ix, ix)] += N[e] * g
    return K, M, KG


def axial_force(body: BoltBody, F: float) -> np.ndarray:
    """Compression per element (N) for a string force F at the rear face, the bolt accelerating as a free body:
    N(xi) = F (1 - m(<xi)/m)."""
    cum = np.cumsum(body.m_el) - 0.5 * body.m_el
    return F * (1.0 - cum / body.mass_g)


def flex(body: BoltBody, F: float, e_mm: float) -> dict[str, float]:
    """Flex and stability of the bolt under the launch force F (N) acting e_mm off the axis at the rear face.

    lambda_z / lambda_y: buckling factor (critical F over F) with the axial force of a freely accelerating bolt,
    pinned at the rear face (the string, which wraps the round end in plan and holds the face by friction in z)
    and at the shaft's front end (the trough), in pitch (x-z) and yaw (x-y). f1: first free-free bending frequency
    (Hz, x-z). Tang stress: F/A + |F e| c / I at the tang (constant moment there: the inertia of the 18 mm tang
    is under 6 % of the bolt), times 1/(1 - 1/lambda_z) on the bending part."""
    b = body.bolt
    E = b.E_GPa * 1e3
    N = axial_force(body, F)
    n = len(body.xi)
    i_r = 0
    i_f = int(np.argmin(np.abs(body.xi - body.shaft_xi[1])))
    keep = [i for i in range(2 * n) if i not in (2 * i_r, 2 * i_f)]
    lam = {}
    for name, I in (("z", body.I_z), ("y", body.I_y)):
        K, M, KG = _beam_mats(body, I, E, N)
        mu_ = eigh(KG[np.ix_(keep, keep)], K[np.ix_(keep, keep)], eigvals_only=True)  # K positive definite
        lam[name] = 1.0 / float(mu_.max()) if mu_.max() > 0 else math.inf
    K, M, _ = _beam_mats(body, body.I_z, E)
    w2 = eigh(K, M * 1e-3, eigvals_only=True)  # g -> kg; K N/mm -> scale below
    w2 = np.sort(np.abs(w2))[2:]  # two rigid modes
    f1 = math.sqrt(w2[0] * 1e3) / (2.0 * math.pi)  # K in N/mm = 1e3 N/m
    i_t = 0
    At, It, ct = body.A[i_t], body.I_z[i_t], body.c_z[i_t]
    amp = 1.0 / (1.0 - 1.0 / lam["z"]) if lam["z"] > 1.0 else math.inf
    sig_ax = F / At
    sig_b = abs(F * e_mm) * ct / It
    # shaft at its rear end, the same moment less the tang's share of inertia (bound: the full moment)
    i_s = int(np.searchsorted(0.5 * (body.xi[1:] + body.xi[:-1]), b.lt))
    sig_shaft = N[i_s] / body.A[i_s] + abs(F * e_mm) * body.c_z[i_s] / body.I_z[i_s] * amp
    EI_shaft = E * math.pi * b.od ** 4 / 64.0
    return {"F_N": F, "e_mm": e_mm, "lambda_pitch": lam["z"], "lambda_yaw": lam["y"], "F_cr_pitch_N": lam["z"] * F,
            "F_cr_yaw_N": lam["y"] * F, "f1_Hz": f1, "amplification": amp, "tang_axial_MPa": sig_ax,
            "tang_bending_MPa": sig_b * amp, "tang_stress_MPa": sig_ax + sig_b * amp, "shaft_root_stress_MPa": sig_shaft,
            "yield_MPa": b.yield_MPa, "EI_shaft_Nmm2": EI_shaft,
            "spine_150_mm": 8.63 * 150.0 ** 3 / (48.0 * EI_shaft)}


# ------------------------------------------------------------------ 3. pitch on the trough

@dataclass
class Trough:
    x_rear: float
    x_front: float
    z0: float
    slope: float

    def z(self, x: float) -> float:
        return self.z0 + self.slope * x


@dataclass
class Spring:
    """BoltSpring hump over the bolt: contact at x_h with the bolt top; force k (z_top - z_eff) when positive.

    preload_N (BOLT-G): a hold-down preloaded against a fixed stop at z_eff (the BoltHold arm): force
    preload_N + k (z_top - z_eff) while the bolt top is above the stop, 0 once it is below (the arm rests on its stop).
    0 (default) is BAL-05's linear hump."""
    x_h: float
    z_eff: float
    k_N_per_mm: float
    mu: float = 0.0
    preload_N: float = 0.0


@dataclass
class ShotHistory:
    """From BAL-03: time (s), nock travel from the latch (mm), bolt speed (m/s), string force on the bolt (N)."""
    t: np.ndarray
    travel: np.ndarray
    v: np.ndarray
    F: np.ndarray
    t_exit: float
    v_exit: float


@dataclass
class TautString:
    """The string at the nock as a massless taut cord, vertical force on the tang face (audit BAL-05.2 F1).

    two_T(travel): twice the tension of one half, N. U(travel): leg from the nock to the cam tangent point, mm.
    u(travel): span from the nock to the BoltGuide wall-top support, mm (None, nan or >= U: no support).
    D(travel): how far the walls lift the string's rest z at the nock above its free z, mm (0: no support).

    dz = z_rest - z_n (z_rest: the string's z at the nock with no tang force, on the wall tops where they carry it;
    z_n: where the face holds it). Vertical force on the tang, + up:

        f = 2T max(dz / u, (dz - D) / U)

    - dz > 0, held below its rest on the wall tops: the cord bends over the wall top at u: 2T dz / u (stiff).
    - dz < 0, pushed above its rest: it stays on the wall top while dz / u is the steeper slope, then leaves the walls
      and the whole leg pulls toward the free z: 2T (z_free - z_n) / U. The walls can push up, never pull down.
    - no support (walls cut, or before the walls are reached): u = U, D = 0, 2T dz / U both ways.
    f is continuous and decreases with z_n, so the slip inverse is unique: dz_at."""
    two_T: Callable[[float], float]
    U: Callable[[float], float]
    u: Callable[[float], float] | None = None
    D: Callable[[float], float] | None = None

    def parts(self, tr: float) -> tuple[float, float, float, float]:
        tT = max(float(self.two_T(tr)), 0.0)
        U = float(self.U(tr))
        u = float(self.u(tr)) if self.u is not None else math.nan
        D = float(self.D(tr)) if self.D is not None else 0.0
        if not (math.isfinite(u) and 0.0 < u < U) or not D > 0.0:
            u, D = U, 0.0
        return tT, U, u, D

    def tension(self, tr: float) -> float:
        """Tension of one half, N (0 when BAL-03's power string is slack)."""
        return 0.5 * max(float(self.two_T(tr)), 0.0)

    def force(self, tr: float, dz: float) -> float:
        tT, U, u, D = self.parts(tr)
        return tT * max(dz / u, (dz - D) / U)

    def dz_at(self, tr: float, f: float) -> float:
        """dz at which the cord exerts f (the inverse of force)."""
        tT, U, u, D = self.parts(tr)
        if tT <= 0.0:
            return 0.0
        return min(f * u / tT, D + f * U / tT)


@dataclass
class PitchResult:
    max_gap_front_mm: float  # largest gap under the shaft's front contact (nose lift) while over the floor
    max_gap_rear_mm: float  # largest gap under the shaft's rear end
    max_gap_mm: float
    lift_travel_mm: float | None  # travel at which a floor contact first opens by more than 0.01 mm
    theta_exit_deg: float  # pitch relative to the floor slope at string exit (+ nose up)
    theta_dot_exit_dps: float
    theta_guide_deg: float  # at the shaft's rear end leaving the guide front
    theta_dot_guide_dps: float
    z_rear_guide_mm: float  # rear-end lift above the floor line when the shaft leaves the guide
    W_floor_J: float  # friction work on the floor (and the spring) up to string exit
    W_floor_total_J: float  # to guide exit
    N_floor_peak_N: float
    face_margin_min_mm: float  # string centre inside the tang's rear-face flat (edge breaks off); < 0: off the face
    spring_peak_N: float
    M_nose_up_max_Nmm: float
    M_nose_down_max_Nmm: float
    sign_runs: list[tuple[float, float, str]]  # (travel from, to, 'up'/'down') while the string pushes
    hist: dict[str, list[float]] = field(default_factory=dict)
    # vertical string-tang face load and the tang root (audit BAL-05.1 F1, F3)
    fz_face_max_N: float = 0.0  # largest |vertical force of the string on the tang face|
    fz_face_F_N: float = 0.0  # string force F at that instant
    fz_face_travel_mm: float = 0.0
    sat_ratio_max: float = 0.0  # compliant coupling: largest |k dz| / (mu_nock F); > 1 means the face slipped
    tang_root_M_max_Nmm: float = 0.0  # largest |F e + f_z l_tang| about the tang root (y axis)
    tang_root_stress_MPa: float = 0.0  # F/A + |M| c / I at that root, static (no step factor, no P-delta)
    tang_root_F_N: float = 0.0  # string force at that instant (axial part F / A)
    coupling: str = "rigid"
    # slack phase (audit BAL-05.3 F1): travel ranges where the string tension is at or below slack_T_N
    slack: str = "none"
    slack_runs: list[tuple[float, float]] = field(default_factory=list)
    retension_dz_mm: list[tuple[float, float]] = field(default_factory=list)  # (travel, z_rest - z_n) at re-tension


def pitch_run(body: BoltBody, sh: ShotHistory, zs: Callable[[float], float], x_r0: float, trough: Trough,
              spring: Spring | None, mu_floor: float, mu_nock: float, k_c: float = 1e4, zeta_c: float = 0.3,
              dt_us: float = 1.0, edge_break: float = 0.2, record_every: int = 20, v_eps: float = 0.01,
              k_up: Callable[[float], float] | None = None,
              k_down: Callable[[float], float] | None = None, arm_at_rest: bool = False,
              law: TautString | None = None, slack: str = "rest", slack_T_N: float = 1.0) -> PitchResult:
    """Integrate z and pitch of the bolt. k_c: penalty stiffness of each floor contact, N/mm. zs(travel): string
    centre z at the nock when the tang exerts no vertical force on it. x_r0: tang rear face x at the latch.

    String-tang coupling in z (audit BAL-05.1 F1):
    - k_up None ("rigid"): the string's z is prescribed and infinitely stiff; friction mu_nock F on the face drags
      the tang toward the string's z velocity. An upper bound on what the string can do to the tail.
    - law given ("compliant", the model of record): the string is a massless taut cord at the nock with rest z
      zs(travel); the tang holds it at z_n, the contact point on the face; vertical force on the tang
      f = law.force(travel, zs - z_n) (TautString: the wall-top wrap 2T/u below the rest z where the walls carry the
      string, the leg toward the free z above it, 2T/U where nothing carries it).
    - k_up given, no law ("linear", kept to reproduce earlier submissions): f = k (zs - z_n), k = k_up(travel) when
      the string is held below its rest z and k_down(travel) (default k_up) when held above it. Note: submission 2
      passed 2T/U as k_up and 2T/u as k_down for the walls as drawn, the wrong way round (audit BAL-05.2 F1).
    Either way |f| <= mu_nock F: under the cap the contact sticks (z_n moves with the face); at the cap it slips
    (z_n is where the law gives f = -+ mu F), with slip memory. The arm of F is z_n, where the string actually bears.
    arm_at_rest=True puts the arm at zs instead (the audit BAL-05.1 variant; kept to reproduce it).

    Slack phase (audit BAL-05.3 F1; law given only). BAL-03's power string goes slack (tension 0) for several mm
    after the snap while the nock still rides on the tang. Where law.tension(travel) <= slack_T_N (N, one half;
    default 1 N, `assumed`: BAL-03 gives exactly 0 when slack and >= 10 N within 0.1 mm of re-tension) the taut-string
    law does not apply: no vertical force on the tang (f = 0, the cord has no stiffness), and the cord's z at the nock
    is not determined by this massless model. Two stated bounds:
    - slack="rest": the cord follows its rest z zs(travel) while slack, so at re-tension it starts on its taut shape
      (dz = 0). Bound (b) of the audit.
    - slack="hold": the cord stays where it last touched the face (the contact point is frozen on the face) while
      slack; at re-tension the law sees dz = zs - z_n, however far the rest z has moved. Bound (a); what submission 3
      did implicitly, now also when the residual force F is exactly 0.
    The string force F from BAL-03 (m dv/dt, 0.2-1 N while slack) still acts at z_n. slack="none" applies the law
    through the slack window (T = 0 gives f = 0, so the point sticks unless F <= 0): submission 3's behaviour, kept
    to reproduce it. The PitchResult lists the slack windows and z_rest - z_n at each re-tension."""
    if slack not in ("rest", "hold", "none"):
        raise ValueError(f"slack must be 'rest', 'hold' or 'none', not {slack!r}")
    b = body.bolt
    m = body.mass_g * 1e-3  # kg
    Ig = body.I_g * 1e-9  # kg m^2
    xg = body.xi_g
    lt, ls_end = body.shaft_xi
    segs = ((0.0, lt, -0.5 * b.h), (lt, ls_end, -0.5 * b.od))
    kc = k_c * 1e3  # N/m
    cc = 2.0 * zeta_c * math.sqrt(kc * 0.5 * m)
    th0 = math.atan(trough.slope)
    # seated: shaft bottom on the floor line
    x_c0 = x_r0 + xg
    z_c0 = trough.z(x_c0) + 0.5 * b.od / math.cos(th0) - m * G_ACC / (2 * kc) * 1e3
    t_hist, tr_hist, v_hist, F_hist = sh.t, sh.travel, sh.v, sh.F
    t_last = float(t_hist[-1])
    tr_last, v_last = float(tr_hist[-1]), float(sh.v_exit)
    dz_tr = 0.01

    def kin(t: float) -> tuple[float, float, float]:
        if t <= t_last:
            return (float(np.interp(t, t_hist, tr_hist)), float(np.interp(t, t_hist, v_hist)),
                    float(np.interp(t, t_hist, F_hist)) if t <= sh.t_exit else 0.0)
        return tr_last + v_last * (t - t_last) * 1e3, v_last, 0.0

    out_W = [0.0, 0.0]
    compliant = law is not None or k_up is not None
    kd_of = k_down if k_down is not None else k_up

    def f_of(tr: float, dz: float) -> float:
        if law is not None:
            return law.force(tr, dz)
        return (k_up(tr) if dz >= 0.0 else kd_of(tr)) * dz

    def dz_of(tr: float, f: float) -> float:
        if law is not None:
            return law.dz_at(tr, f)
        k = k_up(tr) if f >= 0.0 else kd_of(tr)
        return f / k if k > 0.0 else 0.0
    def is_slack(tr: float) -> bool:
        return law is not None and slack != "none" and tr > 0.0 and law.tension(tr) <= slack_T_N
    slack_runs: list[list[float]] = []
    retension: list[tuple[float, float]] = []
    # contact point of the string on the face, along the face from the axis (mm); sticks with the tang
    eta = [(zs(0.0) - (z_c0 - xg * math.sin(th0))) / math.cos(th0)]

    def coupling_force(tr: float, F: float, z_s: float, z_axis_face: float, c: float):
        """(f_z on the tang, z of the string on the face, |k dz| / cap), or None when rigid."""
        if not compliant:
            return None
        z_n = z_axis_face + eta[0] * c
        if is_slack(tr):  # no taut law: no vertical force; z_n as the slack bound sets it (eta updated per step)
            return 0.0, z_n, 0.0
        dz = z_s - z_n
        f = f_of(tr, dz)
        cap = mu_nock * F if F > 0.0 else 0.0
        ratio = abs(f) / cap if cap > 0.0 else 0.0
        if abs(f) > cap:  # slipping: the string sits where the cap holds it
            f = math.copysign(cap, f)
            z_n = z_s - dz_of(tr, f)
        return f, z_n, ratio
    rec: dict[str, list[float]] = {k: [] for k in ("t_ms", "travel_mm", "z_mm", "theta_deg", "gap_front_mm",
                                                   "gap_rear_mm", "N_floor_N", "M_string_Nmm", "spring_N")}

    def forces(t: float, y: np.ndarray, want: bool = False):
        z_c, th, zd, thd = y  # mm, rad, m/s, rad/s
        tr, v, F = kin(t)
        c, s = math.cos(th), math.sin(th)
        x_c = x_r0 + tr + xg
        Fz = -m * G_ACC
        tau = 0.0
        # string on the rear face
        z_s = zs(tr)
        z_axis_face = z_c - xg * s
        cf = coupling_force(tr, F, z_s, z_axis_face, c)
        if cf is None:
            z_n, ratio = z_s, 0.0
            z_s_dot = (zs(tr + dz_tr) - zs(tr - dz_tr)) / (2 * dz_tr) * v
            v_face = zd - thd * xg * c * 1e-3
            fn = -mu_nock * F * math.tanh((v_face - z_s_dot) / v_eps) if F > 0.0 else 0.0
        else:
            fn, z_n, ratio = cf
            if F <= 0.0 and not (is_slack(tr) and slack == "hold"):
                fn, z_n = 0.0, z_s
            if arm_at_rest:
                z_n = z_s
        r_z = (z_n - z_c) * 1e-3
        r_x = (-xg * c) * 1e-3
        M_str = -r_z * F
        Fz += fn
        tau += M_str + r_x * fn
        # floor
        Ntot, Wdot, gaps = 0.0, 0.0, {}
        for k_seg, (a_, b_, zeta) in enumerate(segs):
            xa = x_c + (a_ - xg) * c - zeta * s
            xb = x_c + (b_ - xg) * c - zeta * s
            lo, hi = max(xa, trough.x_rear), min(xb, trough.x_front)
            if lo >= hi:
                continue
            for xp in (lo, hi):
                xi_p = xg + (xp - x_c + zeta * s) / c
                zp = z_c + (xi_p - xg) * s + zeta * c
                gap = zp - trough.z(xp)
                key = ("rear" if xp == lo else "front") + str(k_seg)
                gaps[key] = gap
                if gap >= 0.0:
                    continue
                vz = zd + thd * ((xi_p - xg) * c - zeta * s) * 1e-3 - trough.slope * v
                Nn = max(0.0, -kc * gap * 1e-3 - cc * vz)
                fx = -mu_floor * Nn * math.tanh(v / v_eps)
                Fz += Nn
                rx, rz = (xp - x_c) * 1e-3, (zp - z_c) * 1e-3
                tau += rx * Nn - rz * fx
                Ntot += Nn
                Wdot += -fx * v
        Fsp = 0.0
        if spring is not None:
            xi_h = xg + (spring.x_h - x_c) / c
            if 0.0 <= xi_h <= ls_end:
                top = 0.5 * b.h if xi_h < lt else 0.5 * b.od
                z_top = z_c + (xi_h - xg) * s + top * c
                pen = z_top - spring.z_eff
                if pen > 0.0:
                    Fsp = spring.preload_N + spring.k_N_per_mm * pen
                    fx = -spring.mu * Fsp * math.tanh(v / v_eps)
                    rx, rz = (spring.x_h - x_c) * 1e-3, (z_top - z_c) * 1e-3
                    Fz -= Fsp
                    tau += rx * (-Fsp) - rz * fx
                    Wdot += -fx * v
        acc = (Fz / m, tau / Ig)
        if not want:
            return acc, Wdot
        face = (z_n - z_axis_face) / c  # string centre relative to the axis at the rear face
        margin = min(face - (-0.5 * b.h + edge_break), (0.5 * b.h - edge_break) - face)
        g_front = min([g for k_, g in gaps.items() if k_ == "front1"] or [math.nan])
        g_rear = min([g for k_, g in gaps.items() if k_ == "rear1"] or [math.nan])
        return acc, Wdot, dict(tr=tr, v=v, F=F, N=Ntot, M=M_str * 1e3, margin=margin, gaps=gaps, g_front=g_front,
                               g_rear=g_rear, Fsp=Fsp, x_c=x_c, fn=fn, face=face, ratio=ratio)

    def deriv(t, y):
        (a_z, a_th), Wd = forces(t, y)
        return np.array([y[2] * 1e3, y[3], a_z, a_th]), Wd

    y = np.array([z_c0, th0, 0.0, 0.0])
    was_slack = [False]
    dt = dt_us * 1e-6
    t = 0.0
    res = dict(gf=0.0, gr=0.0, gmax=0.0, lift=None, Np=0.0, margin=math.inf, Fsp=0.0, Mu=0.0, Md=0.0,
               fz=0.0, fzF=0.0, fztr=0.0, sat=0.0, Mr=0.0, sr=0.0, sF=0.0)
    At, It, ct = b.t * b.h, b.t * b.h ** 3 / 12.0, 0.5 * b.h  # tang section
    exit_state = None
    runs: list[list] = []
    W = 0.0
    W_exit = None
    step = 0
    while True:
        _, _, info = forces(t, y, want=True)
        tr = info["tr"]
        if info["F"] > 0.0:
            res["margin"] = min(res["margin"], info["margin"])
            if abs(info["fn"]) > res["fz"]:
                res["fz"], res["fzF"], res["fztr"] = abs(info["fn"]), info["F"], tr
            # moment about the tang root (y axis): r = (-l_t, e) from the root, force (F, f_z): M = e F + l_t f_z
            Mr = abs(info["face"] * info["F"] + lt * info["fn"])
            if Mr > res["Mr"]:
                res["Mr"], res["sr"], res["sF"] = Mr, info["F"] / At + Mr * ct / It, info["F"]
            Mn = info["M"]
            res["Mu"] = max(res["Mu"], Mn)
            res["Md"] = max(res["Md"], -Mn)
            sgn = "up" if Mn >= 0 else "down"
            if abs(Mn) > 1.0:
                if runs and runs[-1][2] == sgn:
                    runs[-1][1] = tr
                else:
                    runs.append([tr, tr, sgn])
        for kk, g in info["gaps"].items():
            if kk not in ("front1", "rear1"):  # the tang sits 0.5 above the floor line: a contact, not a lift measure
                continue
            res["gmax"] = max(res["gmax"], g)
            if kk == "front1":
                res["gf"] = max(res["gf"], g)
            else:
                res["gr"] = max(res["gr"], g)
            if g > 0.01 and res["lift"] is None:
                res["lift"] = tr
        res["Np"] = max(res["Np"], info["N"])
        res["Fsp"] = max(res["Fsp"], info["Fsp"])
        if step % record_every == 0:
            for k_, v_ in (("t_ms", t * 1e3), ("travel_mm", tr), ("z_mm", y[0]), ("theta_deg", math.degrees(y[1] - th0)),
                           ("gap_front_mm", info["g_front"]), ("gap_rear_mm", info["g_rear"]), ("N_floor_N", info["N"]),
                           ("M_string_Nmm", info["M"]), ("spring_N", info["Fsp"])):
                rec[k_].append(float(v_))
        if exit_state is None and t >= sh.t_exit:
            exit_state = (math.degrees(y[1] - th0), math.degrees(y[3]))
            W_exit = W
        x_shaft_rear = x_r0 + tr + lt
        if x_shaft_rear >= trough.x_front or t > t_last + 0.05:
            xr = x_r0 + tr
            z_rear = (y[0] - xg * math.sin(y[1]) - 0.5 * b.od) - trough.z(xr)
            guide_state = (math.degrees(y[1] - th0), math.degrees(y[3]), z_rear)
            break
        k1, w1 = deriv(t, y)
        k2, w2 = deriv(t + 0.5 * dt, y + 0.5 * dt * k1)
        k3, w3 = deriv(t + 0.5 * dt, y + 0.5 * dt * k2)
        k4, w4 = deriv(t + dt, y + dt * k3)
        tr_prev = tr
        y = y + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        W += dt / 6.0 * (w1 + 2 * w2 + 2 * w3 + w4)
        t += dt
        step += 1
        if compliant:  # stick / slip of the string on the face, with slip memory
            tr_n, _, F_n = kin(t)
            c_n, s_n = math.cos(y[1]), math.sin(y[1])
            z_af = y[0] - xg * s_n
            z_s_n = zs(tr_n)
            z_n = z_af + eta[0] * c_n
            dz = z_s_n - z_n
            f_try = f_of(tr_n, dz)
            cap = mu_nock * F_n if F_n > 0.0 else 0.0
            if is_slack(tr_n):  # slack: no taut law (see the docstring)
                if not slack_runs or slack_runs[-1][1] < tr_prev - 1e-9:
                    slack_runs.append([tr_n, tr_n])
                slack_runs[-1][1] = tr_n
                if slack == "rest":
                    eta[0] = (z_s_n - z_af) / c_n
                was_slack[0] = True
                continue
            if was_slack[0]:  # re-tension: where the cord is against its taut rest z
                retension.append((tr_n, dz))
                was_slack[0] = False
            if cap > 0.0:
                res["sat"] = max(res["sat"], abs(f_try) / cap)  # trial force over the cap: > 1 = the face slips
            if F_n <= 0.0:  # off the string: nothing to stick to; the string sits at its rest z
                eta[0] = (z_s_n - z_af) / c_n
            elif abs(f_try) > cap:
                eta[0] = (z_s_n - dz_of(tr_n, math.copysign(cap, f_try)) - z_af) / c_n
    if exit_state is None:
        exit_state = guide_state[:2]
        W_exit = W
    return PitchResult(
        max_gap_front_mm=res["gf"], max_gap_rear_mm=res["gr"], max_gap_mm=res["gmax"], lift_travel_mm=res["lift"],
        theta_exit_deg=exit_state[0], theta_dot_exit_dps=exit_state[1], theta_guide_deg=guide_state[0],
        theta_dot_guide_dps=guide_state[1], z_rear_guide_mm=guide_state[2], W_floor_J=float(W_exit), W_floor_total_J=W,
        N_floor_peak_N=res["Np"], face_margin_min_mm=res["margin"], spring_peak_N=res["Fsp"],
        M_nose_up_max_Nmm=res["Mu"], M_nose_down_max_Nmm=res["Md"],
        sign_runs=[(float(a), float(b_), c) for a, b_, c in runs], hist=rec,
        fz_face_max_N=res["fz"], fz_face_F_N=res["fzF"], fz_face_travel_mm=res["fztr"], sat_ratio_max=res["sat"],
        tang_root_M_max_Nmm=res["Mr"], tang_root_stress_MPa=res["sr"], tang_root_F_N=res["sF"], coupling="compliant" if compliant else "rigid",
        slack=slack if law is not None else "none", slack_runs=[(float(a), float(b_)) for a, b_ in slack_runs],
        retension_dz_mm=[(float(a), float(d)) for a, d in retension])


def history_from_bal03(r: Any, m_bolt_g: float, drag_bolt: Callable[[float], float] | None = None) -> ShotHistory:
    """BAL-03 ShotResult -> ShotHistory. String force on the bolt = m dv/dt while the bolt is on the string, plus
    the bolt's own friction drag if one was applied (so it is the string's push, not the net force)."""
    h = r.history
    t = np.array(h["t_s"]); v = np.abs(np.array(h["v_bolt_mps"]))
    s = np.array(h["bolt_s_mm"]); c = np.array(h["contact"]) > 0.5
    tr = s[0] - s
    F = m_bolt_g * 1e-3 * np.gradient(v, t)
    if drag_bolt is not None:
        F = F + np.array([drag_bolt(x) for x in tr])
    F = np.where(c, np.maximum(F, 0.0), 0.0)
    on = np.nonzero(c)[0]
    t_exit = float(t[on[-1]]) if len(on) else 0.0
    return ShotHistory(t, tr, v, F, t_exit, float(r.v_bolt_mps))


def nock_apex_x(x_latched: float) -> float:
    """Rear apex of the tang at the latch: the string's front (BAL-08)."""
    return x_latched + STRING_R


def string_leg_U(x_r: float, a: float, tgt: np.ndarray, r_c: float) -> float:
    return float(string_path_round(x_r, a, tgt, r_c)["half_length"])
