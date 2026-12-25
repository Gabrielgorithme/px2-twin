"""BAL-03 time-domain shot model: from sear release to bolt departure, in physical time.

What is modelled (frame B, plan view, both sides symmetric; each force below is per side unless said):

- Bow. One coordinate per side, beta (mm) = string paid out by the cam = growth of the free primary leg
  (leg + arc on the nock) along draw_force's static family solved with the string bent AT THE NOCK
  (``DRAW_SIM.solve_at_string_x(..., kink_y=<nock half width>)``, SUP 2026-12-01 05:50). Every bow
  quantity (cam pose, tangent points, limb shape, Tp, Ts) is the static family's at that beta: the limbs
  and cams move through their static shapes (no limb modes). Kinetic energy 1/2 mu(beta) beta_dot^2,
  mu = sum of m |dx/d beta|^2 over BAL-01's bodies on the family's poses (``referred_bow_mass_beta``; audit
  BAL-03.2 F2: smooth through brace, where BAL-01's m_bow / (d beta / d s)^2 is a 0/0).
- Nock. Position s (mm, draw, 0 at brace, + rearward), mass = BAL-01's primary-string term + the bolt
  while the string pushes it. Moves along x at y = kink (the nock groove).
- String. Exact plan-view geometry of the primary half from the nock arc (centre C(s), radius r) to the
  cam tangent point T(beta) of the bow state: L(s, beta) = sqrt(d^2 - r^2) + r psi, psi the wrap on the
  nock. Stretch per half delta = L(s, beta) - L(s_st(beta), beta) (zero on the static family). Tension per
  primary half T = Tp(beta) + k(beta) delta + c delta_dot, never negative; k = EA / (Lp + (Ts/Tp)^2 Ls) is
  the primary half in series with its cable through the cam ratio of the state (not held at brace).
  STRETCH-ON: with a family whose strings stretch (Family.stretch), delta is measured from the string's length on the
  draw curve at that bow state, L_static(beta) = Lp + Lp (Tp(beta) - Tp0) / EA_draw, so the shot starts exactly on the
  draw curve (tension, pose, energy). EA_draw (slow) shapes that curve, EA (this module's) the string's motion about it.
  Simplification: the string gives back all the energy the slow draw put in it. DRAW-STRETCH's other reduction (fixed-length
  family, start energy corrected) gives the 190 gr bolt about 0.08 J more: that is the size of what is not settled.
- Internal loads (audit BAL-03.1 F2): the cam and the tip are slaved to beta, so their accelerations are
  x'(beta) beta_dd + x''(beta) beta_dot^2. Newton-Euler on the cam (BAL-01 mass, inertia about the axle, CoM)
  gives the cable tension, I_A alpha + m_c r_c x a_A = Tp dp + Ts ds, and the load of the cam on its axle pin,
  strings on the cam - m_c a_CoM; the tip rest (clamps, spacer, pin, screws) and the rigid limb tip then give
  the load on the limb at the clamp and at the end of draw_force's free limb. These are outputs: the dynamics
  carry the cam's inertia in mu, and the stretch split between string and cable stays at the static ratio.
- Potential V = U_c(beta) + 2 Tp delta + k delta^2 (both halves); U_c' = 2 Tp (L0' - e.T') so that the
  static family is an equilibrium of V exactly; U_c is compared with draw_force's U (work residual).
- Losses: string damping c = zeta sqrt(2 k mu) (as BAL-02), bolt friction on the rail mu_r m_b g (assumed),
  an optional limb loss as a fraction eta of the elastic force opposing the bow's motion (0 nominal).
- Release: instantaneous at t = 0, bow at rest in the nut-held latched state (its energy above brace is the
  input E), nock at the latched x. Moving the string from the nut kink to the nock kink changes the string
  geometry at that instant: delta(0) != 0 (slack when the nock is narrower than the nut), which is the
  physical consequence of the nut letting go and is kept, not smoothed.
- Departure: the bolt leaves when the contact force would pull it back; re-contact is inelastic
  (momentum kept). The run ends when the bolt has left for good, the nock is past brace moving rearward and
  the bow has turned back (beta rising), or 3 ms after the last separation. A dry fire stops at the nock's
  brace crossing (every value interpolated to s = 0); past brace is BAL-04's.

Not modelled: limb vibration modes (the limbs keep their static shapes), the cam-relative DOF, nut
dynamics (release is instant), string transverse waves, y and z motions, air. All results are simulated on
assumed masses, EA, damping, friction and limb E.
Units: mm, N, J, g, m/s, s; integration in SI.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np
from scipy.interpolate import PchipInterpolator, RectBivariateSpline

from px2_twin.sims.draw_force.stretch import state_of, stored_J

G_ACC = 9.80665
EA_NOMINAL_N = 300e3  # assumed, as BAL-02 (Dyneema-class cord, material not chosen)
ZETA_NOMINAL = 0.05  # assumed, as BAL-02
RAIL_MU_NOMINAL = 0.20  # assumed: aluminium/plastic bolt on an aluminium rail, dry
LIMB_LOSS_NOMINAL = 0.0  # assumed: no hysteresis in the nominal (upper estimate); band shown in the study
DT_US_NOMINAL = 0.5
MU_HOLD_BELOW_MM = 3.5  # mu_source "held" only (first two builds, comparison): below this draw m_bow/(dbeta/ds)^2 is 0/0
POSE_FIT_BETA_MM = 1.0  # half window (mm of beta) of the local quadratic fits giving the pose derivatives and mu(beta)
K_SEAM_MM = 1.0  # SHOT-SEAM: the string stiffness k joins its brace value smoothly over this much beta (k_through_brace)
# SHOT-SEAM: nock positions tabulated around each bow state's static draw (mm behind / ahead of it). It was (40, 15): with a
# soft cord (EA 75 kN) the nock runs 18.6 mm behind and left the computed cells for filled ones, a one-step 318 N jump
WRAP_BAND_MM = (40.0, 30.0)


def family_beta(fam: "Family") -> np.ndarray:
    """String paid out by the cam per primary half (mm) at every family point, brace = 0: the integral of
    sigma = H / (2 Tp) over the draw (draw_force's lever ratio of the static state)."""
    s = fam.s
    sig = np.r_[0.0, fam.H[1:] / (2.0 * fam.Tp[1:])]
    beta = np.r_[0.0, np.cumsum(0.5 * (sig[1:] + sig[:-1]) * np.diff(s))]
    if np.any(np.diff(beta) <= 0):
        raise ValueError("string pulled out is not monotone along the family")
    return beta


def local_quadratic_d1(x: np.ndarray, y: np.ndarray, half: float, n_min: int = 7) -> np.ndarray:
    """dy/dx at every node of x from a least-squares quadratic over |x - x_j| <= half (at least the n_min nearest
    nodes). y may be (N,) or (N, ...): every column is fitted at once."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    flat = y.reshape(n, -1)
    out = np.empty_like(flat)
    for j, xj in enumerate(x):
        m = np.abs(x - xj) <= half
        if int(m.sum()) < n_min:
            m = np.zeros(n, bool)
            m[np.argsort(np.abs(x - xj))[:n_min]] = True
        dx = x[m] - xj
        a = np.c_[np.ones_like(dx), dx, dx * dx]
        coef, *_ = np.linalg.lstsq(a, flat[m], rcond=None)
        out[j] = coef[1]
    return out.reshape(y.shape)


def referred_bow_mass_beta(fam: "Family", beta: np.ndarray, mass_model: Any, free_length_mm: float,
                           half: float = POSE_FIT_BETA_MM, sides: int = 2) -> dict[str, np.ndarray]:
    """The bow's mass referred to beta (g, both sides) at every family point, term by term: 2 KE / beta_dot^2 of
    BAL-01's bodies (as ``shot_energy.masses.virtual_mass``: limb_free distributed, limb_tip_rigid, tip_rest, cam,
    string_secondary), with every velocity taken as d/d beta of the family's poses instead of d/d draw.

    Audit BAL-03.2 F2. The model's mu was BAL-01's m_bow(s) / (dbeta/ds)^2. At brace both vanish (0/0), so it was
    held below 3.5 mm of draw, and the held value met the steep stretch of the quotient between 3.5 and 5 mm: a
    -1/2 mu' beta_dot^2 jolt in the bow before brace that grew as draw_force's step was refined. Here nothing is
    divided: the poses are smooth in beta through brace and the derivative is a local quadratic over +-half mm of
    beta (at least 7 points; limb_xy is rounded to 0.01 mm by draw_force). Away from brace it is the same quantity
    as BAL-01's quotient (they differ by the derivative fits only; the study prints the difference).
    Masses `assumed` (BAL-01), kinematics simulated."""
    from px2_twin.sims.shot_energy.masses import rigid_ke_coeff, span_ke_coeff

    pts = fam.pts
    mm = mass_model
    axle = np.array([p["axle_xy"] for p in pts], float)
    phi = np.radians([p["phi_deg"] for p in pts])
    tip = np.radians([p["tip_deg"] for p in pts])
    limb = np.array([p["limb_xy"] for p in pts], float)
    ts = np.array([p["secondary_tangent_xy"] for p in pts], float)

    def g(a: np.ndarray) -> np.ndarray:
        return local_quadratic_d1(beta, a, half)

    t_hat = np.c_[np.cos(tip), np.sin(tip)]
    n_hat = np.c_[-np.sin(tip), np.cos(tip)]
    off = np.array([((axle[i] - limb[i, -1]) @ t_hat[i], (axle[i] - limb[i, -1]) @ n_hat[i]) for i in range(len(beta))])
    a_off, b_off = float(np.median(off[:, 0])), float(np.median(off[:, 1]))
    tip_pt = axle - a_off * t_hat - b_off * n_hat

    def body_point(loc: Any) -> np.ndarray:
        return tip_pt + float(loc[0]) * t_hat + float(loc[1]) * n_hat

    w_tip, w_cam = g(tip), g(phi)
    terms: dict[str, np.ndarray] = {}
    nl = limb.shape[1]
    lam = float(mm.v("limb_area")) * float(mm.v("limb_density")) * 1e-3  # g/mm per limb
    n_limbs = float(mm.v("limb_free_mass_per_side")) / (lam * free_length_mm)
    w_st = np.full(nl, free_length_mm / (nl - 1))
    w_st[0] *= 0.5
    w_st[-1] *= 0.5
    terms["limb_free"] = sides * n_limbs * lam * ((g(limb) ** 2).sum(-1) * w_st[None, :]).sum(-1)
    lc = float(mm.v("limb_tip_rigid_length"))
    m_lc = float(mm.v("limb_tip_rigid_mass_per_side"))
    terms["limb_tip_rigid"] = sides * rigid_ke_coeff(m_lc, m_lc * lc**2 / 12.0, g(body_point((lc / 2.0, 0.0))), w_tip)
    m_r = float(mm.v("tip_rest_mass"))
    k_r = float(mm.v("tip_rest_radius_of_gyration"))
    terms["tip_rest"] = sides * rigid_ke_coeff(m_r, m_r * k_r**2, g(body_point(mm.v("tip_rest_com_local"))), w_tip)
    m_c = float(mm.v("cam_mass"))
    c_c = np.asarray(mm.v("cam_com_local"), float)
    i_axle = float(mm.v("cam_I_axle"))
    com = axle + np.c_[np.cos(phi) * c_c[0] - np.sin(phi) * c_c[1], np.sin(phi) * c_c[0] + np.cos(phi) * c_c[1]]
    terms["cam"] = sides * rigid_ke_coeff(m_c, i_axle - m_c * float(c_c @ c_c), g(com), w_cam)
    mu_s = float(mm.v("string_secondary_linear_density")) * 1e-3
    post = np.asarray(fam.secondary_post, float)
    vs = ts - post
    span_s = np.hypot(vs[:, 0], vs[:, 1])
    e_s = vs / span_s[:, None]
    wrap_s = np.clip(fam.Ls - span_s, 0.0, None)
    r_s = np.hypot(*(ts - axle).T)
    terms["string_secondary"] = sides * (span_ke_coeff(mu_s, span_s, np.zeros_like(e_s), g(e_s))
                                         + mu_s * wrap_s * ((g(axle) ** 2).sum(-1) + (r_s * w_cam) ** 2))
    return terms


def k_through_brace(xu: np.ndarray, k: np.ndarray, width: float) -> np.ndarray:
    """SHOT-SEAM. k(beta) of the family with its last ``width`` mm before brace replaced by the cubic that leaves the
    family's curve with its value and slope at ``width`` and arrives at the brace value with slope 0 (k is held past
    brace). xu: the uniform beta grid.

    Why. k follows the lever ratio of the STATIC family, whose string turns straight as sqrt(beta) when beta goes to 0,
    so dk/dbeta grows without bound there and stops dead at brace. The bow feels it as the force -dk/dbeta delta^2. In a
    shot the nock is still 16 to 23 mm behind brace when the bow passes beta 0: its string does not turn straight there
    and nothing happens (with the lever ratio taken at the string's real angle, k passes brace smoothly at 252 N/mm). The static table made it a push of 1 to 3 us on the bow: 932 N at the clamp on a smooth 771 N (250 gr). The
    work of the change of k is kept, spread over ``width``; the energy still closes, as dk is the slope of this k."""
    i0, i1 = int(np.argmin(np.abs(xu))), int(np.searchsorted(xu, width))
    if width <= 0.0 or i1 + 1 >= len(xu):
        return k
    out = np.array(k, float)
    w = float(xu[i1] - xu[i0])
    u = (xu[i0:i1 + 1] - xu[i0]) / w
    slope = float(k[i1 + 1] - k[i1 - 1]) / float(xu[i1 + 1] - xu[i1 - 1])
    out[i0:i1 + 1] = k[i0] + (k[i1] - k[i0]) * u * u * (3.0 - 2.0 * u) + w * slope * u * u * (u - 1.0)
    return out


def local_quadratic(x: np.ndarray, y: np.ndarray, half: float, n_min: int = 7) -> tuple[np.ndarray, np.ndarray]:
    """First and second derivative of y(x) at every node from a least-squares quadratic over |x - x_j| <= half
    (widened to the n_min nearest nodes where the window holds fewer)."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    d1 = np.empty_like(x)
    d2 = np.empty_like(x)
    for j, xj in enumerate(x):
        m = np.abs(x - xj) <= half
        if int(m.sum()) < n_min:
            m = np.zeros_like(m)
            m[np.argsort(np.abs(x - xj))[:n_min]] = True
        c2, c1, _ = np.polyfit(x[m] - xj, y[m], 2)
        d1[j], d2[j] = c1, 2.0 * c2
    return d1, d2


class _Tab:
    """Uniform-grid linear interpolation of several columns; constant-slope extrapolation outside."""

    def __init__(self, x: np.ndarray, cols: list[np.ndarray], n: int, node_at: float | None = None):
        self.x0, self.x1 = float(x[0]), float(x[-1])
        self.n = n
        self.h = (self.x1 - self.x0) / n
        if node_at is not None and self.x0 < node_at < self.x1:
            # grid with a node exactly at node_at (the brace: the columns have a kink there), same step or finer
            m = max(1, int(math.ceil((node_at - self.x0) / self.h)))
            self.h = (node_at - self.x0) / m
            self.n = int(math.ceil((self.x1 - self.x0) / self.h - 1e-9))
            self.x1 = self.x0 + self.n * self.h
        xu = self.x0 + self.h * np.arange(self.n + 1)
        self.xu = xu
        self.cols = [np.interp(xu, x, c).tolist() for c in cols]

    def at(self, x: float) -> list[float]:
        u = (x - self.x0) / self.h
        i = int(u)
        if i < 0:
            i = 0
        elif i >= self.n:
            i = self.n - 1
        f = u - i
        return [c[i] + f * (c[i + 1] - c[i]) for c in self.cols]


class CellPoly:
    """Exact piecewise form of a bicubic RectBivariateSpline: one tensor-product cubic per knot cell,
    evaluated in plain Python (value, d/dy, d/dx in one call). Outside the knot box the end cell's
    polynomial is extended (smooth extrapolation; scipy's ev clamps instead)."""

    def __init__(self, spl: RectBivariateSpline):
        tx, ty = (np.unique(np.asarray(k_, float)) for k_ in spl.get_knots())
        self.xk = [float(v) for v in tx]
        self.yk = [float(v) for v in ty]
        nx, ny = len(tx) - 1, len(ty) - 1
        tt = np.array([0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0])
        V = np.vander(tt, 4, increasing=True)
        Vi = np.linalg.inv(V)
        hx, hy = np.diff(tx), np.diff(ty)
        xs = (tx[:-1, None] + hx[:, None] * tt[None, :]).ravel()
        ys = (ty[:-1, None] + hy[:, None] * tt[None, :]).ravel()
        Z = spl(xs, ys, grid=True).reshape(nx, 4, ny, 4)
        C = np.einsum("am,imjn,bn->ijab", Vi, Z, Vi)  # C[i, j, a, b] * u^a v^b, u, v in [0, 1]
        self.C = C.tolist()
        self.hx, self.hy = hx.tolist(), hy.tolist()
        self.nx, self.ny = nx, ny

    def eval3(self, x: float, y: float) -> tuple[float, float, float]:
        """(f, df/dy, df/dx) at (x, y)."""
        i = bisect_right(self.xk, x) - 1
        if i < 0:
            i = 0
        elif i >= self.nx:
            i = self.nx - 1
        j = bisect_right(self.yk, y) - 1
        if j < 0:
            j = 0
        elif j >= self.ny:
            j = self.ny - 1
        hx, hy = self.hx[i], self.hy[j]
        u = (x - self.xk[i]) / hx
        v = (y - self.yk[j]) / hy
        c = self.C[i][j]
        f = fu = fv = 0.0
        for a in (3, 2, 1, 0):
            r = c[a]
            g = ((r[3] * v + r[2]) * v + r[1]) * v + r[0]
            gv = (3.0 * r[3] * v + 2.0 * r[2]) * v + r[1]
            fu = fu * u + f
            f = f * u + g
            fv = fv * u + gv
        return f, fv / hy, fu / hx


def leg_geometry(cx: float, cy: float, tx: float, ty: float, r: float) -> tuple[float, float, float]:
    """Primary half from the nock arc (centre (cx, cy), radius r, string arriving along +y on its -x side and
    wrapping clockwise seen from +z) to the point (tx, ty). Returns (L = leg + r psi, e_x, e_y): e is the unit
    direction of the leg toward T; dL/dC = -e."""
    dx, dy = tx - cx, ty - cy
    d = math.hypot(dx, dy)
    a = math.atan2(dy, dx)
    th = a - math.asin(r / d)
    leg = math.sqrt(d * d - r * r)
    psi = 0.5 * math.pi - th
    return leg + r * psi, math.cos(th), math.sin(th)


@dataclass
class Family:
    """draw_force's static family on one holder (kink y), brace first, with BAL-01 virtual masses."""

    kink_y: float
    pin_r: float
    x_brace: float
    s: np.ndarray  # draw of the solved points (mm), brace = 0 first
    pts: list[dict]  # draw_force points (model_dump), brace row first (built from BraceState)
    U: np.ndarray
    H: np.ndarray
    Tp: np.ndarray
    Ts: np.ndarray
    Lp: float
    Ls: float
    U_brace: float
    m_str: np.ndarray  # primary-string term at the nock (g), both sides
    m_bow: np.ndarray  # rest of the bow referred to the nock (g), both sides
    terms: dict[str, np.ndarray]  # every virtual-mass term (g), brace row = 0 except the string's (held)
    secondary_post: tuple[float, float]
    source: str = ""
    # rigid bodies of one side for the internal loads (audit BAL-03.1 F2), SI, from BAL-01's mass model:
    # cam (mass, inertia about the axle, CoM in the cam frame from the axle), tip rest and the rigid limb tip
    # (mass, CoM in the tip frame from the axle). Empty: the loads are the string forces on the cam only.
    bodies: dict = field(default_factory=dict)
    # bow mass referred to beta per term (g, both sides) on the family points (referred_bow_mass_beta, audit
    # BAL-03.2 F2). Empty: Fields falls back to BAL-01's m_bow / (dbeta/ds)^2 held below MU_HOLD_BELOW_MM.
    mu_beta_terms: dict = field(default_factory=dict)
    # STRETCH-ON: the stretch the family was solved with (draw_force.stretch.StretchState), None = strings of fixed length.
    # U is then limbs + strings, and the stretch delta of the shot is measured from the string's length AT THAT DRAW, so the
    # shot starts on the draw curve and runs back along it; the shot's own EA acts on what the string moves away from it.
    stretch: Any = None

    def static_stretch_mm(self, tp: Any) -> Any:
        """Growth of one primary half from its brace length on the static family at tension tp (0 for fixed lengths)."""
        st = self.stretch
        return 0.0 if st is None else st.Lp0_mm * (np.asarray(tp, float) - st.Tp0_N) / st.ea_primary_N

    def tp_past_brace_slope(self, beta: np.ndarray) -> float:
        """dTp/dbeta the static tension is continued with past brace: the family's over its first 3 mm of draw."""
        j = int(np.searchsorted(self.s, 3.0))
        return float((self.Tp[j] - self.Tp[0]) / (beta[j] - beta[0]))


def rigid_bodies(mass_model: Any, axle_offset_local: tuple[float, float]) -> dict:
    """One side's rigid bodies, SI, from BAL-01's mass model (all `assumed`: CAD volume x density).

    Cam: mass, inertia about the axle, CoM in the cam frame (origin the axle, x axis at phi).
    Tip rest (clamps, spacer, axle pin, screws) and the rigid limb tip (the 50 mm straight past draw_force's
    free length): mass and CoM in the tip frame (x along the limb tangent at tip_deg), given from the axle,
    which sits at ``axle_offset_local`` in that frame (snapshot ``limb.axle_offset_local``)."""
    v = mass_model.v
    ox, oy = (float(axle_offset_local[0]), float(axle_offset_local[1]))
    c_c = [float(x) for x in v("cam_com_local")]
    c_r = [float(x) for x in v("tip_rest_com_local")]
    lc = float(v("limb_tip_rigid_length"))
    return {
        "cam_kg": float(v("cam_mass")) * 1e-3,
        "cam_I_axle_kgm2": float(v("cam_I_axle")) * 1e-9,
        "cam_com_m": (c_c[0] * 1e-3, c_c[1] * 1e-3),
        "tip_rest_kg": float(v("tip_rest_mass")) * 1e-3,
        "tip_rest_com_m": ((c_r[0] - ox) * 1e-3, (c_r[1] - oy) * 1e-3),
        "limb_tip_rigid_kg": float(v("limb_tip_rigid_mass_per_side")) * 1e-3,
        "limb_tip_rigid_com_m": ((0.5 * lc - ox) * 1e-3, (0.0 - oy) * 1e-3),
    }


def build_family(df_out: Any, vm: Any, secondary_post: tuple[float, float], kink_y: float, pin_r: float,
                 include_overtravel: bool = True, source: str = "", bodies: dict | None = None) -> Family:
    """Family from a DrawForceOutput solved on one holder (points + over-travel on the same holder) and its
    VirtualMass (computed on the same point list)."""
    d = df_out.model_dump() if hasattr(df_out, "model_dump") else df_out
    v = vm.model_dump() if hasattr(vm, "model_dump") else vm
    pts = list(d["points"]) + (list(d.get("overtravel_points") or []) if include_overtravel else [])
    pts = sorted(pts, key=lambda p: p["draw_mm"])
    # drop duplicates in draw
    keep = [pts[0]]
    for p in pts[1:]:
        if p["draw_mm"] > keep[-1]["draw_mm"] + 1e-6:
            keep.append(p)
    pts = keep
    s = np.array([p["draw_mm"] for p in pts], float)
    if len(v["draw_mm"]) != len(s) or not np.allclose(v["draw_mm"], s):
        raise ValueError("virtual mass and family points differ")
    b = d["brace"]
    brace_row = dict(b)
    brace_row.update(draw_mm=0.0, string_x_B=b["x_B"], hook_N=0.0, u_primary=None)
    terms = {k: np.r_[0.0 if k != "string_primary" else v["terms_g"][k][0], np.asarray(t, float)]
             for k, t in v["terms_g"].items()}
    m_str = terms["string_primary"]
    m_bow = sum(t for k, t in terms.items() if k != "string_primary")
    u_b = stored_J(d, b)
    return Family(
        kink_y=float(kink_y), pin_r=float(pin_r), x_brace=float(b["x_B"]),
        s=np.r_[0.0, s], pts=[brace_row] + pts,
        U=np.r_[u_b, [stored_J(d, p) for p in pts]], H=np.r_[0.0, [p["hook_N"] for p in pts]],
        Tp=np.r_[b["Tp_N"], [p["Tp_N"] for p in pts]], Ts=np.r_[b["Ts_N"], [p["Ts_N"] for p in pts]],
        Lp=float(d["Lp_mm"]), Ls=float(d["Ls_mm"]), U_brace=u_b,
        m_str=m_str, m_bow=m_bow, terms=terms, secondary_post=tuple(secondary_post), source=source,
        bodies=dict(bodies or {}), stretch=state_of(d),
    )


def build_wrap_table(fam: Family, beta: np.ndarray, cam_polyline: tuple, s_step_near: float = 1.0,
                     s_step_far: float = 2.0, beta_neg: float = 6.0, pose_every: int = 3,
                     band: tuple[float, float] | None = WRAP_BAND_MM, s_min: float = -25.0,
                     keep_mask: bool = False) -> dict:
    """delta(beta, s) per primary half on a grid: bow states = the family's points (every one to 12 mm of
    draw, every second beyond) plus poses extrapolated linearly in beta past brace; nock draw s from -25 mm
    to the family's end. Lengths from draw_force's ``_primary_wrap`` with the string bent at the family's
    kink. Grid points where the wrap routine finds no tangent (far from any state the shot visits) are filled
    by linear extrapolation along s. ``s_min`` (default -25 mm, BAL-03's table) extends the nock range forward of
    brace for runs that go on after the bolt has left (BAL-11's ring-down). ``keep_mask`` (BAL-11 audit 2, F1) adds
    ``computed``: True where the wrap routine gave the length, False where the cell was skipped (``band``) or filled,
    so that a run can stop when it enters extrapolated geometry. Default off: the default table is unchanged."""
    from px2_twin.sims.draw_force.sim import _primary_wrap

    p1, s1, tau1 = cam_polyline
    s = fam.s
    idx = [i for i in range(len(s)) if s[i] <= 12.0 or i % pose_every == 0 or i == len(s) - 1]
    ax = np.array([fam.pts[i]["axle_xy"] for i in range(len(s))], float)
    ph = np.array([fam.pts[i]["phi_deg"] for i in range(len(s))], float)
    sl_ax = (ax[3] - ax[1]) / (beta[3] - beta[1])
    sl_ph = (ph[3] - ph[1]) / (beta[3] - beta[1])
    b_neg = np.linspace(-beta_neg, 0.0, 13)[:-1]
    poses = [(float(b), ax[0] + sl_ax * b, ph[0] + sl_ph * b) for b in b_neg]
    poses += [(float(beta[i]), ax[i], ph[i]) for i in idx]
    s_grid = np.r_[np.arange(float(s_min), 20.0, s_step_near), np.arange(20.0, float(s[-1]), s_step_far), float(s[-1])]
    dl = np.full((len(poses), len(s_grid)), np.nan)
    n_skip = 0
    tp_neg = fam.tp_past_brace_slope(beta) if fam.stretch is not None else 0.0
    for a, (_b, axle, phi) in enumerate(poses):
        tp_ = float(np.interp(_b, beta, fam.Tp)) if _b >= 0.0 else float(fam.Tp[0]) + tp_neg * _b
        lp_ = fam.Lp + float(fam.static_stretch_mm(tp_))  # the string's length on the draw curve at this bow state
        s_pose = float(np.interp(max(_b, 0.0), beta, s))  # static draw of this bow state
        for j, sn in enumerate(s_grid):
            if band is not None and s_pose > 12.0 and not (s_pose - band[0] <= sn <= s_pose + band[1]):
                n_skip += 1  # a nock this far from the bow's static draw is never reached: filled below
                continue
            try:
                dl[a, j] = _primary_wrap(p1, s1, tau1, fam.kink_y, fam.pin_r, np.asarray(axle, float), float(phi),
                                         fam.x_brace - float(sn) + fam.pin_r)["L"] - lp_
            except Exception:  # noqa: BLE001 - no tangent: filled below
                pass
    n_fill = int(np.isnan(dl).sum()) - n_skip
    computed = ~np.isnan(dl)
    for a in range(len(poses)):
        row = dl[a]
        good = ~np.isnan(row)
        if good.all():
            continue
        g = np.where(good)[0]
        x0, x1 = s_grid[g[0]], s_grid[g[-1]]
        lo_sl = (row[g[1]] - row[g[0]]) / (s_grid[g[1]] - s_grid[g[0]])
        hi_sl = (row[g[-1]] - row[g[-2]]) / (s_grid[g[-1]] - s_grid[g[-2]])
        for j in np.where(~good)[0]:
            sj = s_grid[j]
            row[j] = row[g[0]] + lo_sl * (sj - x0) if sj < x0 else (row[g[-1]] + hi_sl * (sj - x1) if sj > x1
                                                                    else np.interp(sj, s_grid[g], row[g]))
    out = {"beta": np.array([p[0] for p in poses]), "s": s_grid, "delta": dl, "filled": n_fill, "skipped": n_skip,
           "band_mm": list(band) if band is not None else None, "pose_every": pose_every}
    if keep_mask:
        out["computed"] = computed
    return out


def bal02_wrap_table(fam: Family, beta: np.ndarray, like: dict) -> dict:
    """BAL-02's string geometry on the grid of ``like`` (a table from build_wrap_table): delta = G(|s|) - beta,
    G(s) = integral of sigma ds = the family's beta at draw s. The demand depends on the nock's draw only, not
    on where the cam is (BAL-02 elastic.py). Used only to explain the difference between the two models."""
    s_g = np.asarray(like["s"], float)
    b_g = np.asarray(like["beta"], float)
    g = np.interp(np.abs(s_g), fam.s, beta)
    return {"beta": b_g, "s": s_g, "delta": g[None, :] - b_g[:, None], "filled": 0, "geometry": "bal02"}


class Fields:
    """Tables of the model built from a Family for one string EA.

    The stretch per primary half is delta(beta, s) = L(s, pose(beta)) - Lp, L the length draw_force's own
    wrap routine (``_primary_wrap``: nock arc, span, wrap on the cam profile) gives for the nock at draw s and
    the cam at the pose (axle, phi) of bow state beta. It is tabulated on a (beta, s) grid and smoothed by a
    bicubic spline, whose derivatives give the forces, so that they derive from the potential. On the family,
    delta = 0 to draw_force's tolerance (``delta_on_family_max_mm``).
    """

    def __init__(self, fam: Family, ea_n: float, cam_polyline: tuple | None, wrap_table: dict | None = None,
                 k_at_brace: bool = False, mu_hold_mm: float = MU_HOLD_BELOW_MM, mu_source: str = "kinematic",
                 k_seam_mm: float = K_SEAM_MM):
        self.fam, self.ea = fam, float(ea_n)
        s = fam.s
        self.sigma_df = np.r_[0.0, fam.H[1:] / (2.0 * fam.Tp[1:])]
        beta = family_beta(fam)
        dbeta_ds = np.gradient(beta, s)
        self.wrap = wrap_table if wrap_table is not None else build_wrap_table(fam, beta, cam_polyline)
        w = self.wrap
        self.spl = RectBivariateSpline(w["beta"], w["s"], w["delta"], kx=3, ky=3)
        self.poly = CellPoly(self.spl)
        self.delta_on_family_max_mm = float(np.max(np.abs(self.spl.ev(beta[1:], s[1:]))))
        ratio = fam.Ts / fam.Tp
        k = ea_n / (fam.Lp + ratio**2 * fam.Ls)  # N/mm per half
        if k_at_brace:  # BAL-02's choice: one spring length for the whole shot (comparison only)
            k = np.full_like(k, k[0])
        self.k_at_brace = bool(k_at_brace)
        # Bow mass referred to beta. "kinematic" (nominal, audit BAL-03.2 F2): from the beta-derivatives of the
        # poses, no 0/0 at brace (referred_bow_mass_beta). "held": BAL-01's m_bow / (dbeta/ds)^2 held below
        # mu_hold_mm of draw (the first two builds; kept for the comparison in the study).
        ok = s >= mu_hold_mm
        j0 = int(np.argmax(ok))
        with np.errstate(divide="ignore", invalid="ignore"):
            mu_q = np.where(ok, fam.m_bow / dbeta_ds**2, np.nan)
        mu_q[:j0] = mu_q[j0]
        self.mu_quotient = mu_q
        if mu_source == "kinematic" and fam.mu_beta_terms:
            mu = np.asarray(sum(np.asarray(v, float) for v in fam.mu_beta_terms.values()), float)
            self.mu_source = "kinematic: sum of m |dx/dbeta|^2 over BAL-01's bodies on the family's poses"
        elif mu_source in ("kinematic", "held"):
            mu = mu_q
            self.mu_source = f"held: BAL-01 m_bow / (dbeta/ds)^2, held below {mu_hold_mm} mm of draw"
        else:
            raise ValueError(f"mu_source {mu_source!r}")
        self.massless = bool(np.all(fam.m_bow <= 0))
        if self.massless:
            mu = np.zeros_like(mu)
        upx = np.array([-(p["u_primary"] or (0.0, -1.0))[0] if p.get("u_primary") else 0.0 for p in fam.pts])
        upy = np.array([-(p["u_primary"])[1] if p.get("u_primary") else 1.0 for p in fam.pts])
        sx2 = np.array([p["secondary_tangent_xy"][0] for p in fam.pts])
        sy2 = np.array([p["secondary_tangent_xy"][1] for p in fam.pts])
        px, py = fam.secondary_post
        sl = np.hypot(px - sx2, py - sy2)
        usx, usy = (px - sx2) / sl, (py - sy2) / sl
        axx = np.array([p["axle_xy"][0] for p in fam.pts])
        axy = np.array([p["axle_xy"][1] for p in fam.pts])
        phi = np.array([p["phi_deg"] for p in fam.pts])
        tip = np.array([p["tip_deg"] for p in fam.pts])
        b_lo = float(w["beta"][0])
        bx = np.r_[b_lo, beta]

        def ext(c: np.ndarray) -> np.ndarray:
            sl_ = float((c[2] - c[1]) / (beta[2] - beta[1]))
            return np.r_[c[0] + sl_ * b_lo, c]

        def hold(c: np.ndarray) -> np.ndarray:
            return np.r_[c[0], c]

        cols = {"tp": ext(fam.Tp), "k": hold(k), "mu": hold(mu), "ratio": hold(ratio), "s_st": hold(s),
                "upx": hold(upx), "upy": hold(upy), "usx": hold(usx), "usy": hold(usy),
                "axx": ext(axx), "axy": ext(axy), "phi": ext(phi), "tip": ext(tip)}
        self.names = list(cols)
        n = max(4000, int(round((bx[-1] - bx[0]) / 5e-3)))
        self.tab = _Tab(bx, [cols[k_] for k_ in self.names], n, node_at=0.0)  # brace on a node
        xu, h = self.tab.xu, self.tab.h
        # Smooth columns: shape-preserving cubic (PCHIP) on the family (beta >= 0) only. Past brace (beta < 0)
        # there is no static family: Tp continues linearly with the family's slope over its first 3 mm of draw,
        # k and mu are held at their brace values. (A cubic spline through the one 6 mm interval past brace next
        # to 0.02 mm intervals at brace overshoots by an order of magnitude: k 7400 N/mm, Tp -244 N at beta -4;
        # that was the first build of this model and voided its numbers.)
        self.tp_slope_past_brace = fam.tp_past_brace_slope(beta)
        past = xu < 0.0
        for val in ("tp", "k", "mu"):
            c = np.asarray(cols[val][1:], float)  # on the family, brace first
            col = PchipInterpolator(beta, c)(np.clip(xu, 0.0, None))
            if val == "tp":
                col[past] = c[0] + self.tp_slope_past_brace * xu[past]
            else:
                col[past] = c[0]
            if val == "k":
                col = k_through_brace(xu, col, float(k_seam_mm))
            self.tab.cols[self.names.index(val)] = col.tolist()
        for val in ("tp", "k", "mu"):
            self.names.append("d" + val)
            self.tab.cols.append(np.gradient(np.asarray(self.tab.cols[self.names.index(val)]), h).tolist())
        # Pose derivatives along beta for the internal loads (audit BAL-03.1 F2): the cam and the tip are slaved
        # to beta, so their accelerations are x'(beta) beta_dd + x''(beta) beta_dot^2. On the family: np.gradient
        # on the solved points (unrounded axle, phi, tip). Past brace: the slope ext() extrapolates the pose with,
        # no curvature (the pose there is linear in beta; audit BAL-03.1 checked it against draw_force braces of
        # longer strings to 0.003 mm). Lever arms dp, ds (signed, draw_force's) are held past brace.
        # The derivatives are a local quadratic fit over +-POSE_FIT_BETA_MM of beta (at least 7 points), not finite
        # differences: near brace the family's points are 0.005 mm of beta apart and a difference quotient of the
        # slope there turned solver noise into x'' of order 1/mm, which beta_dot^2 (19 m/s in a dry fire) made
        # into kilonewtons of fictitious tip inertia (found while building this).
        xd = np.r_[b_lo, -1e-9, beta]
        dpc = np.array([p["dp_mm"] for p in fam.pts], float)
        dsc = np.array([p["ds_mm"] for p in fam.pts], float)
        for nm, c in (("axx", axx), ("axy", axy), ("phi", phi), ("tip", tip)):
            d1, d2 = local_quadratic(beta, c, POSE_FIT_BETA_MM)
            self.names.append("v" + nm)
            self.tab.cols.append(np.interp(xu, xd, np.r_[d1[0], d1[0], d1]).tolist())
            self.names.append("a" + nm)
            self.tab.cols.append(np.interp(xu, xd, np.r_[0.0, 0.0, d2]).tolist())
        for nm, c in (("dp", dpc), ("ds", dsc)):
            self.names.append(nm)
            self.tab.cols.append(np.interp(xu, xd, np.r_[c[0], c[0], c]).tolist())
        # bow potential: dU_c/dbeta = -2 Tp d delta / d beta at the nock on the family (equilibrium of V there);
        # past brace (beta < 0) the nock is held at brace in that expression
        s_st = np.interp(xu, beta, s)
        s_st = np.where((xu >= 0) & (xu < beta[1]), np.sqrt(np.clip(np.interp(xu, beta[:2], s[:2] ** 2), 0, None)), s_st)
        s_st[xu < 0] = 0.0
        tp_u = np.asarray(self.tab.cols[self.names.index("tp")])
        duc = -2.0 * tp_u * self.spl.ev(xu, s_st, dx=1)
        self.names.append("dUc")
        self.tab.cols.append(duc.tolist())
        ucol = np.r_[0.0, np.cumsum(0.5 * (duc[1:] + duc[:-1]) * h)] * 1e-3
        ucol += fam.U_brace - float(np.interp(0.0, xu, ucol))
        self.names.append("Uc")
        self.tab.cols.append(ucol.tolist())
        self.ix = {k_: i for i, k_ in enumerate(self.names)}
        uc_pts = np.interp(beta, xu, ucol)
        self.Uc_residual_J = float(np.max(np.abs((uc_pts - fam.U_brace) - (fam.U - fam.U_brace))))
        smax = float(s[-1])
        # nock string mass and its slope: the slope is taken on the tabulated (linearly interpolated) mass itself,
        # so that the -1/2 m'(s) sd^2 force is the derivative of the 1/2 m(s) sd^2 kinetic energy the energy
        # check uses. (Session 2 set the slope to zero over the first family interval, 0 to 2.28 mm, while the
        # table still varied the mass from 2.28 mm on: 0.11 mg x 1/2 x (150 m/s)^2 = 1.2 mJ of residual in dry fire.)
        self.tab_s = _Tab(s, [fam.m_str], max(2000, int(round(smax / 0.02))))
        self.tab_s.cols.append(np.gradient(np.asarray(self.tab_s.cols[0]), self.tab_s.h).tolist())
        self.beta, self.s = beta, s
        self.beta_max = float(beta[-1])
        self.dbeta_ds = dbeta_ds

    def bow(self, beta: float) -> list[float]:
        return self.tab.at(beta)

    def uc(self, beta: float) -> float:
        return self.tab.at(beta)[self.ix["Uc"]]

    def beta_at_energy(self, e_above_brace_j: float) -> float:
        uc = np.asarray(self.tab.cols[self.ix["Uc"]])
        target = self.fam.U_brace + e_above_brace_j
        lo = int(np.searchsorted(self.tab.xu, 0.0))
        if not (uc[lo] <= target <= uc[-1]):
            raise ValueError(f"energy {e_above_brace_j:.3f} J outside the family (max {uc[-1] - self.fam.U_brace:.3f} J)")
        return float(np.interp(target, uc[lo:], self.tab.xu[lo:]))

    def energy_above_brace_at_x(self, x_B: float) -> float:
        """draw_force's U - U_brace on this family at string x (static; limbs + strings where the strings stretch)."""
        sx = self.fam.x_brace - x_B
        return float(np.interp(sx, self.fam.s, self.fam.U)) - self.fam.U_brace


@dataclass
class ShotResult:
    bolt_g: float
    E_shot_J: float
    v_bolt_mps: float
    t_exit_ms: float
    s_exit_mm: float
    separations: int
    KE_bolt_J: float
    efficiency: float
    exit_partition_J: dict[str, float]
    energy_residual_J: float
    energy_residual_max_J: float
    Tp_peak_N: float
    Tp_peak_t_ms: float
    Tp_peak_s_mm: float
    Ts_peak_N: float
    Ts_peak_t_ms: float
    Ts_peak_s_mm: float
    axle_peak_N: float
    axle_peak_t_ms: float
    axle_peak_s_mm: float
    T_release_N: float
    delta_release_mm: float
    slack_ms: float
    nock_speed_brace_mps: float | None
    recoil: dict[str, float]
    history: dict[str, list[float]] = field(default_factory=dict)
    params: dict[str, float] = field(default_factory=dict)
    # peaks while the bolt is on the string (launch) - the ones above run to the end of the run (after exit too)
    Tp_peak_on_N: float = 0.0
    Tp_peak_on_s_mm: float = 0.0
    Ts_peak_on_N: float = 0.0
    axle_peak_on_N: float = 0.0
    t_end_ms: float = 0.0
    axle_release_N: float = 0.0
    t_first_taut_ms: float = 0.0
    # audit BAL-03.1 F2: "axle" above is the load of the cam on its axle pin (string + cable force on the cam less
    # the cam's inertia); the string + cable force on the cam alone (the first build's "axle load") is cam_load;
    # clamp is the tip assembly on the limb (pin load less the tip rest's inertia); Ts is the cable tension from
    # the cam's moment balance (I alpha included), not the static ratio. Per side.
    cam_load_peak_N: float = 0.0
    cam_load_peak_t_ms: float = 0.0
    clamp_peak_N: float = 0.0
    clamp_peak_t_ms: float = 0.0
    limb_end_peak_N: float = 0.0
    Ts_min_N: float = 0.0
    Ts_min_t_ms: float = 0.0
    cam_load_peak_on_N: float = 0.0
    clamp_peak_on_N: float = 0.0
    at_brace: dict[str, float] = field(default_factory=dict)  # every load at the nock's brace crossing (s = 0)
    end_partition_J: dict[str, float] = field(default_factory=dict)  # the same partition at the end of the run
    release_loads: dict[str, float] = field(default_factory=dict)  # the same at t = 0
    # the same peaks over the time the bow is at or past brace (beta <= 0): the string stopping the bow
    stop_peaks: dict[str, float] = field(default_factory=dict)
    stop_peaks_t_ms: dict[str, float] = field(default_factory=dict)
    stop_peaks_s_mm: dict[str, float] = field(default_factory=dict)
    stop_peaks_beta_mm: dict[str, float] = field(default_factory=dict)
    # the same over the stroke: the bow before its first arrival at brace (release, release snap, power stroke)
    stroke_peaks: dict[str, float] = field(default_factory=dict)
    stroke_peaks_t_ms: dict[str, float] = field(default_factory=dict)
    stroke_peaks_s_mm: dict[str, float] = field(default_factory=dict)
    stroke_peaks_beta_mm: dict[str, float] = field(default_factory=dict)


def simulate(
    f: Fields, m_bolt_g: float, e_shot_j: float, x_latched_B: float, zeta: float = ZETA_NOMINAL,
    rail_mu: float = RAIL_MU_NOMINAL, limb_loss: float = LIMB_LOSS_NOMINAL, dt_us: float = DT_US_NOMINAL,
    record_every_us: float = 10.0, crossbow_mass_g: float = 1880.79, t_max_ms: float = 40.0,
    dry_fire_past_brace: bool = False, drag: Callable[[float, bool], float] | None = None,
) -> ShotResult:
    """One shot. e_shot_j: energy above brace held by the bow at release (nut-held latched state); the
    bow starts where U_c - U_brace = e_shot_j. The nock starts at x_latched_B. A dry fire (m_bolt_g 0) stops at
    the nock's brace crossing unless dry_fire_past_brace (then it runs to the bow's first stop, outside the
    range where the past-brace extrapolation was checked: an indication for BAL-04, not a result).
    drag (BAL-05): optional extra friction on the nock, drag(s_mm, contact) >= 0 in N, opposing the nock's motion
    (string on the BoltGuide walls, bolt on the trough floor under its real normal force); its work is a loss.
    None (default) leaves the model exactly as before."""
    fam = f.fam
    ix = f.ix
    r, ky = fam.pin_r, fam.kink_y
    xb = fam.x_brace
    mb = m_bolt_g * 1e-3
    dt = dt_us * 1e-6
    I_TP, I_DTP, I_K, I_DK, I_MU, I_DMU = (ix[k] for k in ("tp", "dtp", "k", "dk", "mu", "dmu"))
    I_DUC, I_UC, I_RATIO, I_UPX, I_UPY = ix["dUc"], ix["Uc"], ix["ratio"], ix["upx"], ix["upy"]
    poly3 = f.poly.eval3
    tab, tab_s = f.tab, f.tab_s
    f_fric = rail_mu * mb * G_ACC
    v_eta = 0.05  # m/s, smoothing of the limb-loss sign
    I_USX, I_USY, I_PHI, I_TIP, I_DP, I_DS = (ix[k] for k in ("usx", "usy", "phi", "tip", "dp", "ds"))
    I_VAXX, I_VAXY, I_VPHI, I_VTIP = (ix[k] for k in ("vaxx", "vaxy", "vphi", "vtip"))
    I_AAXX, I_AAXY, I_APHI, I_ATIP = (ix[k] for k in ("aaxx", "aaxy", "aphi", "atip"))
    bod = fam.bodies
    has_b = bool(bod)
    if has_b:
        m_c, i_c = bod["cam_kg"], bod["cam_I_axle_kgm2"]
        ccx, ccy = bod["cam_com_m"]
        m_r, (crx, cry) = bod["tip_rest_kg"], bod["tip_rest_com_m"]
        m_l, (clx, cly) = bod["limb_tip_rigid_kg"], bod["limb_tip_rigid_com_m"]
    d2r = math.pi / 180.0

    def loads(st, bd: float, bdd: float) -> tuple[float, ...]:
        """Internal loads of one side (audit BAL-03.1 F2), from the cam and tip kinematics slaved to beta:
        a = x'(beta) beta_dd + x''(beta) beta_dot^2. Newton-Euler on the cam gives the cable tension (moment about
        the axle: I_A alpha + m_c r_c x a_A = Tp dp + Ts ds) and the pin load; the tip rest and the rigid limb tip
        then give the load on the limb. Returns, in N, plan view:
        (strings on the cam x, y; Ts; cam on its axle pin x, y; tip assembly on the limb at the clamp x, y;
        at the end of draw_force's free limb x, y). Without bodies: Ts = T (Ts/Tp)(beta) and every load is the
        string force on the cam (the first build)."""
        row = st[10]
        ten = st[2]
        upx, upy = -row[I_UPX], -row[I_UPY]  # u_primary: from the cam toward the nock
        usx, usy = row[I_USX], row[I_USY]
        if not has_b:
            ts = ten * row[I_RATIO]
            fx, fy = ten * upx + ts * usx, ten * upy + ts * usy
            return fx, fy, ts, fx, fy, fx, fy, fx, fy
        b2 = bd * bd * 1e3
        a_ax = row[I_VAXX] * bdd + row[I_AAXX] * b2  # axle acceleration, m/s^2
        a_ay = row[I_VAXY] * bdd + row[I_AAXY] * b2
        w_c = row[I_VPHI] * d2r * 1e3 * bd  # cam angular speed, rad/s
        al_c = (row[I_VPHI] * bdd + row[I_APHI] * b2) * d2r * 1e3  # rad/s^2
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

    def nock_mass(s: float) -> tuple[float, float]:
        ms, dms = tab_s.at(abs(s))
        return ms * 1e-3, (dms if s >= 0 else -dms)

    def state(s: float, sd: float, b: float, bd: float):
        """Tension and generalized forces. Returns (F_s [N], F_b [N per mm of beta... as N], T, Ts, delta,
        delta_dot [m/s], p_damp [W], V [J], e_x, e_y, bow row)."""
        row = tab.at(b)
        tp, dtp, k, dk = row[I_TP], row[I_DTP], row[I_K], row[I_DK]
        mu = row[I_MU] * 1e-3
        # delta, d delta / d s (the leg's x direction cosine at the nock), d delta / d beta
        delta, ex, dd_db = poly3(b, s)
        ey = 0.0
        t_el = tp + k * delta
        if t_el <= 0.0:
            ten = 0.0
            p_d = 0.0
            dd = ex * sd + dd_db * bd
            v_pot = row[I_UC] - tp * tp / k * 1e-3
            f_s = 0.0
            f_b = -row[I_DUC] + 2.0 * tp * dtp / k - tp * tp * dk / (k * k)
        else:
            c = zeta * math.sqrt(2.0 * k * 1e3 * mu) if mu > 0 else 0.0
            dd = ex * sd + dd_db * bd  # m/s
            ten = t_el + c * dd
            if ten < 0.0:
                ten = 0.0
            p_d = 2.0 * (ten - t_el) * dd
            v_pot = row[I_UC] + (2.0 * tp * delta + k * delta * delta) * 1e-3
            f_s = -2.0 * ten * ex
            f_b = -row[I_DUC] - 2.0 * dtp * delta - dk * delta * delta - 2.0 * ten * dd_db
        if limb_loss > 0.0:
            f_b -= limb_loss * abs(row[I_DUC]) * math.tanh(bd / v_eta)
        return f_s, f_b, ten, ten * row[I_RATIO], delta, dd, p_d, v_pot, ex, ey, row

    def acc(s: float, sd: float, b: float, bd: float, contact: bool):
        st = state(s, sd, b, bd)
        f_s, f_b, row = st[0], st[1], st[10]
        ms, dms = nock_mass(s)
        mu = row[I_MU] * 1e-3
        fr = 0.0
        if contact and mb > 0.0:
            fr = f_fric if sd < 0.0 else (-f_fric if sd > 0.0 else 0.0)
        if drag is not None:
            dg = drag(s, contact)
            fr += dg if sd < 0.0 else (-dg if sd > 0.0 else 0.0)
        m_n = ms + (mb if contact else 0.0)
        s_dd = (f_s + fr - 0.5 * dms * sd * sd) / m_n
        b_dd = (f_b - 0.5 * row[I_DMU] * bd * bd) / mu if mu > 0 else 0.0
        p_loss = st[6] + abs(fr * sd)
        if limb_loss > 0.0:
            p_loss += limb_loss * abs(row[I_DUC]) * math.tanh(bd / v_eta) * bd
        return s_dd, b_dd, p_loss, st

    s = float(xb - x_latched_B)
    b = f.beta_at_energy(e_shot_j)
    if f.massless:
        raise ValueError("massless bow: use the rigid limit")
    sd = bd = 0.0
    contact = mb > 0.0
    xbolt, vbolt = s, 0.0  # bolt position along s and speed (m/s along s)
    a0 = acc(s, sd, b, bd, contact)
    st0 = a0[3]
    e0 = st0[7]
    T_release, delta_release = st0[2], st0[4]
    loss = 0.0
    chatter = 0.0
    fric_free = 0.0
    t = 0.0
    n_sep = 0
    t_last_sep = None
    exit_rec: dict[str, Any] = {}

    # The string force on the cam (as the first build reported it), the cable tension and the loads behind it, per
    # side. The primary at the cam points toward the nock along the family's direction at this bow state (not
    # corrected for the nock's offset from the family; under a degree while the bolt is on the string).
    def quantities(st, bd_: float, bdd: float) -> tuple[dict[str, float], tuple[float, ...]]:
        ld = loads(st, bd_, bdd)
        return ({"Tp": st[2], "Ts": ld[2], "cam": math.hypot(ld[0], ld[1]), "pin": math.hypot(ld[3], ld[4]),
                 "clamp": math.hypot(ld[5], ld[6]), "limb_end": math.hypot(ld[7], ld[8])}, ld)

    q0, ld0 = quantities(st0, 0.0, a0[1])
    peak = {k_: (v_, 0.0, s) for k_, v_ in q0.items()}
    peak_on = {k_: (v_, s) for k_, v_ in q0.items()}
    # The run maximum (peak) split by where the bow is (audit BAL-03.2 F1). Stroke: the bow before its first arrival
    # at brace (beta > 0): release, the release snap (the string, slack while the nock is narrower than the nut,
    # snaps taut about 1 ms after release) and the power stroke. Stop: the bow at or past brace (beta <= 0), where
    # the string stops the limbs and cams. Each with its time, nock draw s and bow beta. The run maximum is the
    # larger of the two. (The first two builds quoted the stop peak only and called the pre-brace maxima a jolt of
    # the held bow mass; with mu(beta) from the kinematics that jolt is gone and the snap is a load, F1/F2.)
    peak_stop = {k_: (0.0, 0.0, 0.0, 0.0) for k_ in q0}
    peak_stroke = {k_: (v_, 0.0, s, b) for k_, v_ in q0.items()}
    reached_brace = [False]
    ts_min = (q0["Ts"], 0.0)

    def update_peaks(q: dict[str, float], t_: float, s_: float, on: bool, b_: float = 1.0) -> None:
        if b_ <= 0.0:
            reached_brace[0] = True
        for k_, v_ in q.items():
            if v_ > peak[k_][0]:
                peak[k_] = (v_, t_, s_)
            if on and v_ > peak_on[k_][0]:
                peak_on[k_] = (v_, s_)
            if b_ <= 0.0 and v_ > peak_stop[k_][0]:
                peak_stop[k_] = (v_, t_, s_, b_)
            if not reached_brace[0] and v_ > peak_stroke[k_][0]:
                peak_stroke[k_] = (v_, t_, s_, b_)

    slack_t = 0.0
    t_taut = None  # first instant the string carries tension after release
    hist: dict[str, list[float]] = {k_: [] for k_ in ("t_s", "s_mm", "bolt_s_mm", "v_nock_mps", "v_bolt_mps", "beta_mm",
                                                       "Tp_N", "Ts_N", "Ts_static_ratio_N", "cam_x_N", "cam_y_N",
                                                       "pin_x_N", "pin_y_N", "pin_N", "clamp_x_N", "clamp_y_N",
                                                       "clamp_N", "limb_end_N", "delta_mm", "contact", "E_residual_J")}
    rec_n = max(1, int(round(record_every_us / dt_us)))
    resid_max = 0.0
    nock_brace_v = None
    brace_state: dict[str, float] = {}
    step = 0
    n_max = int(t_max_ms * 1e-3 / dt)

    def total_energy(s_, sd_, b_, bd_, contact_, st_) -> float:
        ms, _ = nock_mass(s_)
        mu = st_[10][I_MU] * 1e-3
        e = st_[7] + 0.5 * ms * sd_ * sd_ + 0.5 * mu * bd_ * bd_
        e += 0.5 * mb * (sd_ if contact_ else vbolt) ** 2
        return e

    def partition(s_, sd_, b_, bd_, st_, v_bolt_) -> dict[str, float]:
        """Where E_shot is at this instant (J). E_shot is the bow's energy above brace with the string at the
        family's tension (strain included). If the string is slack the instant the nut lets go (nock narrower than
        the nut), the strain energy the model's start holds above the slack state leaves the model at t = 0
        (released_at_release_J; it goes into string motion, not modelled); negative if the start is stretched."""
        ms_, _ = nock_mass(s_)
        mu_ = st_[10][I_MU] * 1e-3
        return {
            "bolt_J": 0.5 * mb * v_bolt_ * v_bolt_,
            "nock_string_KE_J": 0.5 * ms_ * sd_ * sd_,
            "bow_KE_J": 0.5 * mu_ * bd_ * bd_,
            "bow_PE_above_brace_J": st_[10][I_UC] - fam.U_brace,
            "string_stretch_J": st_[7] - st_[10][I_UC],
            "damping_and_limb_loss_J": loss,
            "rail_friction_free_J": fric_free,
            "recontact_loss_J": chatter,
            "released_at_release_J": (fam.U_brace + e_shot_j) - e0,
        }

    exit_part: dict[str, float] = {}

    while step < n_max:
        a1 = acc(s, sd, b, bd, contact)
        if contact and mb > 0.0:
            # contact force on the bolt along -s (forward): N = -(m_b a_s) - friction already in a_s
            # bolt alone would have a_b = fr / m_b; separation when the nock decelerates harder than the bolt can
            fr = f_fric if sd < 0.0 else 0.0
            a_bolt_free = fr / mb
            if a1[0] > a_bolt_free + 1e-9:
                contact = False
                n_sep += 1
                t_last_sep = t
                xbolt, vbolt = s, sd
                a1 = acc(s, sd, b, bd, contact)
                exit_part = partition(s, sd, b, bd, a1[3], sd)
        st = a1[3]
        if st[2] <= 0.0:
            slack_t += dt
        elif t_taut is None:
            t_taut = t
        q, ld = quantities(st, bd, a1[1])
        update_peaks(q, t, s, contact or mb == 0.0, b)
        if q["Ts"] < ts_min[0]:
            ts_min = (q["Ts"], t)
        if step % rec_n == 0:
            e_now = total_energy(s, sd, b, bd, contact, st) + loss + chatter + fric_free
            resid = e_now - e0
            resid_max = max(resid_max, abs(resid))
            for k_, v_ in (("t_s", t), ("s_mm", s), ("bolt_s_mm", s if contact else xbolt), ("v_nock_mps", -sd),
                           ("v_bolt_mps", -(sd if contact else vbolt)), ("beta_mm", b), ("Tp_N", st[2]), ("Ts_N", ld[2]),
                           ("Ts_static_ratio_N", st[3]), ("cam_x_N", ld[0]), ("cam_y_N", ld[1]), ("pin_x_N", ld[3]),
                           ("pin_y_N", ld[4]), ("pin_N", q["pin"]), ("clamp_x_N", ld[5]), ("clamp_y_N", ld[6]),
                           ("clamp_N", q["clamp"]), ("limb_end_N", q["limb_end"]), ("delta_mm", st[4]),
                           ("contact", 1.0 if contact else 0.0), ("E_residual_J", resid)):
                hist[k_].append(float(v_))
        sd_prev = sd

        def deriv(y, cont=contact):
            a = acc(y[0], y[1], y[2], y[3], cont)
            return (y[1] * 1e3, a[0], y[3] * 1e3, a[1], a[2])

        y = (s, sd, b, bd)
        k1 = (sd * 1e3, a1[0], bd * 1e3, a1[1], a1[2])
        k2 = deriv(tuple(y[i] + 0.5 * dt * k1[i] for i in range(4)))
        k3 = deriv(tuple(y[i] + 0.5 * dt * k2[i] for i in range(4)))
        k4 = deriv(tuple(y[i] + dt * k3[i] for i in range(4)))
        s_prev = s
        s, sd, b, bd = (y[i] + dt / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(4))
        loss += dt / 6.0 * (k1[4] + 2 * k2[4] + 2 * k3[4] + k4[4])
        t += dt
        step += 1
        if not contact and mb > 0.0:
            # free bolt: rail friction while it moves forward
            if vbolt < 0.0:
                v_new = min(0.0, vbolt + f_fric / mb * dt)
                fric_free += 0.5 * mb * (vbolt * vbolt - v_new * v_new)
                xbolt += 0.5 * (vbolt + v_new) * dt * 1e3
                vbolt = v_new
            if s < xbolt:
                ms, _ = nock_mass(s)
                v_new = (ms * sd + mb * vbolt) / (ms + mb)
                chatter += 0.5 * ms * sd * sd + 0.5 * mb * vbolt * vbolt - 0.5 * (ms + mb) * v_new * v_new
                sd = v_new
                s = xbolt
                contact = True
        if s_prev > 0.0 >= s and nock_brace_v is None:
            # The nock crosses brace inside this step: every quantity at s = 0 exactly, linear between the two ends
            # of the step (audit BAL-03.1 F4: the dry fire used to report the last step before brace, which moved
            # with dt and with the stretch-table grid).
            w = s_prev / (s_prev - s) if s_prev > s else 1.0
            a_e = acc(s, sd, b, bd, contact)
            q_e, _ = quantities(a_e[3], bd, a_e[1])
            q_b = {k_: q[k_] + w * (q_e[k_] - q[k_]) for k_ in q}
            nock_brace_v = -(sd_prev + w * (sd - sd_prev))
            t_b = t - dt + w * dt
            brace_state = dict(q_b, t_ms=t_b * 1e3, v_mps=nock_brace_v)
            if mb == 0.0:
                update_peaks(q_b, t_b, 0.0, True, min(b, 0.0))
                exit_rec = {"t": t_b, "s": 0.0, "v": nock_brace_v}
                exit_part = partition(s, sd, b, bd, a_e[3], 0.0)
                if not dry_fire_past_brace:
                    # A dry fire stops at the brace crossing: past brace the bow's pose is extrapolated (checked to
                    # beta -1.6 mm by audit BAL-03.1) and a dry fire goes much deeper; the after-brace peak is BAL-04's.
                    break
        # End of the run: the bolt gone for good (dry fire: the nock past brace), the nock past brace moving rearward
        # and the bow turned back by the string (beta rising): the first stop of the limbs and cams is in the run.
        # Fallback 3 ms after the last separation. (The first build stopped a dry fire at the brace crossing and a
        # bolt run when the nock turned, whatever the bow was doing.)
        if mb == 0.0 or (not contact and t_last_sep is not None):
            if (s < 0.0 and sd > 0.0 and bd > 0.0) or (mb > 0.0 and (t - t_last_sep) > 3e-3):
                break
    st = state(s, sd, b, bd)
    if mb > 0.0:
        v_exit = -vbolt
        t_exit = t_last_sep if t_last_sep is not None else t
    else:
        v_exit = exit_rec.get("v", -sd)
        t_exit = exit_rec.get("t", t)
    e_end = total_energy(s, sd, b, bd, contact, st)
    resid = e_end + loss + chatter + fric_free - e0
    ke_bolt = 0.5 * mb * v_exit * v_exit
    end_part = partition(s, sd, b, bd, st, v_exit)
    part = exit_part or end_part
    # rail friction while in contact is inside `loss`; split it out for the table
    e_shot = float(e_shot_j)  # the input; e0 - U_brace differs from it by released_at_release_J
    recoil = {
        "crossbow_mass_g": crossbow_mass_g,
        "bolt_momentum_Ns": mb * v_exit,
        "free_recoil_mps": mb * v_exit / (crossbow_mass_g * 1e-3),
        "free_recoil_energy_J": 0.5 * (mb * v_exit) ** 2 / (crossbow_mass_g * 1e-3),
    }
    return ShotResult(
        bolt_g=m_bolt_g, E_shot_J=e_shot, v_bolt_mps=v_exit, t_exit_ms=t_exit * 1e3,
        s_exit_mm=float(xbolt if mb > 0 else exit_rec.get("s", s)), separations=n_sep, KE_bolt_J=ke_bolt,
        efficiency=ke_bolt / e_shot if mb > 0 else 0.0, exit_partition_J=part, end_partition_J=end_part,
        energy_residual_J=resid,
        energy_residual_max_J=max(resid_max, abs(resid)),
        Tp_peak_N=peak["Tp"][0], Tp_peak_t_ms=peak["Tp"][1] * 1e3, Tp_peak_s_mm=peak["Tp"][2],
        Ts_peak_N=peak["Ts"][0], Ts_peak_t_ms=peak["Ts"][1] * 1e3, Ts_peak_s_mm=peak["Ts"][2],
        axle_peak_N=peak["pin"][0], axle_peak_t_ms=peak["pin"][1] * 1e3, axle_peak_s_mm=peak["pin"][2],
        T_release_N=T_release, delta_release_mm=delta_release, slack_ms=slack_t * 1e3,
        Tp_peak_on_N=peak_on["Tp"][0], Tp_peak_on_s_mm=peak_on["Tp"][1], Ts_peak_on_N=peak_on["Ts"][0],
        axle_peak_on_N=peak_on["pin"][0], t_end_ms=t * 1e3, axle_release_N=q0["pin"],
        t_first_taut_ms=(t_taut or 0.0) * 1e3,
        cam_load_peak_N=peak["cam"][0], cam_load_peak_t_ms=peak["cam"][1] * 1e3, clamp_peak_N=peak["clamp"][0],
        clamp_peak_t_ms=peak["clamp"][1] * 1e3, limb_end_peak_N=peak["limb_end"][0], Ts_min_N=ts_min[0],
        Ts_min_t_ms=ts_min[1] * 1e3, cam_load_peak_on_N=peak_on["cam"][0], clamp_peak_on_N=peak_on["clamp"][0],
        at_brace=brace_state, release_loads={k_: float(v_) for k_, v_ in q0.items()},
        stop_peaks={k_: float(v_[0]) for k_, v_ in peak_stop.items()},
        stop_peaks_t_ms={k_: float(v_[1]) * 1e3 for k_, v_ in peak_stop.items()},
        stop_peaks_s_mm={k_: float(v_[2]) for k_, v_ in peak_stop.items()},
        stop_peaks_beta_mm={k_: float(v_[3]) for k_, v_ in peak_stop.items()},
        stroke_peaks={k_: float(v_[0]) for k_, v_ in peak_stroke.items()},
        stroke_peaks_t_ms={k_: float(v_[1]) * 1e3 for k_, v_ in peak_stroke.items()},
        stroke_peaks_s_mm={k_: float(v_[2]) for k_, v_ in peak_stroke.items()},
        stroke_peaks_beta_mm={k_: float(v_[3]) for k_, v_ in peak_stroke.items()},
        nock_speed_brace_mps=nock_brace_v, recoil=recoil, history=hist,
        params={"ea_N": f.ea, "zeta": zeta, "rail_mu": rail_mu, "limb_loss": limb_loss, "dt_us": dt_us,
                "kink_y": fam.kink_y, "x_latched_B": x_latched_B},
    )
