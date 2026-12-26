"""DRY-PAST tests: the solved past-brace poses start on the family's brace, obey virtual work, and leave every
column of BAL-03's model for beta >= 0 as it was."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import _build_cam_polylines
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import Fields, family_beta, simulate
from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace, past_wrap_table, solve_past_brace

X_L = -183.135
E = 19.567


@pytest.fixture(scope="module")
def ctx():
    d = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    s = solve_family(d, cad, 1.25, 3.5236)
    polys = _build_cam_polylines(cad.cam, step=d.solver.cam_polyline_step_mm)
    poses = solve_past_brace(s, d, cad, polys, [0.5 * i for i in range(33)])
    return {"s": s, "d": d, "cad": cad, "poses": poses}


def test_first_pose_is_the_family_brace(ctx):
    b = ctx["s"].family.pts[0]
    p = ctx["poses"][0]
    assert abs(p.beta_mm) < 1e-6
    assert math.hypot(p.axle_xy[0] - b["axle_xy"][0], p.axle_xy[1] - b["axle_xy"][1]) < 1e-6
    assert abs(p.phi_deg - b["phi_deg"]) < 1e-6
    assert math.isclose(p.Tp_N, b["Tp_N"], rel_tol=1e-6)


def test_poses_obey_virtual_work(ctx):
    """dU = 2 Tp dbeta between neighbouring braces (both cams): beta is the coordinate the model's potential uses."""
    ps = ctx["poses"]
    assert len(ps) == 33
    for a, b in zip(ps, ps[1:]):
        assert b.beta_mm < a.beta_mm
        du = (a.U_J - b.U_J) * 1e3
        work = (a.Tp_N + b.Tp_N) * (a.beta_mm - b.beta_mm)  # 2 halves x mean Tp x dbeta
        assert math.isclose(du, work, rel_tol=0.01), (a.dL_mm, du, work)


def test_family_columns_unchanged(ctx):
    s = ctx["s"]
    fam = s.family
    tab = past_wrap_table(fam, family_beta(fam), s.cam_polyline, ctx["poses"], s_min=-30.0)
    f0 = Fields(fam, 300e3, s.cam_polyline, wrap_table=tab)
    f1 = fields_past_brace(s, 300e3, tab, ctx["poses"], ctx["cad"].limb.free_length_mm)
    xu = np.asarray(f0.tab.xu)
    keep = xu >= 0.0
    for name in ("tp", "k", "mu", "axx", "axy", "phi", "tip", "vphi", "aphi", "dp", "ds", "dUc"):
        a = np.asarray(f0.tab.cols[f0.ix[name]])[keep]
        b = np.asarray(f1.tab.cols[f1.ix[name]])[keep]
        np.testing.assert_array_equal(a, b, err_msg=name)
    # stretch at the brace nock past brace is -beta (the coordinate's definition)
    for p in ctx["poses"][1:]:
        assert abs(float(f1.spl.ev(p.beta_mm, 0.0)) + p.beta_mm) < 0.02, p.beta_mm


def test_dry_fire_past_brace_closes_energy(ctx):
    s = ctx["s"]
    fam = s.family
    tab = past_wrap_table(fam, family_beta(fam), s.cam_polyline, ctx["poses"], s_min=-30.0)
    f = fields_past_brace(s, 300e3, tab, ctx["poses"], ctx["cad"].limb.free_length_mm)
    r = simulate(f, 0.0, E, X_L, dry_fire_past_brace=True)
    assert r.energy_residual_max_J <= 1e-3 * E
    assert min(r.history["beta_mm"]) > float(tab["beta"][0])  # the bow stops inside the solved poses


def test_poses_on_the_builds_limb_root():
    """DRYFIRE-EA-LOAD: p2_sized's limb is draw_force's crown + TPU root with the CAD tip grip (LIMB-TWIN). The
    past-brace poses must be on that same limb: they start on the family's brace with the family's limb points (they
    had 31 points of a rigid-clamp limb against the family's 36), and obey virtual work with the root's energy."""
    from px2_twin.sims.draw_force.sim import limb_frame_cad
    from px2_twin.sims.shot_dynamics.sim import family_setup
    from px2_twin.twin.build import (_v, build_design, cam_mass_overrides, cam_polylines, load_definition,
                                     nock_kink)

    defn = load_definition("p2_sized")
    design = build_design(defn)
    assert design.limbs_strings.root_model == "crown_tpu"
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    polys = cam_polylines(defn, design)
    nky, nkr = nock_kink(defn)
    s = family_setup(design, cad, nky, float(_v(defn, "length_kink_y")), cam_mass_overrides(defn, design, cad), polys, nkr)
    poses = solve_past_brace(s, design, cad, polys, [float(i) for i in range(11)])
    b, p = s.family.pts[0], poses[0]
    assert len(poses) == 11
    assert abs(p.beta_mm) < 1e-6
    assert math.hypot(p.axle_xy[0] - b["axle_xy"][0], p.axle_xy[1] - b["axle_xy"][1]) < 1e-6
    assert math.isclose(p.Tp_N, b["Tp_N"], rel_tol=1e-6)
    np.testing.assert_allclose(np.array(p.limb_xy), np.array(b["limb_xy"]), atol=0.0051)  # the family rounds to 0.01
    # STRETCH-ON: the family's U_brace is limbs + strings, a pose's U_J the limbs alone; the difference is the strings' own
    assert math.isclose(p.U_J, b["U_J"], rel_tol=1e-4)
    st = s.family.stretch
    cords = (st.Lp0_mm * p.Tp_N ** 2 / st.ea_primary_N + st.Ls0_mm * p.Ts_N ** 2 / st.ea_cable_N) * 1e-3  # two of each
    assert math.isclose(s.family.U_brace - p.U_J, cords, rel_tol=0.01)
    for a, c in zip(poses, poses[1:]):
        work = (a.Tp_N + c.Tp_N) * (a.beta_mm - c.beta_mm)
        assert math.isclose((a.U_J - c.U_J) * 1e3, work, rel_tol=0.03), (a.dL_mm, work)
    free = limb_frame_cad(design, cad).limb.free_length_mm
    tab = past_wrap_table(s.family, family_beta(s.family), s.cam_polyline, poses, s_min=-30.0)
    f = fields_past_brace(s, 222.5e3, tab, poses, free)
    mu = np.asarray(f.tab.cols[f.ix["mu"]])
    assert mu.min() > 0.0 and mu.max() < 3.0 * float(mu[np.asarray(f.tab.xu) >= 0.0][0])


def test_string_length_is_smooth_through_the_straight_line(ctx):
    """DRYFIRE-SIGN: at a fixed pose past brace the nock is swept from 20 mm behind the string's straight line to 40 mm in
    front of it. The length has no kink on the line, its rate is the string's own direction at the nock (so the tension's
    work is the stretch's, no energy made), and it is the length of a string drawn from the centre line over the cam.
    Before, the arc on the nock was added on both sides of the line: a kink of 2 r / leg and 0.7 mm too long at 17 mm."""
    from px2_twin.sims.draw_force.sim import _primary_wrap

    fam, (p1, s1, tau1) = ctx["s"].family, ctx["s"].cam_polyline
    q = ctx["poses"][12]
    axle, r, ky = np.array(q.axle_xy), fam.pin_r, fam.kink_y
    x_line = _primary_wrap(p1, s1, tau1, ky, r, axle, q.phi_deg, None)["brace_x"]
    h = 0.5
    x = x_line + np.arange(-20.0, 40.0 + h / 2, h)
    w = [_primary_wrap(p1, s1, tau1, ky, r, axle, q.phi_deg, float(v) + r) for v in x]
    L, ux = np.array([a["L"] for a in w]), np.array([a["u"][0] for a in w])
    assert ux[0] < 0.0 < ux[-1]
    slope = np.diff(L) / h
    np.testing.assert_allclose(slope, 0.5 * (ux[1:] + ux[:-1]), atol=2e-4)  # was off by up to 2 r / leg = 0.036 per mm x mm
    bend = np.diff(slope)
    assert bend.max() < 1.3 * np.median(bend), "kink on the straight line"
    c, s = math.cos(math.radians(q.phi_deg)), math.sin(math.radians(q.phi_deg))
    P = np.c_[axle[0] + p1[:, 0] * c - p1[:, 1] * s, axle[1] + p1[:, 0] * s + p1[:, 1] * c]
    for v, a in zip(x, w):
        if v > x_line:  # nothing but the string in front of the line: straight from the centre line to the cam
            i = int(np.argmin(np.hypot(*(P - a["t"]).T)))
            drawn = ky + math.hypot(P[i, 0] - v, P[i, 1] - ky) + s1[i]
            assert abs(a["L"] - drawn) < 0.03, (v - x_line, a["L"], drawn)


def test_stretch_table_and_dry_fire_with_the_signed_arc(ctx):
    """DRYFIRE-SIGN: the same in the table the dry fire runs on (no kink along the nock at any past-brace pose), and the
    run on it closes its energy to 0.01 % while the peak falls in front of the straight line."""
    s = ctx["s"]
    fam = s.family
    tab = past_wrap_table(fam, family_beta(fam), s.cam_polyline, ctx["poses"], s_min=-60.0)
    near = (tab["s"] >= -40.0) & (tab["s"] <= 15.0)
    bend = np.diff(tab["delta"][tab["beta"] < -1.0][:, near], 2, axis=1)
    assert (bend.max(axis=1) < 1.3 * np.median(bend, axis=1)).all()
    f = fields_past_brace(s, 300e3, tab, ctx["poses"], ctx["cad"].limb.free_length_mm)
    r = simulate(f, 0.0, E, X_L, dry_fire_past_brace=True)
    assert r.stop_peaks_s_mm["Ts"] < 0.0
    assert r.energy_residual_max_J <= 1e-4 * E


@pytest.fixture(scope="module")
def pick():
    """BAL-04's own bow (the STR-03 pick, cam D), where the spike was found: the frozen bow's k barely changes at brace."""
    from px2_twin.sims.shot_dynamics import after_shot_pick as A

    A._init()
    return A._CTX


def test_no_force_spike_where_the_bow_passes_brace(pick):
    """SHOT-SEAM: the bow passes beta 0 with the nock still about 20 mm behind brace, so no load has a reason to jump there.
    The string stiffness k of the static family has a slope without bound at brace; unsmoothed (k_seam_mm=0) it pushed the
    clamp up by a fifth for about 3 us. Every load in the last 0.05 mm before brace stays within 3 % of its value 0.3 mm
    before, and the smoothed k keeps the family's own values from K_SEAM_MM on and at brace."""
    from px2_twin.sims.shot_dynamics.model import K_SEAM_MM

    s, e = pick["s"], pick["e"]
    rise = {}
    for seam in (0.0, K_SEAM_MM):
        f = s.fields(300e3, k_seam_mm=seam)
        r = simulate(f, 250 * 0.06479891, e, X_L, record_every_us=0.5)
        b, t = np.array(r.history["beta_mm"]), np.array(r.history["t_s"])
        first = t <= t[int(np.argmax(b <= 0.0))]
        c = np.array(r.history["clamp_N"])
        rise[seam] = c[first & (b < 0.05)].max() / c[int(np.argmax(b < 0.3))] - 1.0
        assert r.energy_residual_max_J <= 1e-3 * E
    assert rise[0.0] > 0.10 and rise[K_SEAM_MM] < 0.03, rise
    a, b = s.fields(300e3, k_seam_mm=0.0), s.fields(300e3)
    ka, kb, xu = np.asarray(a.tab.cols[a.ix["k"]]), np.asarray(b.tab.cols[b.ix["k"]]), np.asarray(b.tab.xu)
    out = (xu <= 0.0) | (xu >= K_SEAM_MM + 0.01)
    np.testing.assert_array_equal(ka[out], kb[out])
    assert np.abs(np.asarray(b.tab.cols[b.ix["dk"]])[xu < K_SEAM_MM]).max() < 0.2 * np.abs(np.asarray(a.tab.cols[a.ix["dk"]])).max()


def test_a_soft_cord_stays_in_the_computed_stretch_table(pick):
    """SHOT-SEAM: at EA 75 kN the nock runs far behind the bow's static draw. With the old table (computed to 15 mm behind)
    it crossed into filled cells and the clamp load jumped 318 N in one 0.5 us step."""
    from px2_twin.sims.shot_dynamics.model import WRAP_BAND_MM

    s = pick["s"]
    f = s.fields(75e3)
    r = simulate(f, 154 * 0.06479891, pick["e"], X_L, record_every_us=0.5)
    b, sn = np.array(r.history["beta_mm"]), np.array(r.history["s_mm"])
    st = np.interp(np.clip(b, 0.0, None), f.beta, f.s)
    lag = (sn - st)[st > 12.0].max()
    assert 15.0 < lag < WRAP_BAND_MM[1] - 5.0, lag
    jump = np.abs(np.diff(np.array(r.history["clamp_N"])))[(b[1:] < 5.0) & (b[1:] > 0.05)]
    assert jump.max() < 30.0, jump.max()
