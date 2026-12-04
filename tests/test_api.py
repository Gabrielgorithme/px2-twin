"""FastAPI endpoint tests for PX2 Digital Twin."""

from __future__ import annotations

from fastapi.testclient import TestClient

from px2_twin.api.server import app


def test_api_routes():
    client = TestClient(app)

    r_idx = client.get("/")
    assert r_idx.status_code == 200
    assert "PX2 Digital Twin" in r_idx.text
    r_pan = client.get("/panels")
    assert r_pan.status_code == 200
    assert "PX2 Unified Digital Twin" in r_pan.text

    r_sch = client.get("/api/schema")
    assert r_sch.status_code == 200
    sch = r_sch.json()
    assert "design_schema" in sch
    assert sch["dag_order"][0] == "draw_force"

    r_pre = client.get("/api/presets")
    assert r_pre.status_code == 200
    pre = r_pre.json()
    assert "frozen_2026_11_29" in pre["names"]
    assert "cad_baseline" in pre["names"]

    r_run = client.post(
        "/api/run",
        json={"preset": "frozen_2026_11_29", "overrides": {"plates_sliders.mu": 0.1}},
    )
    assert r_run.status_code == 200
    body = r_run.json()
    assert abs(body["summary"]["peak_hook_N"] - 517.0) < 15.0

    r_sw = client.post(
        "/api/sweep",
        json={
            "preset": "frozen_2026_11_29",
            "param": "plates_sliders.mu",
            "values": [0.0, 0.2],
        },
    )
    assert r_sw.status_code == 200
    rows = r_sw.json()["rows"]
    assert len(rows) == 2
    assert rows[1]["summary"]["carriage_max_flank_MPa"] > rows[0]["summary"]["carriage_max_flank_MPa"]
