"""BAL-05 rail model: limiting cases with known answers, and the BAL-03 drag hook."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from px2_twin.core.allowables import SY_7075_MPA
from px2_twin.sims.bolt.design import Bolt, bolts_from, euler_linear, load_designs
from px2_twin.sims.bolt.rail import (ShotHistory, TautString, Trough, bolt_body, flex, pitch_run, wall_support)


def _rod(L=200.0, od=5.0, E=71.7, rho=2.81) -> Bolt:
    """A plain round rod: no tang, no cone."""
    return Bolt("rod", "7075-T6", rho, E, SY_7075_MPA, od, L, 2.5, 4.0, 0.0, 0.0)


def test_rod_mass_inertia_frequency_and_buckling():
    b = _rod()
    body = bolt_body(b)
    m = 0.25 * math.pi * 25.0 * 200.0 * 2.81e-3
    assert math.isclose(body.mass_g, m, rel_tol=1e-9)
    assert math.isclose(body.xi_g, 100.0, rel_tol=1e-9)
    assert math.isclose(body.I_g, m * 200.0 ** 2 / 12.0, rel_tol=1e-6)
    EI = 71.7e3 * math.pi * 5.0 ** 4 / 64.0
    # free-free beam: f1 = (4.7300^2 / 2 pi) sqrt(EI / (m' L^4))
    mp = m * 1e-3 / 0.2  # kg/m
    r = flex(body, 300.0, 0.0)
    f1_exact = 4.7300 ** 2 / (2 * math.pi) * math.sqrt((EI * 1e-6) / (mp * 0.2 ** 4))  # EI N mm^2 -> N m^2
    assert math.isclose(r["f1_Hz"], f1_exact, rel_tol=5e-3), (r["f1_Hz"], f1_exact)
    # axial force falling linearly to zero, pinned-pinned: 18.6 EI / L^2 (Timoshenko; BAL-08 euler_linear)
    F_cr = euler_linear(71.7, 5.0, 200.0)
    assert math.isclose(r["F_cr_pitch_N"], F_cr, rel_tol=0.01), (r["F_cr_pitch_N"], F_cr)
    assert math.isclose(r["F_cr_yaw_N"], F_cr, rel_tol=0.01)
    # no eccentricity: tang stress is the axial stress only
    assert math.isclose(r["tang_stress_MPa"], 300.0 / (math.pi * 6.25), rel_tol=1e-9)


def test_tang_is_the_weak_plane_and_stress_grows_with_offset():
    b = bolts_from(load_designs())[0]
    body = bolt_body(b)
    assert math.isclose(body.mass_g, b.mass_g(), rel_tol=1e-9)
    r0, r1 = flex(body, 300.0, 0.0), flex(body, 300.0, 0.8)
    assert r1["tang_stress_MPa"] > r0["tang_stress_MPa"] + 0.8 * 300.0 * 2.0 / (2.5 * 4.0 ** 3 / 12.0)
    assert r0["lambda_yaw"] < r0["lambda_pitch"]  # tang 2.5 wide in y, 4 tall in z


class _Wall:
    """A guide made of one wall line at |y| = 3.6 whose top makes the cord centre clear z_top."""

    def __init__(self, z_top: float, x_from: float):
        self.z_top, self.x_from = z_top, x_from

    def z_needed(self, x: float, y: float) -> float:
        return self.z_top if (x >= self.x_from and 3.4 <= abs(y) <= 3.9) else -math.inf


def test_wall_support_is_the_tangent_from_the_cam():
    tgt = np.array([-66.8, 15.0])
    x_r = -180.0
    w0 = wall_support(_Wall(25.0, -200.0), x_r, 1.25, tgt, 1.25, 25.389)  # wall below the string plane
    assert w0["n_per_T"] == 0.0
    w = wall_support(_Wall(26.5, -200.0), x_r, 1.25, tgt, 1.25, 25.389)
    assert w["z_nock"] == 26.5
    th = math.atan(w["slope"])
    assert math.isclose(w["n_per_T"], 2 * math.sin(th), rel_tol=1e-12)
    # the outermost point of the wall band carries the leg: slope = (z - plane) / distance to the cam
    assert math.isclose(w["slope"], (26.5 - 25.389) / w["leg_mm"], rel_tol=1e-9)
    assert 3.4 <= abs(w["support_xy"][1]) <= 3.9


def _hist(F: float, t_end=4e-3, m=0.01):
    t = np.linspace(0.0, t_end, 4001)
    a = F / m
    v = a * t
    tr = 0.5 * a * t ** 2 * 1e3
    return ShotHistory(t, tr, v, np.full_like(t, F), t_end, float(v[-1]))


def test_pitch_seated_without_offset_and_sign_of_the_moment():
    b = _rod(L=150.0)
    b = replace(b, lt=1e-6)
    body = bolt_body(b)
    tro = Trough(-1000.0, 1000.0, 0.0, 0.0)
    sh = _hist(20.0, m=body.mass_g * 1e-3)
    axis = 2.5
    r0 = pitch_run(body, sh, lambda x: axis, 0.0, tro, None, 0.0, 0.0)
    assert r0.max_gap_mm < 1e-3 and abs(r0.theta_exit_deg) < 1e-3
    up = pitch_run(body, sh, lambda x: axis - 0.5, 0.0, tro, None, 0.0, 0.0)  # string below the axis: nose up
    assert up.max_gap_front_mm > 0.05 and up.theta_exit_deg > 0 and up.M_nose_up_max_Nmm > 9.0
    dn = pitch_run(body, sh, lambda x: axis + 0.5, 0.0, tro, None, 0.0, 0.0)  # above: nose down, rear lifts
    assert dn.max_gap_rear_mm > dn.max_gap_front_mm and dn.M_nose_down_max_Nmm > 9.0


def test_pitch_converges_with_step():
    b = bolts_from(load_designs())[0]
    body = bolt_body(b)
    tro = Trough(-172.15, -16.0, 23.554, 0.003)
    sh = _hist(250.0, t_end=3e-3, m=body.mass_g * 1e-3)
    zs = lambda x: 25.39 if x > 1.0 else 24.93  # noqa: E731
    r = [pitch_run(body, sh, zs, -181.635, tro, None, 0.2, 0.2, dt_us=dt) for dt in (1.0, 0.5, 0.25)]
    for k in ("max_gap_front_mm", "theta_exit_deg"):
        v = [getattr(x, k) for x in r]
        assert abs(v[1] - v[2]) <= 0.01 * max(abs(v[2]), 1e-3) + 1e-4, (k, v)
        assert abs(v[0] - v[2]) <= 0.02 * max(abs(v[2]), 1e-3) + 1e-4, (k, v)


@pytest.fixture(scope="module")
def fam():
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.shot_dynamics.build import solve_family
    return solve_family(load_preset("frozen_2026_11_29"), load_snapshot(), 0.585, 3.5236).fields(300e3)


def test_bal03_drag_hook(fam):
    from px2_twin.sims.shot_dynamics.model import simulate
    r0 = simulate(fam, 9.981, 19.567, -183.135, rail_mu=0.0)
    rz = simulate(fam, 9.981, 19.567, -183.135, rail_mu=0.0, drag=lambda s, c: 0.0)
    assert rz.v_bolt_mps == r0.v_bolt_mps
    rd = simulate(fam, 9.981, 19.567, -183.135, rail_mu=0.0, drag=lambda s, c: 2.0 if c else 0.0)
    assert rd.energy_residual_max_J <= 1e-3 * 19.567
    # 2 N over the ~146 mm stroke is ~0.29 J of friction work: the bolt loses about that (part comes out of the bow)
    dke = r0.KE_bolt_J - rd.KE_bolt_J
    assert 0.1 < dke < 0.35, dke


def _rise_case():
    b = replace(_rod(L=150.0), lt=1e-6)
    body = bolt_body(b)
    tro = Trough(-1000.0, 1000.0, 0.0, 0.0)
    sh = _hist(20.0, m=body.mass_g * 1e-3)
    axis = 2.5
    zs = lambda x: axis + 0.5 * min(max(x - 1.0, 0.0) / 2.0, 1.0)  # noqa: E731  the string rises 0.5 mm over 1-3 mm
    return body, tro, sh, zs


def test_compliant_coupling_limits():
    """Audit BAL-05.1 F1: the string-tang coupling in z. mu_nock 0 -> no vertical force, whatever the stiffness; a very
    stiff string -> the rigid model; a very soft string -> no drag on the tail; the face force never exceeds mu F."""
    body, tro, sh, zs = _rise_case()
    r0 = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.0)
    c0 = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.0, k_up=lambda x: 1e3)
    assert math.isclose(c0.max_gap_rear_mm, r0.max_gap_rear_mm, abs_tol=1e-6)
    assert math.isclose(c0.theta_exit_deg, r0.theta_exit_deg, abs_tol=1e-6)
    assert c0.fz_face_max_N == 0.0
    rig = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.2)
    stiff = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.2, k_up=lambda x: 1e5)
    soft = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.2, k_up=lambda x: 1e-3)
    assert rig.max_gap_rear_mm > 0.3  # the rigid string carries the tail up
    assert abs(stiff.max_gap_rear_mm - rig.max_gap_rear_mm) < 0.1 * rig.max_gap_rear_mm
    assert soft.fz_face_max_N < 1e-2
    for r in (rig, stiff, soft):
        assert r.fz_face_max_N <= 0.2 * 20.0 + 1e-9
    assert stiff.sat_ratio_max >= 1.0 and soft.sat_ratio_max < 1.0


def test_soft_string_sticks_and_keeps_its_arm():
    """A soft string that sticks stays where it touched the face: its arm follows the contact point, not its rest z.
    String 0.5 below the axis at rest, rising to the axis: stuck, it keeps pushing 0.5 below (nose up)."""
    b = replace(_rod(L=150.0), lt=1e-6)
    body = bolt_body(b)
    tro = Trough(-1000.0, 1000.0, 0.0, 0.0)
    sh = _hist(20.0, m=body.mass_g * 1e-3)
    zs = lambda x: 2.5 - (0.5 if x < 0.5 else 0.0)  # noqa: E731
    slide = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.0)
    stick = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.2, k_up=lambda x: 1e-3)
    rest = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.2, k_up=lambda x: 1e-3, arm_at_rest=True)
    assert stick.max_gap_front_mm > 0.1 > 10 * slide.max_gap_front_mm  # stuck low on the face: the nose lifts
    assert math.isclose(rest.max_gap_front_mm, slide.max_gap_front_mm, abs_tol=0.01)


def test_tang_root_includes_the_face_load():
    """Audit BAL-05.1 F3: the tang root moment is F e + f_z l_t, so a vertical face load adds to the eccentric one."""
    b = bolts_from(load_designs())[0]
    body = bolt_body(b)
    tro = Trough(-1000.0, 1000.0, 0.0, 0.0)
    sh = _hist(250.0, t_end=3e-3, m=body.mass_g * 1e-3)
    axis = 2.5
    zs = lambda x: axis + (0.5 if x > 1.0 else 0.0)  # noqa: E731
    r0 = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.0)
    r1 = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 0.3)
    I, c = b.t * b.h ** 3 / 12.0, 0.5 * b.h
    assert r1.fz_face_max_N > 1.0
    assert r1.tang_root_M_max_Nmm >= r0.tang_root_M_max_Nmm
    assert math.isclose(r1.tang_root_stress_MPa, r1.tang_root_F_N / (b.t * b.h) + r1.tang_root_M_max_Nmm * c / I,
                        rel_tol=1e-12)


def test_taut_string_law_takes_the_wall_wrap_below_and_the_leg_above():
    """Audit BAL-05.2 F1: walls as drawn, the string held below its rest z on the wall tops bends over the wall top at u
    (2T/u); lifted above them it leaves the walls and the whole leg pulls toward the free z (2T (z_free - z_n)/U). The
    walls push up, never pull down. Without a support the law is 2T/U both ways."""
    tT, U, u, D = 40.0, 120.0, 4.0, 1.0
    law = TautString(lambda x: tT, lambda x: U, lambda x: u, lambda x: D)
    assert math.isclose(law.force(0.0, 1.0), tT * 1.0 / u)  # held 1 mm below the wall-top rest: 10 N up
    assert math.isclose(law.force(0.0, -1.0), tT * (-1.0 - D) / U)  # 1 mm above it: off the walls, 0.67 N down
    assert math.isclose(law.force(0.0, -0.01), tT * -0.01 / u)  # just above: still on the wall top
    assert law.force(0.0, 0.0) == 0.0
    zs = np.linspace(-5.0, 5.0, 2001)
    f = np.array([law.force(0.0, d) for d in zs])
    assert np.all(np.diff(f) > 0.0)  # continuous, monotonic in dz
    for fi in (-3.0, -0.5, -0.01, 0.0, 0.3, 7.0):
        assert math.isclose(law.force(0.0, law.dz_at(0.0, fi)), fi, abs_tol=1e-12)
    free = TautString(lambda x: tT, lambda x: U)
    assert math.isclose(free.force(0.0, 1.0), tT / U) and math.isclose(free.force(0.0, -1.0), -tT / U)
    nan_u = TautString(lambda x: tT, lambda x: U, lambda x: math.nan, lambda x: 0.0)
    assert math.isclose(nan_u.force(0.0, 1.0), tT / U)


def test_pitch_run_wall_wrap_direction():
    """The same law inside pitch_run. The string's rest z jumps 1 mm up while the face holds it (stuck, mu_nock 1):
    the tang feels 2T/u x 1 = 10 N up, not 2T/U (0.33 N). Jumping 1 mm down: the leg, 2T (1 + D)/U = 0.67 N, not 2T/u."""
    b = replace(_rod(L=150.0), lt=1e-6)
    body = bolt_body(b)
    tro = Trough(-1000.0, 1000.0, 0.0, 0.0)
    sh = _hist(20.0, m=body.mass_g * 1e-3)
    law = TautString(lambda x: 40.0, lambda x: 120.0, lambda x: 4.0, lambda x: 1.0)
    up = pitch_run(body, sh, lambda x: 2.5 + (1.0 if x > 0.5 else 0.0), 0.0, tro, None, 0.0, 1.0, law=law)
    down = pitch_run(body, sh, lambda x: 2.5 - (1.0 if x > 0.5 else 0.0), 0.0, tro, None, 0.0, 1.0, law=law)
    assert 9.0 < up.fz_face_max_N <= 10.0 + 1e-9
    assert math.isclose(down.fz_face_max_N, 40.0 * 2.0 / 120.0, rel_tol=1e-3)


def test_slack_window_is_explicit_and_both_bounds_are_stated():
    """Audit BAL-05.3 F1: where the string's tension is 0 (BAL-03's slack window) the taut-string law does not apply.
    History: F 20 N, except a small positive residual 0.25 N while the string is slack (travel 0.5 to 2 mm, T = 0);
    the string's rest z rises 1 mm at travel 1 mm, inside the window. slack="rest": the cord follows its rest z, so it
    re-tensions on its taut shape (dz 0, no face load). slack="hold": the cord stays where it last touched the face, so
    at re-tension it is 1 mm under its rest z and the law (2T/u, stuck at mu_nock 1) puts 10 N on the tang. "none"
    (submission 3) holds too, but only because the residual F is not 0."""
    b = replace(_rod(L=150.0), lt=1e-6)
    body = bolt_body(b)
    tro = Trough(-1000.0, 1000.0, 0.0, 0.0)
    sh = _hist(20.0, m=body.mass_g * 1e-3)
    win = (sh.travel > 0.5) & (sh.travel < 2.0)
    sh = replace(sh, F=np.where(win, 0.25, sh.F))
    law = TautString(lambda x: 0.0 if 0.5 < x < 2.0 else 40.0, lambda x: 120.0, lambda x: 4.0, lambda x: 1.0)
    assert law.tension(1.0) == 0.0 and law.tension(3.0) == 20.0
    zs = lambda x: 2.5 + (1.0 if x > 1.0 else 0.0)  # noqa: E731
    kw = dict(law=law, slack_T_N=1.0)
    rest = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 1.0, slack="rest", **kw)
    hold = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 1.0, slack="hold", **kw)
    sub3 = pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 1.0, slack="none", **kw)
    for r in (rest, hold):
        assert len(r.slack_runs) == 1
        a, e = r.slack_runs[0]
        assert 0.5 <= a < 0.55 and 1.95 < e < 2.0
        assert len(r.retension_dz_mm) == 1 and 2.0 <= r.retension_dz_mm[0][0] < 2.05
    assert abs(rest.retension_dz_mm[0][1]) < 1e-6  # one step of tang motion after the reset
    assert rest.fz_face_max_N < 0.5  # only what the tang's own small motion after re-tension stretches (0.19 N)
    assert math.isclose(hold.retension_dz_mm[0][1], 1.0, abs_tol=0.02)
    assert 9.0 < hold.fz_face_max_N <= 10.0 + 1e-9
    assert sub3.slack == "none" and sub3.slack_runs == [] and 9.0 < sub3.fz_face_max_N <= 10.0 + 1e-9
    # F exactly 0 in the window: hold still holds (submission 3 reset the point there, the B400 mu 0.3 anomaly)
    sh0 = replace(sh, F=np.where(win, 0.0, sh.F))
    hold0 = pitch_run(body, sh0, zs, 0.0, tro, None, 0.0, 1.0, slack="hold", **kw)
    sub30 = pitch_run(body, sh0, zs, 0.0, tro, None, 0.0, 1.0, slack="none", **kw)
    assert 9.0 < hold0.fz_face_max_N and sub30.fz_face_max_N < 0.5
    with pytest.raises(ValueError):
        pitch_run(body, sh, zs, 0.0, tro, None, 0.0, 1.0, slack="maybe", **kw)


def test_preloaded_hold_down_bears_over_the_shaft_and_lets_go_past_the_step():
    """BOLT-G: a hold-down preloaded against a stop 0.15 over the tang top, 1 mm ahead of the tang-shaft step, bears
    with P0 + k * 0.35 on the shaft and nothing once the step has passed (it rests on its stop over the tang)."""
    from px2_twin.sims.bolt.guide_g import hold_down
    b = bolts_from(load_designs())[1]
    body = bolt_body(b)
    tro = Trough(-1000.0, 1000.0, 0.0, 0.0)
    sh = _hist(20.0, m=body.mass_g * 1e-3)
    axis = 0.5 * b.od
    sp = hold_down(tro, 0.0, b.od, b.h, 0.2, p0=1.5, k=0.1, dx=b.lt + 1.0, gap=0.15)
    assert math.isclose(sp.z_eff, axis + 0.5 * b.h + 0.15, abs_tol=1e-9) and sp.preload_N == 1.5
    r = pitch_run(body, sh, lambda x: axis, 0.0, tro, sp, 0.2, 0.0, record_every=1)
    assert math.isclose(r.spring_peak_N, 1.5 + 0.1 * 0.35, rel_tol=0.02), r.spring_peak_N
    tr = np.array(r.hist["travel_mm"]); fs = np.array(r.hist["spring_N"])
    assert fs[tr > 1.05].max() == 0.0 and fs[tr < 0.9].min() > 1.4
    # the default (preload 0) is BAL-05's linear hump
    sp0 = replace(sp, preload_N=0.0, k_N_per_mm=5.0)
    r0 = pitch_run(body, sh, lambda x: axis, 0.0, tro, sp0, 0.2, 0.0)
    assert math.isclose(r0.spring_peak_N, 5.0 * 0.35, rel_tol=0.02)


def test_guide_options_clear_the_string_and_keep_the_floor():
    """BOLT-G profiles: zone A lid 0.30 -> 0.15 over the floor, zone B at the wall height, floor line unchanged, and
    a Ø3 string at the plane z 25.389 clears zone A by >= 0.25 everywhere."""
    from px2_twin.sims.bolt.guide_g import D_FRONT, D_REAR, WALL_H, ZONE_B_X, profile
    g = {"bottom_z0": 23.55429, "bottom_slope": 0.0030428, "rear_x": -172.146, "front_x": -15.993}
    for opt in ("S", "R"):
        pf = profile(opt, g)
        assert math.isclose(pf.lid(g["rear_x"]), D_REAR) and math.isclose(pf.lid(ZONE_B_X - 1e-9), D_FRONT, abs_tol=1e-6)
        assert pf.lid(-20.0) == WALL_H
        assert math.isclose(float(pf.top_z(-100.0, 0.0)), pf.floor(-100.0), abs_tol=1e-12)
        worst = min(25.389 - pf.z_needed(x, y) for x in np.arange(-172.0, ZONE_B_X, 2.0) for y in np.arange(-4.8, 4.81, 0.4))
        assert worst >= 0.25, (opt, worst)
        assert 25.389 - pf.z_needed(-20.0, 3.0) < 0.0  # zone B is in the string plane: only the dry-fire reach keeps it clear
    today = profile("today", g)
    assert 25.389 - today.z_needed(-100.0, 3.0) < -1.0
