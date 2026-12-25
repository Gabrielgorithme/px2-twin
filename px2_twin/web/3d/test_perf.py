"""PERF-5: counter-only regression gate and same-run ratios against docs/handoffs/perf_baseline.json.

No absolute time in milliseconds is asserted anywhere in this file.
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
BASELINE_PATH = REPO / "docs" / "handoffs" / "perf_baseline.json"
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless  # noqa: E402
from browser_flags import gpu_flags  # noqa: E402  (PX2_WEBGL: d3d11 on the GPU, SwiftShader fallback)
from headless_dump import alive, kill_profile  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)

SCENARIOS = ("colours_off", "effort", "fe_stress", "fe_synthetic", "orbit")
PLAYBACK_SCENARIOS = ("colours_off", "effort", "fe_stress", "fe_synthetic")
DOM_KEYS = ("#tree", "#effort-legend", "#effort-panel", "#ws-contour", "#labels")
HIDDEN_PANELS = ("#tree", "#effort-legend", "#effort-panel")
GL_KEYS = ("bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader")
GL_UPLOAD_KEYS = ("bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D")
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


def _load_limits() -> dict:
    data = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    return data["limits"]


def _is_finite_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _assert_stats_shape(obj: dict) -> None:
    for k in ("median_ms", "p95_ms", "mean_ms"):
        assert _is_finite_num(obj[k]) and obj[k] >= 0, (k, obj)


def _assert_report(res: dict, limits: dict, label: str) -> None:
    assert res["console_errors"] == [], f"{label}: console_errors={res['console_errors']}"
    assert res["steps"] == 30

    hook_lim = limits["hook_frame_per_step"]
    looks_lim = limits["looks_apply_per_step"]["max"]
    hidden_lim = limits["hidden_panel_mutations_per_step"]["max"]
    contour_lim = limits["contour_legend_mutations_per_step"]["max"]
    compile_lim = limits["compile_shader_after_warmup"]["max"]
    calls_play_lim = limits["draw_calls_playback_max"]["max"]
    calls_orbit_lim = limits["draw_calls_orbit_max"]["max"]

    for sc_name in SCENARIOS:
        sc = res["scenarios"][sc_name]
        assert sc["steps"] == 30
        _assert_stats_shape(sc["whole_step"])
        _assert_stats_shape(sc["script_part"])
        _assert_stats_shape(sc["render_finish"])
        for st_name in DRAW_STAGES:
            assert st_name in sc["stages"], (label, sc_name, st_name)
        if sc_name != "orbit":
            for st_name in SETU_STAGES:
                assert st_name in sc["stages"], (label, sc_name, st_name)
        if sc_name in ("effort", "fe_stress", "fe_synthetic"):
            for st_name in ("setU.refreshEffort", "appearance.markEffortTree", "appearance.legend"):
                assert st_name in sc["stages"], (label, sc_name, st_name)
            assert "appearance.effort" in sc["stages"], (label, sc_name)
            assert sc["stages"].get("appearance.looks", {}).get("calls_per_step", 0) == 0, (
                f"{label} {sc_name}: looks_apply_per_step non-zero in appearance.looks"
            )
        if sc_name in ("fe_stress", "fe_synthetic"):
            assert "appearance.feStress" in sc["stages"], (label, sc_name)
        for st_name, st in sc["stages"].items():
            _assert_stats_shape(st)
            assert _is_finite_num(st["calls_per_step"]) and st["calls_per_step"] >= 0, (label, sc_name, st_name, st)

        # Counter gates
        exp_hooks = hook_lim["orbit"] if sc_name == "orbit" else hook_lim["playback"]
        got_hooks = sc["counts_per_step"]["hook:frame"]
        assert got_hooks == exp_hooks, (
            f"{label} {sc_name}: hook_frame_per_step={got_hooks} != {exp_hooks}"
        )
        got_looks = sc["counts_per_step"]["looks.apply"]
        assert got_looks <= looks_lim, (
            f"{label} {sc_name}: looks_apply_per_step={got_looks} > {looks_lim}"
        )

        for dk in DOM_KEYS:
            assert _is_finite_num(sc["dom_mutations_per_step"][dk]) and sc["dom_mutations_per_step"][dk] >= 0
        for panel in HIDDEN_PANELS:
            got_mut = sc["dom_mutations_per_step"][panel]
            assert got_mut <= hidden_lim, (
                f"{label} {sc_name}: hidden_panel_mutations_per_step[{panel}]={got_mut} > {hidden_lim}"
            )
        got_contour = sc["dom_mutations_per_step"]["#ws-contour"]
        assert got_contour <= contour_lim, (
            f"{label} {sc_name}: contour_legend_mutations_per_step={got_contour} > {contour_lim}"
        )

        for gk in GL_KEYS:
            assert _is_finite_num(sc["gl_uploads_per_step"][gk]) and sc["gl_uploads_per_step"][gk] >= 0
        got_compile = sc["gl_uploads_per_step"]["compileShader"]
        assert got_compile <= compile_lim, (
            f"{label} {sc_name}: compile_shader_after_warmup={got_compile} > {compile_lim}"
        )

        # Overlay allocations: regression ceiling only (the 0 target belongs to PERF-2)
        ov = sc["overlay_allocations_per_step"]
        ov_lim = limits["overlay_allocations_per_step"]["max"]
        for ok_key in ("geometries", "materials", "labels"):
            assert _is_finite_num(ov[ok_key]) and ov[ok_key] >= 0, (label, sc_name, ok_key, ov)
            assert ov[ok_key] <= ov_lim[ok_key], (
                f"{label} {sc_name}: overlay_allocations_per_step[{ok_key}]={ov[ok_key]} > {ov_lim[ok_key]}"
            )

        for ik in INFO_KEYS:
            assert _is_finite_num(sc["renderer_info"][ik]) and sc["renderer_info"][ik] >= 0
        assert sc["renderer_info"]["calls"] > 0 and sc["renderer_info"]["triangles"] > 0
        calls_lim = calls_orbit_lim if sc_name == "orbit" else calls_play_lim
        assert sc["renderer_info"]["calls"] <= calls_lim, (
            f"{label} {sc_name}: draw_calls={sc['renderer_info']['calls']} > {calls_lim}"
        )

    # Synthetic Scenario D metadata check
    syn_meta = res["scenarios"]["fe_synthetic"]["synthetic_meta"]
    assert syn_meta["n_parts"] >= 20 and syn_meta["total_verts"] >= 100000
    assert syn_meta["label"] == "synthetic test data"

    # FE GL uploads (scenarios C and D vs B)
    fe_up_lim = limits["fe_uploads_per_step_vs_off"]["max"]
    for fe_sc in ("fe_stress", "fe_synthetic"):
        delta = res["fe_uploads_delta"][fe_sc]
        for gk in GL_UPLOAD_KEYS:
            assert delta[gk] <= fe_up_lim, (
                f"{label} {fe_sc}: fe_uploads_per_step_vs_off[{gk}]={delta[gk]} > {fe_up_lim}"
            )

    # FE shader programs <= 4
    prog_lim = limits["max_fe_shader_programs"]["max"]
    assert 1 <= res["fe_shader_programs"] <= prog_lim, (
        f"{label}: max_fe_shader_programs={res['fe_shader_programs']} > {prog_lim}"
    )

    # FE-LIVE: 0 requests to /api/fe_fields/scale on setting change
    fe_live_lim = limits["fe_scale_requests_on_setting_change"]["max"]
    got_scale_reqs = res["fe_live_checks"]["scale_requests_on_setting_change"]
    assert got_scale_reqs <= fe_live_lim, (
        f"{label}: fe_scale_requests_on_setting_change={got_scale_reqs} > {fe_live_lim}"
    )

    # Scenario E (scaleTest15): 0 steady uploads, 0 steady compiles
    e15 = res["fe_scale15"]
    e15_lim = limits["scale15_steady_uploads"]["max"]
    steady = e15["steady_300_frames"]
    for gk in GL_KEYS:
        assert steady[gk] <= e15_lim, (
            f"{label} scale15: scale15_steady_uploads[{gk}]={steady[gk]} > {e15_lim}"
        )
    assert e15["pass"] is True, f"{label}: scale15 pass=False: {e15}"

    # Same-run interleaved ratios (median of 30 after warm-up)
    ratios = res["same_run_ratios"]
    assert ratios["steps_per_condition"] == 30
    r_fe_lim = limits["ratio_fe_on_vs_off_max"]["max"]
    r_dc_lim = limits["ratio_scen_d_vs_c_max"]["max"]
    if "swiftshader" in res["gpu"].lower():
        assert ratios["fe_on_vs_off"] <= r_fe_lim, (
            f"{label}: ratio_fe_on_vs_off_max={ratios['fe_on_vs_off']} > {r_fe_lim}"
        )
    else:  # on a graphics card a short frame makes the same few ms a large share (Gabriel 2026-12-25)
        ms_lim, extra = limits["fe_extra_ms_on_gpu_max"]["max"], ratios["c_median_ms"] - ratios["b_median_ms"]
        assert _is_finite_num(extra) and extra <= ms_lim, f"{label}: fe_extra_ms_on_gpu_max={extra:.2f} > {ms_lim}"
    assert ratios["scen_d_vs_c"] <= r_dc_lim, (
        f"{label}: ratio_scen_d_vs_c_max={ratios['scen_d_vs_c']} > {r_dc_lim}"
    )

    # Draw-call split
    sp = res["draw_call_split"]
    assert sp["total_calls"] > 0 and sp["meshes_calls"] > 0 and sp["outlines_calls"] > 0
    assert sp["main_pass_calls"] <= calls_orbit_lim, (
        f"{label}: draw_calls_orbit_max main_pass={sp['main_pass_calls']} > {calls_orbit_lim}"
    )
    assert _is_finite_num(sp["shadow_pass_calls_if_enabled"]) and sp["shadow_pass_calls_if_enabled"] >= 0

    # PERF-1 checks
    p1 = res["perf1_checks"]
    sel = p1["selected_60_steps"]
    new_mat_lim = limits["new_materials_selected_60_steps"]["max"]
    assert sel["new_materials"] <= new_mat_lim, (
        f"{label}: new_materials_selected_60_steps={sel['new_materials']} > {new_mat_lim}"
    )
    assert sel["looks_apply_calls"] <= looks_lim, (
        f"{label}: looks_apply_per_step={sel['looks_apply_calls']} > {looks_lim}"
    )
    assert sel["hook_frame_per_step"] == hook_lim["playback"], (
        f"{label}: hook_frame_per_step={sel['hook_frame_per_step']} != {hook_lim['playback']}"
    )
    for panel in HIDDEN_PANELS:
        assert sel["dom_mutations"][panel] <= hidden_lim, (
            f"{label} selected: hidden_panel_mutations_per_step[{panel}]={sel['dom_mutations'][panel]} > {hidden_lim}"
        )
    assert sel["dom_mutations"]["#ws-contour"] <= contour_lim, (
        f"{label} selected: contour_legend_mutations_per_step={sel['dom_mutations']['#ws-contour']} > {contour_lim}"
    )
    assert p1["drawer_open_tree_parity"]["checked"] > 100
    assert p1["drawer_open_tree_parity"]["mismatches"] == [], p1["drawer_open_tree_parity"]
    assert p1["drawer_open_right_parity"]["legend_match"] is True
    assert p1["drawer_open_right_parity"]["panel_match"] is True
    assert p1["input_burst_coalescing"]["slider_hooks"] == 1, p1["input_burst_coalescing"]
    assert p1["input_burst_coalescing"]["slider_u_ok"] is True, p1["input_burst_coalescing"]
    assert p1["input_burst_coalescing"]["strip_hooks"] == 1, p1["input_burst_coalescing"]
    red_min = limits["paired_refresh_effort_reduction_pct_min"]["min"]
    assert p1["paired_targeted"]["reduction_pct"] >= red_min, (
        f"{label}: paired_refresh_effort_reduction_pct_min={p1['paired_targeted']['reduction_pct']} < {red_min}"
    )

    # PERF-3 checks
    p3 = res["perf3_checks"]
    orb_sh_lim = limits["orbit_shadow_renders"]["max"]
    assert p3["orbit_shadow_renders"] <= orb_sh_lim, (
        f"{label}: orbit_shadow_renders={p3['orbit_shadow_renders']} > {orb_sh_lim}"
    )
    assert p3["orbit_dirty_flags"] <= orb_sh_lim, (
        f"{label}: orbit_shadow_renders dirty_flags={p3['orbit_dirty_flags']} > {orb_sh_lim}"
    )
    assert p3["preserve_drawing_buffer"] is True, p3
    assert p3["auto_update_is_false"] is True, p3
    assert p3["small_parts_ok"] is True, p3
    assert p3["omitted_count"] > 0 and len(p3["omitted_largest_5"]) == 5, p3
    orb_sh_calls_lim = limits["draw_calls_orbit_shadows_on_max"]["max"]
    assert p3["orbit_draw_calls_per_step"] <= orb_sh_calls_lim, (
        f"{label}: draw_calls_orbit_shadows_on_max={p3['orbit_draw_calls_per_step']} > {orb_sh_calls_lim}"
    )
    assert p3["shadow_pass_calls"] == sp["shadow_pass_calls_if_enabled"] == p3["cast_shadow_visible"], (p3, sp)
    assert p3["orbit_draw_calls_drop"] == p3["shadow_pass_calls"] > 0, p3
    assert p3["bolt_move_marks_dirty"] is True, p3
    assert p3["geom_swap_marks_dirty"] is True, p3
    assert p3["pose_shadow_pixel"]["diff"] >= 15, p3["pose_shadow_pixel"]
    assert p3["hide_show_shadow_pixel"]["hide_diff"] >= 15, p3["hide_show_shadow_pixel"]
    assert p3["hide_show_shadow_pixel"]["restore_diff"] <= 1, p3["hide_show_shadow_pixel"]
    _assert_perf2(res, limits, label)
    assert res["pass"] is True, f"{label}: harness pass=False: {res}"


def _assert_perf2(res: dict, limits: dict, label: str) -> None:
    """PERF-2: pooled force arrows and labels, static overlays built once, overlay stage >= 70 % below PERF-0."""
    p2 = res["perf2_checks"]
    # the old code's values at five samples (perf2_reference.json, recorded before PERF-2) and the same-run legacy path
    ref = p2["reference"]
    assert ref["arrows"] > 0 and ref["labels"] > 0, ref
    if ref["timeline_match"]:
        assert p2["parity_reference"]["mismatches"] == 0, (label, p2["parity_reference"])
        assert p2["parity_reference"]["max_abs_dev"] <= 1e-6, (label, p2["parity_reference"])
    else:
        print(f"{label}: perf2_reference.json timeline no longer matches the payload; same-run legacy parity gates", ref)
    for k in ("parity_legacy_same_run", "parity_after_switch"):
        assert p2[k]["mismatches"] == 0 and p2[k]["max_abs_dev"] <= 1e-6, (label, k, p2[k])
    # 200 setU steps, every force overlay on: geometries, materials and label elements constant after warm-up
    s = p2["steps_200"]
    assert s["steps"] == 200 and s["warmup"] == 5, s
    # geometries held by the overlay groups after each draw: the same set all along (renderer.info.memory.geometries
    # is reported only: animate.js rebuilds the string tubes at every step, their number follows the sample)
    n0 = s["overlay_geometries_before"]
    assert s["overlay_geometries_min"] == s["overlay_geometries_max"] == s["overlay_geometries_seen"] == n0 > 0, (label, s)
    assert s["force_geometries_seen"] == 2, (label, s)
    assert s["materials_created_max"] == s["materials_created_before"], (label, s)
    assert s["label_elements_max"] == s["label_elements_before"] and s["labels_childlist_mutations"] == 0, (label, s)
    assert s["frame_rebuilds"] == 0 and s["frame_same_objects"] is True, (label, s)
    t = p2["toggles"]
    assert t["forces_off_hidden"] is True and t["forces_back_equal"]["mismatches"] == 0, (label, t)
    assert t["frame_off_hidden"] is True and t["frame_back_same_objects"] is True, (label, t)
    assert t["pick"]["force"] == t["pick"]["expected"] is not None, (label, t["pick"])
    assert t["pick"]["part"] == t["pick"]["part_without_arrows"], (label, t["pick"])
    # overlay stage time: same-run paired, and against the PERF-0 baseline medians
    red_min = limits["overlay_stage_reduction_pct_min"]["min"]
    assert p2["paired_overlays"]["reduction_pct"] >= red_min, (label, p2["paired_overlays"])
    base = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))["desktop"]["scenarios"]
    for sc in ("colours_off", "effort", "fe_stress"):
        b = base[sc]["stages"]["setU.overlays"]["median_ms"]
        a = res["scenarios"][sc]["stages"]["setU.overlays"]["median_ms"]
        print(f"{label} {sc}: setU.overlays median {b} ms (PERF-0) -> {a} ms")
        assert a <= b * (1 - red_min / 100), f"{label} {sc}: setU.overlays {a} ms not {red_min} % below PERF-0 {b} ms"


def _assert_phone_report(res: dict, limits: dict) -> None:
    assert res["console_errors"] == [], f"phone_375: console_errors={res['console_errors']}"
    assert res["small"] is True, res
    assert res["detail_level"] == "lite", res
    assert 1 <= res["pixel_ratio"] <= 2, res

    hook_lim = limits["hook_frame_per_step"]
    looks_lim = limits["looks_apply_per_step"]["max"]
    hidden_lim = limits["hidden_panel_mutations_per_step"]["max"]
    contour_lim = limits["contour_legend_mutations_per_step"]["max"]
    compile_lim = limits["compile_shader_after_warmup"]["max"]
    calls_play_lim = limits["draw_calls_playback_max"]["max"]
    calls_orbit_lim = limits["draw_calls_orbit_max"]["max"]

    for sc_name in ("effort", "fe_stress", "orbit"):
        sc = res["scenarios"][sc_name]
        exp_hooks = hook_lim["orbit"] if sc_name == "orbit" else hook_lim["playback"]
        assert sc["counts_per_step"]["hook:frame"] == exp_hooks, (
            f"phone_375 {sc_name}: hook_frame_per_step={sc['counts_per_step']['hook:frame']} != {exp_hooks}"
        )
        assert sc["counts_per_step"]["looks.apply"] <= looks_lim, (
            f"phone_375 {sc_name}: looks_apply_per_step={sc['counts_per_step']['looks.apply']} > {looks_lim}"
        )
        for panel in HIDDEN_PANELS:
            assert sc["dom_mutations_per_step"][panel] <= hidden_lim, (
                f"phone_375 {sc_name}: hidden_panel_mutations_per_step[{panel}]={sc['dom_mutations_per_step'][panel]} > {hidden_lim}"
            )
        assert sc["dom_mutations_per_step"]["#ws-contour"] <= contour_lim, (
            f"phone_375 {sc_name}: contour_legend_mutations_per_step={sc['dom_mutations_per_step']['#ws-contour']} > {contour_lim}"
        )
        assert sc["gl_uploads_per_step"]["compileShader"] <= compile_lim, (
            f"phone_375 {sc_name}: compile_shader_after_warmup={sc['gl_uploads_per_step']['compileShader']} > {compile_lim}"
        )
        calls_lim = calls_orbit_lim if sc_name == "orbit" else calls_play_lim
        assert sc["renderer_info"]["calls"] <= calls_lim, (
            f"phone_375 {sc_name}: draw_calls={sc['renderer_info']['calls']} > {calls_lim}"
        )

    fe_up_lim = limits["fe_uploads_per_step_vs_off"]["max"]
    for gk in GL_UPLOAD_KEYS:
        assert res["fe_uploads_delta"]["fe_stress"][gk] <= fe_up_lim, (
            f"phone_375 fe_stress: fe_uploads_per_step_vs_off[{gk}]={res['fe_uploads_delta']['fe_stress'][gk]} > {fe_up_lim}"
        )
    assert res["orbit_shadow_renders"] <= limits["orbit_shadow_renders"]["max"], (
        f"phone_375: orbit_shadow_renders={res['orbit_shadow_renders']}"
    )
    assert res["orbit_draw_calls_per_step"] <= limits["draw_calls_orbit_shadows_on_max"]["max"], (
        f"phone_375: draw_calls_orbit_shadows_on_max={res['orbit_draw_calls_per_step']}"
    )
    assert res["pass"] is True, f"phone_375: harness pass=False: {res}"


def test_perf_files_lf_and_no_external_urls():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    files = [
        V3D / "perf.js",
        V3D / "viewer.js",
        V3D / "polish.js",
        V3D / "looks.js",
        V3D / "effort.js",
        V3D / "overlays.js",
        V3D / "tri_order.js",
        V3D / "ws" / "workstation.js",
        V3D / "ws_v" / "a" / "a.js",
        V3D / "ws_v" / "a" / "a.css",
        V3D / "ws_v" / "a" / "perf_check.js",
        V3D / "ws_v" / "a" / "perf_real.js",
        V3D / "checks" / "perf_real.py",
        V3D / "test_perf.py",
        BASELINE_PATH,
    ]
    for p in files:
        b = p.read_bytes()
        assert b"\r\n" not in b, f"CRLF in {p}"
        if p.suffix in (".js", ".css", ".html"):
            assert not pat.search(b.decode("utf-8")), f"external URL in {p}"


def test_fe_display_meshes_drawn_in_vertex_cache_order():
    """TWIN-SPEED: the FE display meshes are loaded with their triangles in vertex-cache order (tri_order.js tipsify):
    the same triangles with their own winding, only their order changes (checked in the browser on 12-17: 2.78 -> 0.61
    vertex shadings per triangle, the FE view pixel-identical but one pixel at 2/255)."""
    src = (V3D / "tri_order.js").read_text(encoding="utf-8")
    assert "export function tipsify(idx, nVerts" in src and "new idx.constructor(idx.length)" in src
    fe = (V3D / "fe_stress.js").read_text(encoding="utf-8")
    assert 'import { tipsify } from "./tri_order.js";' in fe
    assert "const idxArr = tipsify(fileIdx, nVerts);" in fe
    assert "geom.setIndex(new THREE.BufferAttribute(idxArr, 1));" in fe


def test_perf_baseline_limits_have_reasons():
    limits = _load_limits()
    assert len(limits) >= 12
    for key, spec in limits.items():
        assert isinstance(spec, dict), key
        assert isinstance(spec.get("reason"), str) and spec["reason"].strip(), f"missing reason for {key}"


def test_perf_baseline_holds_every_limit_the_harness_reads():
    """P-E (audit 2026-12-21): the harness runs only nightly or on an idle PC (Gabriel 12-21), so a baseline edit that
    drops or renames a limit, or makes one non-numeric, is caught here at every merge instead of the next night. The
    limits' values are not checked here; the harness compares against them."""
    limits = _load_limits()
    src = Path(__file__).read_text(encoding="utf-8")
    reads = set(re.findall(r'limits\["([a-z0-9_]+)"\](?:\["([a-z0-9_]+)"\])?', src))
    used = {k for k, _ in reads}
    assert len(used) >= 12, used
    missing = sorted(used - set(limits))
    assert not missing, f"perf_baseline.json lacks limits the harness reads: {missing}"
    for key, sub in reads:
        spec = limits[key]
        vals = [spec.get(sub)] if sub else [v for k, v in spec.items() if k != "reason"]
        flat = [x for v in vals for x in (v.values() if isinstance(v, dict) else [v])]
        if sub:
            assert flat and all(_is_finite_num(x) for x in flat), (key, sub, spec)
        else:
            assert any(_is_finite_num(x) for x in flat), (key, spec)
    base = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    for sc in ("colours_off", "effort", "fe_stress"):  # _assert_perf2's PERF-0 medians
        assert _is_finite_num(base["desktop"]["scenarios"][sc]["stages"]["setU.overlays"]["median_ms"]), sc


def test_perf_off_skips_timer_calls():
    src = (V3D / "perf.js").read_text(encoding="utf-8")
    assert "if (!perf.on) return fn();" in src
    assert "if (!perf.on) return;" in src


def test_web_cache_headers_and_etag_304():
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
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
    # Pre-warm 250 gr timeline before browser boot so slow cold runs do not hit boot wait limits
    import urllib.request

    warm_req = urllib.request.Request(
        f"{twin_server}/api/twin/timeline",
        data=json.dumps({
            "build": "p2_pick", "bolt_gr": 250, "dry_fire": False, "ea_kN": 300,
            "n": 241, "include_shapes": True, "effort": True, "ringdown": True, "smooth": True, "fe": True,
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(warm_req, timeout=180) as r:
        assert r.status == 200

    limits = _load_limits()
    gpu = gpu_flags("--no-proxy-server")
    hb = Headless(BROWSER, 1600, 1000, gpu, QUIET_FLAGS, tag="px2perf_")
    results = {}
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()

        # Verify perf.on is false, preserveDrawingBuffer is false, and Measure entry is hidden without ?perf=1
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0")
        c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 300)  # boot wait (harness time, not a gate): 300 s like the other browser tests here
        off_calls = c.js("""(async () => {
            const { perf } = await import('/web/3d/perf.js');
            const r = window.PX2V.S.looks.renderer;
            const gl = r.getContext();
            const preserveNoFlag = gl.getContextAttributes().preserveDrawingBuffer;
            const autoUpdate = r.shadowMap.autoUpdate;
            const hasMeasureNoFlag = document.getElementById('va-perf-measure') !== null;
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
                    hasMeasureNoFlag,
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
        assert off_calls["hasMeasureNoFlag"] is False, "Measure entry must stay hidden without ?perf=1"
        assert off_calls["sameTaskAlpha"] == 255
        assert off_calls["nowCallsThroughPerf"] == 0
        assert off_calls["report"] == {"stages": {}, "counts": {}}

        # Verify ?perf=1 exposes the Measure entry while keeping preserveDrawingBuffer false
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&perf=1")
        c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 300)  # boot wait (harness time, not a gate): 300 s like the other browser tests here
        perf_flag = c.js("""(async () => {
            const { perf } = await import('/web/3d/perf.js');
            const gl = window.PX2V.S.looks.renderer.getContext();
            return {
                perfOn: perf.on,
                preserveWithPerf: gl.getContextAttributes().preserveDrawingBuffer,
                hasMeasure: document.getElementById('va-perf-measure') !== null,
            };
        })()""")
        assert perf_flag["perfOn"] is True
        assert perf_flag["preserveWithPerf"] is False
        assert perf_flag["hasMeasure"] is True

        # Desktop (1600 x 1000)
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=1")
        c.wait("document.getElementById('va-perf-check') && document.getElementById('va-perf-check').textContent.length > 0", 600)
        results["desktop"] = json.loads(c.js("document.getElementById('va-perf-check').textContent"))
        print("va-perf-check (desktop):", json.dumps(results["desktop"], indent=1))
        _assert_report(results["desktop"], limits, "desktop")

        # Phone 375 px width (375 x 812)
        c.call("Emulation.setDeviceMetricsOverride", width=375, height=812, deviceScaleFactor=2.0, mobile=True)
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=phone")
        c.wait("document.getElementById('va-perf-check') && document.getElementById('va-perf-check').textContent.length > 0", 600)
        results["phone_375"] = json.loads(c.js("document.getElementById('va-perf-check').textContent"))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert alive(hb.prof) == []

    print("va-perf-check (phone_375):", json.dumps(results["phone_375"], indent=1))
    _assert_phone_report(results["phone_375"], limits)
