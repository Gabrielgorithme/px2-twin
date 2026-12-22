"""TWIN-UI: the workstation's read-only routes are copies of the build's own data, never recomputed.

- /api/twin/latch_geometry: latch_contact's outlines and pivots, equal to run_build's output.
- /api/twin/mechanism_geometry: the build's design (carriage, plates and sliders, lever, limits), the definition's
  rear pin, the CAD slots, the cam tracks the run solved with, slider_beam's maxima; the cam frame convention is
  checked against the timeline's own tangent points (the string and cable legs end on the turned tracks).
- /api/twin/audits: the "established (audit round n passed, date)" first lines of docs/established.
- 202 while the build warms.
"""

from __future__ import annotations

import math

import pytest
from fastapi.testclient import TestClient

from px2_twin.api.server import app
from px2_twin.twin import service as svc
from px2_twin.twin.audits import passed_audits
from px2_twin.twin.build import build_design, load_definition


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    s = svc.TwinService(answer_dir=tmp_path_factory.mktemp("answers"))
    s.warm("p2_pick")
    return s


@pytest.fixture(scope="module")
def client(service):
    mp = pytest.MonkeyPatch()
    mp.setattr(svc, "SERVICE", service)
    yield TestClient(app)
    mp.undo()


def test_latch_geometry_is_run_builds_latch_output(client, service):
    r = client.get("/api/twin/latch_geometry?build=p2_pick")
    assert r.status_code == 200
    g = r.json()
    lc = service.warm("p2_pick").res.sims["latch_contact"]
    for k in ("nut_pivot_B", "sear_pivot_B", "trigger_pivot_B", "nut_poly_rel_B", "sear_poly_rel_B", "trigger_poly_rel_B"):
        assert g[k] == lc[k], k
    assert g["provenance"] == "simulated"


def test_mechanism_geometry_copies_the_design(client):
    r = client.get("/api/twin/mechanism_geometry?build=p2_pick")
    assert r.status_code == 200
    m = r.json()
    defn = load_definition("p2_pick")
    d = build_design(defn)
    assert m["carriage"] == d.carriage.model_dump(mode="json")
    assert m["plates_sliders"] == d.plates_sliders.model_dump(mode="json")
    assert m["lever"]["pivot_B"] == list(d.lever.pivot_B)
    assert m["limits"]["w300_static_limit_MPa"] == d.limits.w300_static_limit_MPa
    assert m["rear_pin"] == defn["rear_pin"]
    assert m["slots"]["plates"]["SliderBody_MidPlateV2-1"]["rear_slot"]["width_mm"] == pytest.approx(4.2)
    assert len(m["cam"]["primary"]) > 50 and len(m["cam"]["cable"]) > 50


def test_mechanism_geometry_is_built_once(client, monkeypatch):
    """PLAY-SHOT-START: every request rebuilt the design (8-24 s measured 12-21) and Play waits for it."""
    first = client.get("/api/twin/mechanism_geometry?build=p2_pick").json()
    calls = []
    real = svc.build_design
    monkeypatch.setattr(svc, "build_design", lambda d: calls.append(1) or real(d))
    assert client.get("/api/twin/mechanism_geometry?build=p2_pick").json() == first
    assert not calls


def test_cam_frame_puts_the_tangent_points_on_the_turned_tracks(client):
    """The page places the cam with point_B = axle_B + R(cam_phi) p: the timeline's string and cable legs must end
    on the tracks so turned (within the track decimation)."""
    m = client.get("/api/twin/mechanism_geometry?build=p2_pick").json()
    P = client.post("/api/twin/timeline", json={"build": "p2_pick", "n": 241, "include_shapes": True}).json()
    n = 0
    for s in P["samples"]:
        if s["phase"] != "draw" or "cam_left" not in s["poses"]:
            continue
        ax, ay = s["poses"]["cam_left"]["origin_B"][:2]
        phi = math.radians(s["poses"]["cam_left"]["angle_deg"])
        c, sn = math.cos(phi), math.sin(phi)
        for track, shape in (("primary", "string_primary_left"), ("cable", "cable_secondary_left")):
            t = s["shapes"][shape]["points_B"][-1]
            d = min(math.hypot(ax + p * c - q * sn - t[0], ay + p * sn + q * c - t[1]) for p, q in m["cam"][track])
            assert d < 0.6, (s["u"], track, d)
        n += 1
    assert n > 20


def test_audits_parse_the_established_first_lines(client, tmp_path):
    a = client.get("/api/twin/audits").json()
    assert a["audits"], "docs/established has passed audits"
    for task, v in a["audits"].items():
        assert v["round"] >= 1 and len(v["date"]) == 10, task
    (tmp_path / "X-1.md").write_text("# X-1: established (audit round 2 passed, 2026-12-01)\n", encoding="utf-8")
    (tmp_path / "Y-1.md").write_text("# Y-1: draft\n", encoding="utf-8")
    p = passed_audits(tmp_path)
    assert p["audits"]["X-1"]["round"] == 2 and p["audits"]["X-1"]["date"] == "2026-12-01"
    assert "Y-1.md" in str(p["unparsed"])


def test_geometry_routes_answer_202_while_warming(monkeypatch, tmp_path):
    cold = svc.TwinService(answer_dir=tmp_path)
    monkeypatch.setattr(cold, "warm_in_background", lambda name="p2_pick": None)
    monkeypatch.setattr(svc, "SERVICE", cold)
    c = TestClient(app)
    for route in ("latch_geometry", "mechanism_geometry"):
        r = c.get(f"/api/twin/{route}?build=p2_pick")
        assert r.status_code == 202, route
        assert r.json()["status"] == "warming"
