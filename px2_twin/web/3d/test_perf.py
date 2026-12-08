"""PERF-0: frame-time harness and counter checks (report shape, finite numbers, zero perf overhead when off)."""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless  # noqa: E402
from headless_dump import alive, kill_profile  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)

SCENARIOS = ("colours_off", "effort", "fe_stress", "orbit")
DOM_KEYS = ("#tree", "#effort-legend", "#effort-panel", "#ws-contour", "#labels")
GL_KEYS = ("bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader")
INFO_KEYS = ("calls", "triangles", "programs", "geometries", "textures")
DRAW_STAGES = ("draw.syncOutlines", "draw.render", "draw.positionLabels")
SETU_STAGES = (
    "setU.anim",
    "setU.boltCam",
    "setU.overlays",
    "setU.readout",
    "setU.renderLegend",
    "setU.hooks",
    "hook:frame:0",
)


def _is_finite_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _assert_stats(obj: dict) -> None:
    for k in ("median_ms", "p95_ms", "mean_ms"):
        assert _is_finite_num(obj[k]) and obj[k] >= 0, (k, obj)


def _assert_report(res: dict) -> None:
    assert res["pass"] is True, res
    assert res["console_errors"] == []
    assert res["steps"] == 60
    for sc_name in SCENARIOS:
        sc = res["scenarios"][sc_name]
        assert sc["steps"] == 60
        _assert_stats(sc["whole_step"])
        _assert_stats(sc["script_part"])
        _assert_stats(sc["render_finish"])
        for st_name in DRAW_STAGES:
            assert st_name in sc["stages"], (sc_name, st_name)
        if sc_name != "orbit":
            for st_name in SETU_STAGES:
                assert st_name in sc["stages"], (sc_name, st_name)
        if sc_name in ("effort", "fe_stress"):
            for st_name in ("setU.refreshEffort", "appearance.markEffortTree", "appearance.legend"):
                assert st_name in sc["stages"], (sc_name, st_name)
            assert "appearance.effort" in sc["stages"], sc_name
            assert sc["stages"].get("appearance.looks", {}).get("calls_per_step", 0) == 0
        if sc_name == "fe_stress":
            assert "appearance.feStress" in sc["stages"]
        for st_name, st in sc["stages"].items():
            _assert_stats(st)
            assert _is_finite_num(st["calls_per_step"]) and st["calls_per_step"] >= 0, (sc_name, st_name, st)
        assert _is_finite_num(sc["counts_per_step"]["hook:frame"])
        assert _is_finite_num(sc["counts_per_step"]["looks.apply"])
        assert sc["counts_per_step"]["looks.apply"] == 0, (sc_name, sc["counts_per_step"])
        if sc_name != "orbit":
            assert sc["counts_per_step"]["hook:frame"] == 1, (sc_name, sc["counts_per_step"])
        else:
            assert sc["counts_per_step"]["hook:frame"] == 0, (sc_name, sc["counts_per_step"])
        for dk in DOM_KEYS:
            assert _is_finite_num(sc["dom_mutations_per_step"][dk]) and sc["dom_mutations_per_step"][dk] >= 0
        assert sc["dom_mutations_per_step"]["#tree"] == 0, (sc_name, sc["dom_mutations_per_step"])
        assert sc["dom_mutations_per_step"]["#effort-legend"] == 0, (sc_name, sc["dom_mutations_per_step"])
        assert sc["dom_mutations_per_step"]["#effort-panel"] == 0, (sc_name, sc["dom_mutations_per_step"])
        assert sc["dom_mutations_per_step"]["#ws-contour"] <= 3, (sc_name, sc["dom_mutations_per_step"])
        for gk in GL_KEYS:
            assert _is_finite_num(sc["gl_uploads_per_step"][gk]) and sc["gl_uploads_per_step"][gk] >= 0
        for ik in INFO_KEYS:
            assert _is_finite_num(sc["renderer_info"][ik]) and sc["renderer_info"][ik] >= 0
        assert sc["renderer_info"]["calls"] > 0 and sc["renderer_info"]["triangles"] > 0

    sp = res["draw_call_split"]
    assert sp["total_calls"] > 0 and sp["meshes_calls"] > 0 and sp["outlines_calls"] > 0
    assert _is_finite_num(sp["shadow_pass_calls_if_enabled"]) and sp["shadow_pass_calls_if_enabled"] >= 0

    p1 = res["perf1_checks"]
    sel = p1["selected_60_steps"]
    assert sel["new_materials"] == 0, sel
    assert sel["looks_apply_calls"] == 0, sel
    assert sel["hook_frame_per_step"] == 1, sel
    assert sel["dom_mutations"]["#tree"] == 0, sel
    assert sel["dom_mutations"]["#effort-legend"] == 0, sel
    assert sel["dom_mutations"]["#effort-panel"] == 0, sel
    assert sel["dom_mutations"]["#ws-contour"] <= 3, sel
    assert p1["drawer_open_tree_parity"]["checked"] > 100
    assert p1["drawer_open_tree_parity"]["mismatches"] == [], p1["drawer_open_tree_parity"]
    assert p1["drawer_open_right_parity"]["legend_match"] is True
    assert p1["drawer_open_right_parity"]["panel_match"] is True
    assert p1["input_burst_coalescing"]["slider_hooks"] == 1, p1["input_burst_coalescing"]
    assert p1["input_burst_coalescing"]["slider_u_ok"] is True, p1["input_burst_coalescing"]
    assert p1["input_burst_coalescing"]["strip_hooks"] == 1, p1["input_burst_coalescing"]
    assert p1["paired_targeted"]["reduction_pct"] >= 60.0, p1["paired_targeted"]

    p3 = res["perf3_checks"]
    assert p3["preserve_drawing_buffer"] is True, p3
    assert p3["auto_update_is_false"] is True, p3
    assert p3["small_parts_ok"] is True, p3
    assert p3["omitted_count"] > 0 and len(p3["omitted_largest_5"]) == 5, p3
    assert p3["orbit_shadow_renders"] == 0 and p3["orbit_dirty_flags"] == 0, p3
    assert p3["shadow_pass_calls"] == sp["shadow_pass_calls_if_enabled"] == p3["cast_shadow_visible"], (p3, sp)
    assert p3["orbit_draw_calls_drop"] == p3["shadow_pass_calls"] > 0, p3
    assert p3["bolt_move_marks_dirty"] is True, p3
    assert p3["geom_swap_marks_dirty"] is True, p3
    assert p3["pose_shadow_pixel"]["diff"] >= 15, p3["pose_shadow_pixel"]
    assert p3["hide_show_shadow_pixel"]["hide_diff"] >= 15, p3["hide_show_shadow_pixel"]
    assert p3["hide_show_shadow_pixel"]["restore_diff"] <= 1, p3["hide_show_shadow_pixel"]


def test_perf_files_lf_and_no_external_urls():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    files = [
        V3D / "perf.js",
        V3D / "viewer.js",
        V3D / "polish.js",
        V3D / "looks.js",
        V3D / "effort.js",
        V3D / "ws" / "workstation.js",
        V3D / "ws_v" / "a" / "a.js",
        V3D / "ws_v" / "a" / "perf_check.js",
        V3D / "test_perf.py",
    ]
    for p in files:
        b = p.read_bytes()
        assert b"\r\n" not in b, f"CRLF in {p}"
        if p.suffix in (".js", ".css", ".html"):
            assert not pat.search(b.decode("utf-8")), f"external URL in {p}"


def test_perf_off_skips_timer_calls():
    src = (V3D / "perf.js").read_text(encoding="utf-8")
    assert "if (!perf.on) return fn();" in src
    assert "if (!perf.on) return;" in src


def test_web_cache_headers_and_etag_304():
    repo = V3D.parents[2]
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))
    from fastapi.testclient import TestClient
    from px2_twin.api.server import app

    client = TestClient(app)
    r1 = client.get("/web/3d/viewer.js")
    assert r1.status_code == 200
    assert r1.headers.get("cache-control") == "no-cache"
    etag = r1.headers.get("etag")
    assert etag

    r2 = client.get("/web/3d/viewer.js", headers={"If-None-Match": etag})
    assert r2.status_code == 304
    assert r2.headers.get("cache-control") == "no-cache"


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_perf_harness_desktop_and_phone(twin_server):
    gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    hb = Headless(BROWSER, 1600, 1000, gpu, QUIET_FLAGS, tag="px2perf_")
    results = {}
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()

        # Verify perf.on is false and preserveDrawingBuffer is false by default when check/still/record flags are absent
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0")
        c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 180)
        off_calls = c.js("""(async () => {
            const { perf } = await import('/web/3d/perf.js');
            const r = window.PX2V.S.looks.renderer;
            const gl = r.getContext();
            const preserveNoFlag = gl.getContextAttributes().preserveDrawingBuffer;
            const autoUpdate = r.shadowMap.autoUpdate;
            const origNow = performance.now.bind(performance);
            let nowCalls = 0;
            performance.now = () => { nowCalls++; return origNow(); };
            try {
                const onBefore = perf.on;
                window.PX2V.setSample(10);
                window.PX2V.setSample(20);
                window.PX2V.draw();
                const px = new Uint8Array(4);
                gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
                return {
                    onBefore,
                    preserveNoFlag,
                    autoUpdate,
                    sameTaskAlpha: px[3],
                    nowCallsThroughPerf: nowCalls,
                    report: perf.report(),
                };
            } finally {
                performance.now = origNow;
            }
        })()""")
        assert off_calls["onBefore"] is False
        assert off_calls["preserveNoFlag"] is False
        assert off_calls["autoUpdate"] is False
        assert off_calls["sameTaskAlpha"] == 255
        assert off_calls["nowCallsThroughPerf"] == 0
        assert off_calls["report"] == {"stages": {}, "counts": {}}

        # Desktop (1600 x 1000)
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=1")
        c.wait("document.getElementById('va-perf-check') && document.getElementById('va-perf-check').textContent.length > 0", 600)
        results["desktop"] = json.loads(c.js("document.getElementById('va-perf-check').textContent"))

        # Phone 375 px width (375 x 812)
        c.call("Emulation.setDeviceMetricsOverride", width=375, height=812, deviceScaleFactor=2.0, mobile=True)
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=1")
        c.wait("document.getElementById('va-perf-check') && document.getElementById('va-perf-check').textContent.length > 0", 600)
        results["phone_375"] = json.loads(c.js("document.getElementById('va-perf-check').textContent"))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert alive(hb.prof) == []

    base_path = V3D.parents[2] / "docs" / "handoffs" / "perf_baseline.json"
    baseline = json.loads(base_path.read_text(encoding="utf-8")) if base_path.exists() else {}
    for label, res in results.items():
        print(f"va-perf-check ({label}):", json.dumps(res, indent=1))
        _assert_report(res)
        if label in baseline:
            for sc_name in ("effort", "fe_stress"):
                b_ref = baseline[label]["scenarios"][sc_name]["stages"]["setU.refreshEffort"]["median_ms"]
                c_ref = res["scenarios"][sc_name]["stages"]["setU.refreshEffort"]["median_ms"]
                assert c_ref <= 0.4 * b_ref, (label, sc_name, c_ref, b_ref)
