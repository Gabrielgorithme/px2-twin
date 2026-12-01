"""BAL-03 time-domain shot model: from sear release to bolt departure, in physical time.

What is modelled (frame B, plan view, both sides symmetric; each force below is per side unless said):

- Bow. One coordinate per side, beta (mm) = string paid out by the cam = growth of the free primary leg
  (leg + arc on the nock) along draw_force's static family solved with the string bent AT THE NOCK
  (``DRAW_SIM.solve_at_string_x(..., kink_y=<nock half width>)``, SUP 2026-12-01 05:50). Every bow
  quantity (cam pose, tangent points, limb shape, Tp, Ts) is the static family's at that beta: the limbs
  and cams move through their static shapes (no limb modes). Kinetic energy 1/2 mu(beta) beta_dot^2,
  mu = BAL-01 bow mass referred to the nock / (d beta / d s)^2.
- Nock. Position s (mm, draw, 0 at brace, + rearward), mass = BAL-01's primary-string term + the bolt
  while the string pushes it. Moves along x at y = kink (the nock groove).
- String. Exact plan-view geometry of the primary half from the nock arc (centre C(s), radius r) to the
  cam tangent point T(beta) of the bow state: L(s, beta) = sqrt(d^2 - r^2) + r psi, psi the wrap on the
  nock. Stretch per half delta = L(s, beta) - L(s_st(beta), beta) (zero on the static family). Tension per
  primary half T = Tp(beta) + k(beta) delta + c delta_dot, never negative; k = EA / (Lp + (Ts/Tp)^2 Ls) is
  the primary half in series with its cable through the cam ratio of the state (not held at brace). The
  cable carries Ts_dyn = T (Ts/Tp)(beta) (cam inertia is in mu; the cam-relative DOF is not modelled).
- Potential V = U_c(beta) + 2 Tp delta + k delta^2 (both halves); U_c' = 2 Tp (L0' - e.T') so that the
  static family is an equilibrium of V exactly; U_c is compared with draw_force's U (work residual).
- Losses: string damping c = zeta sqrt(2 k mu) (as BAL-02), bolt friction on the rail mu_r m_b g (assumed),
  an optional limb loss as a fraction eta of the elastic force opposing the bow's motion (0 nominal).
- Release: instantaneous at t = 0, bow at rest in the nut-held latched state (its energy above brace is the
  input E), nock at the latched x. Moving the string from the nut kink to the nock kink changes the string
  geometry at that instant: delta(0) != 0 (slack when the nock is narrower than the nut), which is the
  physical consequence of the nut letting go and is kept, not smoothed.
- Departure: the bolt leaves when the contact force would pull it back; re-contact is inelastic
  (momentum kept). The run ends when the bolt has left for good: the nock is past brace moving rearward,
  or 3 ms after the last separation.

Not modelled: limb vibration modes (the limbs keep their static shapes), the cam-relative DOF, nut
dynamics (release is instant), string transverse waves, y and z motions, air. All results are simulated on
assumed masses, EA, damping, friction and limb E.
Units: mm, N, J, g, m/s, s; integration in SI.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from scipy.interpolate import PchipInterpolator, RectBivariateSpline

G_ACC = 9.80665
EA_NOMINAL_N = 300e3  # assumed, as BAL-02 (Dyneema-class cord, material not chosen)
ZETA_NOMINAL = 0.05  # assumed, as BAL-02
RAIL_MU_NOMINAL = 0.20  # assumed: aluminium/plastic bolt on an aluminium rail, dry
LIMB_LOSS_NOMINAL = 0.0  # assumed: no hysteresis in the nominal (upper estimate); band shown in the study
DT_US_NOMINAL = 0.5
MU_HOLD_BELOW_MM = 3.5  # below this static draw the referred bow mass is a 0/0 of two derivatives: held (as BAL-02)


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


def build_family(df_out: Any, vm: Any, secondary_post: tuple[float, float], kink_y: float, pin_r: float,
                 include_overtravel: bool = True, source: str = "") -> Family:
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
    return Family(
        kink_y=float(kink_y), pin_r=float(pin_r), x_brace=float(b["x_B"]),
        s=np.r_[0.0, s], pts=[brace_row] + pts,
        U=np.r_[b["U_J"], [p["U_J"] for p in pts]], H=np.r_[0.0, [p["hook_N"] for p in pts]],
        Tp=np.r_[b["Tp_N"], [p["Tp_N"] for p in pts]], Ts=np.r_[b["Ts_N"], [p["Ts_N"] for p in pts]],
        Lp=float(d["Lp_mm"]), Ls=float(d["Ls_mm"]), U_brace=float(b["U_J"]),
        m_str=m_str, m_bow=m_bow, terms=terms, secondary_post=tuple(secondary_post), source=source,
    )


def build_wrap_table(fam: Family, beta: np.ndarray, cam_polyline: tuple, s_step_near: float = 1.0,
                     s_step_far: float = 2.0, beta_neg: float = 6.0, pose_every: int = 3,
                     band: tuple[float, float] | None = (40.0, 15.0)) -> dict:
    """delta(beta, s) per primary half on a grid: bow states = the family's points (every one to 12 mm of
    draw, every second beyond) plus poses extrapolated linearly in beta past brace; nock draw s from -25 mm
    to the family's end. Lengths from draw_force's ``_primary_wrap`` with the string bent at the family's
    kink. Grid points where the wrap routine finds no tangent (far from any state the shot visits) are filled
    by linear extrapolation along s."""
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
    s_grid = np.r_[np.arange(-25.0, 20.0, s_step_near), np.arange(20.0, float(s[-1]), s_step_far), float(s[-1])]
    dl = np.full((len(poses), len(s_grid)), np.nan)
    n_skip = 0
    for a, (_b, axle, phi) in enumerate(poses):
        s_pose = float(np.interp(max(_b, 0.0), beta, s))  # static draw of this bow state
        for j, sn in enumerate(s_grid):
            if band is not None and s_pose > 12.0 and not (s_pose - band[0] <= sn <= s_pose + band[1]):
                n_skip += 1  # a nock this far from the bow's static draw is never reached: filled below
                continue
            try:
                dl[a, j] = _primary_wrap(p1, s1, tau1, fam.kink_y, fam.pin_r, np.asarray(axle, float), float(phi),
                                         fam.x_brace - float(sn) + fam.pin_r)["L"] - fam.Lp
            except Exception:  # noqa: BLE001 - no tangent: filled below
                pass
    n_fill = int(np.isnan(dl).sum()) - n_skip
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
    return {"beta": np.array([p[0] for p in poses]), "s": s_grid, "delta": dl, "filled": n_fill, "skipped": n_skip,
            "band_mm": list(band) if band is not None else None, "pose_every": pose_every}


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
                 k_at_brace: bool = False):
        self.fam, self.ea = fam, float(ea_n)
        s = fam.s
        self.sigma_df = np.r_[0.0, fam.H[1:] / (2.0 * fam.Tp[1:])]
        beta = np.r_[0.0, np.cumsum(0.5 * (self.sigma_df[1:] + self.sigma_df[:-1]) * np.diff(s))]
        if np.any(np.diff(beta) <= 0):
            raise ValueError("string pulled out is not monotone along the family")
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
        ok = s >= MU_HOLD_BELOW_MM
        j0 = int(np.argmax(ok))
        with np.errstate(divide="ignore", invalid="ignore"):
            mu = np.where(ok, fam.m_bow / dbeta_ds**2, np.nan)
        mu[:j0] = mu[j0]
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
        j3 = int(np.searchsorted(s, 3.0))
        self.tp_slope_past_brace = float((fam.Tp[j3] - fam.Tp[0]) / (beta[j3] - beta[0]))
        past = xu < 0.0
        for val in ("tp", "k", "mu"):
            c = np.asarray(cols[val][1:], float)  # on the family, brace first
            col = PchipInterpolator(beta, c)(np.clip(xu, 0.0, None))
            if val == "tp":
                col[past] = c[0] + self.tp_slope_past_brace * xu[past]
            else:
                col[past] = c[0]
            self.tab.cols[self.names.index(val)] = col.tolist()
        for val in ("tp", "k", "mu"):
            self.names.append("d" + val)
            self.tab.cols.append(np.gradient(np.asarray(self.tab.cols[self.names.index(val)]), h).tolist())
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
        """draw_force's U - U_brace on this family at string x (static, rigid string)."""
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


def simulate(
    f: Fields, m_bolt_g: float, e_shot_j: float, x_latched_B: float, zeta: float = ZETA_NOMINAL,
    rail_mu: float = RAIL_MU_NOMINAL, limb_loss: float = LIMB_LOSS_NOMINAL, dt_us: float = DT_US_NOMINAL,
    record_every_us: float = 10.0, crossbow_mass_g: float = 1880.79, t_max_ms: float = 40.0,
) -> ShotResult:
    """One shot. e_shot_j: energy above brace held by the bow at release (nut-held latched state); the
    bow starts where U_c - U_brace = e_shot_j. The nock starts at x_latched_B."""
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
        m_n = ms + (mb if contact else 0.0)
        s_dd = (f_s + fr - 0.5 * dms * sd * sd) / m_n
        b_dd = (f_b - 0.5 * row[I_DMU] * bd * bd) / mu if mu > 0 else 0.0
        p_loss = st[6] + (abs(fr * sd) if contact else 0.0)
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
    st0 = state(s, sd, b, bd)
    e0 = st0[7]
    T_release, delta_release = st0[2], st0[4]
    loss = 0.0
    chatter = 0.0
    fric_free = 0.0
    t = 0.0
    n_sep = 0
    t_last_sep = None
    exit_rec: dict[str, Any] = {}
    peak = {"Tp": (st0[2], 0.0, s), "Ts": (st0[3], 0.0, s), "ax": (0.0, 0.0, s)}
    peak_on = {"Tp": (st0[2], s), "Ts": (st0[3], s), "ax": (0.0, s)}
    slack_t = 0.0
    t_taut = None  # first instant the string carries tension after release
    hist: dict[str, list[float]] = {k_: [] for k_ in ("t_s", "s_mm", "bolt_s_mm", "v_nock_mps", "v_bolt_mps", "beta_mm",
                                                       "Tp_N", "Ts_N", "axle_x_N", "axle_y_N", "axle_N", "delta_mm",
                                                       "contact", "E_residual_J")}
    rec_n = max(1, int(round(record_every_us / dt_us)))
    resid_max = 0.0
    nock_brace_v = None
    step = 0
    n_max = int(t_max_ms * 1e-3 / dt)

    def axle_load(st) -> tuple[float, float]:
        row = st[10]
        ten, ts = st[2], st[3]
        # primary at the cam points from T toward the nock: -e
        # primary at the cam toward the nock: the family's direction at this bow state (not corrected for the
        # nock's offset from the family; the offset turns it by under a degree while the bolt is on the string)
        return -ten * row[I_UPX] + ts * row[ix["usx"]], -ten * row[I_UPY] + ts * row[ix["usy"]]

    def total_energy(s_, sd_, b_, bd_, contact_, st_) -> float:
        ms, _ = nock_mass(s_)
        mu = st_[10][I_MU] * 1e-3
        e = st_[7] + 0.5 * ms * sd_ * sd_ + 0.5 * mu * bd_ * bd_
        e += 0.5 * mb * (sd_ if contact_ else vbolt) ** 2
        return e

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
        st = a1[3]
        if st[2] <= 0.0:
            slack_t += dt
        elif t_taut is None:
            t_taut = t
        ax_x, ax_y = axle_load(st)
        axm = math.hypot(ax_x, ax_y)
        if st[2] > peak["Tp"][0]:
            peak["Tp"] = (st[2], t, s)
        if st[3] > peak["Ts"][0]:
            peak["Ts"] = (st[3], t, s)
        if axm > peak["ax"][0]:
            peak["ax"] = (axm, t, s)
        if contact or mb == 0.0:
            if st[2] > peak_on["Tp"][0]:
                peak_on["Tp"] = (st[2], s)
            if st[3] > peak_on["Ts"][0]:
                peak_on["Ts"] = (st[3], s)
            if axm > peak_on["ax"][0]:
                peak_on["ax"] = (axm, s)
        if step % rec_n == 0:
            e_now = total_energy(s, sd, b, bd, contact, st) + loss + chatter + fric_free
            resid = e_now - e0
            resid_max = max(resid_max, abs(resid))
            for k_, v_ in (("t_s", t), ("s_mm", s), ("bolt_s_mm", s if contact else xbolt), ("v_nock_mps", -sd),
                           ("v_bolt_mps", -(sd if contact else vbolt)), ("beta_mm", b), ("Tp_N", st[2]), ("Ts_N", st[3]),
                           ("axle_x_N", ax_x), ("axle_y_N", ax_y), ("axle_N", axm), ("delta_mm", st[4]),
                           ("contact", 1.0 if contact else 0.0), ("E_residual_J", resid)):
                hist[k_].append(float(v_))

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
            nock_brace_v = -sd
            if mb == 0.0:
                exit_rec = {"t": t, "s": s, "v": -sd}
                break
        # end: bolt gone for good
        if mb > 0.0 and not contact and t_last_sep is not None:
            if (s < 0.0 and sd > 0.0) or (t - t_last_sep) > 3e-3:
                break
    st = state(s, sd, b, bd)
    ms, _ = nock_mass(s)
    mu = st[10][I_MU] * 1e-3
    if mb > 0.0:
        v_exit = -vbolt
        t_exit = t_last_sep if t_last_sep is not None else t
    else:
        v_exit = exit_rec.get("v", -sd)
        t_exit = exit_rec.get("t", t)
    e_end = total_energy(s, sd, b, bd, contact, st)
    resid = e_end + loss + chatter + fric_free - e0
    ke_bolt = 0.5 * mb * v_exit * v_exit
    part = {
        "bolt_J": ke_bolt,
        "nock_string_KE_J": 0.5 * ms * sd * sd,
        "bow_KE_J": 0.5 * mu * bd * bd,
        "bow_PE_above_brace_J": st[10][I_UC] - fam.U_brace,
        "string_stretch_J": st[7] - st[10][I_UC],
        "damping_and_limb_loss_J": loss - 0.0,
        "rail_friction_free_J": fric_free,
        "recontact_loss_J": chatter,
        # E_shot is the bow's energy above brace with the string at the family's tension (strain included). If the
        # string is slack the instant the nut lets go (nock narrower than the nut), its strain energy at the latch
        # leaves the model at t = 0 (it goes into string motion, not modelled); negative if the start is stretched.
        "released_at_release_J": (fam.U_brace + e_shot_j) - e0,
    }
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
        s_exit_mm=float(xbolt if mb > 0 else s), separations=n_sep, KE_bolt_J=ke_bolt,
        efficiency=ke_bolt / e_shot if mb > 0 else 0.0, exit_partition_J=part, energy_residual_J=resid,
        energy_residual_max_J=max(resid_max, abs(resid)),
        Tp_peak_N=peak["Tp"][0], Tp_peak_t_ms=peak["Tp"][1] * 1e3, Tp_peak_s_mm=peak["Tp"][2],
        Ts_peak_N=peak["Ts"][0], Ts_peak_t_ms=peak["Ts"][1] * 1e3, Ts_peak_s_mm=peak["Ts"][2],
        axle_peak_N=peak["ax"][0], axle_peak_t_ms=peak["ax"][1] * 1e3, axle_peak_s_mm=peak["ax"][2],
        T_release_N=T_release, delta_release_mm=delta_release, slack_ms=slack_t * 1e3,
        Tp_peak_on_N=peak_on["Tp"][0], Tp_peak_on_s_mm=peak_on["Tp"][1], Ts_peak_on_N=peak_on["Ts"][0],
        axle_peak_on_N=peak_on["ax"][0], t_end_ms=t * 1e3, axle_release_N=math.hypot(*axle_load(st0)),
        t_first_taut_ms=(t_taut or 0.0) * 1e3,
        nock_speed_brace_mps=nock_brace_v, recoil=recoil, history=hist,
        params={"ea_N": f.ea, "zeta": zeta, "rail_mu": rail_mu, "limb_loss": limb_loss, "dt_us": dt_us,
                "kink_y": fam.kink_y, "x_latched_B": x_latched_B},
    )
