"""STR-SEAT: the one seat function (px2_twin.core.string_seat) reads the CAD and STR-SIZE, maps phases to seats, and the
build hands its seats to draw_force. No sim is run here (fast); the sims' use is covered by px2_twin/twin tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from px2_twin.core import string_seat as SS

REPO = Path(__file__).resolve().parents[1]


def test_seats_from_cad_and_string_spec():
    spec = json.loads((REPO / "data" / "string_spec.json").read_text(encoding="utf-8"))
    run = next(r for r in spec["runs"] if "primary" in r["id"].lower())
    hooks = json.loads((REPO / "data" / "cad_snapshots" / "2026-12-01_cam_grooves_hooks.json").read_text(encoding="utf-8"))
    sl, nut = SS.seat("sliders"), SS.seat("nut")
    assert sl.edge_y_B == hooks["hooks"]["plates"]["PlateSliderV3-4 (+y)"]["outer_face_y"] == 10.0
    assert sl.edge_r_mm == 0.0 and sl.width_mm == 20.0
    assert nut.edge_y_B == SS.NUT_FACE_Y == 3.3125 and nut.edge_r_mm == 0.5
    assert SS.NUT_WIDTH_BAND[0] <= nut.width_mm <= SS.NUT_WIDTH_BAND[1]
    for s in (sl, nut):
        off = run["centreline_offset_mm"][SS.SPEC_KEY[s.name]]
        assert s.offset_mm == off
        assert s.kink_y_B == pytest.approx(s.edge_y_B - s.edge_r_mm)
        assert s.kink_r_mm == pytest.approx(s.edge_r_mm + off)
    assert sl.kink == (10.0, pytest.approx(1.336)) and nut.kink == (2.8125, pytest.approx(1.836))


def test_seat_by_phase_and_holder():
    assert SS.seat_for("draw").name == "sliders"
    assert SS.seat_for("latch", "carriage").name == "sliders"
    assert SS.seat_for("latch", "nut").name == "nut"
    assert SS.seat_for("stow").name == "nut" and SS.seat_for("trigger_pull").name == "nut"
    for ph in ("return", "catch", "launch", "after_shot"):
        assert SS.seat_for(ph) is None
    assert SS.seat_for("release", "free") is None and SS.seat_for("catch", "brace") is None
    assert SS.seat_at_rear_pin(-170.0, False, -183.52).name == "sliders"
    assert SS.seat_at_rear_pin(-170.0, True, -183.52).name == "nut"
    with pytest.raises(ValueError):
        SS.seat_at_rear_pin(-184.0, False, -183.52)


def test_width_is_a_parameter():
    """CAR-W: a narrower carriage seat drops in without remodelling."""
    n = SS.narrow_carriage_seat()
    assert n.name == "sliders" and n.edge_y_B == pytest.approx(3.8125) and n.width_mm == pytest.approx(7.625)
    assert n.kink == (pytest.approx(3.3125), pytest.approx(0.5 + 1.336))
    w = SS.seat("sliders", edge_y_B=6.0)
    assert w.kink_y_B == 6.0 and w.kink_r_mm == pytest.approx(1.336) and SS.seat("sliders").edge_y_B == 10.0
    with pytest.raises(ValueError):
        SS.seat("sliders", edge_y_B=0.4, edge_r_mm=0.5)


def test_builds_use_the_seat_function():
    from px2_twin.twin.build import load_definition, string_seats

    pick, strbal = string_seats(load_definition("p2_pick")), string_seats(load_definition("p2_pick_strbal"))
    # STR-SEAT decision 12: both shots keep BAL-04's nut kink (TWIN-1C: p2_pick differs from strbal only in the cam)
    assert pick["shot_nut"] == "nut_kink_y" and strbal["shot_nut"] == "nut_kink_y"
    for s in (pick, strbal):
        assert s["nut"] == SS.seat("nut") and s["sliders"] == SS.seat("sliders")
