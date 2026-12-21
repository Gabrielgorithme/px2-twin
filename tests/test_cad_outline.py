"""px2_twin.cad_outline: outlines from a CAD export and the 0.05 mm match test (pure, no SolidWorks)."""
import math

import numpy as np
import pytest

from px2_twin import cad_outline as co

SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]


def _box(x0, x1, z0, z1, y0=-1.0, y1=1.0):
    v = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    f = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
                  [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    return v, f


def test_projection_along_y_gives_the_xz_outline():
    v, f = _box(0, 10, 0, 10)
    out = co.outline_of(co._project_y(v, f))
    assert co.assert_outline_matches(out, SQUARE)["max"] < 1e-9


def test_same_outline_passes_after_frame_transform():
    cad = co.transform(np.array(SQUARE, float), rot_deg=30, offset=(-200, 5), mirror_x=True)
    sim = co.transform(np.array(SQUARE, float)[::-1], rot_deg=30, offset=(-200, 5), mirror_x=True)  # other direction
    assert co.assert_outline_matches(sim, cad)["max"] < 1e-9


def test_same_number_as_the_latch_route():
    """cad_contact (TRIG-INSERT) and this module measure the same distance: one tool, one meaning of 0.05 mm."""
    from px2_twin.sims.latch_contact import cad_contact as cc
    sim = [[0, 0], [10, 0], [10.04, 10], [0, 10]]
    assert co.outline_deviation(sim, SQUARE, step=1e-3)["max"] == pytest.approx(cc.outline_deviation(sim, SQUARE),
                                                                                  abs=1e-3)


def test_transform_rotation_is_counter_clockwise():
    assert np.allclose(co.transform([[1, 0]], rot_deg=90), [[0, 1]])


def test_an_offset_of_0p8_mm_fails_and_names_the_spot():
    sim = np.array([[0, 0], [10, 0], [10.8, 10], [0, 10]], float)      # one corner 0.8 mm out (the TRIG-INSERT case)
    with pytest.raises(AssertionError, match=r"from the CAD .*tolerance 0.05"):
        co.assert_outline_matches(sim, SQUARE, what="trigger contact outline")


def test_a_feature_missing_from_the_sim_fails_both_ways_check():
    notch = [[0, 0], [4.9, 0], [5, -1], [5.1, 0], [10, 0], [10, 10], [0, 10]]   # CAD has a thin 1 mm tooth
    r = co.outline_deviation(SQUARE, notch)
    assert r["sim_to_cad"]["max"] < 0.1 and r["cad_to_sim"]["max"] == pytest.approx(1.0)
    with pytest.raises(AssertionError, match="missing from the sim"):
        co.assert_outline_matches(SQUARE, notch)


def test_region_limits_the_check_to_the_contact_zone():
    sim = np.array([[0, 0], [10, 0], [10, 10], [0, 10.5]], float)       # off by up to 0.5 mm near (0, 10) only
    co.assert_outline_matches(sim, SQUARE, region=((5, -1), (11, 6)))   # the zone that matters is clean
    with pytest.raises(AssertionError):
        co.assert_outline_matches(sim, SQUARE)


def test_within_tolerance_passes():
    t = np.linspace(0, 2 * math.pi, 400, endpoint=False)
    cad = np.c_[5 * np.cos(t), 5 * np.sin(t)]
    sim = np.c_[5.03 * np.cos(t), 5.03 * np.sin(t)]
    assert co.assert_outline_matches(sim, cad)["max"] == pytest.approx(0.03, abs=2e-3)
