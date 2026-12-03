"""STR-08: line-contact solver and clamp-edge post-processing (fast tests; the study itself is not run here)."""

import math

import numpy as np
import pytest

from px2_twin.sims.draw_force.root import RootOption
from px2_twin.sims.string_opt.clamp_edge import (E2_LIMB, E_AL, LINERS, NU_AL, NU_LIMB, face_strains, oedometric,
                                                 tip_edge_table)
from px2_twin.sims.string_opt.contact_line import estar, hertz_line, solve_adaptive, solve_line_contact

ES = estar(E2_LIMB, NU_LIMB, E_AL, NU_AL)


@pytest.mark.parametrize("r", [1.0, 47.0, 163.0])
def test_solver_reproduces_hertz_line_contact(r):
    q = 30.5
    h = hertz_line(q, r, ES)
    res = solve_adaptive(lambda s: s**2 / (2 * r), 0.0, q, ES, n=480, window=3 * h["b"] + 0.05)
    assert res["p_max"] == pytest.approx(h["p0"], rel=2e-3)
    assert res["width"] / 2 == pytest.approx(h["b"], rel=0.03)
    assert res["q_check"] == pytest.approx(q, rel=1e-9)
    assert not res["edge_hit"]


def test_discretisation_converges_both_ways_on_an_asymmetric_profile():
    # R 100 crown on one side, R 1 blend on the other (the as-drawn retainer's front end), tangent at x = 0
    def gap(x):
        return np.where(x < 0, x**2 / 200.0, x**2 / 2.0)

    p = [solve_adaptive(gap, 0.0, 30.0, ES, n=n, window=2.0)["p_max"] for n in (120, 240, 480)]
    assert abs(p[2] - p[1]) / p[2] < 5e-3
    assert abs(p[1] - p[0]) / p[2] < 3e-2
    # the pressure lies between the two Hertz limits
    assert hertz_line(30.0, 100.0, ES)["p0"] < p[2] < hertz_line(30.0, 1.0, ES)["p0"]


def test_liner_spreads_the_load_and_keeps_it():
    x = np.linspace(-0.6, 0.6, 241)
    h = x**2 / 2.0
    bare = solve_line_contact(x, h, 30.0, ES)
    lc = LINERS["uhmw0.25"]["t"] / oedometric(LINERS["uhmw0.25"]["E"], LINERS["uhmw0.25"]["nu"])
    lined = solve_line_contact(x, h, 30.0, ES, liner_c=lc)
    assert lined["p_max"] < 0.5 * bare["p_max"]
    assert lined["width"] > 2 * bare["width"]
    assert lined["q_check"] == pytest.approx(30.0, rel=1e-9)


def test_tip_edge_pressure_falls_with_the_edge_radius():
    rows = tip_edge_table({"M_Nmm": 347.3, "V_N": 352.8})
    p = {r["case"]: r["p_edge_MPa"] for r in rows}
    seq = [r["p_edge_MPa"] for r in rows[:4]]  # sharp, R 0.5, R 1, R 2
    assert all(a > b for a, b in zip(seq, seq[1:]))
    assert p["edge R 1.0 + UHMW-PE 0.25 liner"] < p["edge R 1.0"]
    # statics: exit force = V/2 + M/2/L
    assert rows[0]["F_exit_N_per_limb"] == pytest.approx(352.8 / 2 + 347.3 / 2 / 20.0)


def test_face_strains_sign_and_membrane():
    s = np.linspace(-58, 22, 81)
    m = -1000.0 * np.clip(s + 40.0, 0, None)  # hogging moment growing toward the retainer
    prof = dict(s_eval=s, m_stat=m, ei=2 * 35000 * 191.2, ea=2 * 35000 * 95.7, p_comp=600.0)
    fs = face_strains(prof, 5.0)
    k = int(np.argmax(fs["bending"]))
    assert fs["tension"][k] > 0 > fs["compression"][k]
    em = -600.0 / prof["ea"] * 100
    assert fs["tension"][k] + fs["compression"][k] == pytest.approx(2 * em)


def test_profile_record_is_opt_in():
    assert RootOption().record_profile is False
    assert math.isfinite(oedometric(700.0, 0.45))


def test_tip_axial_needs_a_positive_stop():
    """Audit STR-08.1 F1: with a clearance fit the slot faces carry no axial force; the end wall does."""
    from px2_twin.sims.string_opt.clamp_edge import tip_axial

    a = tip_axial({"N_N": -733.2}, nl=2, flat_w=25.0)
    assert a["into_stop"] is True
    assert a["N_per_limb"] == pytest.approx(366.6)
    assert a["friction_grip_clearance_fit_N"] == 0.0
    # friction alone: 2 faces x mu x k x d/2 must equal the axial force
    for key, mu in (("mu 0.15", 0.15), ("mu 0.30", 0.30)):
        d = a["interference_needed_mm"][key]
        assert 2 * mu * a["wall_k_N_per_mm"] * d / 2 == pytest.approx(366.6)
    assert a["interference_needed_mm"]["mu 0.15"] > 0.2  # not a fit anyone can hold on a 2 mm wall
    assert a["end_face_p_MPa"] == pytest.approx(366.6 / (25.0 * 4.0))
    assert a["end_wall_margin"] > 10


def test_pick_cases_cover_the_crown_range_and_the_cushion():
    from px2_twin.sims.string_opt.clamp_edge import BUILDS, cases, geometries

    cs = cases("pick")
    ids = {c["id"] for c in cs}
    assert all(c["build"] == "pick" for c in cs)
    assert {"asis_E35", "R80_E35", "R60_E35", "R50_E35", "R40_E35", "R40_tpu100w5_E40", "R40_refine2_E35"} <= ids
    assert all(c["geo"] in geometries() for c in cs)
    assert BUILDS["pick"]["flat_w"] == 25.0 and BUILDS["pick"]["preset"] == "str03_pick_camD_30x5"
    # the frozen study's case list is unchanged (no build key: Run 1's cache and JSON stay valid)
    assert len(cases()) == 16 and all("build" not in c for c in cases())
