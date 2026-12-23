"""LIMB-ROOT-TWIN: LIMB-ROOT's solved root and tip fields on the twin's limbs, and the limbs in the mesh view.

Data checks (no browser): data/fe_fields/limb_root/twin_limb_root.json is what tools/fe/limb_root_twin.py builds from
the committed LIMB-ROOT fields (source hashes), its drawn extrema equal LIMB-ROOT's tables at every state, and every
FE-LIMB limb case maps to a LIMB-ROOT state except dry fire (no LIMB-ROOT state: the mask stays).
Browser check: with the FE colours on, every limb draws its root and tip patches with the state beside its FE-LIMB case,
the drawn peaks equal the tables, the patches lie on the posed limb at three samples, the mesh view draws the limbs'
element lines, and the frame time with and without the patches is stated.
Root shape (coord/limb-root, 12-23): the drawn limb's first 60 mm on p2_sized against the simulated shape, the retainer
crown and the rear holder, at rest and at full draw.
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
    # LIMB-CROWN2 (12-12) re-solved the root on the retainer crown f_R300e (LIMB-CROWN's method and results file): its
    # table rows are the root's tables now
    crown = json.loads((REPO / "docs" / "fe" / "limb_crown" / "results.json").read_text(encoding="utf-8"))
    for stn, rec in js["states"].items():
        r, t = rec["root"], rec["tip"]
        assert r["source"] == "LIMB-CROWN" and r["geo"] == "f_R300e", stn
        row = {"root": crown[f"geo={r['geo']}|state={stn}"],
               "tip": next(o for o in res["tip"] if o["state"] == stn and o.get("mat", "nom") == "nom" and o.get("mu") == 0.2
                           and o.get("dens", 1) == 1 and o.get("geo", "cad") == "cad")}
        # tables: root tension max / compression min (LIMB-CROWN), tip exit-zone tension max / compression min (LIMB-ROOT)
        assert r["drawn_max_pct"] == pytest.approx(row["root"]["top_max_pct"], abs=1e-6), stn
        assert r["drawn_min_pct"] == pytest.approx(row["root"]["bot_min_pct"], abs=1e-6), stn
        assert t["drawn_max_pct"] == pytest.approx(row["tip"]["exit_zone"]["top_max_pct"], abs=1e-6), stn
        assert t["drawn_min_pct"] == pytest.approx(row["tip"]["exit_zone"]["bot_min_pct"], abs=1e-6), stn
        assert max(max(c) for c in r["eps_pct"]) == r["drawn_max_pct"] and min(min(c) for c in r["eps_pct"]) == r["drawn_min_pct"]
        assert r["x"][0] == -58.0 and r["x"][-1] == js["root_s_range"][1] == 30.0
        assert t["x"][0] == js["tip_a_range"][0] >= -3.0 and t["x"][-1] == 17.0
    # the compression face under the crown with its contact term is carried for the label (LIMB-CROWN2 established)
    assert js["states"]["full"]["root"]["contact_strain"]["hertz_total_min_pct"] == pytest.approx(-0.694, abs=1e-3)
    assert js["states"]["rear_stop"]["root"]["contact_strain"]["hertz_total_min_pct"] == pytest.approx(-0.717, abs=1e-3)
    assert js["states"]["full"]["root"]["contact_strain"]["verdict"] == "PASS"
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


# ------------------------------------------------------------------------------------------------ browser, no app server
JS_STARTUP = r"""
(async () => {
  const THREE = await import("three");
  const { Animator } = await import("/web/3d/animate.js");
  const { LimbRootView } = await import("/web/3d/fe_limb_root.js");
  const { OverlayRegistry } = await import("/web/3d/overlays.js");
  const { applied, bootLook, look } = await import("/web/3d/ws_v/a/va_look.js");
  const until = async (ok) => { const t0 = performance.now(); while (!ok()) { if (performance.now() - t0 > 8000) throw new Error("no: " + ok); await new Promise((r) => setTimeout(r, 20)); } };

  // a straight limb with the CAD section (5 x 30 mm, R 2.5 rounds) and its R 2.5 round ends 0.3 mm past the patches; the
  // limb-tip frame ST at s 182 (the mesh sets up to 12-14) or at the clamp mouth, s 212.158 (since 12-17)
  const RR = 2.5, HW = 12.5, S0 = 28, ST = S0 + Number(new URLSearchParams(location.search).get("tip")), END = S0 + 212.158 + 17.3, U = [Math.cos(0.26), Math.sin(0.26)], O = [-320, 60];
  const at = (s, n = 0) => [O[0] + s * U[0] - n * U[1], O[1] + s * U[1] + n * U[0]];
  const ring = [];
  for (const [z, a0] of [[HW, 0], [-HW, Math.PI]]) for (let k = 0; k <= 16; k++) { const a = a0 + (Math.PI * k) / 16; ring.push([RR * Math.cos(a), z + RR * Math.sin(a)]); }
  const P = [], st = [], off = [], I = [], m = ring.length;
  const S = [-30.3], D = [0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 2.5]; // stations: dense in the round ends
  for (const d of D) S.push(-30.3 + d);
  for (let s = -27; s < END - 2.6; s += 2) S.push(s);
  for (const d of [...D].reverse()) S.push(END - d);
  S.push(END);
  for (const s of S) {
    const d = Math.min(s + 30.3, END - s), h = d >= RR ? 1 : Math.sqrt(Math.max(0, RR * RR - (RR - d) ** 2)) / RR;
    for (const [n, z] of ring) { P.push(...at(s, n * h), z); st.push(s); off.push(n * h); }
  }
  for (let i = 0; i + 1 < st.length / m; i++) for (let j = 0; j < m; j++) { const a = i * m + j, b = i * m + ((j + 1) % m); I.push(a, a + m, b, b, a + m, b + m); }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(P), 3));
  g.setIndex(I);
  const tip = { M: new THREE.Matrix4() };
  const lb = { sid: "limb", node: "limb#1", zc: 0, P0: Float32Array.from(P), st, off, s0: S0, sT: ST, Lcad: ST - S0, tip,
    centreline: Array.from({ length: 106 }, (_, k) => at((ST * k) / 105)), part: { mesh: new THREE.Mesh(g) } };
  const anim = Object.create(Animator.prototype);
  anim.limbs = { limb: lb };
  const bend = (R) => { // the free length on a circle of radius R, the tip riding on its end (Animator's own rule)
    const L = ST - S0, on = (s) => { const x = R * Math.sin(s / R), y = R * (1 - Math.cos(s / R)), p = at(S0); return [p[0] + x * U[0] - y * U[1], p[1] + x * U[1] + y * U[0]]; };
    const e = on(L), c = at(ST);
    tip.M.makeTranslation(e[0], e[1], 0).multiply(new THREE.Matrix4().makeRotationZ(L / R)).multiply(new THREE.Matrix4().makeTranslation(-c[0], -c[1], 0));
    anim.deformLimb(lb, Array.from({ length: 41 }, (_, k) => on((L * k) / 40)));
  };

  // the page's own parts: the switch behind PX2V.setFeStress, the patches, the startup steps
  const overlays = new OverlayRegistry(new THREE.Scene(), document.body);
  overlays.register({ key: "stress", defaultOn: true });
  overlays.register({ key: "fe_stress" });
  const V = window.PX2V = { ready: false, S: {}, overlays }, feOn = () => overlays.state.fe_stress.enabled;
  const view = new LimbRootView(new THREE.Scene());
  view.data = await (await fetch("/twin_limb_root.json")).json();
  const mat = new THREE.MeshStandardMaterial({ flatShading: true });
  const feStress = { overlayMaterial: () => mat, pickSummary: () => ({ load_case: "latched_E35" }) };
  const draw = (R) => {
    bend(R);
    view.sync({ anim, feOn: feOn(), mesh: null, feStress, payload: null, sampleIdx: 0, look: "" });
    const r = view.rigs.get("limb"), l = view.state().limbs["limb#1"], out = { fe: feOn(), shown: !!l?.shown, visible: !!l?.patches.root.visible, dist: null };
    if (!r) return out;
    const q = new THREE.Vector3(), c = new THREE.Vector3(), t = new THREE.Triangle(), pos = g.attributes.position, d = [];
    for (const p of Object.values(r.patches)) {
      const a = p.positions();
      for (let i = 0; i < p.st.length; i += 7) {
        let best = Infinity;
        q.fromArray(a, 3 * i);
        for (let f = 0; f < I.length; f += 3) { t.setFromAttributeAndIndices(pos, I[f], I[f + 1], I[f + 2]); best = Math.min(best, q.distanceToSquared(t.closestPointToPoint(q, c))); }
        d.push(Math.sqrt(best));
      }
    }
    d.sort((x, y) => x - y);
    out.dist = { p50: d[Math.floor(d.length / 2)], p95: d[Math.floor(0.95 * d.length)], max: d[d.length - 1], n: d.length };
    return out;
  };

  const res = {};
  bootLook();
  V.ready = true;
  await until(() => applied.steps.includes("true|"));
  res.at_start = { fe: feOn() };
  const want = !feOn(); // the other state than the saved one, asked for while the page still starts
  overlays.setEnabled("fe_stress", true);
  res.landed = draw(900);
  overlays.setEnabled("fe_stress", want);
  document.body.dataset.wsReady = "1";
  await until(() => applied.steps.includes("true|1"));
  res.want = want; res.colour = look.colour;
  const { patchBase } = await import("/web/3d/fe_limb_root.js");
  res.base = Object.fromEntries(["root", "grip", "tip"].map((k) => [k, patchBase(view.data, lb, k) - S0]));
  res.after_start = draw(400);
  overlays.setEnabled("fe_stress", false);
  res.off = draw(600);
  overlays.setEnabled("fe_stress", true);
  res.on_again = draw(300);
  return JSON.stringify(res);
})()
"""


@pytest.fixture
def static_page():
    """The viewer's files and an empty page with its import map; no app server, no build."""
    import re
    import threading
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    index = (V3D / "ws_v" / "a" / "index.html").read_text(encoding="utf-8")
    html = "<!doctype html><html><head>" + re.search(r'<script type="importmap">.*?</script>', index, re.S).group(0) + "</head><body></body></html>"
    bodies = {"/page.html": ("text/html", html.encode()), "/twin_limb_root.json": ("application/json", (SRC / "twin_limb_root.json").read_bytes())}

    class H(SimpleHTTPRequestHandler):
        extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}

        def do_GET(self):
            hit = bodies.get(self.path.split("?")[0])
            if not hit:
                return super().do_GET()
            self.send_response(200)
            self.send_header("Content-Type", hit[0])
            self.send_header("Content-Length", str(len(hit[1])))
            self.end_headers()
            self.wfile.write(hit[1])

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(H, directory=str(REPO / "px2_twin")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{srv.server_address[1]}/page.html"
    finally:
        srv.shutdown()
        srv.server_close()


@pytest.mark.parametrize("saved, tip", [("effort", 182.0), ("fe", 212.158)])
def test_patches_follow_the_limb_through_startup(static_page, saved, tip):
    """LIMB-DRAW-OFF, quick: the patches lie on the limb with the limb-tip frame at s 182 and at the clamp mouth. FE stress
    switched on while the page still starts stays on when the startup puts the saved colour back, so the patches keep
    following the limb; switched off, they do not claim to be shown. The page's own modules on a made-up limb: no app
    server, no FE field but the limb's own file."""
    from browser_life import Headless
    from headless_dump import kill_profile
    from render_checks import BROWSERS, QUIET_FLAGS

    browser = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        pytest.skip("no headless browser")
    hb = Headless(browser, 400, 300, [], QUIET_FLAGS, tag="px2limbstart_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.goto(f"{static_page}?colour={saved}&tip={tip}")
        c.wait("document.readyState === 'complete'", 20)
        res = json.loads(c.js(JS_STARTUP))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    print("limb patches through startup:", json.dumps(res))
    assert res["at_start"]["fe"] is (saved == "fe") and res["want"] is (saved != "fe")
    for k in ("landed", "after_start", "off", "on_again"):
        r = res[k]
        assert r["shown"] is r["visible"], (k, r)
        if r["shown"]:  # the browser test's own limits
            d = r["dist"]
            assert d["n"] > 100 and d["p50"] <= 0.05 and d["p95"] <= 0.25 and d["max"] <= 1.0, (k, r)
    assert res["base"] == pytest.approx({"root": 0.0, "grip": 182.0, "tip": 212.158}, abs=1e-6)  # both limb-tip frames
    assert res["landed"]["shown"] and res["on_again"]["shown"] and not res["off"]["shown"]
    assert res["after_start"]["fe"] is res["want"] and res["after_start"]["shown"] is res["want"], res
    assert (res["colour"] == "fe") is res["want"]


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
    from browser_flags import gpu_flags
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
    hb = Headless(browser, 1600, 1000, gpu_flags(), QUIET_FLAGS, tag="px2limbroot_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        # fedetail=lite: the light stress detail SwiftShader picks by itself, kept on a graphics card (fe_stress.js)
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&theme=light&fedetail=lite")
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


# ------------------------------------------------------------------------------------------------ the drawn root's shape
JS_ROOT = r"""
window.__root = null;
(async () => {
  const V = window.PX2V, S = V.S, out = { build: S.payload.build.name, samples: {} };
  // each part cut at the limb's mid-width, in the limb's root frame: s along its 15 deg axis from the clamp exit
  // B(-286.43, +-72.74), n to the tension side (draw_force/root.py). Per station: the lowest and highest n of the cut
  const C15 = Math.cos(Math.PI / 12), S15 = Math.sin(Math.PI / 12), ST = [];
  for (let s = -56; s <= 60; s++) ST.push(s);
  const frame = (x, y, sg) => { const dx = x + 286.43, dy = sg * y - 72.74; return [dx * C15 + dy * S15, -dx * S15 + dy * C15]; };
  const faces = (mesh, zc, sg) => {
    const P = mesh.geometry.attributes.position.array, I = mesh.geometry.index.array, e = mesh.matrixWorld.elements;
    const lo = ST.map(() => null), hi = ST.map(() => null);
    const at = (v) => { const x = P[3 * v], y = P[3 * v + 1], z = P[3 * v + 2]; return [0, 1, 2].map((k) => e[k] * x + e[4 + k] * y + e[8 + k] * z + e[12 + k]); };
    for (let f = 0; f < I.length; f += 3) {
      const v = [at(I[f]), at(I[f + 1]), at(I[f + 2])], c = [];
      for (let k = 0; k < 3; k++) {
        const a = v[k], b = v[(k + 1) % 3], da = a[2] - zc, db = b[2] - zc;
        if ((da < 0) !== (db < 0)) { const t = da / (da - db); c.push(frame(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, sg)); }
      }
      if (c.length < 2 || Math.abs(c[0][0] - c[1][0]) < 1e-9) continue;
      const [a, b] = c[0][0] < c[1][0] ? c : [c[1], c[0]];
      for (let i = Math.max(0, Math.ceil(a[0]) + 56); i < ST.length && ST[i] <= b[0]; i++) {
        const n = a[1] + ((b[1] - a[1]) * (ST[i] - a[0])) / (b[0] - a[0]);
        lo[i] = lo[i] == null ? n : Math.min(lo[i], n); hi[i] = hi[i] == null ? n : Math.max(hi[i], n);
      }
    }
    return { lo, hi };
  };
  for (const [name, i] of [["rest", 0], ["full_draw", V.namedSamples().full_draw]]) {
    V.setSample(i); V.draw();
    const row = (out.samples[name] = {});
    for (const lb of Object.values(S.anim.limbs)) {
      const sg = Math.sign(lb.P0[1]), zc = lb.zc + 0.013; // off the mesh's own vertices
      const near = (re) => S.parts.find((p) => re.test(p.product) && Math.sign(p.info.bbox_B[0][1]) === sg && p.info.bbox_B[0][2] < zc && p.info.bbox_B[1][2] > zc);
      row[lb.sid] = { limb: faces(lb.part.mesh, zc, sg), crown: faces(near(/LimbRetainer/).mesh, zc, sg).hi, holder: faces(near(/^RearLimbHolder/).mesh, zc, sg).lo,
        sim: S.payload.samples[i].shapes[lb.sid].points_B.map((p) => frame(p[0], p[1], sg)) };
    }
  }
  return JSON.stringify(out);
})().then((r) => { window.__root = r; }, (e) => { window.__root = JSON.stringify({ error: String(e) + " " + (e.stack || "") }); });
"""


def test_drawn_root_is_the_simulated_root(twin_server):
    """Gabriel 12-22: the limbs "warp a bit at rest against the retainer". p2_sized is simulated on the crown + TPU root,
    so its shape already bears on the crown; the twin still added the rigid clamp's 0.96 mm crown offset, and kept the root
    at the CAD's full-draw bend (a 0.36 mm step at the clamp exit at rest). Limits: the mesh's own accuracy (its rows every
    few mm and the contract's 0.01 mm rounding, 0.024 mm at most) rounded up to 0.05 mm; on the crown and the holder
    0.1 mm more, the CAD's right half sitting 0.1 mm off the mirrored simulation."""
    import numpy as np
    from browser_flags import gpu_flags
    from browser_life import Headless
    from headless_dump import kill_profile
    from render_checks import BROWSERS, QUIET_FLAGS

    browser = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        pytest.skip("no headless browser")
    hb = Headless(browser, 800, 500, gpu_flags(), QUIET_FLAGS, tag="px2limbseat_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0")
        c.wait("!!(window.PX2V && PX2V.ready === true && PX2V.S.payload && Object.keys(PX2V.S.anim?.limbs || {}).length === 4)", 600)
        c.js(JS_ROOT, await_promise=False)
        c.wait("!!window.__root", 120)
        res = json.loads(c.js("window.__root"))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert "error" not in res, res.get("error")
    assert res["build"] == "p2_sized"
    st, bad = np.arange(-56, 61), []
    for name, limbs in res["samples"].items():
        assert len(limbs) == 4
        for sid, r in limbs.items():
            lo, hi, crown, holder = (np.array(a, float) for a in (r["limb"]["lo"], r["limb"]["hi"], r["crown"], r["holder"]))
            mid, sim = (lo + hi) / 2, np.array(r["sim"])
            k = st >= 1
            off = np.abs(mid[k] - np.interp(st[k], sim[:, 0], sim[:, 1])).max()  # the drawn mid-plane on the simulated one
            seat = np.nanmin(lo - crown)  # the limb bears on the crown: neither through it nor off it
            rear = np.nanmin((holder - hi)[st <= -43])  # and on the rear holder's flat
            # no kink: the bend over 8 mm, every mm, clamp exit included, is one the limb can take (0.81 %, its cocking
            # peak, on c = 2.5 mm) plus the 0.02 mm mesh accuracy
            j = (st[8:-8] >= -40) & (st[8:-8] <= 50)
            bend = np.abs(mid[:-16] - 2 * mid[8:-8] + mid[16:])[j].max() / 64
            row = dict(off_sim_mm=off, crown_gap_mm=seat, holder_gap_mm=rear, bend_per_mm=bend)
            print("limb root:", name, sid, {a: round(float(b), 4) for a, b in row.items()})
            if not (off <= 0.05 and abs(seat) <= 0.15 and abs(rear) <= 0.15 and bend <= 0.0081 / 2.5 + 4 * 0.02 / 64):
                bad.append((name, sid, row))
    assert not bad, bad
