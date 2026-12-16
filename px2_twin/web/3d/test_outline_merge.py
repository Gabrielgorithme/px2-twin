"""TOY-OUTLINE: the outlines of the parts that never move, drawn from one merged geometry (outline_merge.js).

Model against model, computed in the test: the static set against Animator.update at every sample, the merged path
against the per-part path in the same browser session (draw calls, uploads, pixels). No reference number is pinned
except the spec's fixed picture tolerance (6 views, at most 0.05 % of pixels differing by more than 3/255).
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless  # noqa: E402
from headless_dump import alive, kill_profile  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
PAGE = "/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&aa=0"
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.S.payload && PX2V.S.outlineMerge"
PIXEL_PCT_MAX = 0.05  # TOY-OUTLINE spec, fixed before measuring: at most 0.05 % of pixels differ by more than 3/255
VIEWS = 6


def test_outline_files_lf_and_no_external_urls():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    for p in (V3D / "outline_merge.js", V3D / "ws_v" / "a" / "outline_check.js", V3D / "looks.js"):
        b = p.read_bytes()
        assert b"\r\n" not in b, p.name
        assert not pat.search(b.decode("utf-8")), p.name


def test_static_set_is_computed_not_listed():
    src = (V3D / "outline_merge.js").read_text(encoding="utf-8")
    # no CAD node name (they all carry "#<n>") is typed in the module: the set comes from the payload
    assert not re.search(r"[\"'`][^\"'`\n]*#\d+[\"'`]", src)
    assert "payload.samples" in src and "anim.pose(" in src


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_merged_outlines_same_picture_fewer_draws_no_uploads(twin_server):
    gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server"]
    if os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1":
        gpu.append("--no-sandbox")
    hb = Headless(BROWSER, 1600, 1000, gpu, QUIET_FLAGS, tag="px2outl_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 300)  # boot wait (harness time, not a gate), as the other browser tests here
        c.js("window.__outlineHome = { pos: PX2V.camera.position.toArray(), tgt: PX2V.controls.target.toArray() }")
        res = c.js("(async () => { const m = await import('/web/3d/ws_v/a/outline_check.js'); return JSON.stringify(await m.outlineCheck()); })()")
        res = json.loads(res)

        # ?outlines=0: no outline drawn on either path
        c.goto(f"{twin_server}{PAGE}&outlines=0")
        c.wait(READY, 300)
        off = c.js("""(() => { const V = PX2V, L = V.S.looks, R = L.renderer;
            const n = () => { V.draw(); return R.info.render.calls; };
            L.setOutlineMerge(true); const a = n(); L.setOutlineMerge(false); const b = n(); L.setOutlineMerge(true);
            return { group_visible: L.edgeGroup.visible, merged: a, per_part: b, built: !!L.merged }; })()""")
        # ?outlines=parts: one outline per part (the path before TOY-OUTLINE)
        c.goto(f"{twin_server}{PAGE}&outlines=parts")
        c.wait(READY, 300)
        parts = c.js("""(() => { const L = PX2V.S.looks; return { merge: L.outlineMerge,
            in_scene: (L.merged?.groups || []).some((g) => !!g.line.parent), group_visible: L.edgeGroup.visible }; })()""")
        # ?outlines=static: the static merge only (the spec's literal variant), moving bodies keep one outline per part
        c.goto(f"{twin_server}{PAGE}&outlines=static")
        c.wait(READY, 300)
        static_only = c.js("""(() => { const L = PX2V.S.looks; return { groups: L.merged.groups.map((g) => g.key),
            static: PX2V.S.outlineMerge.static }; })()""")
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert alive(hb.prof) == []
    print("outline_check:", json.dumps(res, indent=1))
    print("outlines=0:", off, "outlines=parts:", parts, "outlines=static:", static_only)

    # the static set: computed from the payload, and Animator.update agrees at every sample
    assert res["n_samples"] > 100 and res["n_static"] > 0
    assert res["merged_built"] is True
    assert res["static_moved_in_animator"] == [], res["static_moved_in_animator"]
    assert res["body_parts_apart_in_animator"] == [], res["body_parts_apart_in_animator"]
    assert res["rigid_or_rule_never_moved"] == [], res["rigid_or_rule_never_moved"]
    assert res["moving_by_kind"].get("bends", 0) >= 2 and res["moving_by_kind"].get("tube", 0) >= 1
    assert res["merged_index"] == res["merged_index_expected"] > 0
    assert res["merged_vertex_mismatch"] == 0
    assert res["merged_uniform_vec4"] * 4 >= res["n_parts"] and res["merged_uniform_vec4"] <= 64  # phone budget: 256

    # draw calls: one draw per group replaces one per drawn member outline
    for k, v in res["calls"].items():
        assert v["fewer"] == res["expected_fewer"] > 0, (k, v, res["expected_fewer"])

    # uploads: none while colours flip and three static parts are hidden and shown; the state did follow
    up = res["uploads"]
    assert len(res["toggled_parts"]) == 3
    assert all(v == 0 for v in up["gl"].values()), up["gl"]
    assert up["hidden_state"] == [0, 0, 0] and all(s in (1, 2) for s in up["shown_state"]) and up["shown_matches_before"]
    assert up["state_changed_by_colour"] > 0, "the effort colours flip some outlines between dark and light"

    # the picture: the spec's 6 views, then the behaviours, path against path
    assert len(res["pixels"]) == VIEWS
    for k, v in {**res["pixels"], **{f"beh:{a}": b for a, b in res["behaviours"].items() if isinstance(b, dict) and "px" in b}}.items():
        assert v["lit"] > 0.05 * v["px"], (k, v)  # something was drawn
        assert v["layers_ok"], (k, v)
        assert v["differ_pct"] <= PIXEL_PCT_MAX, (k, v)
    assert res["cutaway"]["n"] > 0 and res["cutaway"]["merged_state_zero"]
    beh = res["behaviours"]
    assert beh["selected_state"] in (1, 2)
    sw = beh["switch_off_calls"]
    assert sw["group_visible"] is False and sw["merged"] == sw["per_part"]

    assert off["group_visible"] is False and off["merged"] == off["per_part"] and off["built"] is True
    assert parts == {"merge": False, "in_scene": False, "group_visible": True}
    assert static_only == {"groups": ["static"], "static": res["n_static"]}
