"""px2_twin.cad_outline: outlines from a CAD export and the 0.05 mm match test (pure, no SolidWorks)."""
import math

import numpy as np
import pytest

from px2_twin import cad_outline as co

SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]


def _export(loop, plane="-5.25"):
    edges = [[loop[i], loop[(i + 1) % len(loop)]] for i in range(len(loop))]   # repeated joints like CAD-D3 files
    return {"faces": {plane: [{"outer": True, "edges": edges}, {"outer": False, "edges": [[[4, 4], [5, 4], [5, 5]]]}]}}


def test_outline_from_faces_joins_edges_and_drops_repeats():
    pts = co.outline_from_faces(_export(SQUARE), plane=-5.25)
    assert pts.tolist() == [[0, 0], [10, 0], [10, 10], [0, 10]]
    assert co.outline_from_faces(_export(SQUARE), outer=False).shape == (3, 2)
    with pytest.raises(ValueError):
        co.outline_from_faces(_export(SQUARE), plane=3.0)


def test_same_outline_passes_after_frame_transform():
    cad = co.transform(co.outline_from_faces(_export(SQUARE)), rot_deg=30, offset=(-200, 5), mirror_x=True)
    sim = co.transform(np.array(SQUARE, float)[::-1], rot_deg=30, offset=(-200, 5), mirror_x=True)  # other direction
    r = co.assert_outline_matches(sim, cad)
    assert r["max"] < 1e-9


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
