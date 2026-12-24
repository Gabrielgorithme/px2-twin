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
        assert set(s["peaks_after_audited_end"]) == {"Tp_N", "Ts_N", "pin_N", "clamp_N"}


    assert b["seam_vs_bal03"]["Tp_N"] < 0.5
    # DRYFIRE-RING: the dry run is on the solved past-brace poses, BAL-03's launch on the linear ones: the same loads until
    # the bow reaches brace, a small difference between there and the string's (stated in the summary, not hidden)
    assert d["seam_to_bow_brace_Tp_N"] < 0.5
    assert d["seam_vs_bal03"]["nock_x_mm"] < 0.1 and d["seam_vs_bal03"]["beta_mm"] < 0.1


def test_dry_fire_runs_past_brace_until_it_settles(answers):
    """DRYFIRE-RING (Gabriel 12-21): a dry fire used to stop 0.2 ms after the string's first stop (left the stretch table's
    pose range). It now goes on, slack string and rebounds included, to the bolt's settle test."""
    p = answers["dry"][0]
    d = p["shot"]["ringdown"]
    assert d["stop_reason"] == "settled" and d["settled"], d["stop_reason_text"]
    assert d["run_end_ms"] > 10 * d["audited_end_ms"]
    assert d["end_tip_fraction"] <= 0.05 and d["end_nock_fraction"] <= 0.05
    assert d["energy_residual_max_J"] <= d["residual_tol_J"]
    rs = [s for s in p["samples"] if s["segment"] == "ring_down" and "past_audited_end" in s["scalars"]]
    slack = [s for s in rs if s["scalars"]["Tp_N"]["value"] <= 0]
    assert slack and all(any("drawing" in n for n in s["notes"]) for s in slack)
    # the settled motion is what the timeline shows at its end: within a tenth of the first swing of the bow at rest
    assert abs(rs[-1]["scalars"]["beta_mm"]["value"]) < 0.1 * abs(d["beta_min_mm"])
    assert "damping" in d["not_modelled"] and "assumed" in d["provenance"]


@pytest.mark.parametrize("mode", ["bolt", "dry"])
def test_extrapolated_geometry_marked(answers, mode):
    """Gabriel 12-05: ring-down samples whose bow sits past the past-brace poses audited by BAL-03.1 (beta -1.6 mm)
    carry scalars.extrapolated_geometry. DRYFIRE-RING: the dry fire's poses there are solved, so it carries no marker and
    the finding (DRY-PAST) is closed."""
    p, _ = answers[mode]
    rg = p["shot"]["ringdown"]
    assert rg["beta_audited_mm"] == -1.6
    for s in p["samples"]:
        if s["segment"] != "ring_down" or "past_audited_end" not in s["scalars"]:
            assert "extrapolated_geometry" not in s["scalars"]
            continue
        flagged = "extrapolated_geometry" in s["scalars"]
        if mode == "dry":
            assert not flagged
            continue
        assert flagged == (s["scalars"]["beta_mm"]["value"] < -1.6)
    if mode == "dry":
        assert rg["past_brace_poses"] == "solved" and rg["beta_min_mm"] >= rg["beta_solved_mm"]
    assert rg["open_finding"] is None


def test_string_clearance_sees_a_centreline_inside_a_part(tmp_path):
    """The dry fire's string where it crosses the BoltGuide's front cradle: its centreline is inside the wall, so the depth
    is more than the string's radius. The tool skipped its inside test on every part of an export (split vertices, read as
    not watertight), and the depth stopped at the radius (0.89 mm told for 1.34)."""
    import importlib
    import json

    sc = importlib.import_module("px2_twin.web.3d.checks.string_clearance")
    line = {"points_B": [[-17.5, 0.0, 24.942], [-17.5, 6.0, 24.942]]}
    pay, out = tmp_path / "p.json", tmp_path / "o.json"
    pay.write_text(json.dumps({"samples": [{"phase": "after_shot", "segment": "ring_down", "poses": {},
                                            "shapes": {"string_primary_left": line}}]}), encoding="utf-8")
    sc.main(["--payload", str(pay), "--mesh", "px2_2026-12-21", "--out", str(out)])
    g = next(g for g in json.loads(out.read_text(encoding="utf-8"))["groups"] if g["node"] == "BoltGuide#1")
    assert g["centre_inside"] and g["mesh_closed"]
    assert g["depth_mm"] == pytest.approx(1.34, abs=0.05) and g["depth_mm"] > g["r_mm"]


@pytest.mark.parametrize("bolt_gr", [250.0, None])
def test_the_pages_shot_and_latch_samples_are_the_sims_own(client, bolt_gr, monkeypatch):
    """PLAY-SHOT-AGREE: the timeline the page plays (smooth, n 241) reads the shot at the run's stored instants, never on a
    straight line between two of them (up to 200 us apart: 4 N off in a cable where the string snaps taut). The same while
    the latch closes, on latch_contact's frames (the nut was 0.17 deg off where it leaves its open stop)."""
    s = svc.SERVICE
    monkeypatch.setattr(s, "_gaps", lambda b: None)  # the cocking and release layer is not under test
    cm = s.cycle_model("p2_pick", bolt_gr, 300.0, ringdown=True, smooth=True)
    runs = dict(zip(cm.shot.track.keys, cm.shot.track.rows))
    tl = cm.timeline(241)
    shot = [x for x in tl.samples if x.coord_name == "time_s" and x.simulated]
    assert {x.segment for x in shot} == ({"launch", "after_shot", "ring_down"} if bolt_gr else {"launch", "ring_down"})
    for x in shot:
        row = runs.get(x.scalars["time_s"].value)
        assert row is not None, (x.segment, x.scalars["time_s"].value)
        assert [x.scalars[k].value for k in ("Tp_N", "Ts_N", "v_nock_mps")] == [row[k] for k in ("Tp_N", "Ts_N", "v_nock_mps")]
    close = [x for x in tl.samples if (x.phase, x.segment) == ("latch", "close")]
    assert len(close) > 20
    for x in close:
        assert float(x.coord_value).is_integer(), x.coord_value
        fr = cm.lc.close.rows[int(x.coord_value)]
        for part in ("nut", "sear", "trigger"):
            assert x.poses[part].angle_deg == pytest.approx(-fr[f"{part}_deg"], abs=1e-9)
    us = [x.u for x in tl.samples]
    assert all(b > a for a, b in zip(us, us[1:])) and us[0] == 0.0 and us[-1] == 1.0
