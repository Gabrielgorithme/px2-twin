"""TWIN-UI2: the strings' one reader (placeholder and file), its route, the sliders' CAD cut, and the page wiring.

Static checks only (no browser): the drawing itself is checked by the viewer self-tests in this folder and by the
before/after pictures in docs/handoffs/TWIN-UI2.md.
"""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from px2_twin.api.server import app
from px2_twin.twin.string_spec import PLACEHOLDER_D_MM, SPEC_PATH, string_spec

HERE = Path(__file__).resolve().parent
OUTLINES = HERE / "twin" / "slider_outlines_px2_2026-12-04.json"


def test_string_spec_placeholder_is_marked(tmp_path):
    s = string_spec(tmp_path / "absent.json")
    assert s["placeholder"] is True and "placeholder" in s["source"]
    for role in ("string_primary", "cable_secondary"):
        r = s["runs"][role]
        assert r["placeholder"] is True and r["d_mm"] == PLACEHOLDER_D_MM == 2.0 and r["offset_mm"] == 1.0


def test_string_spec_reads_str_size_file(tmp_path):
    f = tmp_path / "string_spec.json"
    f.write_text(json.dumps({"runs": [
        {"id": "primary_string", "d_bare_mm": 2.2, "d_served_mm": {"centre": 2.9, "ends": 2.6}, "centreline_offset_mm": {"nut_seat": 1.45, "cam_groove": 1.3}},
        {"id": "cable_left", "d_bare_mm": 2.4, "centreline_offset_mm": {}},
    ]}), encoding="utf-8")
    s = string_spec(f)
    assert s["placeholder"] is False
    p, c = s["runs"]["string_primary"], s["runs"]["cable_secondary"]
    assert p["d_mm"] == 2.2 and p["offset_mm"] == 1.45 and p["d_served_mm"]["centre"] == 2.9 and p["placeholder"] is False
    assert c["d_mm"] == 2.4 and c["offset_mm"] == 1.2  # no seat named: half the diameter


def test_string_spec_route_matches_reader():
    r = TestClient(app).get("/api/twin/string_spec")
    assert r.status_code == 200
    assert r.json() == json.loads(json.dumps(string_spec()))
    if not SPEC_PATH.exists():
        assert r.json()["placeholder"] is True


def test_slider_outlines_are_the_cad_oblongs():
    d = json.loads(OUTLINES.read_text(encoding="utf-8"))
    assert d["provenance"] == "from CAD (mesh section)"
    f, r = d["sliders"]["front_pin"], d["sliders"]["rear_pin"]
    # front: Ø3 bore, flat 3.0 x across flats 4.1, centred on the pin (the preset's slider)
    assert abs(f["bore_d_mm"] - 3.0) < 0.05 and abs(f["across_flats_mm"] - 4.1) < 0.05 and abs(f["length_mm"] - 7.1) < 0.05
    assert abs(f["ahead_mm"] - f["behind_mm"]) < 0.1
    # rear (CAD-C): Ø5 bore, across flats 6.1, flat 3.0, arc centres 0.5 behind / 2.5 ahead of the pin
    assert abs(r["bore_d_mm"] - 5.0) < 0.05 and abs(r["across_flats_mm"] - 6.1) < 0.05
    assert abs(r["behind_mm"] - (0.5 + 3.05)) < 0.06 and abs(r["ahead_mm"] - (2.5 + 3.05)) < 0.06
    # not a rectangle: the outline has rounded ends (points between the flats and the tips)
    assert len(r["outline_uv"]) > 30 and len(f["outline_uv"]) > 30
    # as-built rear slot 6.2 (CAD-C); at the rear stop (pin B x -183.52) the slider's tail sits on the slot end
    s = d["slots"]["rear_mid"]
    assert abs(s["width_mm"] - 6.2) < 0.02
    assert abs((-183.52 - r["behind_mm"]) - s["rear_extremity_x_B"]) < 0.06


def test_page_reads_strings_and_outlines_through_one_place():
    anim = (HERE / "animate.js").read_text(encoding="utf-8")
    view = (HERE / "viewer.js").read_text(encoding="utf-8")
    ws = (HERE / "ws" / "workstation.js").read_text(encoding="utf-8")
    assert "export function stringRun(" in anim and "/api/twin/string_spec" in view
    assert "stringRun(" in ws and "slider_outlines_" in ws
    # the old fixed CAD-cord fallback is gone from the workstation
    assert "2.996" not in ws
    eff = (HERE / "effort.js").read_text(encoding="utf-8")
    assert "export function holdRangeGaps(" in eff and "held_from" in eff
