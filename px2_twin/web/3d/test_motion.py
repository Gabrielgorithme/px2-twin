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
from headless_dump import dump_dom  # noqa: E402

MESH = "px2_2026-12-04"
RULE = V3D / "twin" / f"swivel_rule_{MESH}.json"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


def test_swivel_rule_is_a_stated_display_rule():
    R = json.loads(RULE.read_text(encoding="utf-8"))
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
        [BROWSER, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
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
