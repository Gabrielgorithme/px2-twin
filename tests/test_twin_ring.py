"""TWIN-RING: POST /api/twin/timeline with ``ringdown: true`` plays the shot's aftermath past BAL-03's end.

- The answer gains the segment after_shot.ring_down (simulated, sources shot_dynamics), after launch and BAL-03's own
  after_shot; in a dry fire it takes the place of the unsimulated after_shot placeholder.
- Its native samples are shot_dynamics.ringdown's samples, re-indexed, every one past BAL-03's audited end and marked
  (scalars.past_audited_end, a note); no bolt pose once the bolt has flown off. BAL-03's samples are not marked.
- Every sample outside ring_down is the answer without ringdown, field for field; before launch u included (the
  new segment takes its u from after_shot's span only); the answer without ringdown is unchanged (test_twin_api).
- shot.ringdown carries the summary: criterion, stop reason, audited end, loads after it.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from px2_twin.api.server import app
from px2_twin.twin import service as svc


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    s = svc.TwinService(answer_dir=tmp_path_factory.mktemp("answers"))
    s.warm("p2_pick")
    mp = pytest.MonkeyPatch()
    mp.setattr(svc, "SERVICE", s)
    yield TestClient(app)
    mp.undo()


def _post(client, **body):
    r = client.post("/api/twin/timeline", json={"build": "p2_pick", "ea_kN": 300, **body})
    assert r.status_code == 200, r.text[:300]
    return r.json()


@pytest.fixture(scope="module")
def answers(client):
    out = {}
    for mode, kw in (("bolt", {"bolt_gr": 250}), ("dry", {"dry_fire": True})):
        out[mode] = (_post(client, **kw, n=None, include_shapes=False, ringdown=True),
                     _post(client, **kw, n=None, include_shapes=False))
    return out


@pytest.mark.parametrize("mode", ["bolt", "dry"])
def test_ring_down_segment_and_marked_samples(answers, mode):
    p, plain = answers[mode]
    rg = p["shot"]["ringdown"]
    segs = [(g["phase"], g["name"]) for g in p["segments"]]
    assert segs[-1] == ("after_shot", "ring_down") and segs.index(("launch", "launch")) < len(segs) - 1
    assert (("after_shot", "after_shot") in segs) == (mode == "bolt")
    ring = p["segments"][-1]
    assert ring["simulated"] and ring["sources"] == ["shot_dynamics"] and ring["coord_name"] == "time_s"
    assert "past bal-03's audited end" in ring["description"].lower() and rg["stop_reason_text"] in ring["description"]
    t_aud = rg["audited_end_ms"] * 1e-3
    rs = [s for s in p["samples"] if s["segment"] == "ring_down"]
    assert len(rs) == ring["n_native"] == rg["n_samples"] > 2
    for s in rs:
        assert s["scalars"]["time_s"]["value"] > t_aud and s["scalars"]["past_audited_end"]["value"] is True
        assert s["simulated"] and any("past BAL-03's audited end" in n for n in s["notes"])
        assert "bolt" not in s["poses"] and s["scalars"]["bolt"]["value"] is None
    for s in p["samples"]:
        if s["segment"] != "ring_down":
            assert "past_audited_end" not in s["scalars"]
    assert p["twin_request"]["ringdown"] is True and "ringdown" not in plain["twin_request"]
    assert "ringdown" not in plain["shot"]


@pytest.mark.parametrize("mode", ["bolt", "dry"])
def test_samples_outside_ring_down_are_the_plain_answer(answers, mode):
    p, plain = answers[mode]
    a = [s for s in p["samples"] if s["segment"] != "ring_down"]
    b = [s for s in plain["samples"] if not (mode == "dry" and s["phase"] == "after_shot")]
    assert len(a) == len(b) > 1000
    for x, y in zip(a, b):  # phase_progress is a ratio of u values: equal to rounding
        assert {k: v for k, v in x.items() if k not in ("u", "phase_progress")} == {
            k: v for k, v in y.items() if k not in ("u", "phase_progress")}
        assert x["phase_progress"] == pytest.approx(y["phase_progress"], abs=1e-12)
    assert p["shot"]["row"] == plain["shot"]["row"]
    for x, y in zip(a, b):
        if x["phase"] not in ("launch", "after_shot"):
            assert x["u"] == y["u"]
    us = [s["u"] for s in p["samples"]]
    assert all(b >= a for a, b in zip(us, us[1:])) and us[-1] == 1.0


def test_summary_states_the_end_and_its_reason(answers):
    b = answers["bolt"][0]["shot"]["ringdown"]
    d = answers["dry"][0]["shot"]["ringdown"]
    assert b["audited_end_ms"] == pytest.approx(answers["bolt"][0]["shot"]["row"]["t_end_ms"])
    assert d["audited_end_ms"] == pytest.approx(answers["dry"][0]["shot"]["row"]["t_exit_ms"])
    for s in (b, d):
        assert s["criterion"].startswith("settled when") and s["run_end_ms"] > s["audited_end_ms"]
        assert s["seam_vs_bal03"]["Tp_N"] < 0.5
        assert set(s["peaks_after_audited_end"]) == {"Tp_N", "Ts_N", "pin_N", "clamp_N"}


@pytest.mark.parametrize("mode", ["bolt", "dry"])
def test_extrapolated_geometry_marked(answers, mode):
    """Gabriel 12-05: ring-down samples whose bow sits past the past-brace poses audited by BAL-03.1 (beta -1.6 mm)
    carry scalars.extrapolated_geometry; the dry fire's are all there and carry the open finding (DRY-PAST)."""
    p, _ = answers[mode]
    rg = p["shot"]["ringdown"]
    assert rg["beta_audited_mm"] == -1.6
    for s in p["samples"]:
        if s["segment"] != "ring_down" or "past_audited_end" not in s["scalars"]:
            assert "extrapolated_geometry" not in s["scalars"]
            continue
        flagged = "extrapolated_geometry" in s["scalars"]
        assert flagged == (s["scalars"]["beta_mm"]["value"] < -1.6)
        if mode == "dry":
            assert flagged and any("DRY-PAST" in n for n in s["notes"])
    if mode == "dry":
        assert "DRY-PAST" in rg["open_finding"] and "DRY-PAST" in p["segments"][-1]["description"]
    else:
        assert rg["open_finding"] is None
