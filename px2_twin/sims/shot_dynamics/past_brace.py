"""DRY-PAST: the bow's real geometry past brace, for the dry fire's string stop.

BAL-03's model (``model.Fields`` / ``model.build_wrap_table``) holds the bow past brace (beta < 0, the cam taking
in more string than at brace) as a linear extrapolation: the cam axle, cam angle and limb-tip angle continue with
the slope of the family's first points, the static string tension Tp continues with the slope of its first 3 mm of
draw, and the spring constant k, the bow mass mu, the lever arms and the cable direction are held at their brace
values. Audit BAL-03.1 checked that extrapolation to beta -1.6 mm only; a dry fire goes to about -6.3 mm.

Here the past-brace poses are solved instead, with draw_force's own equations (``draw_force.sim``: the limb
elastica with the RK4 shooting and the axle offset of the tip grip, ``_primary_wrap`` and ``_secondary_wrap`` on the
build's cam tracks, the cable of fixed length to its post, moment and force balance of the cam): a pose past brace
is **the brace of a longer primary string** (Lp + dL, cable and post unchanged). The bow's static path is one
degree of freedom (the cable is taut), and these braces are its equilibria with the string pulling along its brace
line, the same static-shape assumption the family makes before brace. Each pose is placed on BAL-03's coordinate
by beta = Lp - L(s = 0, pose): the string the cam has taken in with the nock held at brace, so that the stretch
table gives delta(beta, 0) = -beta exactly, as the linear extrapolation does to first order.

Each pose also carries where the strings are on the drawn cam D (``cam_proposal.md`` section 3), so that the
physical end of the motion can be found:
- the primary's tangent point, in mm along its groove from the fixed point (groove end 108.264 mm);
- the cable's tangent point on the R11 circle, in mm of wrap past its fixed point (-10.8933, 1.5283), where the
  lead to the H1 boss leaves; zero wrap = cable fully unwound, the tangent then jumps to the boss;
- the static Tp and Ts (zero Ts = the cable going slack, the bow's static path ending).

``fields_past_brace`` then builds BAL-03's Fields on a stretch table computed on these poses and replaces every
past-brace column (pose, its beta-derivatives, Tp, k from the real lever ratio, the bow mass mu referred to beta
from the poses, lever arms, cable direction, bow potential). Every column for beta >= 0 is the family's, so a run
is unchanged up to the bow's brace arrival. Everything is simulated on assumed inputs (E 35 GPa, masses, EA).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any

import numpy as np
from scipy.optimize import fsolve

from px2_twin.sims.shot_dynamics.model import (POSE_FIT_BETA_MM, Fields, family_beta, local_quadratic,
                                               referred_bow_mass_beta)

# drawn cam D, cam frame (origin on the axle), docs/strings/cam_proposal.md section 3 (STR-14 close-out)
CABLE_R = 11.0
CABLE_FIXED_PT = (-10.8933, 1.5283)  # the lead to the H1 boss leaves the R11 circle here
CABLE_BOSS_C = (-8.1149, 21.3320)  # H1 boss centre (R8 pitch)
PRIMARY_GROOVE_END_MM = 108.264  # primary groove length from its fixed point (CAD-11, cam_proposal.md)


@dataclass
class PastPose:
    dL_mm: float  # extra primary length of the brace this pose is
    beta_mm: float  # BAL-03's coordinate: Lp - L(s = 0, pose), negative past brace
    axle_xy: tuple[float, float]
    phi_deg: float
    tip_deg: float
    Tp_N: float  # static string tension of that brace (per half)
    Ts_N: float
    dp_mm: float
    ds_mm: float
    U_J: float  # elastic energy of the limbs (both sides), draw_force's
    brace_x_B: float  # where this longer string's nock sits at its own brace
    limb_xy: list = field(default_factory=list)
    secondary_tangent_xy: tuple[float, float] = (0.0, 0.0)
    primary_tangent_xy: tuple[float, float] = (0.0, 0.0)
    primary_on_groove_mm: float = 0.0  # tangent point from the primary's fixed point, along its track
    cable_wrap_mm: float = 0.0  # cable still wrapped on R11 past its fixed point (0 = fully unwound)
    axial_clamp_N: float = 0.0


def _shooter(design: Any, cad: Any):
    """draw_force's limb for this design: returns shoot(m0, f) -> axle, m_res, traj, and root_diag(m0, f, traj).

    ``root_model`` 'rigid': the clamp at B with the snapshot's tip grip. 'crown_tpu' (LIMB-TWIN, p2_sized since
    12-17): the crown + TPU root on draw_force's own root table, the free limb from its junction on and the CAD tip
    grip (``limb_frame_cad``). Until DRYFIRE-EA-LOAD only the rigid limb was here: on p2_sized the poses then
    belonged to another limb than the family's (limb polylines of 31 and 36 points, axle loads of 170 kN)."""
    from px2_twin.sims.draw_force.sim import _compute_A, _compute_I, _root_diag_tab, limb_frame_cad, twin_root_option

    crown = getattr(design.limbs_strings, "root_model", "rigid") == "crown_tpu"
    ls, sv, lc = design.limbs_strings, design.solver, limb_frame_cad(design, cad).limb
    e_mpa = ls.E_GPa * 1000.0
    i1 = _compute_I(ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode)
    a1 = _compute_A(ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode)
    nl = ls.limbs_per_cam
    ei, ea = nl * e_mpa * i1, nl * e_mpa * a1
    clamp = np.array(lc.clamp_B, float)
    th0 = math.radians(lc.clamp_angle_deg)
    lfree = lc.free_length_mm
    ax_off = np.array(lc.axle_offset_local, float)
    rk_n = max(20, int(sv.elastica_rk4_steps))
    t0 = np.array([math.cos(th0), math.sin(th0)])
    n0 = np.array([-math.sin(th0), math.cos(th0)])
    s_j, table = 0.0, None
    if crown:
        from px2_twin.sims.draw_force.root_table import get_table

        opt = twin_root_option()
        s_j = float(opt.s_junction)
        table = get_table(opt, ei, ls.limb_thickness_mm)
    h = (lfree - s_j) / rk_n

    def shoot(m0: float, f_vec: np.ndarray, record: bool = False):
        fx, fy = float(f_vec[0]), float(f_vec[1])
        x, y, th, m = float(clamp[0]), float(clamp[1]), th0, float(m0)
        if table is not None:
            r_t = table.eval(float(m0), float(f_vec @ n0), float(-(f_vec @ t0)))
            if r_t is None:  # outside the table, or beside a grid point with no root solution
                if record:
                    raise ValueError("past_brace: the limb root table has no value at a converged pose")
                return np.array([1e6, 1e6]), 1e9, None
            p0 = clamp + t0 * (s_j - r_t[0]) + n0 * r_t[1]
            x, y, th = float(p0[0]), float(p0[1]), th0 + r_t[2]
        rec = [(x, y, th, m)]

        def d(th_, m_):
            c, s = math.cos(th_), math.sin(th_)
            return c, s, m_ / ei, -(c * fy - s * fx)

        for _ in range(rk_n):
            k1 = d(th, m)
            k2 = d(th + 0.5 * h * k1[2], m + 0.5 * h * k1[3])
            k3 = d(th + 0.5 * h * k2[2], m + 0.5 * h * k2[3])
            k4 = d(th + h * k3[2], m + h * k3[3])
            x += h / 6.0 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            y += h / 6.0 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
            th += h / 6.0 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
            m += h / 6.0 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
            if record:
                rec.append((x, y, th, m))
        t_vec = np.array([math.cos(th), math.sin(th)])
        n_vec = np.array([-math.sin(th), math.cos(th)])
        axle = np.array([x, y]) + ax_off[0] * t_vec + ax_off[1] * n_vec
        r = axle - np.array([x, y])
        m_res = m - (r[0] * fy - r[1] * fx)
        return axle, float(m_res), (np.array(rec) if record else None)

    s_arr = s_j + np.linspace(0.0, lfree - s_j, rk_n + 1)

    def root_diag(m0: float, f_vec: np.ndarray, m_arr: np.ndarray) -> tuple[float, list]:
        """Energy of the root segment (both sides, J) and its points before the free limb's (draw_force's)."""
        if table is None:
            return 0.0, []
        p_j = float(-(f_vec @ t0))
        d_t = table.eval_diag(float(m0), float(f_vec @ n0), p_j)
        if d_t is None:
            raise ValueError("past_brace: the limb root table has no value at a converged pose")
        g = _root_diag_tab(d_t, p_j, s_arr, m_arr, ei, ea, ls.limb_thickness_mm, nl, clamp, th0)
        return g["U_root_J"], g["limb_xy_root"]

    return shoot, dict(ei=ei, ea=ea, lfree=lfree, nl=nl, rk_n=rk_n, clamp=clamp, th0=th0, ax_off=ax_off,
                       t=ls.limb_thickness_mm, s_arr=s_arr, root_diag=root_diag, crown=crown)


def _cable_wrap_mm(sec_t_B: np.ndarray, axle: np.ndarray, phi_deg: float) -> float:
    """Cable wrapped on the R11 circle between its fixed point and the tangent point (mm, CCW from the fixed point
    in the cam frame, as the cable leaves the circle towards the post)."""
    c, s = math.cos(math.radians(phi_deg)), math.sin(math.radians(phi_deg))
    d = sec_t_B - axle
    q = np.array([d[0] * c + d[1] * s, -d[0] * s + d[1] * c])
    a_t = math.atan2(q[1], q[0])
    a_f = math.atan2(CABLE_FIXED_PT[1], CABLE_FIXED_PT[0])
    da = (a_t - a_f) % (2 * math.pi)
    if da > math.pi:
        da -= 2 * math.pi
    return CABLE_R * da


def solve_past_brace(setup: Any, design: Any, cad: Any, polys: tuple, dl_mm: list[float]) -> list[PastPose]:
    """The braces of the build's string lengthened by each dL (mm, increasing from 0), by continuation from the
    family's brace. setup: shot_dynamics ``build.Setup`` (its family gives Lp, Ls, the post, the kink and the
    brace); polys: the build's ((p1, s1, tau1), (p2, s2, tau2)). Stops at the first dL that does not converge
    or where a track has no tangent (the string or cable off its track): the poses so far are returned."""
    from px2_twin.sims.draw_force.sim import _lever_arm, _primary_wrap, _secondary_wrap

    fam = setup.family
    (p1, s1, tau1), (p2, s2, tau2) = polys
    post = np.asarray(fam.secondary_post, float)
    lp, ls_len = float(fam.Lp), float(fam.Ls)
    shoot, lim = _shooter(design, cad)
    ky, pin_r = float(fam.kink_y), float(fam.pin_r)
    xb0 = float(fam.x_brace)

    def eqs(xv, lp_):
        m0, fx, fy, phi, tp = xv
        axle, mres, _ = shoot(m0, np.array([fx, fy]))
        try:
            pr = _primary_wrap(p1, s1, tau1, ky, pin_r, axle, phi, None)
            sc = _secondary_wrap(p2, s2, tau2, post, axle, phi)
        except Exception:  # noqa: BLE001
            return [1e3] * 5
        dp = _lever_arm(axle, pr["t"], pr["u"])
        ds = _lever_arm(axle, sc["t"], sc["u"])
        ts = -tp * dp / ds
        fs = tp * pr["u"] + ts * sc["u"]
        return [mres / 1e3, fx - fs[0], fy - fs[1], pr["L"] - lp_, sc["L"] - ls_len]

    b = fam.pts[0]
    ax0 = np.array(b["axle_xy"], float)
    f0 = np.array([b["Fx_N"], b["Fy_N"]], float)
    r0 = ax0 - lim["clamp"]
    if lim["crown"]:  # the moment at the root's junction, not at the clamp: from the family's first free-limb point
        r0 = ax0 - np.array(b["limb_xy"][-31], float)
    x = np.array([r0[0] * f0[1] - r0[1] * f0[0], f0[0], f0[1], b["phi_deg"], b["Tp_N"]], float)
    out: list[PastPose] = []
    for dl in dl_mm:
        xn, info, ier, _ = fsolve(eqs, x, args=(lp + dl,), full_output=True, xtol=1e-12)
        if ier != 1 or float(np.abs(info["fvec"]).max()) > 1e-6:
            break
        x = xn
        m0, fx, fy, phi, tp = x
        axle, _, traj = shoot(m0, np.array([fx, fy]), record=True)
        pr = _primary_wrap(p1, s1, tau1, ky, pin_r, axle, phi, None)
        sc = _secondary_wrap(p2, s2, tau2, post, axle, phi)
        dp = _lever_arm(axle, pr["t"], pr["u"])
        ds = _lever_arm(axle, sc["t"], sc["u"])
        # nock held at the family's brace x: the string the cam has taken in (BAL-03's beta, negative)
        l0 = _primary_wrap(p1, s1, tau1, ky, pin_r, axle, phi, xb0 + pin_r)["L"]
        m_arr = traj[:, 3]
        u_root, xy_root = lim["root_diag"](m0, np.array([fx, fy]), m_arr)
        u_j = float(np.trapezoid(m_arr ** 2 / (2.0 * lim["ei"]), lim["s_arr"]) * 2.0 / 1000.0) + u_root
        idx = np.unique(np.round(np.linspace(0, lim["rk_n"], 31)).astype(int))
        n_ax = -(fx * np.cos(traj[:, 2]) + fy * np.sin(traj[:, 2]))
        # primary tangent along the groove from the fixed point: s_wrap on the track from its start
        rad = math.radians(phi)
        c, s = math.cos(rad), math.sin(rad)
        d = pr["t"] - axle
        tc = np.array([d[0] * c + d[1] * s, -d[0] * s + d[1] * c])
        j = int(np.argmin(np.hypot(*(p1 - tc).T)))
        out.append(PastPose(
            dL_mm=float(dl), beta_mm=float(lp - l0), axle_xy=(float(axle[0]), float(axle[1])), phi_deg=float(phi),
            tip_deg=math.degrees(float(traj[-1, 2])), Tp_N=float(tp), Ts_N=float(-tp * dp / ds), dp_mm=float(dp),
            ds_mm=float(ds), U_J=u_j, brace_x_B=float(pr["brace_x"]),
            limb_xy=xy_root + [[float(traj[k, 0]), float(traj[k, 1])] for k in idx],
            secondary_tangent_xy=(float(sc["t"][0]), float(sc["t"][1])),
            primary_tangent_xy=(float(pr["t"][0]), float(pr["t"][1])),
            primary_on_groove_mm=float(s1[j]), cable_wrap_mm=_cable_wrap_mm(np.asarray(sc["t"]), axle, phi),
            axial_clamp_N=float(n_ax[0])))
    return out


def _unwound(track_start: np.ndarray, pin_y: float, pin_r: float, axle: np.ndarray, phi_deg: float, pin_x: float) -> dict:
    """The string with no tangent point left on the cam's track: fully unwound, straight from the nock to the start of
    the track (arc length 0, its fixed end). ``_primary_wrap``'s length, continuous with it where the wrap reaches 0."""
    from px2_twin.sims.draw_force.sim import _nock_wrap_angle

    rad = math.radians(phi_deg)
    c, s = math.cos(rad), math.sin(rad)
    t = np.array([axle[0] + track_start[0] * c - track_start[1] * s, axle[1] + track_start[0] * s + track_start[1] * c])
    pc = np.array([pin_x, pin_y], float)
    u = np.array([-1.0, 0.0])
    for _ in range(6):
        q = pc + pin_r * np.array([u[1], -u[0]])
        span = float(np.hypot(*(q - t)))
        u = (q - t) / span
    return {"L": float(pin_y + pin_r * _nock_wrap_angle(u) + span), "t": t}


def past_wrap_table(fam: Any, beta: np.ndarray, cam_polyline: tuple, poses: list[PastPose],
                    s_min: float = -40.0, s_step_near: float = 1.0, s_step_far: float = 2.0,
                    pose_every: int = 3, tangents: bool = False) -> dict:
    """``model.build_wrap_table`` with the solved past-brace poses in place of the linear ones (every grid point
    computed, mask kept, no band). The family's poses are the same as build_wrap_table's. ``tangents``
    (DRYFIRE-RING): also ``tangent_xy``, where the string leaves the cam for that nock (frame B; NaN where not
    computed), for drawing a string whose nock is far from the bow's static draw; and where a row's wrap runs out going
    forward (a half-drawn bow with its nock far in front of brace: the string is off the track), ``_unwound``'s length,
    accepted only if it joins the row's last wrapped length within the nock's own step (counted in ``unwound``)."""
    from px2_twin.sims.draw_force.sim import _primary_wrap

    p1, s1, tau1 = cam_polyline
    s = fam.s
    idx = [i for i in range(len(s)) if s[i] <= 12.0 or i % pose_every == 0 or i == len(s) - 1]
    # the string's length on the static path at each bow state (Lp, plus its stretch where the family has it, STRETCH-ON)
    def lp_at(tp: float) -> float:
        return fam.Lp + float(fam.static_stretch_mm(tp))

    past = [p for p in sorted(poses, key=lambda q: q.beta_mm) if p.beta_mm < -1e-6]
    rows = [(p.beta_mm, np.array(p.axle_xy), p.phi_deg) for p in past]
    rows += [(float(beta[i]), np.array(fam.pts[i]["axle_xy"], float), float(fam.pts[i]["phi_deg"])) for i in idx]
    lps = [lp_at(p.Tp_N) for p in past] + [lp_at(float(fam.Tp[i])) for i in idx]
    s_grid = np.r_[np.arange(float(s_min), 20.0, s_step_near), np.arange(20.0, float(s[-1]), s_step_far),
                   float(s[-1])]
    dl = np.full((len(rows), len(s_grid)), np.nan)
    tan = np.full((len(rows), len(s_grid), 2), np.nan)
    for a, (_b, axle, phi) in enumerate(rows):
        for j, sn in enumerate(s_grid):
            try:
                w = _primary_wrap(p1, s1, tau1, fam.kink_y, fam.pin_r, axle, phi, fam.x_brace - float(sn) + fam.pin_r)
                dl[a, j] = w["L"] - lps[a]
                tan[a, j] = w["t"]
            except Exception:  # noqa: BLE001
                pass
    unwound = 0
    if tangents:
        for a, (_b, axle, phi) in enumerate(rows):
            g = np.where(~np.isnan(dl[a]))[0]
            for j in range(int(g[0]) - 1, -1, -1) if len(g) else ():
                w = _unwound(np.asarray(p1[0], float), fam.kink_y, fam.pin_r, axle, phi,
                             fam.x_brace - float(s_grid[j]) + fam.pin_r)
                if abs(w["L"] - lps[a] - dl[a, j + 1]) > 1.05 * float(s_grid[j + 1] - s_grid[j]):
                    break  # not the same string: left as not computed
                dl[a, j], tan[a, j] = w["L"] - lps[a], w["t"]
                unwound += 1
    computed = ~np.isnan(dl)
    for a in range(len(rows)):
        row = dl[a]
        good = ~np.isnan(row)
        if good.all():
            continue
        g = np.where(good)[0]
        row[~good] = np.interp(s_grid[~good], s_grid[g], row[g])
    out = {"beta": np.array([r[0] for r in rows]), "s": s_grid, "delta": dl, "filled": int((~computed).sum()),
           "skipped": 0, "band_mm": None, "pose_every": pose_every, "computed": computed,
           "geometry": "DRY-PAST solved past-brace poses"}
    if tangents:
        out["tangent_xy"], out["unwound"] = tan, unwound
    return out


SEAM_MM = 1.0  # past-brace columns blended to the family's brace values over this much beta (see fields_past_brace)


def fields_past_brace(setup: Any, ea_n: float, table: dict, poses: list[PastPose], free_length_mm: float,
                      seam_mm: float = SEAM_MM, hold_mu: bool = False) -> Fields:
    """BAL-03's Fields on ``table`` (``past_wrap_table``) with every past-brace column from the solved poses.

    Replaced for beta < 0 (each was a linear extrapolation or a held brace value): tp (static Tp of the pose), k
    (EA / (Lp + (Ts/Tp)^2 Ls) with the pose's lever ratio), ratio, mu (BAL-01's bodies referred to beta on the
    poses, ``referred_bow_mass_beta`` over poses and family together), the cable direction usx/usy, the poses
    axx/axy/phi/tip and their first and second beta-derivatives (local quadratic over +-POSE_FIT_BETA_MM), the lever
    arms dp/ds, then the derivative columns and the bow potential (dUc = -2 Tp d delta / d beta at s = 0, as in
    Fields). Columns for beta >= 0 are untouched. The primary direction upx/upy stays held at brace (it depends on
    the nock, not the bow; Fields holds it too).

    Seam. The poses themselves are continuous at brace (dL 0 is the family's brace to 1e-9 mm), but their
    beta-derivatives are not quite: on the family the string leaves the nock at an angle of about sqrt(2 beta / l),
    so the family's poses carry a sqrt(beta) term that its one-sided quadratic fit at brace smooths, while past
    brace the string is straight. The fitted mu differs by about 1 % across brace (46.58 g on the family, 46.05 g
    from the fit over both sides), and a step in mu is an impulsive -1/2 mu' beta_dot^2 in the loads (a 10 kN
    spike at beta_dot 19 m/s). So mu and the pose derivatives past brace are blended linearly from the family's
    brace value at beta 0 to the solved value at -seam_mm (C0; the study varies seam_mm). hold_mu: mu held at its
    brace value past brace, as BAL-03 does (comparison). free_length_mm: of the limb the poses are on, i.e.
    ``limb_frame_cad(design, cad).limb.free_length_mm`` (212 on 'crown_tpu', the snapshot's 182 on 'rigid')."""
    fam = setup.family
    f = Fields(fam, float(ea_n), setup.cam_polyline, wrap_table=table)
    pp = sorted([p for p in poses if p.beta_mm < -1e-6], key=lambda q: q.beta_mm)
    if not pp:
        return f
    beta_f = family_beta(fam)
    xu = np.asarray(f.tab.xu)
    past = xu < 0.0
    bp = np.array([p.beta_mm for p in pp] + [0.0])
    b0 = fam.pts[0]

    def col(vals_past: list[float], brace_val: float) -> np.ndarray:
        return np.interp(xu[past], bp, np.r_[vals_past, brace_val])

    ramp = np.clip(1.0 + xu[past] / float(seam_mm), 0.0, 1.0) if seam_mm > 0 else np.zeros(int(past.sum()))

    def fam_at0(name: str) -> float:
        return float(np.asarray(f.tab.cols[f.ix[name]])[~past][0])

    def blend(name: str, v: np.ndarray, v0_real: float) -> np.ndarray:
        """v past brace (on xu[past]), its own value at beta 0 v0_real; the difference to the family's brace value
        added with weight 1 at brace, 0 at -seam_mm."""
        return v + (fam_at0(name) - v0_real) * ramp

    def put(name: str, v: np.ndarray) -> None:
        c = np.asarray(f.tab.cols[f.ix[name]], float)
        c[past] = v
        f.tab.cols[f.ix[name]] = c.tolist()

    ratio_p = [p.Ts_N / p.Tp_N for p in pp]
    ratio_b = float(fam.Ts[0] / fam.Tp[0])
    put("tp", col([p.Tp_N for p in pp], float(fam.Tp[0])))
    put("ratio", col(ratio_p, ratio_b))
    k_p = [ea_n / (fam.Lp + r * r * fam.Ls) for r in ratio_p]
    put("k", col(k_p, float(ea_n / (fam.Lp + ratio_b ** 2 * fam.Ls))))
    # mu: the same bodies and the same derivative fits as the family's, over poses and family together
    pts_all = [dict(axle_xy=p.axle_xy, phi_deg=p.phi_deg, tip_deg=p.tip_deg, limb_xy=p.limb_xy,
                    secondary_tangent_xy=p.secondary_tangent_xy) for p in pp] + list(fam.pts)
    pseudo = SimpleNamespace(pts=pts_all, secondary_post=fam.secondary_post, Ls=fam.Ls)
    beta_all = np.r_[bp[:-1], beta_f]
    terms = referred_bow_mass_beta(pseudo, beta_all, setup.mass_model, float(free_length_mm))
    mu_all = np.asarray(sum(np.asarray(v, float) for v in terms.values()), float)
    n_p = len(pp)
    if hold_mu:
        put("mu", np.full(int(past.sum()), fam_at0("mu")))
    else:
        put("mu", blend("mu", np.interp(xu[past], beta_all[: n_p + 1], mu_all[: n_p + 1]), float(mu_all[n_p])))
    px_, py_ = fam.secondary_post
    usx, usy = [], []
    for p in pp:
        dx, dy = px_ - p.secondary_tangent_xy[0], py_ - p.secondary_tangent_xy[1]
        n = math.hypot(dx, dy)
        usx.append(dx / n)
        usy.append(dy / n)
    usx_b = np.asarray(f.tab.cols[f.ix["usx"]])[~past][0]
    usy_b = np.asarray(f.tab.cols[f.ix["usy"]])[~past][0]
    put("usx", col(usx, usx_b))
    put("usy", col(usy, usy_b))
    put("dp", col([p.dp_mm for p in pp], float(b0["dp_mm"])))
    put("ds", col([p.ds_mm for p in pp], float(b0["ds_mm"])))
    poses_c = {"axx": [p.axle_xy[0] for p in pp], "axy": [p.axle_xy[1] for p in pp], "phi": [p.phi_deg for p in pp],
               "tip": [p.tip_deg for p in pp]}
    fam_c = {"axx": [q["axle_xy"][0] for q in fam.pts], "axy": [q["axle_xy"][1] for q in fam.pts],
             "phi": [q["phi_deg"] for q in fam.pts], "tip": [q["tip_deg"] for q in fam.pts]}
    for nm in ("axx", "axy", "phi", "tip"):
        allv = np.r_[poses_c[nm], fam_c[nm]]
        d1, d2 = local_quadratic(beta_all, allv, POSE_FIT_BETA_MM)
        put(nm, np.interp(xu[past], beta_all[: n_p + 1], allv[: n_p + 1]))
        put("v" + nm, blend("v" + nm, np.interp(xu[past], beta_all[: n_p + 1], d1[: n_p + 1]), float(d1[n_p])))
        put("a" + nm, blend("a" + nm, np.interp(xu[past], beta_all[: n_p + 1], d2[: n_p + 1]), float(d2[n_p])))
    h = f.tab.h
    for val in ("tp", "k", "mu"):
        f.tab.cols[f.ix["d" + val]] = np.gradient(np.asarray(f.tab.cols[f.ix[val]]), h).tolist()
    # bow potential, as Fields: dUc/dbeta = -2 Tp d delta/d beta at the nock (s = 0 past brace)
    s_st = np.interp(xu, beta_f, fam.s)
    s_st = np.where((xu >= 0) & (xu < beta_f[1]),
                    np.sqrt(np.clip(np.interp(xu, beta_f[:2], fam.s[:2] ** 2), 0, None)), s_st)
    s_st[past] = 0.0
    tp_u = np.asarray(f.tab.cols[f.ix["tp"]])
    duc = -2.0 * tp_u * f.spl.ev(xu, s_st, dx=1)
    f.tab.cols[f.ix["dUc"]] = duc.tolist()
    ucol = np.r_[0.0, np.cumsum(0.5 * (duc[1:] + duc[:-1]) * h)] * 1e-3
    ucol += fam.U_brace - float(np.interp(0.0, xu, ucol))
    f.tab.cols[f.ix["Uc"]] = ucol.tolist()
    f.past_poses = pp
    return f

