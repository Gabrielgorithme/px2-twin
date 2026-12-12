"""LIMB-ROOT-TWIN: LIMB-ROOT's solved root and tip fields on the twin's limbs, and the limbs in the mesh view.

Data checks (no browser): data/fe_fields/limb_root/twin_limb_root.json is what tools/fe/limb_root_twin.py builds from
the committed LIMB-ROOT fields (source hashes), its drawn extrema equal LIMB-ROOT's tables at every state, and every
FE-LIMB limb case maps to a LIMB-ROOT state except dry fire (no LIMB-ROOT state: the mask stays).
Browser check: with the FE colours on, every limb draws its root and tip patches with the state beside its FE-LIMB case,
the drawn peaks equal the tables, the patches lie on the posed limb at three samples, the mesh view draws the limbs'
element lines, and the frame time with and without the patches is stated.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
V3D = Path(__file__).resolve().parent
SRC = REPO / "data" / "fe_fields" / "limb_root"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(V3D / "checks"))


def _twin() -> dict:
    return json.loads((SRC / "twin_limb_root.json").read_text(encoding="utf-8"))


def test_twin_file_is_current_and_peaks_equal_tables():
    js = _twin()
    assert js["format"] == "px2.limb_root_twin"
    for name, h in js["source_files"].items():
        assert hashlib.sha256((SRC / name).read_bytes()).hexdigest()[:16] == h, f"{name} changed: python -m tools.fe.limb_root_twin"
    res = json.loads((REPO / "docs" / "fe" / "limb_root" / "results.json").read_text(encoding="utf-8"))
    for stn, rec in js["states"].items():
        row = {k: next(o for o in res[k] if o["state"] == stn and o.get("mat", "nom") == "nom" and o.get("mu") == 0.2
                       and o.get("dens", 1) == 1 and o.get("geo", "cad") == "cad") for k in ("root", "tip")}
        r, t = rec["root"], rec["tip"]
        # LIMB-ROOT tables: root tension max / compression min, tip exit-zone tension max / compression min
        assert r["drawn_max_pct"] == pytest.approx(row["root"]["top_max_pct"], abs=1e-6), stn
        assert r["drawn_min_pct"] == pytest.approx(row["root"]["bot_min_pct"], abs=1e-6), stn
        assert t["drawn_max_pct"] == pytest.approx(row["tip"]["exit_zone"]["top_max_pct"], abs=1e-6), stn
        assert t["drawn_min_pct"] == pytest.approx(row["tip"]["exit_zone"]["bot_min_pct"], abs=1e-6), stn
        assert max(max(c) for c in r["eps_pct"]) == r["drawn_max_pct"] and min(min(c) for c in r["eps_pct"]) == r["drawn_min_pct"]
        assert r["x"][0] == -58.0 and r["x"][-1] == js["root_s_range"][1] == 30.0
        assert t["x"][0] == js["tip_a_range"][0] >= -3.0 and t["x"][-1] == 17.0
    # the converged compression face under the crown is carried for the label (LIMB-ROOT 5d)
    assert js["states"]["full"]["root"]["contact_strain"]["converged_min_pct"] == pytest.approx(-0.9919, abs=1e-4)
    assert js["states"]["rear_stop"]["root"]["contact_strain"]["converged_min_pct"] == pytest.approx(-1.0218, abs=1e-4)
    # FE-LIMB cases -> LIMB-ROOT states (dry fire: none)
    man = json.loads((REPO / "data" / "fe_fields" / "manifest.d" / "FE-LIMB.json").read_text(encoding="utf-8"))
    cases = {e["load_case"] for e in man["entries"]}
    assert set(js["case_map"]) == cases - {"dry_fire_EA300_E35"}
    assert all(v in js["states"] for v in js["case_map"].values())
    # mesh: LIMB-ROOT's base-mesh limb columns, 16 layers; FE-LIMB's 61 beam stations
    assert js["mesh"]["root"]["n_layers"] == js["mesh"]["tip"]["n_layers"] == 16
    assert len(js["mesh"]["beam_stations_s"]) == 61


def test_twin_file_rebuilds_identically():
    from tools.fe.limb_root_twin import build

    assert json.loads(json.dumps(build(), separators=(",", ":"))) == _twin()


def test_twin_file_served_and_not_a_field():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.twin.fe_fields import discover_fe_fields

    r = TestClient(app).get("/api/fe_fields/limb_root/twin_limb_root.json")
    assert r.status_code == 200 and r.json()["format"] == "px2.limb_root_twin"
    assert "twin_limb_root" not in json.dumps(discover_fe_fields())


# ------------------------------------------------------------------------------------------------ browser
JS_RUN = r"""
window.__lr = null; window.__lrStage = "start";
(async () => {
  const V = window.PX2V, S = V.S, out = {};
  const raf2 = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  out.requests_before_fe = performance.getEntriesByType("resource").filter((e) => /twin_limb_root/.test(e.name)).length;
  const tw = performance.now();
  while (performance.now() - tw < 300000 && !(S.anim && Object.keys(S.anim.limbs || {}).length >= 4)) await new Promise((r) => setTimeout(r, 500));
  V.setFeStress(true);
  const t0 = performance.now();
  while (performance.now() - t0 < 300000) {
    if (!S.feStressOn) { V.setFeStress(false); V.setFeStress(true); } // the FE catalogue may land after the first toggle
    V.draw(); await new Promise((r) => setTimeout(r, 250));
    const st = V.limbRoot();
    if (st && st.loaded && Object.keys(st.limbs).length >= 4 && Object.values(st.limbs).every((l) => l.patches.root.visible)) break;
  }
  out.load_ms = Math.round(performance.now() - t0);
  window.__lrStage = "loaded " + JSON.stringify(V.limbRoot()).slice(0, 600);
  const ns = S.payload.samples.length;
  const ph = (i) => S.payload.samples[i].phase;
  let latched = 0;
  for (let i = 0; i < ns; i++) if (ph(i) === "trigger_pull") latched = i;
  const shot = [...Array(ns).keys()].find((i) => ph(i) === "launch");
  // distance from patch vertices to the posed limb mesh (brute force over the limb's triangles)
  const distTo = (geom, pts) => {
    const P = geom.attributes.position.array, I = geom.index ? geom.index.array : null;
    const nT = I ? I.length / 3 : P.length / 9;
    const out = [];
    for (const q of pts) {
      let best = Infinity;
      for (let f = 0; f < nT; f++) {
        const ids = [0, 1, 2].map((k) => (I ? I[3 * f + k] : 3 * f + k));
        const v = ids.map((i) => [P[3 * i], P[3 * i + 1], P[3 * i + 2]]);
        best = Math.min(best, triDist(q, v[0], v[1], v[2]));
      }
      out.push(best);
    }
    return out;
  };
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  function triDist(p, a, b, c) { // Ericson, closest point on triangle
    const ab = sub(b, a), ac = sub(c, a), ap = sub(p, a);
    const d1 = dot(ab, ap), d2 = dot(ac, ap);
    let q;
    if (d1 <= 0 && d2 <= 0) q = a;
    else {
      const bp = sub(p, b), d3 = dot(ab, bp), d4 = dot(ac, bp);
      const cp = sub(p, c), d5 = dot(ab, cp), d6 = dot(ac, cp);
      const vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
      if (d3 >= 0 && d4 <= d3) q = b;
      else if (d6 >= 0 && d5 <= d6) q = c;
      else if (vc <= 0 && d1 >= 0 && d3 <= 0) { const v = d1 / (d1 - d3); q = [a[0] + v * ab[0], a[1] + v * ab[1], a[2] + v * ab[2]]; }
      else if (vb <= 0 && d2 >= 0 && d6 <= 0) { const w = d2 / (d2 - d6); q = [a[0] + w * ac[0], a[1] + w * ac[1], a[2] + w * ac[2]]; }
      else if (va <= 0 && (d4 - d3) >= 0 && (d5 - d6) >= 0) { const w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); q = [b[0] + w * (c[0] - b[0]), b[1] + w * (c[1] - b[1]), b[2] + w * (c[2] - b[2])]; }
      else { const den = 1 / (va + vb + vc), v = vb * den, w = vc * den; q = [a[0] + ab[0] * v + ac[0] * w, a[1] + ab[1] * v + ac[1] * w, a[2] + ab[2] * v + ac[2] * w]; }
    }
    const d = sub(p, q);
    return Math.sqrt(dot(d, d));
  }
  out.samples = [];
  for (const k of [0, latched, shot]) {
    V.setSample(k); V.draw(); await raf2();
    const st = V.limbRoot();
    const row = { sample: k, phase: ph(k), gen: S._answerGen ?? null, limbs: {} };
    for (const [node, l] of Object.entries(st.limbs)) {
      const r = S.limbRoot.rigs.get(l.sid);
      const limbGeom = S.byNode[node].mesh.geometry;
      const dd = [], far = [];
      for (const kind of ["root", "tip"]) {
        const p = r.patches[kind];
        const a = p.positions(); // the patch's vertices in the shared patch mesh
        const pts = [];
        const idx = [];
        for (let i = 0; i < p.st.length; i += 37) { pts.push([a[3 * i], a[3 * i + 1], a[3 * i + 2]]); idx.push(i); }
        const d = distTo(limbGeom, pts);
        d.forEach((v, j) => { if (v > 1 && far.length < 12) far.push([kind, +(p.st[idx[j]] - (kind === "root" ? r.lb.s0 : r.lb.sT)).toFixed(2), idx[j] % 18, +v.toFixed(2)]); });
        dd.push(...d);
      }
      dd.sort((x, y) => x - y);
      const tipT = r.lb.tip?.M?.elements;
      row.limbs[node] = { case: l.case, state: l.state, shown: l.shown,
        root: l.patches.root.drawn, tip: l.patches.tip.drawn,
        dist_p50: +dd[Math.floor(dd.length / 2)].toFixed(4), dist_p95: +dd[Math.floor(0.95 * dd.length)].toFixed(4), dist_max: +dd[dd.length - 1].toFixed(4),
        far, diag: l.diag, tip_moved: tipT ? +Math.hypot(tipT[12], tipT[13], tipT[14]).toFixed(2) : null };
    }
    if (k === 0) { // diagnostic: one limb's patch column 2 (every ring point) and the limb geometry it is measured on
      const [node0, l0] = Object.entries(st.limbs)[0];
      const r0 = S.limbRoot.rigs.get(l0.sid), g0 = S.byNode[node0].mesh.geometry;
      out.probe = { node: node0, limb_vertices: g0.attributes.position.count, indexed: !!g0.index };
      for (const kind of ["root", "tip"]) {
        const p = r0.patches[kind], a = p.positions();
        const ids = [...Array(18).keys()].map((j) => 36 + j);
        const pts = ids.map((i) => [a[3 * i], a[3 * i + 1], a[3 * i + 2]]);
        out.probe[kind] = { st: p.st[37], off: ids.map((i) => +p.off[i].toFixed(3)), p0_37: [...p.P0.slice(111, 114)].map((v) => +v.toFixed(3)),
          pos_37: pts[1].map((v) => +v.toFixed(3)), d: distTo(g0, pts).map((v) => +v.toFixed(3)) };
      }
    }
    out.samples.push(row);
    window.__lrStage = "sample " + k;
  }
  // frame time, FE colours on, mesh off: without and with the root / tip patches (same page, same run)
  V.setSample(latched); V.draw(); await raf2();
  const LR = S.limbRoot;
  S.limbRoot = null; LR.group.visible = false; LR.meshGroup.visible = false;
  window.__lrStage = "frame";
  out.frame_without = (await V.frameTime(20, true)).frame;
  S.limbRoot = LR;
  out.frame_with = (await V.frameTime(20, true)).frame;
  // mesh view: the limbs' element lines
  window.__lrStage = "mesh";
  V.setFeMesh(true);
  const t1 = performance.now();
  while (performance.now() - t1 < 120000) {
    V.draw(); await raf2();
    const st = V.limbRoot();
    if (Object.values(st.limbs).every((l) => l.lines.visible)) break;
  }
  const st = V.limbRoot();
  out.mesh = Object.fromEntries(Object.entries(st.limbs).map(([n, l]) => [n, l.lines]));
  out.frame_mesh_on = (await V.frameTime(20, true)).frame;
  S.limbRoot = null; LR.group.visible = false; LR.meshGroup.visible = false;
  out.frame_mesh_on_without = (await V.frameTime(20, true)).frame;
  S.limbRoot = LR;
  V.setFeMesh(false); V.draw(); await raf2();
  out.mesh_off_hides = !S.limbRoot.meshGroup.visible;
  out.poses = V.limbRoot().poses; out.last_pose_ms = V.limbRoot().lastPoseMs;
  return JSON.stringify(out);
})().then((r) => { window.__lr = r; }, (e) => { window.__lr = JSON.stringify({ error: String(e) + " " + (e.stack || "") }); });
"""


def test_limb_root_twin_browser(twin_server):
    from browser_life import Headless
    from headless_dump import alive, kill_profile
    from render_checks import BROWSERS, QUIET_FLAGS

    browser = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        pytest.skip("no headless browser")
    import urllib.request
    warm = urllib.request.Request(  # as test_view_mesh: warm the default timeline before the page asks for it
        f"{twin_server}/api/twin/timeline",
        data=json.dumps({"build": "p2_pick", "bolt_gr": 250, "dry_fire": False, "ea_kN": 300, "n": 241,
                         "include_shapes": True, "effort": True, "ringdown": True, "smooth": True, "fe": True}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(warm, timeout=180) as r:
        assert r.status == 200
    gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    hb = Headless(browser, 1600, 1000, gpu, QUIET_FLAGS, tag="px2limbroot_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&theme=light")
        c.wait("!!(window.PX2V && window.PX2V.ready === true && window.PX2V.limbRoot)", 600)
        c.js(JS_RUN, await_promise=False)
        c.wait("!!window.__lr", 1500)
        res = json.loads(c.js("window.__lr"))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert alive(hb.prof) == []
    print("limb-root-twin:", json.dumps(res, indent=1))
    out = REPO / "audit_out" / "limb_root_twin_browser.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    assert "error" not in res, res.get("error")
    assert res["requests_before_fe"] == 0
    js = _twin()
    for row in res["samples"]:
        assert len(row["limbs"]) == 4
        for node, l in row["limbs"].items():
            stn = js["case_map"][l["case"]]
            assert l["shown"] and l["state"] == stn, (row["sample"], node)
            rec = js["states"][stn]
            for kind in ("root", "tip"):  # drawn peaks equal LIMB-ROOT's tables (float32-free: computed in JS doubles)
                assert l[kind]["max_pct"] == pytest.approx(rec[kind]["drawn_max_pct"], abs=1e-9), (node, kind)
                assert l[kind]["min_pct"] == pytest.approx(rec[kind]["drawn_min_pct"], abs=1e-9), (node, kind)
            # on the posed limb: VIEW-MESH's position limits (p95 <= 0.25 mm, max <= 1.0 mm; the GLB's faceted rounds and
            # end corners against the patch's 9-point R 2.5 rounds), median ~0 (a pose error moves it by millimetres)
            assert l["dist_p50"] <= 0.05 and l["dist_p95"] <= 0.25 and l["dist_max"] <= 1.0, (row["sample"], node, l)
    for n, m in res["mesh"].items():
        assert m["visible"] and m["n_segments"] > 5000, n
    assert res["mesh_off_hides"] is True
