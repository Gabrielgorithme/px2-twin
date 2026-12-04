"""TWIN-11: polish of the 3D twin (docs/handoffs/TWIN-11.md).

- The main app's 3D button opens the twin on p2_pick (its default run); another preset or a sidebar override still
  reaches the 3D view as before; the 2D panels are unchanged.
- docs/twin/HOWTO.md covers start, rebuilding the mesh set and the part map after a CAD change, adding an effort row,
  adding a build; the screenshots under docs/show/twin/ are each under 1 MB; the handoff states the frame times.
- In headless Edge/Chrome, at desktop size and at 390 x 844: the TWIN-11 self-test (``selftest=polish``: camera
  presets and their eased moves, follow the bolt, phase colours and event marks, errors in plain words, panels and
  drawers, small-screen settings), and the viewer's existing self-tests (``selftest=1``, ``shot``, ``effort``) at
  390 x 844 with the same pass criteria as at desktop size (test_viewer3d, test_shot, test_effort).
"""

from __future__ import annotations

import json
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
V3D = REPO / "px2_twin" / "web" / "3d"
WEB = REPO / "px2_twin" / "web"
sys.path.insert(0, str(V3D))
sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))
from headless_dump import dump_dom, kill_tree  # noqa: E402  (browser and server shut down with their whole process trees, TWIN-11)

from test_shot import BROWSER  # noqa: E402  (same browsers as TWIN-9)

PHONE = (390, 844)
DESKTOP = (1400, 900)
OVERRIDE_Q = "%7B%22limbs_strings.limb_width_mm%22%3A22%7D"  # as test_viewer3d


# ------------------------------------------------------------------ static
def test_3d_button_opens_the_twin_build_by_default():
    sw = (WEB / "view_switch.js").read_text(encoding="utf-8")
    app = (WEB / "app.js").read_text(encoding="utf-8")
    m = re.search(r'const APP_DEFAULT_PRESET = "(\w+)"', sw)
    assert m and f'currentPreset: "{m.group(1)}"' in app, "view_switch's default preset must be app.js's"
    assert 'const TWIN_BUILD = "p2_pick"' in sw and "&build=${TWIN_BUILD}" in sw
    # another preset or an override: the preset view of that run, as before (render step 13 runs it)
    assert "&preset=${encodeURIComponent(preset)}" in sw and "&overrides=${encodeURIComponent(JSON.stringify(overrides))}" in sw


def test_main_app_2d_panels_unchanged():
    """TWIN-11 touches only the 3D entry point of the main app (view_switch.js)."""
    base = subprocess.run(["git", "merge-base", "HEAD", "main"], cwd=str(REPO), capture_output=True, text=True).stdout.strip()
    if not base:
        pytest.skip("no main branch to compare with")
    out = subprocess.run(["git", "diff", "--name-only", base, "--", "px2_twin/web/index.html", "px2_twin/web/app.js",
                          "px2_twin/web/styles.css", "px2_twin/web/panels"], cwd=str(REPO), capture_output=True, text=True)
    if out.returncode != 0:
        pytest.skip("no main branch to compare with")
    assert out.stdout.strip() == "", out.stdout


def test_howto_covers_the_four_topics():
    h = (REPO / "docs" / "twin" / "HOWTO.md").read_text(encoding="utf-8")
    for head in ("## Start it", "## After a CAD change: the mesh set and the part map", "## Add an effort row", "## Add a build"):
        assert head in h, head
    for cmd in ("python -m tools.mesh_pipeline", "python -m tools.twin_partmap", "px2_twin/effort", "data/twin/builds/"):
        assert cmd in h, cmd


def test_screenshots_under_1_mb():
    shots = sorted((REPO / "docs" / "show" / "twin").glob("*.png"))
    assert len(shots) >= 10
    assert {p.name.split("_")[0] for p in shots} >= {"desktop", "phone"}
    big = [(p.name, p.stat().st_size) for p in shots if p.stat().st_size >= 1_000_000]
    assert not big, big


def test_handoff_states_frame_times():
    t = (REPO / "docs" / "handoffs" / "TWIN-11.md").read_text(encoding="utf-8")
    assert "## Frame time" in t and "390 x 844" in t and "d3d11" in t and "## Decisions" in t


def test_small_screen_rules_in_the_source():
    css = (V3D / "viewer.css").read_text(encoding="utf-8")
    js = (V3D / "polish.js").read_text(encoding="utf-8")
    viewer = (V3D / "viewer.js").read_text(encoding="utf-8")
    assert "@media (max-width: 767px)" in css and "export const PHONE_MAX_W = 767" in js
    assert "export const PIXEL_RATIO_CAP = 2" in js and "Math.min(PIXEL_RATIO_CAP" in viewer
    assert 'antialias: params.get("aa") !== "0" && !SMALL' in viewer


def test_polish_computes_no_physics():
    """polish.js draws and lays out; it reads no payload sample (TWIN-PLAN 3.2-1)."""
    src = (V3D / "polish.js").read_text(encoding="utf-8")
    for word in ("samples", "scalars", "forces", "value_N", "effort"):
        assert word not in src, word


# ------------------------------------------------------------------ in the browser
@pytest.fixture(scope="module")
def server():
    if BROWSER is None:
        pytest.skip("no Edge/Chrome for the headless self-test")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1",
                            "--port", str(port)], cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        t0 = time.time()
        while True:  # the server warms p2_pick in the background (TWIN-6)
            try:
                with urllib.request.urlopen(f"{base}/api/twin/run_info?build=p2_pick", timeout=30) as r:
                    if r.status == 200:
                        break
            except (urllib.error.URLError, ConnectionError, TimeoutError):
                pass
            if time.time() - t0 > 600:
                raise TimeoutError("p2_pick did not warm")
            time.sleep(2.0)
        yield base
    finally:
        kill_tree(srv)


def page_selftest(base: str, tmp_path: Path, query: str, size: tuple[int, int], budget_ms: int = 180000) -> dict:
    out = dump_dom(
        [BROWSER, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", f"--window-size={size[0]},{size[1]}", f"--virtual-time-budget={budget_ms}",
         "--dump-dom", f"{base}/web/3d/index.html?{query}"],
        tmp_path / "prof", timeout=600,
    )
    m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), f"self-test did not run at {size} (viewer failed to load?)"
    return json.loads(m.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))


@pytest.mark.parametrize("size", [DESKTOP, PHONE], ids=["desktop", "390x844"])
def test_polish_selftest(server, tmp_path, size):
    res = page_selftest(server, tmp_path, "build=p2_pick&selftest=polish", size)
    assert res.get("error") is None, res.get("error")
    assert res["small"] is (size[0] < 768)
    for k in ("presets_ok", "ease_ok", "follow_ok", "timeline_ok", "plain_ok", "small_ok", "layout_ok"):
        assert res[k] is True, (k, res)
    assert res["console_errors"] == [] and res["pass"] is True


def test_viewer_selftest_at_390(server, tmp_path):
    """test_viewer3d's in-page self-test and its pass criteria, at 390 x 844."""
    res = page_selftest(server, tmp_path, f"selftest=1&overrides={OVERRIDE_Q}", PHONE, 60000)
    assert res["parts_loaded"] == res["parts_in_manifest"] == 191
    assert res["frames_total"] == res["frames_expected"]
    assert res["orbit_moved_mm"] > 50 and res["orbit_radius_change_mm"] < 0.01
    assert res["orbit_selected_nothing"] is True
    assert res["click_selected"] == res["click_tree"] == res["click_info"] == res["click_target"]
    assert res["slider_unreachable"] == 0 and res["slider_input"][1] == res["slider_input"][2]
    assert res["ui_validated_claims"] == 0
    assert res["overrides"] == {"limbs_strings.limb_width_mm": 22} and "+ 1 override" in res["run_badge"]
    assert res["pass"] is True, res


def test_shot_selftest_at_390(server, tmp_path):
    """test_shot's in-page self-test and its pass criteria, at 390 x 844."""
    res = page_selftest(server, tmp_path, "build=p2_pick&selftest=shot", PHONE, 120000)
    assert res.get("error") is None, res.get("error")
    sl = res["slider"]
    assert sl["posts"] == 1 and sl["api_calls"] == 1 and sl["hud_exit_speed"] == sl["api_v_bolt_mps"]
    assert len(res["readouts"]) == 3 and all(not r["bad"] for r in res["readouts"])
    assert res["ui_validated_claims"] == 0 and res["console_errors"] == []
    assert res["pass"] is True, res


def test_effort_selftest_at_390(server, tmp_path):
    """test_effort's in-page self-test and its pass criteria (_check), at 390 x 844."""
    from test_effort import _check

    res = page_selftest(server, tmp_path, "build=p2_pick&selftest=effort", PHONE, 180000)
    _check(res)
    assert res["dry1200"]["peak"]["u"] > 1
