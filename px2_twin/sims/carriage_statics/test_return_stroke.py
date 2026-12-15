"""TOY-TAB: carriage statics in three friction senses (return_stroke.solve_point_sense).

Model against model, computed here: the pulling sense is _solve_point bit for bit; the frictionless lever torque is
the string force times d(rear-pin x)/d(lever angle) (virtual work: the slot normal forces do no work on a carriage
that moves along x); pulling and returning bracket the frictionless value."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.schema import DesignSpec
from px2_twin.sims.carriage_statics.return_stroke import solve_point_sense
from px2_twin.sims.carriage_statics.sim import _solve_point


@pytest.fixture(scope="module")
def design() -> DesignSpec:
    from px2_twin.twin.build import build_design, load_definition

    return build_design(load_definition("p2_sized"))


XS = np.linspace(-183.52, -39.0, 97)
FS = (0.0, 0.3, 5.0, 120.0, 399.0)


def test_pull_sense_is_solve_point_bit_for_bit(design):
    for x in XS:
        for F in FS:
            a, b = _solve_point(design, float(x), F), solve_point_sense(design, float(x), F, 1.0)
            for k in ("C", "N1", "N2", "hand", "J", "lever_deg", "u", "jam"):
                assert a[k] == b[k], (x, F, k)


def test_frictionless_torque_is_virtual_work(design):
    lv = design.lever
    for x in XS[1:-1]:
        F = 250.0
        r0 = solve_point_sense(design, float(x), F, 0.0)
        e = 1e-5
        th = [math.radians(solve_point_sense(design, float(x) + s * e, F, 0.0)["lever_deg"]) for s in (-1, 1)]
        dx_dth = abs(2 * e / (th[1] - th[0]))
        assert r0["tau_Nmm"] == pytest.approx(F * dx_dth, rel=1e-6), x
        assert r0["hand_signed_N"] == pytest.approx(r0["tau_Nmm"] / lv.grip_radius_mm, rel=1e-15)


def test_pull_and_return_bracket_frictionless(design):
    for x in XS:
        for F in FS[2:]:
            p, z, r = (solve_point_sense(design, float(x), F, s) for s in (1.0, 0.0, -1.0))
            assert p["converged"] and z["converged"] and r["converged"]
            assert p["tau_Nmm"] >= z["tau_Nmm"] - 1e-9 >= r["tau_Nmm"] - 2e-9, (x, F)
            assert p["tau_Nmm"] > r["tau_Nmm"]
            assert p["hand_signed_N"] == pytest.approx(p["hand"], rel=1e-15)


def test_no_load_no_force(design):
    for s in (1.0, -1.0, 0.0):
        r = solve_point_sense(design, -100.0, 0.0, s)
        assert r["C"] == r["N1"] == r["N2"] == r["tau_Nmm"] == 0.0
