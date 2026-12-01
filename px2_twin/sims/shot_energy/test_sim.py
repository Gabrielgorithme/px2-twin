"""Tests of the BAL-02 energy-balance launch model (shot_energy)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW
from px2_twin.sims.shot_energy.elastic import ElasticFields, reference_2dof
from px2_twin.sims.shot_energy.energy import (
    CLOSURE_KEPT_MAX,
    CLOSURE_ZETA_MIN,
    LATCHED_X_CORE04,
    ClosureDomainError,
    ShotPath,
    dry_fire_rigid_bound,
    dry_fire_speed,
    launch,
)
from px2_twin.sims.shot_energy.masses import GRAIN_G, load_mass_model, virtual_mass
from px2_twin.sims.shot_energy.sim import SIM
from px2_twin.sims.shot_energy.study import _setup, _string_overrides, steel_swap_overrides, tip_mass_cases


@pytest.fixture(scope="module")
def frozen():
    design = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    out, _ = DRAW.run(design, cad, {})
    mm = load_mass_model(design, cad)
    vm = virtual_mass(out, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
    return design, cad, out, mm, ShotPath(out, vm)


def test_energy_for_the_shot_is_latched_minus_brace(frozen):
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    # CORE-04: 19.78 J limb energy latched, 0.285 J at brace (simulated)
    assert path.energy_above_brace(s_l) + path.U_brace == pytest.approx(19.78, abs=0.005)
    assert path.U_brace == pytest.approx(0.285, abs=0.001)
    assert path.energy_above_brace(s_l) == pytest.approx(19.497, abs=0.002)
    # AUD scratch for STR-09.1: nut pivot z 16, latched x -182.058 -> 18.956 J
    assert path.energy_above_brace(path.s_at_x(-182.058)) == pytest.approx(18.956, abs=0.002)


def test_balance_closes_and_efficiency_rises_with_bolt_mass(frozen):
    *_, mm, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    fld = ElasticFields(path)
    rows = [launch(path, b, s_l, fields=fld) for b in mm.v("bolt_mass_candidates_g")]
    for r in rows:
        assert r["method"] == "closure"  # every candidate bolt is inside the closure's domain at the nominal string
        assert abs(r["balance_residual_J"]) < 1e-9
        assert 0 < r["efficiency"] < 1
    eff = [r["efficiency"] for r in rows]
    assert all(b > a for a, b in zip(eff, eff[1:]))
    # nominal string at 154 gr: pinned so a change in the model shows (simulated, assumed EA and damping).
    # New pins: the closure of the balance was replaced after audit BAL-02.1 (was 60.3 m/s, 0.931 with the kappa rule).
    assert rows[0]["v_mps"] == pytest.approx(57.5, abs=0.2)
    assert rows[0]["efficiency"] == pytest.approx(0.846, abs=0.003)
    assert rows[2]["efficiency"] == pytest.approx(0.928, abs=0.003)


def test_nominal_result_is_not_the_rigid_bound(frozen):
    """Audit BAL-02.1 finding 1: the result must not sit on the rigid-string bound at any bolt."""
    *_, mm, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    fld = ElasticFields(path)
    for b in mm.v("bolt_mass_candidates_g"):
        r = launch(path, b, s_l, fields=fld)
        rigid = launch(path, b, s_l, None)
        assert r["efficiency"] < rigid["efficiency"] - 0.01
        assert r["E_string_stretch_J"] > 0.1


def test_closure_follows_the_reference_solution(frozen):
    """The closure against a direct solution of the same elastic system (EA 300 kN, zeta 0.05)."""
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    fld = ElasticFields(path)
    for gr, tol in ((154, 0.03), (250, 0.01), (400, 0.005)):
        b = gr * GRAIN_G
        r = launch(path, b, s_l, fields=fld)
        q = reference_2dof(fld, b, s_l, 300e3, 0.05, dt_us=2.0)
        assert abs(q["energy_drift_J"]) < 0.02  # of 19.5 J
        assert q["separations"] == 1
        assert abs(r["efficiency"] - q["efficiency"]) < tol
        assert r["efficiency"] <= q["efficiency"] + 0.002  # first order: it never flatters the system
    # both reach the rigid bound with a stiff string
    b = 154 * GRAIN_G
    rigid = launch(path, b, s_l, None)["efficiency"]
    assert launch(path, b, s_l, 3e8, fields=fld)["efficiency"] == pytest.approx(rigid, abs=5e-4)
    assert reference_2dof(fld, b, s_l, 5e6, 0.05, dt_us=2.0)["efficiency"] == pytest.approx(rigid, abs=3e-3)


def test_closure_band_holds_across_its_domain(frozen):
    """Audit BAL-02.3 finding 1: the stated band (3.5 to 0.1 points below the reference, never above) must hold at
    more than one EA and zeta. Points are the worst of the dense scan (domain_scan, 2280 points, frozen build) and
    one at each corner of the domain; below CLOSURE_ZETA_MIN the closure is refused."""
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    fld = ElasticFields(path)
    pts = [(200e3, 0.05, 11.0), (100e3, 0.075, 16.0), (125e3, 0.1, 14.0), (400e3, 0.15, 7.0), (300e3, 0.2, 8.0),
           (1200e3, 0.05, 30.0), (1200e3, 0.2, 4.0), (150e3, 0.05, 30.0), (600e3, 0.06, 6.0)]
    for ea, z, g in pts:
        r = launch(path, g, s_l, ea, z, fields=fld, use="closure")
        q = reference_2dof(fld, g, s_l, ea, z)
        d = (r["efficiency"] - q["efficiency"]) * 100
        assert -3.6 <= d <= -0.05, (ea, z, g, d)
    assert CLOSURE_ZETA_MIN == pytest.approx(0.05)
    for ea, z, g in ((150e3, 0.02, 18.0), (200e3, 0.025, 11.0), (150e3, 0.04, 13.0)):  # the audit's out-of-band points
        with pytest.raises(ClosureDomainError):
            launch(path, g, s_l, ea, z, fields=fld, use="closure")
        assert launch(path, g, s_l, ea, z, fields=fld)["method"] == "reference_2dof"


def test_elastic_fields_are_consistent_with_draw_force(frozen):
    *_, path = frozen
    f = ElasticFields(path)
    # virtual work on the static family: dU/dbeta = 2 Tp (N), beta = string paid out per half
    lhs = np.gradient(f.U[5:] * 1e3, f.G[5:])
    assert np.max(np.abs(lhs / (2 * f.Tp[5:]) - 1)) < 0.01
    # sigma is the sine of the string angle at the nock: 0 at brace, below 1, rising with draw
    assert f.sig[0] == 0.0 and np.all(np.diff(f.sig) > 0) and f.sig[-1] < 1.0
    # bow mass referred to the string: finite at brace although both m and sigma vanish there
    assert 40.0 < f.mu[0] < 90.0 and np.all(np.isfinite(f.mu))


def test_heavier_string_never_helps(frozen):
    """Audit BAL-02.1 finding 1 (d): bolt energy must fall as the string gets heavier."""
    design, cad, out, _, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    for gr in (154, 200):
        ke = []
        for mu in (4.0, 5.0, 6.0, 6.9):
            p = _setup("x", overrides=_string_overrides(mu), design=design, cad=cad, draw_out=out)[4]
            ke.append(launch(p, gr * GRAIN_G, s_l)["KE_bolt_J"])
        assert all(y < x for x, y in zip(ke, ke[1:]))


def test_rigid_string_is_the_upper_bound(frozen):
    *_, mm, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    e = path.energy_above_brace(s_l)
    for b in mm.v("bolt_mass_candidates_g"):
        rigid = launch(path, b, s_l, None)
        assert rigid["efficiency"] == pytest.approx(b / (b + path.m[0]), rel=1e-9)
        assert rigid["KE_bolt_J"] == pytest.approx(e * b / (b + path.m[0]), rel=1e-9)
        for ea in (75e3, 300e3, 1200e3):
            assert launch(path, b, s_l, ea)["efficiency"] < rigid["efficiency"]
    # the rigid nock speed rises all the way to brace (the bolt leaves at brace on that path)
    s = path.s[path.s <= s_l]
    v2 = 2 * (path.energy_above_brace(s_l) + path.U_brace - path.U[: len(s)]) / ((mm.v("bolt_mass") + path.m[: len(s)]) * 1e-3)
    assert np.argmax(v2) == 0


def test_limit_massless_bow_gives_100_percent(frozen):
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    path0 = ShotPath.__new__(ShotPath)
    path0.__dict__.update(path.__dict__)
    path0.terms = {k: np.zeros_like(v) for k, v in path.terms.items()}
    path0.m = np.zeros_like(path.m)
    for gr in (154, 400):
        r = launch(path0, gr * GRAIN_G, s_l)
        assert r["efficiency"] == pytest.approx(1.0, abs=1e-12)
        assert r["v_mps"] == pytest.approx(math.sqrt(2 * path.energy_above_brace(s_l) / (gr * GRAIN_G * 1e-3)), rel=1e-12)


def test_limit_zero_bolt_gives_dry_fire_speed(frozen):
    """Audit BAL-02.2 finding 1: the zero-bolt limit on the elastic model that gives the results, reached continuously.

    This fails if the closure is used near zero bolt mass (it goes to 0 m/s there) or if the rigid value is returned.
    """
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    fld = ElasticFields(path)
    e = path.energy_above_brace(s_l)
    v0 = launch(path, 0.0, s_l, fields=fld)
    assert v0["method"] == "reference_2dof"
    assert v0["v_mps"] == pytest.approx(dry_fire_speed(path, s_l, fields=fld), rel=1e-12)
    # the elastic system's dry fire on the frozen build, EA 300 kN, zeta 0.05 (simulated; pinned)
    assert v0["v_mps"] == pytest.approx(147.36, abs=0.3)
    # continuous: the bolt speed tends to it, and falls monotonically as the bolt gets heavier
    vs = [launch(path, b, s_l, fields=fld)["v_mps"] for b in (1e-6, 1e-4, 1e-2, 0.1, 0.5, 2.0, 5.0, 10.0)]
    assert vs[0] == pytest.approx(v0["v_mps"], rel=1e-4)
    assert vs[1] == pytest.approx(v0["v_mps"], rel=1e-3)
    assert all(b < a for a, b in zip(vs, vs[1:]))
    # nothing is rescaled: what the rows hold never exceeds E beyond the reference's drift
    for b in (1e-6, 0.1, 1.0, 5.0):
        r = launch(path, b, s_l, fields=fld)
        assert r["method"] == "reference_2dof" and r["closure_kept_fraction"] > CLOSURE_KEPT_MAX
        assert abs(r["balance_residual_J"]) < 0.05
        assert r["KE_bolt_J"] > 0
    # the closure itself refuses to answer there
    with pytest.raises(ClosureDomainError):
        launch(path, 1.0, s_l, fields=fld, use="closure")
    # the rigid string's dry fire is a bound, above the elastic one
    vr = dry_fire_rigid_bound(path, s_l)
    assert vr == pytest.approx(math.sqrt(2 * e / (path.m[0] * 1e-3)), rel=1e-12)
    assert launch(path, 0.0, s_l, None)["v_mps"] == pytest.approx(vr, rel=1e-12)
    assert launch(path, 1e-6, s_l, None)["v_mps"] == pytest.approx(vr, rel=1e-4)
    assert v0["v_mps"] < 0.6 * vr


def test_closure_domain_is_explicit(frozen):
    """Inside its domain the closure gives the row; outside it the reference does, and the row says so."""
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    fld = ElasticFields(path)
    b = 154 * GRAIN_G
    r = launch(path, b, s_l, fields=fld)
    assert r["method"] == "closure" and r["closure_kept_fraction"] == pytest.approx(0.113, abs=0.003)
    q = reference_2dof(fld, b, s_l, 150e3, 0.05, dt_us=1.0)
    r150 = launch(path, b, s_l, 150e3, fields=fld)  # soft string: the bow keeps 22 % in the closure
    assert r150["method"] == "reference_2dof" and r150["v_mps"] == pytest.approx(q["v_bolt_mps"], rel=1e-12)
    r0 = launch(path, 250 * GRAIN_G, s_l, 300e3, 0.0, fields=fld)  # undamped: outside whatever the kept fraction
    assert r0["method"] == "reference_2dof" and r0["closure_kept_fraction"] < CLOSURE_KEPT_MAX
    assert launch(path, b, s_l, None)["method"] == "rigid"
    with pytest.raises(ValueError):
        launch(path, b, s_l, use="kappa")
    # inside the domain, at every scanned point, the closure is below the reference by at most 4 points
    for ea in (150e3, 300e3, 600e3):
        for gr in (154, 250, 400):
            try:
                rc = launch(path, gr * GRAIN_G, s_l, ea, fields=fld, use="closure")
            except ClosureDomainError:
                continue
            qq = reference_2dof(fld, gr * GRAIN_G, s_l, ea, 0.05, dt_us=2.0)
            assert -0.04 < rc["efficiency"] - qq["efficiency"] <= 0.002


def test_stiffer_string_never_loses_more(frozen):
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    fld = ElasticFields(path)
    for gr in (154, 250, 400):
        effs = [launch(path, gr * GRAIN_G, s_l, ea, fields=fld)["efficiency"] for ea in (75e3, 150e3, 300e3, 600e3, 1200e3)]
        assert all(y > x for x, y in zip(effs, effs[1:]))


def test_given_energy_moves_the_start(frozen):
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    r = launch(path, 154 * GRAIN_G, s_l, e_shot_j=18.766)
    assert r["E_shot_J"] == pytest.approx(18.766, abs=1e-9)
    assert r["s_release_mm"] < s_l
    with pytest.raises(ValueError):
        launch(path, 154 * GRAIN_G, s_l, e_shot_j=25.0)


def test_tip_cases_remove_what_they_say(frozen):
    *_, mm, _ = frozen
    cases = {lab: (ov, dm) for lab, ov, dm in tip_mass_cases(mm)}
    steel = 19.744
    ov_al, dm_al = steel_swap_overrides(mm, 2.70, "al")
    assert dm_al == pytest.approx(steel * (1 - 2.70 / 7.7), abs=0.01)
    _, dm_ti = steel_swap_overrides(mm, 4.43, "ti")
    assert dm_ti == pytest.approx(steel * (1 - 4.43 / 7.7), abs=0.01)
    assert ov_al["tip_rest_mass"]["value"] == pytest.approx(float(mm.v("tip_rest_mass")) - dm_al, abs=1e-9)
    assert cases["tip mass -30 %"][1] == pytest.approx(0.3 * float(mm.v("tip_assembly_total")), rel=1e-12)
    for ov, _ in cases.values():
        for d in ov.values():
            assert d["provenance"] == "assumed"


def _latch(x: float) -> dict:
    return {"frames": [{"phase": "stowed", "string_B": [x - 1.0, 24.5]}, {"phase": "trigger_pull", "string_B": [x, 24.5]}]}


def test_sim_plugin_takes_the_latched_position_as_an_input(frozen):
    """Audit BAL-02.1 finding 3: the latched string x comes from latch_contact of the preset in hand."""
    design, cad, out, *_ = frozen
    assert SIM.requires == ["draw_force", "latch_contact"]
    res, checks = SIM.run(design, cad, {"draw_force": out, "latch_contact": _latch(-183.126)})
    assert res.latched_string_x_B == -183.126 and "latch_contact of this preset" in res.latched_source
    assert res.E_shot_J == pytest.approx(19.497, abs=0.002)
    assert len(res.rows) == len(res.rigid_upper_bound) == 6
    # audit BAL-02.2: the dry fire is the elastic system's; the rigid value is carried as a bound under its own name
    assert res.dry_fire_nock_mps == pytest.approx(147.36, abs=0.3)
    assert res.dry_fire_rigid_bound_mps == pytest.approx(283.4, abs=0.2)
    assert all(r.method == "closure" for r in res.rows) and all(r.method == "rigid" for r in res.rigid_upper_bound)
    # SUP 06:55: the shot over the as-built range, no single figure called as-built
    assert res.E_shot_range_J == pytest.approx([18.708, 19.562])
    assert [c.E_shot_J for c in res.energy_cases] == pytest.approx([18.708, 18.766, 19.562])
    assert all(len(c.rows) == 3 and c.rows[0].KE_bolt_J / c.rows[0].efficiency == pytest.approx(c.E_shot_J, abs=1e-6) for c in res.energy_cases)
    assert "not the as-built" in res.E_shot_basis and "STR-11" in res.waiting_for
    assert "simulated" in res.provenance and "assumed" in res.provenance
    # another latch (nut pivot z 16.0: x -182.058) gives that preset's energy, not the frozen constant's
    res2, _ = SIM.run(design, cad, {"draw_force": out, "latch_contact": _latch(-182.058)})
    assert res2.E_shot_J == pytest.approx(18.956, abs=0.002)
    assert res2.rows[0].KE_bolt_J < res.rows[0].KE_bolt_J
    assert res2.energy_cases == [] and "not applied" in res2.E_shot_basis
    assert "not applied" in SIM.run(design, cad, {"draw_force": out, "latch_contact": _latch(-182.058)})[1][0].note
    # without latch_contact (direct callers only) the source says it is a fallback
    res3, _ = SIM.run(design, cad, {"draw_force": out})
    assert res3.latched_string_x_B == LATCHED_X_CORE04 and "fallback" in res3.latched_source


def test_sim_plugin_floor_check_can_fail(frozen):
    """Audit BAL-02.1 finding 2: one check, on the energy for the shot at the North Star's assumed 65 %."""
    design, cad, out, *_ = frozen
    _, checks = SIM.run(design, cad, {"draw_force": out, "latch_contact": _latch(-183.126)})
    assert [c.id for c in checks] == ["shot_energy_bolt_floor"]
    c = checks[0]
    assert c.status == "PASS" and c.validation_level == "assumed"
    assert c.value == pytest.approx(0.65 * 19.497, abs=0.01)
    # a bow that stores too little for the floor at 65 % is flagged (latched 12 mm short: about 14 J)
    _, weak = SIM.run(design, cad, {"draw_force": out, "latch_contact": _latch(-171.0)})
    assert weak[0].value < 11.0 and weak[0].status == "WARN"
