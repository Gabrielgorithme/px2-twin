"""STR-MODEL: px2_twin.core.string_model reads STR-SIZE's sized cords into the twin (fast, no solve)."""

import math

import numpy as np

from px2_twin.core import string_model as sm
from px2_twin.twin.build import STRING_MODEL_PARTS, load_definition, string_model


def test_offsets_from_string_spec():
    m = sm.model()
    assert abs(m["primary_delta_mm"] - (1.5 - 1.336)) < 1e-12
    assert abs(m["cable_delta_mm"] - (1.5 - 1.121)) < 1e-12
    assert m["nock_kink"] == (0.0, 1.25 + 1.336)
    assert abs(m["carriage_hx_shift_mm"] - 0.164 * math.cos(math.radians(10.18))) < 1e-9
    assert m["ea_kN"] == 222.5 and m["ea_range_kN"] == [158.9, 270.2]
    ld = m["linear_density_g_per_m"]
    assert 2.221 < ld["primary"] < 5.821 and ld["cable"] == 3.11


def test_tracks_are_continuous_and_deeper():
    from px2_twin.sims.string_opt.build_pick import cam_polylines_d

    (p1, _, _), (p2, _, _) = sm.cam_d_polylines(0.025)
    (q1, _, _), (q2, _, _) = cam_polylines_d(0.025)
    for p in (p1, p2):
        assert np.hypot(*np.diff(p, axis=0).T).max() < 0.03  # no gap where a line meets its arc
    assert abs(np.hypot(*p2.T).mean() - 10.621) < 1e-9  # STR-SIZE R11 effective radius
    assert abs(np.hypot(*q2.T).mean() - 11.0) < 1e-9


def test_builds():
    assert string_model(load_definition("p2_pick")) is None
    d = load_definition("p2_sized")
    assert string_model(d)["parts"] == list(STRING_MODEL_PARTS)
    assert d["ea_kN"]["value"] == 222.5 and d["string_seat"]["shot_nut"] == "seat"
