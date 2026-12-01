"""STR-06: the ripped_one_edge section in draw_force, and the label of the brace-tension checks."""

from __future__ import annotations

import math

import pytest
from scipy.integrate import quad

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.core.sections import limb_second_moment
from px2_twin.sims.draw_force.sim import SIM, _compute_A, _compute_I

CASES = [(20.0, 5.0), (12.0, 5.0), (22.5, 5.0), (20.0, 6.0), (18.0, 4.0), (3.0, 5.0)]


def _width_at(z: float, w: float, t: float) -> float:
    """Width of the ripped strip at height z from mid-thickness: square flat (w - t/2) plus the
    chord of the one remaining half-round end, sqrt(r^2 - z^2)."""
    r = t / 2.0
    return (w - r) + math.sqrt(max(0.0, r * r - z * z))


def _integrated(w: float, t: float) -> tuple[float, float, float]:
    """Area, first moment about mid-thickness and I by adaptive quadrature over the thickness (strip
    integration, independent of the closed form and of core's Green's-theorem test)."""
    r = t / 2.0
    a = quad(lambda z: _width_at(z, w, t), -r, r, epsabs=1e-12, epsrel=1e-12, limit=200)[0]
    q = quad(lambda z: z * _width_at(z, w, t), -r, r, epsabs=1e-12, epsrel=1e-12, limit=200)[0]
    i = quad(lambda z: z * z * _width_at(z, w, t), -r, r, epsabs=1e-12, epsrel=1e-12, limit=200)[0]
    return a, q, i


@pytest.mark.parametrize("w,t", CASES)
def test_ripped_I_closed_form(w, t):
    closed = (w - t / 2.0) * t**3 / 12.0 + math.pi * t**4 / 128.0
    assert _compute_I(w, t, "ripped_one_edge") == pytest.approx(closed, rel=1e-14)
    # mean of stadium (two round ends) and rectangular (none), same overall width; the stadium mode is
    # only a real stadium for w >= t
    if w < t:
        return
    mean = 0.5 * (_compute_I(w, t, "stadium") + _compute_I(w, t, "rectangular"))
    assert _compute_I(w, t, "ripped_one_edge") == pytest.approx(mean, rel=1e-12)


@pytest.mark.parametrize("w,t", CASES)
def test_ripped_I_and_A_against_integration(w, t):
    a, q, i = _integrated(w, t)
    assert abs(q) < 1e-10  # symmetric about mid-thickness: the bending axis is the centroid
    assert _compute_I(w, t, "ripped_one_edge") == pytest.approx(i, rel=1e-9)
    assert _compute_A(w, t, "ripped_one_edge") == pytest.approx(a, rel=1e-9)


def test_ripped_values_and_core_identity():
    assert _compute_I(20.0, 5.0, "ripped_one_edge") == pytest.approx(197.6315, abs=1e-4)
    # t 6: core's t/2 form (overall width w), not the w - 2.5 form of baseline.md 6.1 before STR-06
    assert _compute_I(20.0, 6.0, "ripped_one_edge") == pytest.approx(337.8086, abs=1e-4)
    for mode in ("scaled_25mm", "stadium", "rectangular", "ripped_one_edge"):
        for w, t in CASES:
            assert _compute_I(w, t, mode) == limb_second_moment(w, t, mode)


def test_ripped_out_of_range_raises():
    with pytest.raises(ValueError):
        _compute_I(23.0, 5.0, "ripped_one_edge")  # cuts into the far end of the 25 mm stock
    with pytest.raises(ValueError):
        _compute_I(2.0, 5.0, "ripped_one_edge")


def _design(mode: str, e_gpa: float = 35.0, e_prov: str = "assumed"):
    d = load_preset("frozen_2026_11_29")
    ls = d.limbs_strings.model_copy(update={"section_mode": mode, "E_GPa": e_gpa, "E_provenance": e_prov})
    return d.model_copy(update={"limbs_strings": ls})


def test_draw_force_ripped_scales_with_I():
    """Same geometry, other section: positions and strain identical, every force times I ratio."""
    cad = load_snapshot()
    ref, _ = SIM.run(_design("scaled_25mm"), cad, {})
    rip, checks = SIM.run(_design("ripped_one_edge"), cad, {})
    k = _compute_I(20.0, 5.0, "ripped_one_edge") / _compute_I(20.0, 5.0, "scaled_25mm")
    assert rip.peak_hook_N == pytest.approx(ref.peak_hook_N * k, rel=1e-6)
    assert rip.stored_energy_J == pytest.approx(ref.stored_energy_J * k, rel=1e-6)
    assert rip.brace.Tp_N == pytest.approx(ref.brace.Tp_N * k, rel=1e-6)
    assert rip.peak_strain_pct == pytest.approx(ref.peak_strain_pct, rel=1e-6)
    assert rip.stroke_mm == pytest.approx(ref.stroke_mm, abs=1e-6)
    assert rip.EI_2limbs_Nmm2 == pytest.approx(2 * 35000.0 * 197.631475, rel=1e-6)
    assert all(c.status == "PASS" for c in checks)


def test_brace_tension_checks_are_simulated_whatever_E_provenance():
    """A computed force is a simulation (SUP 2026-12-01 06:55, audit CORE-03.1 O4)."""
    cad = load_snapshot()
    _, c_assumed = SIM.run(_design("scaled_25mm", e_prov="assumed"), cad, {})
    _, c_measured = SIM.run(_design("scaled_25mm", e_prov="measured"), cad, {})
    la = {c.id: c for c in c_assumed}
    lm = {c.id: c for c in c_measured}
    for cid in ("draw_brace_tension", "draw_brace_cable_tension"):
        assert la[cid].validation_level == "simulated"
        assert lm[cid].validation_level == "simulated"
        assert (la[cid].value, la[cid].status, la[cid].limit) == (lm[cid].value, lm[cid].status, lm[cid].limit)
    assert "measured" in lm["draw_brace_tension"].note  # E's provenance stays visible in the note
