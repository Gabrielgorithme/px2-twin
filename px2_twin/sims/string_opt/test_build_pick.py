"""STR-03: build pick on cam D. Fast checks only (the solves are in build_pick.run, about 6 min)."""

from __future__ import annotations

import json
import math

import pytest

from px2_twin.core.engine import load_preset
from px2_twin.sims.string_opt import build_pick as bp


def _metrics():
    if not bp.METRICS.exists():
        pytest.skip("build_pick_metrics.json not generated")
    return json.loads(bp.METRICS.read_text(encoding="utf-8"))


def test_eye_loop_today_matches_the_cad_string_body():
    # today's primary: 2 x (164.81 + 19.43) + 2 R6.45 eyes, against the CAD body's 461 mm (volume / area, BAL-01)
    today = 2 * (bp.LOAD_SKETCH_TODAY + bp.PRIM_FIXED_TO_THROAT_TODAY) + 2 * bp.eye_loop(bp.PRIM_POST_R_TODAY)
    assert abs(today - 461.0) / 461.0 < 0.01
    # a post of zero radius: two legs of the throat distance
    assert bp.eye_loop(1e-9) == pytest.approx(2 * bp.EYE_THROAT_MM, abs=1e-6)
    assert bp.eye_loop(4.0) == pytest.approx(2 * math.sqrt(128) + 4.0 * (2 * math.pi - 2 * math.acos(1 / 3)))


@pytest.mark.parametrize("key", list(bp.BUILDS))
def test_presets_hold_the_sized_build_and_nothing_else(key):
    b = bp.BUILDS[key]
    m = _metrics()["builds"][key]
    d, base = load_preset(b["preset"]), load_preset(bp.BASE_PRESET)
    ls = d.limbs_strings
    assert (ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode, ls.delta_Ls_mm) == (b["width"], 5.0, "stadium", 0.0)
    assert ls.delta_Lp_mm == pytest.approx(m["row"]["dLp"], abs=1e-4)
    # TWIN-CHK item 2: the one other difference allowed is the lock's strain limit, applied by build_pick itself
    a, c = bp.apply_lock_strain_limit(base.model_dump()), d.model_dump()
    for k in a:
        if k not in ("limbs_strings", "name", "description"):
            assert a[k] == c[k], k
    for k in ("limbs_per_cam", "E_GPa", "secondary_post_B"):
        assert getattr(ls, k) == getattr(base.limbs_strings, k)


@pytest.mark.parametrize("key", list(bp.BUILDS))
def test_build_holds_the_hard_limits(key):
    b = _metrics()["builds"][key]
    r = b["row"]
    assert r["valid"] and abs(r["strain_total_full"] - 0.77) < 3e-4
    e40 = b["at_E"]["40"]
    for k in ("peak_full_nut_kink_N", "latched_on_nut_N", "full_on_hooks_N", "rear_stop_on_hooks_N"):
        assert e40[k] <= 600.0, k
    assert b["at_E"]["35"]["latched_on_nut_N"] <= 517.0
    assert e40["hand_hooks_outer_N"] <= 120.0
    # the two-support root strains less than the rigid clamp the strings are sized on
    for x in b["roots"]:
        assert x["strain_total_full"] < r["strain_total_full"]
        assert abs(x["W_minus_dU"]) < 0.010


def test_pick_reproduces_str14_row():
    rep = _metrics()["builds"]["pick"]["reproduces_str14"]
    # size_strain stops at |strain - 0.77| < 2e-4 %; at 0.0075 % per mm of primary that is +-0.027 mm of dLp
    assert abs(rep["dLp"]) < 0.03 and abs(rep["dU_J"]) < 0.01 and abs(rep["peak_N"]) < 0.5 and abs(rep["hand_N"]) < 0.5
