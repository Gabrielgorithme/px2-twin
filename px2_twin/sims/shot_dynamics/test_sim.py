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
