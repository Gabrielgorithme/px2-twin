"""Limb section modes, including 'ripped_one_edge' (CORE-08).

The closed form in px2_twin/core/sections.py is checked against a direct
numerical integration over the section outline (Green's theorem on a finely
discretised polygon), which shares no algebra with the closed form.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from pydantic import ValidationError

from px2_twin.core.engine import load_preset
from px2_twin.core.schema import LimbsStringsSpec
from px2_twin.core.sections import SECTION_MODES, limb_second_moment, ripped_one_edge_I


def _ripped_outline(w: float, t: float, n_arc: int = 20000) -> np.ndarray:
    """Counter-clockwise outline: sawn edge at x=0, flat to x=w-r, half-round end centred at (w-r, 0)."""
    r = t / 2.0
    xc = w - r
    ang = np.linspace(-math.pi / 2, math.pi / 2, n_arc)
    arc = np.column_stack([xc + r * np.cos(ang), r * np.sin(ang)])
    pts = [(0.0, -r)]
    if xc > 0:
        pts.append((xc, -r))
    pts = np.vstack([np.array(pts), arc[1:-1], np.array([[xc, r]] + ([[0.0, r]] if xc > 0 else []))])
    return pts


def _polygon_props(p: np.ndarray):
    """Area, centroid, and second moments about the centroid (Green's theorem)."""
    x, y = p[:, 0], p[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    a = cr.sum() / 2.0
    cx = ((x + x1) * cr).sum() / (6.0 * a)
    cy = ((y + y1) * cr).sum() / (6.0 * a)
    ixx = ((y * y + y * y1 + y1 * y1) * cr).sum() / 12.0  # about x axis (y = 0)
    ixy = ((x * y1 + 2 * x * y + 2 * x1 * y1 + x1 * y) * cr).sum() / 24.0
    ixx_c = ixx - a * cy * cy
    ixy_c = ixy - a * cx * cy
    return a, cx, cy, ixx_c, ixy_c


def test_ripped_one_edge_headline_value_and_str_formula():
    # STR (docs/strings/baseline.md 6.1, task/STR-01): I = (w-2.5)*t^3/12 + pi*t^4/128 = 197.6 at w 20, t 5
    i = limb_second_moment(20.0, 5.0, "ripped_one_edge")
    assert math.isclose(i, 197.6, abs_tol=0.05)
    for w in (5.0, 12.0, 15.0, 18.0, 20.0, 22.5):
        str_i = (w - 2.5) * 5.0**3 / 12.0 + math.pi * 5.0**4 / 128.0
        assert math.isclose(ripped_one_edge_I(w, 5.0), str_i, rel_tol=1e-12)


@pytest.mark.parametrize("w,t", [(20.0, 5.0), (15.0, 5.0), (22.5, 5.0), (2.5, 5.0), (20.0, 6.0), (18.0, 4.0)])
def test_ripped_one_edge_matches_numerical_integration(w, t):
    a, cx, cy, ixx_c, ixy_c = _polygon_props(_ripped_outline(w, t))
    assert math.isclose(a, (w - t / 2) * t + math.pi * t * t / 8, rel_tol=1e-6)
    # symmetric about mid-thickness: bending axis unmoved, no coupling into the width direction
    assert abs(cy) < 1e-9
    assert abs(ixy_c) < 1e-6
    assert math.isclose(ixx_c, ripped_one_edge_I(w, t), rel_tol=1e-6)


def test_ripped_one_edge_is_mean_of_stadium_and_rectangle():
    for w, t in [(20.0, 5.0), (16.0, 5.0), (20.0, 6.0)]:
        st = limb_second_moment(w, t, "stadium")
        rc = limb_second_moment(w, t, "rectangular")
        rp = limb_second_moment(w, t, "ripped_one_edge")
        assert st < rp < rc
        assert math.isclose(rp, 0.5 * (st + rc), rel_tol=1e-12)


def test_ripped_one_edge_numbers_against_other_modes_at_20x5():
    vals = {m: limb_second_moment(20.0, 5.0, m) for m in SECTION_MODES}
    assert math.isclose(vals["scaled_25mm"], 191.2, abs_tol=0.05)
    assert math.isclose(vals["stadium"], 186.9, abs_tol=0.05)
    assert math.isclose(vals["ripped_one_edge"], 197.6, abs_tol=0.05)
    assert math.isclose(vals["rectangular"], 208.3, abs_tol=0.05)


def test_ripped_one_edge_differs_from_str_form_off_5mm():
    # at t 6 the STR form keeps the flat at w-2.5 with an R3 end: overall width 20.5, not 20
    w, t = 20.0, 6.0
    str_i = (w - 2.5) * t**3 / 12.0 + math.pi * t**4 / 128.0
    assert math.isclose(ripped_one_edge_I(w, t), 337.81, abs_tol=0.01)
    assert math.isclose(str_i, 346.81, abs_tol=0.01)


def test_ripped_one_edge_range():
    with pytest.raises(ValueError):
        ripped_one_edge_I(2.4, 5.0)
    with pytest.raises(ValueError):
        ripped_one_edge_I(22.6, 5.0)
    ripped_one_edge_I(2.5, 5.0)
    ripped_one_edge_I(22.5, 5.0)
    with pytest.raises(ValueError):
        limb_second_moment(20.0, 5.0, "nope")


def test_existing_modes_bit_identical_to_draw_force():
    from px2_twin.sims.draw_force.sim import _compute_I

    for mode in ("scaled_25mm", "stadium", "rectangular"):
        for w in (15.0, 18.0, 20.0, 22.0, 25.0, 30.0):
            for t in (4.0, 5.0, 6.0):
                assert limb_second_moment(w, t, mode) == _compute_I(w, t, mode)


def test_schema_accepts_new_mode_and_keeps_default():
    # LIMB-CLEAN (12-10, acceptance: "Schema defaults ... no longer describe the old limb"): the default is the
    # build's stadium; it was scaled_25mm, and CORE-08 adding ripped_one_edge still leaves it untouched.
    assert LimbsStringsSpec().section_mode == "stadium"
    assert LimbsStringsSpec(section_mode="ripped_one_edge").section_mode == "ripped_one_edge"
    with pytest.raises(ValidationError):
        LimbsStringsSpec(section_mode="ripped_two_edges")


@pytest.mark.parametrize("name", ["frozen_2026_11_29", "frozen_cad_nut_z16", "cad_baseline"])
def test_frozen_presets_keep_scaled_mode(name):
    assert load_preset(name).limbs_strings.section_mode == "scaled_25mm"
