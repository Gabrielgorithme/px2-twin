"""DRAW-STRETCH: the stretching-strings option (px2_twin.sims.draw_force.stretch)."""

from __future__ import annotations

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.schema import DrawForceOutput
from px2_twin.sims.draw_force.sim import SIM, _build_cam_polylines, _primary_wrap, _secondary_wrap
from px2_twin.sims.draw_force.stretch import StretchedDrawForceOutput, StringStretch

EA = 170e3


@pytest.fixture(scope="module")
def runs():
    d, cad = load_preset("frozen_2026_11_29"), load_snapshot()
    solve = lambda st: SIM.solve_at_string_x(d, cad, [-183.0], stretch=st)  # noqa: E731
    return dict(design=d, cad=cad, off=SIM.solve_at_string_x(d, cad, [-183.0]), on=solve(StringStretch(EA)),
                stiff=solve(StringStretch(1e12)), slack=solve(StringStretch(EA, lengths_at="slack")),
                off_again=solve(None))


def _hooks(out):
    return np.array([p.hook_N for p in out.points + out.hook_points + out.overtravel_points])


def test_off_is_the_plain_output_and_the_memo_keeps_the_option_apart(runs):
    off, again = runs["off"][0], runs["off_again"][0]
    assert type(off) is DrawForceOutput and "string_stretch" not in off.model_dump()
    assert off.model_dump_json() == again.model_dump_json()  # after stretched solves of the same design
    raw, _, _, _ = SIM._solve_raw(runs["design"], runs["cad"], [-183.0])
    assert raw.model_dump_json() == off.model_dump_json()
    assert type(runs["on"][0]) is StretchedDrawForceOutput


def test_very_stiff_strings_give_the_fixed_length_curve(runs):
    off, stiff = runs["off"][0], runs["stiff"][0]
    assert np.abs(_hooks(off) - _hooks(stiff)).max() < 1e-3
    assert abs(off.stored_energy_J - stiff.stored_energy_J) < 1e-4


def test_brace_is_kept_and_the_draw_is_softer(runs):
    (off, (p0,)), (on, (p1,)), (slack, (p2,)) = runs["off"], runs["on"], runs["slack"]
    assert on.brace.Tp_N == pytest.approx(off.brace.Tp_N, abs=1e-3)
    assert slack.brace.Tp_N < off.brace.Tp_N  # lengths true with no load: longer strings at brace
    assert p2.hook_N < p1.hook_N < p0.hook_N
    assert on.points[-1].strain_pct < off.points[-1].strain_pct


@pytest.mark.parametrize("case", ["on", "slack"])
def test_every_string_is_as_long_as_its_tension_says(runs, case):
    """The lengths measured again on the solved poses, against L0 (1 + (T - T0) / EA)."""
    out, d, cad = runs[case][0], runs["design"], runs["cad"]
    prim, cab = _build_cam_polylines(cad.cam, step=d.solver.cam_polyline_step_mm)
    s, post = out.string_stretch, np.array(d.limbs_strings.secondary_post_B, float)
    for p in out.points[5::60] + out.hook_points[-1:] + out.overtravel_points[-1:]:
        axle = np.array(p.axle_xy)
        lp = _primary_wrap(*prim, p.kink_y_B, p.kink_r_mm, axle, p.phi_deg, p.pin_x_B)["L"]
        ls = _secondary_wrap(*cab, post, axle, p.phi_deg)["L"]
        assert lp == pytest.approx(out.Lp_mm * (1 + (p.Tp_N - s.Tp0_N) / EA), abs=1e-4)
        assert ls == pytest.approx(out.Ls_mm * (1 + (p.Ts_N - s.Ts0_N) / EA), abs=1e-4)


def test_hand_work_is_limb_plus_string_energy(runs):
    on = runs["on"][0]
    strings = on.string_stretch.energy_J(on.points[-1].Tp_N, on.points[-1].Ts_N) - on.string_stretch.energy_J(
        on.brace.Tp_N, on.brace.Ts_N)
    assert strings > 0.1
    # the same closure as with fixed lengths; without the strings' part it would miss by `strings`
    assert on.work_energy_diff_J < runs["off"][0].work_energy_diff_J + 0.005


def test_bad_inputs_are_refused():
    for kw in (dict(ea_primary_N=0.0), dict(ea_primary_N=EA, ea_cable_N=-1.0), dict(ea_primary_N=float("inf")),
               dict(ea_primary_N=EA, lengths_at="loose")):
        with pytest.raises(ValueError):
            StringStretch(**kw)
