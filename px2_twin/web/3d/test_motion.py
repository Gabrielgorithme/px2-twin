"""TWIN-UI4-C: the trigger and HandleSwivel move in the main 3D view (workstation page A, build p2_pick).

- The rule file twin/swivel_rule_<mesh>.json (checks/swivel_clearance.py) is a display rule, stated as such, monotone,
  inside the swivel's travel, and carries the arm / swivel clash it cannot avoid with its lever angle.
- Headless ``?selftest=motion`` on /web/3d/ws_v/a/index.html: the trigger's 3D angle is the payload's poses.trigger
  at every sample and the trigger section's angle at Safe, Fire and release; the swivel follows the rule from the
  drawn lever angle about its pivot bolt; the clash is reported in the status line at the rear stop.
Run from PowerShell (docs/twin_ui/README.md: --dump-dom returns empty under Git Bash). The browser is shut down with
its whole process tree (checks/headless_dump.py).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
sys.path.insert(0, str(V3D / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from headless_dump import dump_dom  # noqa: E402

# The mesh set the workstation opens build p2_pick on (meshes/index.json "builds"), not a hard-coded id.
_IDX = json.loads((V3D / "meshes" / "index.json").read_text(encoding="utf-8"))
MESH = _IDX["builds"].get("p2_pick") or _IDX["default"]
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
PAGE_BUILDS = ("p2_pick",)  # conftest: the page's answer is solved before the browser's clock starts
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


# Every mesh set a build is served on: a CAD resync that re-points a build without a rule leaves the swivel still in the
# timeline and in Play (12-20 and 12-21 sets, Gabriel 12-20 and 12-21). Fix: checks/swivel_clearance.py --mesh <id>.
# CAD-RESYNC-HANDLE: only the sets that still have the swivel; the folding handle's rule has its own test (test_handle_fold.py).
_NODES = {m: {p["node"] for p in json.loads((V3D / "meshes" / m / "parts.json").read_text(encoding="utf-8"))["parts"]} for m in set(_IDX["builds"].values())}


def test_every_served_mesh_has_a_moving_handle():
    for m, nodes in _NODES.items():
        assert ("HandleSwivel#1" in nodes) != ("HandleKey#1" in nodes), m
        assert (V3D / "twin" / f"{'fold' if 'HandleKey#1' in nodes else 'swivel'}_rule_{m}.json").exists(), m


@pytest.mark.parametrize("mesh", sorted(m for m, nodes in _NODES.items() if "HandleSwivel#1" in nodes))
def test_swivel_rule_is_a_stated_display_rule(mesh):
    R = json.loads((V3D / "twin" / f"swivel_rule_{mesh}.json").read_text(encoding="utf-8"))
    assert R["mesh"] == mesh
    assert R["part"] == "HandleSwivel#1" and R["pivot"]["node"] == "M4x30#5" and R["driver_part"] == "lever"
    assert "display rule" in R["provenance"] and "not a simulation" in R["provenance"]
    o = R["pivot"]["origin_B"]
    assert abs(o[0] - -304.7) < 0.2 and abs(o[2] - -36.9) < 0.2, o  # the bolt quoted in core/targets.py
    T = sorted(R["table"], key=lambda t: t["lever_deg"])
    stop = R["travel_deg"]["rearward_stop"]
    assert all(stop <= t["swivel_deg"] <= 0 for t in T)
    assert all(b["swivel_deg"] >= a["swivel_deg"] for a, b in zip(T, T[1:])), "monotone: more lever, more swivel"
    # the margin is kept wherever the rule says it is reachable, and a clash only past the reported onset
    lost = R["margin_lost_below_lever_deg"]
    for t in T:
        if lost is None or t["lever_deg"] > lost:
            assert t["interference_mm3"] == 0 and t["clearance_mm"] >= R["margin_mm"] - 0.01, t
        if t["interference_mm3"] > 0:
            assert R["clash_onset_lever_deg"] is not None and t["lever_deg"] <= R["clash_onset_lever_deg"], t


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
def test_motion_selftest_on_the_workstation(tmp_path, twin_server):
    out = dump_dom(
        [BROWSER, "--headless=new", *gpu_flags(),
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", "--window-size=1920,1080", "--virtual-time-budget=120000",
         "--dump-dom", f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&selftest=motion&nodense=1&shadows=0"],
        tmp_path / "prof", timeout=300,
    )
    m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "motion self-test did not run"
    r = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
    assert r["workstation"] == "1", r
    assert r["trigger_kind"] == "sim_angle" and r["trigger_mark"] == "sim angle", r
    assert r["trigger_max_diff_deg"] < 1e-6 and r["trigger_pivot_err_mm"] < 1e-6
    for k in ("safe", "fire", "release"):
        a = r["at"][k]
        assert abs(a["trigger_section_deg"] - a["trigger_3d_deg"]) < 1e-9, (k, a)
    assert r["trigger_moves"] and r["section_agrees"]
    assert r["swivel_max_diff_deg"] < 1e-6 and r["swivel_pivot_err_mm"] < 1e-6 and r["swivel_monotone"] and r["swivel_marked"]
    assert r["swivel_range_deg"][0] < -10 and r["swivel_range_deg"][0] >= r["swivel_stop_deg"] - 1e-9
    assert r["clash_reported"], r["at"]["rear_stop"]
    assert r["console_errors"] == []
    assert r["pass"] is True, r


# ---------------------------------------------------------------------------------------------------------------------
# TWIN-SMOOTH: no jumps between stages, the bolt on the rail before the shot and in flight after it
# ---------------------------------------------------------------------------------------------------------------------


def _post_timeline(base: str, body: dict) -> dict:
    import urllib.request

    req = urllib.request.Request(f"{base}/api/twin/timeline", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=600) as r:
        assert r.status == 200
        return json.loads(r.read().decode("utf-8"))


def test_smooth_answer_has_no_jump_at_any_stage_change(twin_server):
    """tools/twin_motion_check.py on the answer the 3D view plays (cycle.js: n 241, shapes, ring-down, smooth)."""
    sys.path.insert(0, str(V3D.parents[2]))
    from tools import twin_motion_check as tmc

    req = {"build": "p2_pick", "n": 241, "include_shapes": True, "ringdown": True, "smooth": True}
    for shot in ({"bolt_gr": 250, "ea_kN": 300}, {"dry_fire": True, "ea_kN": 300}):
        p = _post_timeline(twin_server, {**req, **shot})
        r = tmc.check(p)
        assert r["n_at_stage_change"] == 0, [j for j in r["jumps"] if j["at_stage_change"]][:5]
        segs = {w["segment"] for w in r["blend_windows"]}
        assert segs == {"release", "rest"}, segs
        assert all(0.0 <= w["weight"] <= 1.0 for w in r["blend_windows"])
        assert any(sm.get("kind") == "blended" for sm in p["seams"])
        b = r["bolt"]
        if "dry_fire" in shot:
            assert b["n_samples"] == 0  # no bolt in a dry fire
            continue
        assert b["first"].startswith("stow.tilt") and b["last"].startswith("after_shot.ring_down"), b
        assert b["contiguous"] and b["last_x_B"] > 1000.0  # well clear of the crossbow (front of the body x ~0)
        S = p["samples"]
        tp = [s for s in S if s["phase"] in ("trigger_pull", "release")]
        assert all("bolt" in s["poses"] and not any(m["item"] == "bolt" for m in s["missing"]) for s in tp)
        ring = [s for s in S if s["segment"] == "ring_down"]
        xs = [s["poses"]["bolt"]["origin_B"][0] for s in ring]
        assert all(b2 > a for a, b2 in zip(xs, xs[1:])), "the bolt keeps flying forward"
        assert all(s["scalars"]["bolt_x_B"]["value"] == s["poses"]["bolt"]["origin_B"][0] for s in ring)


def test_default_answer_is_unchanged_without_smooth(twin_server):
    p = _post_timeline(twin_server, {"build": "p2_pick", "bolt_gr": 250, "ea_kN": 300, "n": 241, "include_shapes": True,
                                     "ringdown": True})
    S = p["samples"]
    assert len(S) == 241 and not any("blend_window" in s["scalars"] for s in S)
    assert not any("bolt" in s["poses"] for s in S if s["phase"] in ("stow", "trigger_pull", "release"))
    assert not any("bolt" in s["poses"] for s in S if s["segment"] == "ring_down")
    assert "smooth" not in p["twin_request"]


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
def test_smooth_selftest_in_headless_browser(tmp_path, twin_server):
    out = dump_dom(
        [BROWSER, "--headless=new", *gpu_flags(),
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", "--window-size=1400,900", "--virtual-time-budget=120000",
         "--dump-dom", f"{twin_server}/web/3d/index.html?build=p2_pick&selftest=smooth&shadows=0"],
        tmp_path / "prof", timeout=400,
    )
    m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "smooth self-test did not run"
    r = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
    assert r.get("error") is None, r.get("error")
    assert r["requested"] is True
    assert r["bolt_ok"] is True, r["bolt"]
    assert r["cross_ok"] is True, r["cross"]
    assert r["console_errors"] == [] and r["pass"] is True, r
