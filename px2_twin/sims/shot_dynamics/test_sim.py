"""BAL-03 tests: conservation, time step, BAL-02's system reproduced, limits, the past-brace table, the plugin."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.model import Fields, bal02_wrap_table, simulate
from px2_twin.sims.shot_dynamics.sim import GRAIN_G, SIM

X_L = -183.135  # latched x of the frozen preset (latch_contact on Winder)


@pytest.fixture(scope="module")
def ctx():
    d = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    nock = solve_family(d, cad, 1.25, 3.5236)  # nock kink, build string (STR-11)
    hand = solve_family(d, cad, None)  # draw_force's points: BAL-02's path
    nut = solve_family(d, cad, 3.5236, 3.5236)  # nock as wide as the nut: string taut at release
    return {"d": d, "cad": cad, "nock": nock, "nut": nut, "f": nock.fields(300e3), "hand": hand, "fh": hand.fields(300e3)}


def test_energy_conserved_154_and_dry_fire(ctx):
    f = ctx["f"]
    for gr in (154.0, 0.0):
        r = simulate(f, gr * GRAIN_G, 19.567, X_L)
        assert r.energy_residual_max_J <= 1e-3 * 19.567, (gr, r.energy_residual_max_J)
        part = r.exit_partition_J
        total = sum(part.values())
        assert math.isclose(total, 19.567, abs_tol=2e-3), (gr, total, part)


def test_energy_conserved_190(ctx):
    """BOLT-190: the same conservation check at the 190 gr design bolt (154 gr stays as the regression row above)."""
    r = simulate(ctx["f"], 190.0 * GRAIN_G, 19.567, X_L)
    assert r.energy_residual_max_J <= 1e-3 * 19.567, r.energy_residual_max_J
    assert math.isclose(sum(r.exit_partition_J.values()), 19.567, abs_tol=2e-3), r.exit_partition_J


def test_time_step_halved_twice(ctx):
    f = ctx["f"]
    out = [simulate(f, 250 * GRAIN_G, 19.567, X_L, dt_us=dt) for dt in (1.0, 0.5, 0.25)]
    v = [r.v_bolt_mps for r in out]
    tp = [r.Tp_peak_N for r in out]
    ax = [r.axle_peak_N for r in out]
    assert max(v) - min(v) < 2e-3 * v[1], v
    assert max(tp) - min(tp) < 2e-3 * tp[1], tp
    assert max(ax) - min(ax) < 2e-3 * ax[1], ax


def test_reproduces_bal02_reference_system(ctx):
    """With BAL-02's string geometry (demand G(s) - beta), k at brace and no rail friction, this code solves
    BAL-02's elastic system: its bolt speed must equal BAL-02's reference_2dof, an independently written code."""
    from px2_twin.sims.shot_energy.elastic import ElasticFields, reference_2dof
    from px2_twin.sims.shot_energy.energy import ShotPath
    from px2_twin.sims.shot_energy.masses import virtual_mass

    h, fh, d, cad = ctx["hand"], ctx["fh"], ctx["d"], ctx["cad"]
    w2 = bal02_wrap_table(h.family, fh.beta, h.wrap)
    fb = Fields(h.family, 300e3, None, wrap_table=w2, k_at_brace=True)
    df = h.df_out
    vm = virtual_mass(df, h.mass_model, d.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
    path = ShotPath(df, vm)
    ef = ElasticFields(path)
    s_l = path.s_at_x(X_L)
    e = path.energy_above_brace(s_l)
    ref = reference_2dof(ef, 154 * GRAIN_G, s_l, 300e3, zeta=0.05, dt_us=1.0)
    mine = simulate(fb, 154 * GRAIN_G, e, X_L, rail_mu=0.0)
    assert math.isclose(mine.v_bolt_mps, ref["v_bolt_mps"], rel_tol=2e-3), (mine.v_bolt_mps, ref["v_bolt_mps"])


def test_limits_heavy_bolt_and_stiff_string(ctx):
    """Heavy-bolt limit (decision BAL 2026-12-01, ops/decisions): eff -> 1 as the bolt mass grows holds when the
    string is taut at release, i.e. on the nut-kink path. On the nock 1.25 path the string is slack for 0.91 ms
    and snaps taut, so 1 - eff is the itemized loss terms, checked as such."""
    f, nock = ctx["f"], ctx["nock"]
    fn = ctx["nut"].fields(300e3)
    heavy = simulate(fn, 3000 * GRAIN_G, 19.567, X_L)
    assert heavy.efficiency > 0.98, heavy.efficiency
    lossless = simulate(fn, 10000 * GRAIN_G, 19.567, X_L, zeta=0.0, rail_mu=0.0, t_max_ms=200.0)
    assert lossless.efficiency > 0.998, lossless.efficiency
    slack = simulate(f, 3000 * GRAIN_G, 19.567, X_L)
    p = slack.exit_partition_J
    assert math.isclose(19.567 - p["bolt_J"], sum(v for k, v in p.items() if k != "bolt_J"), abs_tol=1e-3), p
    assert slack.slack_ms > 0.5 and p["released_at_release_J"] > 0.05, (slack.slack_ms, p)
    soft = simulate(nock.fields(150e3), 154 * GRAIN_G, 19.567, X_L).efficiency
    nom = simulate(f, 154 * GRAIN_G, 19.567, X_L).efficiency
    stiff = simulate(nock.fields(3000e3), 154 * GRAIN_G, 19.567, X_L).efficiency
    m0 = float(nock.family.m_str[1])  # string share at the nock near brace (g)
    bound = 154 * GRAIN_G / (154 * GRAIN_G + m0)
    assert soft < nom < stiff < bound, (soft, nom, stiff, bound)
    # efficiency rises with bolt mass
    effs = [simulate(f, gr * GRAIN_G, 19.567, X_L).efficiency for gr in (154, 250, 400)]
    assert effs[0] < effs[1] < effs[2], effs
    # BOLT-190 (Gabriel 12-17): the 190 gr design bolt sits between the 154 gr regression row and 250 gr
    e190 = simulate(f, 190 * GRAIN_G, 19.567, X_L).efficiency
    assert effs[0] < e190 < effs[1], (effs, e190)


def test_past_brace_table_is_bounded(ctx):
    """Regression: past brace (beta < 0) Tp continues linearly and k, mu are held; a cubic spline there once
    reached k 7400 N/mm and Tp -244 N (first build of this model)."""
    f = ctx["f"]
    ix = f.ix
    b_lo = float(f.wrap["beta"][0])
    k0, mu0 = f.bow(0.0)[ix["k"]], f.bow(0.0)[ix["mu"]]
    for b in np.linspace(b_lo, -1e-3, 25):
        row = f.bow(float(b))
        assert abs(row[ix["k"]] - k0) < 1e-6 * k0
        assert abs(row[ix["mu"]] - mu0) < 1e-6 * mu0
        assert math.isclose(row[ix["tp"]], f.fam.Tp[0] + f.tp_slope_past_brace * b, rel_tol=1e-6, abs_tol=1e-6)
    ks = np.array([f.bow(float(b))[ix["k"]] for b in np.linspace(0.0, f.beta_max, 400)])
    fam_k = 300e3 / (f.fam.Lp + (f.fam.Ts / f.fam.Tp) ** 2 * f.fam.Ls)
    assert ks.min() >= fam_k.min() - 1e-6 and ks.max() <= fam_k.max() + 1e-6


def test_cell_polynomial_equals_spline(ctx):
    f = ctx["f"]
    rng = np.random.default_rng(3)
    bb = rng.uniform(f.wrap["beta"][0], f.wrap["beta"][-1], 300)
    ss = rng.uniform(f.wrap["s"][0], f.wrap["s"][-1], 300)
    for b, s in zip(bb, ss):
        d0, ds, db = f.poly.eval3(float(b), float(s))
        assert abs(d0 - float(f.spl.ev(b, s))) < 1e-8
        assert abs(ds - float(f.spl.ev(b, s, dy=1))) < 1e-8
        assert abs(db - float(f.spl.ev(b, s, dx=1))) < 1e-8


def test_plugin_runs_and_refuses_unknown_calibration_item(ctx):
    d, cad = ctx["d"], ctx["cad"]
    with pytest.raises(ValueError):
        SIM.run(d, cad, {}, calibration={"tip_mass_typo": {"value": 60.0, "provenance": "measured", "source": "x"}})
    with pytest.raises(ValueError):
        SIM.run(d, cad, {}, calibration={"cam_mass": {"value": -3.0, "provenance": "measured", "source": "x"}})
    out, checks = SIM.run(d, cad, {}, bolts_gr=(250.0,), nock_kink_y=1.25, length_kink_y=3.5236)
    assert out.nock_kink_y_B == 1.25 and out.timeline_bolt_gr == 250.0
    assert len(out.timeline) > 50 and out.timeline[0].time_s == 0.0
    assert out.rows[0].v_bolt_mps > 40.0 and 0.8 < out.rows[0].efficiency < 1.0
    assert {c.id for c in checks} >= {"shot_dynamics_energy_conserved"}
    assert all(c.status != "FAIL" for c in checks), [(c.id, c.status, c.value) for c in checks]


def test_loads_from_cam_kinematics(ctx):
    """Audit BAL-03.1 F2: the pin load and the cable tension come from the cam's Newton-Euler equations on the
    kinematics slaved to beta. Checked two ways: (1) the axle acceleration the model uses equals the second time
    derivative of the recorded axle path (Savitzky-Golay, 1 us records), so the cam inertia term m_cam a is the
    one the motion implies; (2) with a massless cam the cable tension is the static ratio and the pin load equals
    the string force on the cam."""
    from dataclasses import replace

    from scipy.signal import savgol_filter

    f, nock = ctx["f"], ctx["nock"]
    ix = f.ix
    r = simulate(f, 154 * GRAIN_G, 19.567, X_L, record_every_us=1.0)
    h = r.history
    t = np.asarray(h["t_s"])
    rows = np.array([f.bow(float(b)) for b in h["beta_mm"]])
    dt = t[1] - t[0]
    ax = savgol_filter(rows[:, ix["axx"]] * 1e-3, 21, 3, deriv=2, delta=dt)
    ay = savgol_filter(rows[:, ix["axy"]] * 1e-3, 21, 3, deriv=2, delta=dt)
    i = int(np.argmax(h["pin_N"]))
    m_cam = f.fam.bodies["cam_kg"]
    inertia_model = math.hypot(h["cam_x_N"][i] - h["pin_x_N"][i], h["cam_y_N"][i] - h["pin_y_N"][i])
    inertia_path = m_cam * math.hypot(ax[i], ay[i])
    # the model's term also carries the CoM's alpha x r (cam CoM 2.4 mm off the axle): within 8 %
    assert abs(inertia_model / inertia_path - 1.0) < 0.08, (inertia_model, inertia_path)
    assert r.axle_peak_N < r.cam_load_peak_N and r.clamp_peak_N < r.axle_peak_N, (r.cam_load_peak_N, r.axle_peak_N, r.clamp_peak_N)
    assert r.Ts_min_N > 0.0, r.Ts_min_N  # the cable stays taut: the cam-slaved kinematics hold
    b0 = dict(f.fam.bodies, cam_kg=0.0, cam_I_axle_kgm2=0.0)
    f0 = Fields(replace(nock.family, bodies=b0), 300e3, None, wrap_table=nock.wrap)
    r0 = simulate(f0, 154 * GRAIN_G, 19.567, X_L)
    h0 = r0.history
    for j in range(0, len(h0["t_s"]), 37):
        assert abs(h0["Ts_N"][j] - h0["Ts_static_ratio_N"][j]) <= 1e-3 * max(1.0, h0["Ts_static_ratio_N"][j]) + 0.05
        assert abs(h0["pin_x_N"][j] - h0["cam_x_N"][j]) < 1e-9 and abs(h0["pin_y_N"][j] - h0["cam_y_N"][j]) < 1e-9


def test_plugin_starts_from_nut_held_energy(ctx):
    """Audit BAL-03.1 F1: the plugin starts from the nut-held latched state of the preset's own string. Frozen preset,
    handoff string, latched x -183.135: STR-11 (docs/strings/cad_string_path.md section 0, merged) gives 18.712 J on
    the frozen-design nut (kink 3.3736, the preset's 6.5 mm nut) and 18.770 J on today's nut (3.5236)."""
    d, cad = ctx["d"], ctx["cad"]
    up = {"latch_contact": {"frames": [{"phase": "trigger_pull", "string_B": [X_L, 20.0]}]},
          "shot_energy": {"E_shot_J": 19.501, "rows": []}}
    out, _ = SIM.run(d, cad, up, bolts_gr=(154.0,))
    assert out.E_shot_nut_held and abs(out.nut_kink_y_B - 3.3736) < 1e-4, (out.nut_kink_y_B, out.nut_kink_source)
    assert abs(out.E_shot_J - 18.712) < 1e-3, out.E_shot_J
    assert out.latched_string_x_B == X_L and out.E_energy_balance_J == 19.501
    out2, _ = SIM.run(d, cad, up, bolts_gr=(154.0,), nut_kink=3.5236)
    assert abs(out2.E_shot_J - 18.770) < 1e-3, out2.E_shot_J


def test_bow_mass_referred_to_beta_has_no_jolt(ctx):
    """Audit BAL-03.2 F2: the bow mass is referred to beta from the kinematics, so it has no 0/0 at brace. (1) Away from
    brace it equals BAL-01's m_bow / (dbeta/ds)^2 (same bodies, same poses; only the derivative fits differ). (2) In
    the dry fire, where the held mass of the first two builds gave a pre-brace jolt (clamp run maximum 3989 N against
    a stop peak of 2042 N), the run maxima of the loads are the stop peaks again."""
    f, nock = ctx["f"], ctx["nock"]
    fam = nock.family
    kin = np.asarray(sum(np.asarray(v, float) for v in fam.mu_beta_terms.values()), float)
    q = fam.m_bow[1:] / f.dbeta_ds[1:] ** 2
    ok = fam.s[1:] >= 5.0
    assert np.max(np.abs(kin[1:][ok] / q[ok] - 1.0)) < 0.01
    assert abs(f.bow(0.0)[f.ix["mu"]] - kin[0]) < 1e-6 * kin[0]
    r = simulate(f, 0.0, 19.567, X_L)
    for k in ("pin", "clamp", "limb_end"):
        assert r.stroke_peaks[k] < r.stop_peaks[k], (k, r.stroke_peaks[k], r.stop_peaks[k])
    assert math.isclose(r.clamp_peak_N, r.stop_peaks["clamp"], rel_tol=1e-9), (r.clamp_peak_N, r.stop_peaks)
    assert math.isclose(r.limb_end_peak_N, r.stop_peaks["limb_end"], rel_tol=1e-9)


def test_release_snap_is_a_reported_peak(ctx):
    """Audit BAL-03.2 F1: the nock (1.25) is narrower than the nut, so the string is slack at release and snaps taut
    about 1 ms later, nock about 145 mm behind brace. With a 400 gr bolt and a stiff string that snap is the largest
    clamp load of the shot: it is in the stroke peaks, with its time and place, and the run maximum is it."""
    nock = ctx["nock"]
    r = simulate(nock.fields(1200e3), 400 * GRAIN_G, 19.567, X_L)
    assert r.stroke_peaks["clamp"] > r.stop_peaks["clamp"], (r.stroke_peaks, r.stop_peaks)
    assert r.stroke_peaks_t_ms["clamp"] < r.t_first_taut_ms + 1.0 and r.stroke_peaks_s_mm["clamp"] > 100.0
    assert math.isclose(r.clamp_peak_N, r.stroke_peaks["clamp"], rel_tol=1e-9)
    for k in ("Tp", "Ts", "pin", "clamp"):
        assert math.isclose(max(r.stroke_peaks[k], r.stop_peaks[k]), {"Tp": r.Tp_peak_N, "Ts": r.Ts_peak_N, "pin": r.axle_peak_N,
                                                                     "clamp": r.clamp_peak_N}[k], rel_tol=1e-9), k
