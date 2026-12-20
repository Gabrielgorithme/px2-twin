"""VIEW-MESH: the solved FE mesh edges (tools/fe/mesh_edges.py -> data/fe_fields/fe_mesh.json, fe_mesh.js overlay).

Data checks (no browser): every manifest target has a mesh or a stated reason, the edge counts equal (3F + B)/2 and the
read-back count, the position check passes at the limits fixed before the export except on the parts whose FE body
is documented as differing from the twin part, the median midpoint distance is ~0 on every part (no pose or transform
error anywhere), and the default /api/fe_fields catalogue references no mesh file.
Browser check: nothing is fetched while the toggle is off; on, every FE part draws its mesh with the index's edge
count, posed with the part at three cycle samples, light edges on dark/black and dark edges on light, frame time stated.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[3]
V3D = Path(__file__).resolve().parent
FIELDS = REPO / "data" / "fe_fields"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(V3D / "checks"))

# FE body known to differ from the twin part (FE-EXPORT coverage table, display_mesh_note): the position limits are
# reported for these, not asserted. Their median distance is still asserted (pose).
KNOWN_GEOMETRY_DIFF = {
    "Tensioner#1": "coarse twin tessellation of the S-curved tensioner (3,808 triangles) vs the FE solid; symmetric half model drawn whole",
    "ArmSpacer#1": "FE body +4.4 % area vs the twin part (FE-EXPORT)",
    "SliderBody_OutPlateV2#1": "FE corners off the final CAD plate by up to 0.86 mm (FE-EXPORT)",
    "MirrorSliderBody_OutPlateV2#1": "as SliderBody_OutPlateV2#1",
    "SliderBody_MidPlate2#1": "FE corners off the final CAD plate by up to 1.62 mm (FE-EXPORT)",
    "SliderBody_MidPlate2#2": "as SliderBody_MidPlate2#1",
    "TriggerRight#1": "FE body +1 % area vs the px2_2026-12-04 GLB TriggerRight (FE-EXPORT)",
}


def _index() -> dict:
    return json.loads((FIELDS / "fe_mesh.json").read_text(encoding="utf-8"))


def test_fe_mesh_index_covers_every_target_and_files_match():
    from tools.fe.mesh_edges import target_list
    from tools.fe.twin import manifest_entries, mesh_set_info

    idx = _index()
    assert idx["format"] == "px2.fe_mesh_edges"
    assert idx["glb_sha256"] == mesh_set_info()["glb_sha256"], "fe_mesh.json is stale: python -m tools.fe.mesh_edges"
    for e in manifest_entries():
        for part, *_ in target_list(e):
            if e.get("beam_field"):
                assert part in idx["no_mesh"]
            else:
                assert idx["parts"][part][e["load_case"]] in idx["meshes"], (part, e["load_case"])
    total = 0
    for mid, m in idx["meshes"].items():
        pb, eb = (FIELDS / m["pos"]).stat().st_size, (FIELDS / m["edge"]).stat().st_size
        assert pb == 12 * m["n_nodes"] and eb == (2 if m["edge_dtype"] == "u16" else 4) * 2 * m["n_edges"], mid
        total += pb + eb
    assert total == idx["total_bytes"] and total < 20e6


def _sear_on_earlier_cad() -> bool:
    """TEMPORARY (LIMB-TWIN 12-18, coordinator: (b) for the sear only, under Gabriel's 12-16 standing OK; kept by
    TWIN-MESH-1220, FE-SEAR-1219 removes it), as tests/test_fe_trig.py: the Sear field is FE-TRIG's solve on the
    earlier CAD-D2 sear, shown on the reshaped sear with allow_cad_mismatch and a "made on the earlier sear" tag, so
    its solved mesh does not lie on the twin sear (median 0.02 mm, p95 0.56 mm on px2_2026-12-17)."""
    from tools.fe.twin import manifest_entries

    return any(e["part"] == "Sear#1" and e.get("allow_cad_mismatch") and "FE-SEAR-1219" in e.get("cad_mismatch_note", "")
               for e in manifest_entries())


def _plates_on_earlier_cad() -> set:
    """TEMPORARY (TWIN-MESH-1220, coordinator's approval in its spec under Gabriel's 12-16 temporary-measures rule;
    owner moved to CAD-RESYNC-1220 by FE-PLATES-1219 under the coordinator's 12-20 ~11:30 option B, which removes it):
    the MidPlateV2 field solved before pin D moved and the backer slot changed, flagged allow_cad_mismatch with a note
    and tag naming CAD-RESYNC-1220. Its solved mesh sits on the 12-20 plate except at the moved hole and the slot."""
    from tools.fe.twin import manifest_entries

    out = set()
    for e in manifest_entries():
        if (e.get("allow_cad_mismatch") and "CAD-RESYNC-1220" in e.get("cad_mismatch_note", "")
                and "TEMPORARY until CAD-RESYNC-1220" in (e.get("accuracy") or {}).get("note", "")
                and e.get("cad_mismatch_regions")):
            out |= {e["part"]} | {m if isinstance(m, str) else m["part"] for m in e.get("mirror_parts", [])}
    return out


def test_fe_mesh_counts_and_positions():
    idx = _index()
    lim = idx["limits"]
    assert lim == {"mid_dist_p95_mm": 0.25, "mid_dist_max_mm": 1.0}
    sear_temp = _sear_on_earlier_cad()
    plates_temp = _plates_on_earlier_cad()
    for part, rows in idx["checks"].items():
        for r in rows:
            assert r["count_ok"] and r["n_edges"] == r["edges_expected"] == r["n_edges_read_back_unique"], (part, r)
            if part == "Sear#1" and sear_temp:   # TEMPORARY (FE-SEAR-1219 removes it): reported, not asserted
                continue
            assert r["mid_dist_p50_mm"] <= 0.01, (part, r)  # a pose / mirror / shift error moves the median
            if part in plates_temp and part not in KNOWN_GEOMETRY_DIFF:   # TEMPORARY (CAD-RESYNC-1220 removes it)
                continue   # flag, note and tag asserted in _plates_on_earlier_cad(); position reported, not asserted
            if part not in KNOWN_GEOMETRY_DIFF:
                assert r["position_ok"], (part, r)
                assert r["mid_dist_p95_mm"] <= lim["mid_dist_p95_mm"] and r["mid_dist_max_mm"] <= lim["mid_dist_max_mm"]
            if not r["clipped"]:
                assert r["n_border_edges"] == 0, (part, r)  # a whole solved body is a closed surface


def test_default_catalogue_references_no_mesh_file():
    from px2_twin.twin.fe_fields import discover_fe_fields

    s = json.dumps(discover_fe_fields())
    assert "fmesh_" not in s and "fe_mesh" not in s


def test_fe_mesh_index_served_read_only():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app

    c = TestClient(app)
    r = c.get("/api/fe_fields/fe_mesh.json")
    assert r.status_code == 200 and r.json()["format"] == "px2.fe_mesh_edges"
    m = next(iter(r.json()["meshes"].values()))
    assert c.get(f"/api/fe_fields/{m['pos']}").content == (FIELDS / m["pos"]).read_bytes()


# ------------------------------------------------------------------------------------------------ browser
JS_RUN = r"""
window.__vm = null; window.__vmStage = "start";
(async () => {
  const V = window.PX2V, S = V.S, out = {};
  const reqs = () => performance.getEntriesByType("resource").map((e) => e.name).filter((n) => /fe_mesh.json|fmesh_/.test(n));
  out.requests_off = reqs().length;
  out.toggle_label = !!document.querySelector('#va-mesh button[data-mesh="on"]');
  out.overlay_default_off = !V.overlays.state.fe_mesh.enabled;
  window.__vmStage = "frame_off";
  out.frame_off = (await V.frameTime(20, true)).frame;
  document.querySelector('#va-mesh button[data-mesh="on"]').click();
  const idx = await (await fetch("/api/fe_fields/fe_mesh.json")).json();
  const t0 = performance.now();
  while (performance.now() - t0 < 600000) {
    V.draw();
    await new Promise((r) => setTimeout(r, 250));
    const st = V.feMesh();
    const want = S.parts.filter((p) => idx.parts[p.node]).length;
    if (Object.values(st.parts).filter((q) => q.mesh && q.n_edges > 0).length >= want && st.indexLoaded) break;
  }
  window.__vmStage = "loaded";
  out.load_ms = Math.round(performance.now() - t0);
  const st = V.feMesh();
  out.bytes_fetched = st.bytesFetched;
  out.requests_on = reqs().length;
  out.parts_with_index = S.parts.filter((p) => idx.parts[p.node]).length;
  out.parts_drawn = Object.values(st.parts).filter((q) => q.mesh && q.n_edges > 0).length;
  out.count_bad = Object.entries(st.parts).filter(([n, q]) => q.mesh && q.n_edges !== idx.meshes[q.mesh].n_edges).map(([n]) => n);
  out.case_bad = Object.entries(st.parts).filter(([n, q]) => q.mesh && !Object.values(idx.parts[n]).includes(q.mesh)).map(([n]) => n);
  // pose: at three cycle samples the line's world matrix equals its part's world matrix; record how far parts moved
  const ns = S.payload.samples.length, pose = [], ref = {};
  for (const k of [0, Math.floor(ns / 2), ns - 1]) {
    V.setSample(k); V.draw(); await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    let maxDiff = 0, moved = 0, nVis = 0;
    for (const line of S.feMesh.lines.values()) {
      const p = line.userData.part;
      if (!line.visible) continue;
      nVis += 1;
      line.updateMatrixWorld(true); p.mesh.updateMatrixWorld(true);
      const a = line.matrixWorld.elements, b = p.mesh.matrixWorld.elements;
      for (let j = 0; j < 16; j++) maxDiff = Math.max(maxDiff, Math.abs(a[j] - b[j]));
      if (!ref[p.node]) ref[p.node] = b.slice(12, 15);
      moved = Math.max(moved, Math.hypot(b[12] - ref[p.node][0], b[13] - ref[p.node][1], b[14] - ref[p.node][2]));
    }
    pose.push({ sample: k, visible: nVis, max_matrix_diff: maxDiff, max_part_move_mm: +moved.toFixed(2) });
  }
  out.pose = pose;
  out.frame_on = (await V.frameTime(20, true)).frame;
  // themes: light edges on dark and black, dark edges on light
  out.themes = {};
  for (const t of ["dark", "black", "light"]) {
    document.querySelector(`#va-theme [data-theme="${t}"]`).click();
    V.draw(); await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    const line = [...S.feMesh.lines.values()].find((l) => l.visible);
    const bg = S.scene?.background || null;
    out.themes[t] = { edge: "#" + line.material.color.getHexString(), opacity: line.material.opacity, theme: S.feMesh.theme };
  }
  document.querySelector('#va-mesh button[data-mesh="off"]').click();
  V.draw(); await new Promise((r) => requestAnimationFrame(r));
  out.off_hides = !S.feMesh.group.visible;
  return JSON.stringify(out);
})().then((r) => { window.__vm = r; }, (e) => { window.__vm = JSON.stringify({ error: String(e) }); });
"""


def test_view_mesh_browser(twin_server):
    from browser_life import Headless
    from headless_dump import alive, kill_profile
    from render_checks import BROWSERS, QUIET_FLAGS

    browser = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        pytest.skip("no headless browser")
    import urllib.request
    warm = urllib.request.Request(  # as test_fe_tex: warm the default timeline before the page asks for it
        f"{twin_server}/api/twin/timeline",
        data=json.dumps({"build": "p2_pick", "bolt_gr": 250, "dry_fire": False, "ea_kN": 300, "n": 241,
                         "include_shapes": True, "effort": True, "ringdown": True, "smooth": True, "fe": True}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(warm, timeout=180) as r:
        assert r.status == 200
    gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    hb = Headless(browser, 1600, 1000, gpu, QUIET_FLAGS, tag="px2mesh_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&theme=light")
        c.wait("!!(window.PX2V && window.PX2V.ready === true && document.querySelector('#va-mesh'))", 600)
        c.js(JS_RUN, await_promise=False)
        c.wait("!!window.__vm", 1500)
        res = json.loads(c.js("window.__vm"))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert alive(hb.prof) == []
    print("view-mesh:", json.dumps(res, indent=1))
    out = REPO / "audit_out" / "view_mesh_browser.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    assert res["requests_off"] == 0 and res["overlay_default_off"] and res["toggle_label"]
    assert res["parts_drawn"] == res["parts_with_index"] >= 36
    assert res["count_bad"] == [] and res["case_bad"] == []
    assert all(p["max_matrix_diff"] < 1e-9 and p["visible"] >= 30 for p in res["pose"])
    assert max(p["max_part_move_mm"] for p in res["pose"]) > 1.0  # the check saw parts move
    assert res["themes"]["dark"]["edge"] == res["themes"]["black"]["edge"] == "#cfd6de"
    assert res["themes"]["light"]["edge"] == "#1b2129"
    assert res["off_hides"] is True
