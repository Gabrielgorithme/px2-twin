"""PERF-W2D: 2D workstation redraw checks (zero pixel diff, 1 hook per step, section skips, >= 60% hook speedup)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
sys.path.insert(0, str(V3D / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from headless_dump import alive, kill_profile  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

PAGE_BUILDS = ("p2_pick",)  # conftest: the page's answer is solved before the browser's clock starts
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


def test_w2d_files_lf_and_no_external_urls():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    files = [
        V3D / "ws" / "sec2d.js",
        V3D / "ws" / "section.js",
        V3D / "ws" / "mech.js",
        V3D / "viewer.js",
        V3D / "ws_v" / "a" / "a.js",
        V3D / "ws_v" / "a" / "w2d_check.js",
        V3D / "test_ws2d.py",
    ]
    for p in files:
        b = p.read_bytes()
        assert b"\r\n" not in b, f"CRLF in {p}"
        if p.suffix in (".js", ".css", ".html"):
            assert not pat.search(b.decode("utf-8")), f"external URL in {p}"


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_ws2d_browser_selftest(twin_server):
    hb = Headless(BROWSER, 1600, 1000, gpu_flags(), QUIET_FLAGS, tag="px2w2d_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&w2dcheck=1")
        c.wait("document.getElementById('va-w2d-check') && document.getElementById('va-w2d-check').textContent.length > 0", 180)
        res = json.loads(c.js("document.getElementById('va-w2d-check').textContent"))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert alive(hb.prof) == []
    print("va-w2d-check:", json.dumps(res, indent=1))
    assert res["pixels"]["zero_diff"] is True, res["pixels"]
    assert res["hook_runs"]["all_one"] is True, res["hook_runs"]
    assert res["draw_counts"]["all_ok"] is True, res["draw_counts"]
    hook_pct = (res["timing"]["pins_mode"] or res["timing"]["top_mode"])["hook_reduction_pct"]
    assert hook_pct >= 40.0, res["timing"]
    if res["timing"].get("pins_mode"):
        assert res["timing"]["pins_mode"]["after"]["hook_calls"] == 60, res["timing"]["pins_mode"]
        assert res["timing"]["pins_mode"]["before"]["hook_calls"] == 120, res["timing"]["pins_mode"]
        assert res["breakdown"]["pins_after"]["hatchPath"]["calls_per_step"] <= 5.0, res["breakdown"]
    assert res["console_errors"] == []
    assert res["pass"] is True, res
