"""Tests of the BAL-02 energy-balance launch model (shot_energy)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW
from px2_twin.sims.shot_energy.energy import LATCHED_X_CORE04, ShotPath, dry_fire_speed, launch
from px2_twin.sims.shot_energy.masses import GRAIN_G, load_mass_model, virtual_mass
from px2_twin.sims.shot_energy.sim import SIM
from px2_twin.sims.shot_energy.study import steel_swap_overrides, tip_mass_cases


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
    rows = [launch(path, b, s_l) for b in mm.v("bolt_mass_candidates_g")]
    for r in rows:
        assert abs(r["balance_residual_J"]) < 1e-9
        assert 0 < r["efficiency"] < 1
    eff = [r["efficiency"] for r in rows]
    assert all(b >= a - 1e-9 for a, b in zip(eff, eff[1:]))
    # nominal coupling at 154 gr: pinned so a change in the model shows (simulated, assumed EA and kappa)
    assert rows[0]["v_mps"] == pytest.approx(60.3, abs=0.2)
    assert rows[0]["efficiency"] == pytest.approx(0.931, abs=0.003)


def test_rigid_string_is_the_upper_bound(frozen):
    *_, mm, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    e = path.energy_above_brace(s_l)
    for b in mm.v("bolt_mass_candidates_g"):
        rigid = launch(path, b, s_l, None)
        assert rigid["efficiency"] == pytest.approx(b / (b + path.m[0]), rel=1e-9)
        assert rigid["KE_bolt_J"] == pytest.approx(e * b / (b + path.m[0]), rel=1e-9)
        for ea in (75e3, 150e3, 300e3, 600e3):
            assert launch(path, b, s_l, ea)["efficiency"] <= rigid["efficiency"] + 1e-12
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
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    vd = dry_fire_speed(path, s_l)
    assert vd == pytest.approx(math.sqrt(2 * path.energy_above_brace(s_l) / (path.m[0] * 1e-3)))
    assert launch(path, 0.0, s_l)["v_mps"] == pytest.approx(vd, rel=1e-12)
    # continuous as the bolt mass goes to zero
    assert launch(path, 1e-6, s_l)["v_mps"] == pytest.approx(vd, rel=1e-4)


def test_coupling_enters_as_kappa_times_ea(frozen):
    *_, path = frozen
    s_l = path.s_at_x(LATCHED_X_CORE04)
    b = 154 * GRAIN_G
    a = launch(path, b, s_l, 300e3, 0.5)
    c = launch(path, b, s_l, 150e3, 1.0)
    assert a["v_mps"] == pytest.approx(c["v_mps"], rel=1e-12)
    # stiffer coupling never loses more
    effs = [launch(path, b, s_l, ea)["efficiency"] for ea in (50e3, 100e3, 200e3, 400e3, 800e3)]
    assert all(y >= x - 1e-12 for x, y in zip(effs, effs[1:]))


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


def test_sim_plugin_frozen(frozen):
    design, cad, out, *_ = frozen
    res, checks = SIM.run(design, cad, {"draw_force": out})
    assert res.latched_string_x_B == LATCHED_X_CORE04
    assert res.E_shot_J == pytest.approx(19.497, abs=0.002)
    assert len(res.rows) == len(res.rigid_upper_bound) == 6
    assert {c.id for c in checks} == {"shot_energy_balance_closed", "shot_energy_bolt_floor"}
    assert all(c.status != "FAIL" for c in checks)
    assert "simulated" in res.provenance and "assumed" in res.provenance
