"""FastAPI endpoint tests for PX2 Digital Twin."""

from __future__ import annotations

from fastapi.testclient import TestClient

from px2_twin.api.server import app


def test_api_routes():
    client = TestClient(app)

    # TWIN-UI4-A (Gabriel 12-05): "/" opens the workstation variation A on the default build p2_sized (TWIN-FIX3; p2_pick before); the classic workstation
    # stays reachable at its own URL
    r_red = client.get("/", follow_redirects=False)
    assert r_red.status_code in (302, 307)
    assert r_red.headers["location"] == "/web/3d/ws_v/a/index.html?build=p2_sized"
    r_idx = client.get("/")
    assert r_idx.status_code == 200
    assert "PX2 twin" in r_idx.text and 'id="ws-m-pins"' in r_idx.text
    r_ws = client.get("/web/3d/ws.html")
    assert r_ws.status_code == 200
    assert "PX2 Digital Twin" in r_ws.text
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
