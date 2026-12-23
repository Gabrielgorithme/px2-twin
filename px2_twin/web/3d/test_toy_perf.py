"""TOY-PERF (Gabriel 12-14: "it should run smoothly on any modern laptop or phone"): Play's per-frame work, guarded
with counters, never milliseconds (the test machine renders in software, SwiftShader).

Per Play frame of a scripted session (pull, hold, release, snap-back; toy/perf_play.js), after one warm-up period:
- GPU uploads: only the limb, string and twisted-spring vertex buffers (every buffer whose contents changed in the frame
  belongs to a limb mesh, a string / cable tube, wrap, end or cord, or is the position or normal of a small spring the
  movers rule twists, SMALL-MOVERS, drawn by that spring and its outline alone), no texture upload, and no more
  buffer uploads than such buffers changed; 0 shader compiles; 0 new geometries, textures or materials;
- DOM: 0 mutations of the read-out elements (strip, gauge, read-out panel, tree) outside the 10 Hz read-out tick;
- parts that did not move are not re-placed (the Animator's own list of what it placed this frame);
- draw calls in Play at the phone size (390 x 844), counted and reported (target 150; the handoff says what stands
  in the way);
- the picture: at 5 lever angles the limb and string vertex positions and normals of the optimised frame equal the
  Animator's own full update (the timeline's path, unchanged) within 1e-4 mm and 1e-3;
- the lite switch sets the FE display's existing detail level (detailLevel() answers "lite") and the pixel-ratio cap,
  and adds no second mechanism; PX2V.frameTime(n, true) runs in Play (the scripted session as the moving frame).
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
from browser_flags import gpu_flags  # noqa: E402  (PX2_WEBGL: d3d11 on the GPU, SwiftShader fallback)
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = gpu_flags("--no-proxy-server")
BUILD = "p2_sized"
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0&play=1&perf=1"
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on"
POS_TOL_MM = 1e-4
NORMAL_TOL = 1e-3
DRAW_CALL_TARGET = 150
OUT = V3D.parents[2] / "scratch" / "test_toy_perf_report.json"


def test_lite_switch_reuses_the_existing_mechanisms():
    """Static: Play's lite switch goes through fe_stress's setDetailLevel and PIXEL_RATIO_CAP, nothing else."""
    mode = (V3D / "toy" / "mode.js").read_text(encoding="utf-8")
    view = (V3D / "viewer.js").read_text(encoding="utf-8")
    assert "setLiteRender" in mode
    body = view[view.index("function setLiteRender("):]
    body = body[:body.index("\n}\n")]
    assert "setDetailLevel(" in body and "PIXEL_RATIO_CAP" in body
    assert not re.search(r"detailLevel\s*=|LITE_|liteLevel", mode), "no second detail mechanism in Play"


# The page side: counters per frame of the scripted session
JS_COUNT = r"""(async () => {
  const V = PX2V, S = V.S, toy = V.toy, R = S.looks.renderer, gl = R.getContext();
  const { perf } = await import('/web/3d/perf.js');
  const { scriptFrame, PERIOD_S } = await import('/web/3d/toy/perf_play.js');
  perf.on = true;
  toy.pause(true);
  toy.reset('rest');
  const DT = 1 / 20;
  // every buffer and material the page has had in its scene, with the buffer's version when last seen: a geometry or
  // material put back from a cache (the string's 2-point and 10-point tubes) is not new; a buffer is new only if it
  // was never in the scene
  const seenBuf = new Map(), seenMat = new Set();
  const look = () => S.looks.scene.traverse((o) => {
    if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => seenMat.add(m));
    const g = o.geometry;
    if (!g || !g.attributes) return;
    for (const a of Object.values(g.attributes)) { const b = a.data || a; seenBuf.set(b, b.version); }
    if (g.index) seenBuf.set(g.index, g.index.version);
  });
  // warm-up: one whole period of the script (shader compiles, first uploads, every geometry the session needs)
  let t = 0;
  for (let k = 0; t < PERIOD_S - 1e-9; k++) { scriptFrame(toy, t, DT); t += DT; V.toy.renderNow(); look(); }
  // which buffers may change: the limb meshes and every string / cable tube, wrap, end (their geometries' attributes)
  const allowedGeo = () => {
    const A = S.anim, g = new Set();
    for (const lb of Object.values(A.limbs)) g.add(lb.part.mesh.geometry);
    for (const o of [...Object.values(A.tubes), ...Object.values(A.wraps || {}), ...Object.values(A.ends || {})]) {
      g.add(o.mesh.geometry);
      if (o.line) g.add(o.line.geometry); // the string's own centre line (amber, dashed, on the mirrored half)
    }
    return g;
  };
  // SMALL-MOVERS: the springs that twist by their vertices (movers of kind 'twist'). Their outline draws the same position
  // buffer, so these go by buffer, not by geometry: position and normal -> the only objects that may draw them
  const springBufs = () => {
    const m = new Map();
    for (const d of Object.values(S.anim.movers)) {
      if (d.kind !== 'twist') continue;
      for (const p of d.nodes) for (const k of ['position', 'normal']) {
        const a = p.mesh.geometry.attributes[k];
        if (a) m.set(a.data || a, new Set([p.mesh, p.edges]));
      }
    }
    return m;
  };
  // one record per buffer: the last geometry seen with it, and every object that draws it (users)
  const attrs = () => {
    const m = new Map();
    const put = (b, o, g, k) => m.set(b, { v: b.version, g, k, name: o.name || o.type, users: [...(m.get(b)?.users || []), o] });
    S.looks.scene.traverse((o) => {
      const g = o.geometry;
      if (!g || !g.attributes) return;
      for (const [k, a] of Object.entries(g.attributes)) put(a.data || a, o, g, k);
      if (g.index) put(g.index, o, g, 'index');
    });
    return m;
  };
  perf.spyGl(gl);
  const ids = ['toy-strip', 'toy-gauge', 'tl-readout', 'tree', 'readout', 'va-readout'].filter((id) => document.getElementById(id));
  perf.watchDom(ids);
  const frames = [];
  const nFrames = Math.round(PERIOD_S / DT);
  t = 0;
  toy.reset('rest');
  V.toy.renderNow();
  perf.reset();
  perf.domCounts();
  for (let k = 0; k < nFrames; k++) {
    look();
    const mem0 = { ...R.info.memory }, prog0 = R.info.programs.length;
    S.anim.lastPlaced = [];
    perf.reset();
    const tick0 = toy.ticks();
    const poses0 = S.anim.poseSigs();
    scriptFrame(toy, t, DT);
    t += DT;
    V.toy.renderNow();
    const c = perf.report().counts;
    const dom = perf.domCounts();
    const after = attrs();
    const changed = [], foreign = [];
    const ok = allowedGeo(), springs = springBufs();
    for (const [b, a] of after) {
      if (!seenBuf.has(b)) { foreign.push(`new buffer ${a.name}.${a.k}`); continue; }
      if (seenBuf.get(b) === b.version) continue;
      changed.push(`${a.name}.${a.k}`);
      const own = springs.get(b);
      if (!ok.has(a.g) && !(own && a.users.every((o) => own.has(o)))) foreign.push(`${a.name}.${a.k}`);
    }
    const newMats = [];
    S.looks.scene.traverse((o) => { if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => { if (!seenMat.has(m)) newMats.push(m.type); }); });
    const poses1 = S.anim.poseSigs();
    const moved = new Set(Object.keys(poses1).filter((id) => poses1[id] !== poses0[id]));
    const placed = S.anim.lastPlaced || [];
    frames.push({
      k, t: +t.toFixed(3), drew: toy.lastDrew(),
      tick: toy.ticks() !== tick0,
      uploads: (c['gl:bufferData'] || 0) + (c['gl:bufferSubData'] || 0),
      tex: (c['gl:texImage2D'] || 0) + (c['gl:texSubImage2D'] || 0) + (c['gl:texStorage2D'] || 0),
      compiles: c['gl:compileShader'] || 0,
      changed: changed.length, foreign,
      geometries: R.info.memory.geometries - mem0.geometries, textures: R.info.memory.textures - mem0.textures,
      programs: R.info.programs.length - prog0, newMats: newMats.length,
      dom, placed_not_moved: placed.filter((id) => !moved.has(id)),
      placed: placed.length, moved: moved.size,
      calls: R.info.render.calls,
    });
  }
  perf.unspyGl();
  toy.pause(false);
  return { frames, ids };
})()"""

JS_PICTURE = r"""(async () => {
  const V = PX2V, S = V.S, toy = V.toy, A = S.anim;
  toy.pause(true);
  const grab = () => {
    const out = {};
    for (const lb of Object.values(A.limbs)) {
      const g = lb.part.mesh.geometry;
      out[`limb:${lb.sid}`] = { p: Array.from(g.attributes.position.array), n: Array.from(g.attributes.normal.array) };
    }
    for (const [k, o] of [...Object.entries(A.tubes), ...Object.entries(A.wraps || {}), ...Object.entries(A.ends || {})]) {
      if (!o.mesh.visible) { out[`tube:${k}`] = { hidden: true }; continue; }
      const g = o.mesh.geometry, pa = g.attributes.position, na = g.attributes.normal;
      const rd = (a) => { const r = []; for (let i = 0; i < a.count; i++) r.push(a.getX(i), a.getY(i), a.getZ(i)); return r; };
      out[`tube:${k}`] = { p: rd(pa), n: rd(na) };
      if (o.line) out[`line:${k}`] = { vis: o.line.visible, p: o.line.visible ? Array.from(o.line.geometry.attributes.position.array) : [] };
    }
    return out;
  };
  const angles = [%ANGLES%];
  const res = [];
  for (const th of angles) {
    toy.pose(th);            // Play's frame: the optimised path
    V.toy.renderNow();
    const fast = grab();
    V.toy.animFullUpdate();      // the Animator's own full update (the timeline's code path) on the same live sample
    const full = grab();
    let dp = 0, dn = 0, keys = 0, mismatch = [];
    for (const k of Object.keys(full)) {
      keys++;
      const a = fast[k], b = full[k];
      if (!a || !!a.hidden !== !!b.hidden || (a.vis !== undefined && a.vis !== b.vis)) { mismatch.push(k); continue; }
      if (b.hidden) continue;
      if (a.p.length !== b.p.length) { mismatch.push(`${k} length ${a.p.length} vs ${b.p.length}`); continue; }
      for (let i = 0; i < b.p.length; i++) dp = Math.max(dp, Math.abs(a.p[i] - b.p[i]));
      if (b.n) for (let i = 0; i < b.n.length; i++) dn = Math.max(dn, Math.abs(a.n[i] - b.n[i]));
    }
    res.push({ theta: th, dp, dn, keys, mismatch });
  }
  toy.pause(false);
  return res;
})()"""


def _page(hb, server, w, h, extra=""):
    c = hb.page()
    c.call("Page.enable")
    c.call("Runtime.enable")
    c.keep_visible()
    c.goto(f"{server}{PAGE}{extra}")
    c.wait(READY, 300)
    return c


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_frame_counters(twin_server):
    report = {}
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toyperf_")
    try:
        c = _page(hb, twin_server, 1600, 1000)
        cnt = c.js(JS_COUNT)
        lv = c.js("({ lo: PX2V.toy.linkage.catchDeg, hi: PX2V.toy.P.th_hi_deg || null, full: PX2V.toy.halfDeg })")
        cat = lv["lo"]
        angles = [cat - 10.0, cat + 1.0, 60.0, 95.0, 130.0]
        pic = c.js(JS_PICTURE.replace("%ANGLES%", ",".join(f"{a:.6f}" for a in angles)))
        c.js("PX2V.toy.setLite(true)")
        lite = c.js("({ level: PX2V.S.feStress ? PX2V.S.feStress.detailLevel() : null, pr: PX2V.S.looks.renderer.getPixelRatio(), chip: PX2V.toy.lite() })")
        c.js("PX2V.toy.setLite(false)")
        unlite = c.js("({ level: PX2V.S.feStress ? PX2V.S.feStress.detailLevel() : null, pr: PX2V.S.looks.renderer.getPixelRatio() })")
        ft = c.js("PX2V.frameTime(8, true)")
        errs = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()
    hb = Headless(BROWSER, 390, 844, GPU, QUIET_FLAGS, tag="px2toyperf_ph_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.call("Emulation.setDeviceMetricsOverride", width=390, height=844, deviceScaleFactor=3, mobile=True)
        c.keep_visible()
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 300)
        phone = c.js("""(async () => {
            const V = PX2V, toy = V.toy, R = V.S.looks.renderer;
            toy.pause(true);
            toy.pose(95); V.toy.renderNow();
            const calls = R.info.render.calls, tris = R.info.render.triangles;
            // what the draws are: visible meshes and lines by kind (one draw each, the shadow pass apart)
            const split = {};
            V.S.looks.scene.traverse((o) => {
              if (!(o.isMesh || o.isLine || o.isPoints)) return;
              let vis = true; for (let q = o; q; q = q.parent) if (!q.visible) { vis = false; break; }
              if (!vis) return;
              const k = (o.isMesh ? 'mesh' : 'line') + ':' + (o.parent && o.parent.name ? o.parent.name : (o.parent === V.S.looks.scene ? 'scene' : 'group'));
              split[k] = (split[k] || 0) + 1;
            });
            toy.pause(false);
            return { calls, tris, split, css: [innerWidth, innerHeight], pr: R.getPixelRatio(), lvl: V.S.feStress ? V.S.feStress.detailLevel() : null };
        })()""")
    finally:
        hb.close()

    frames = cnt["frames"]
    report = {"frames": frames, "picture": pic, "lite": lite, "unlite": unlite, "frameTime": ft, "phone": phone, "dom_ids": cnt["ids"]}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    drew = [f for f in frames if f["drew"]]
    assert len(drew) >= 40, f"the scripted period draws a moving lever in most frames ({len(drew)} of {len(frames)})"
    for f in frames:
        assert f["foreign"] == [], f"frame {f['k']}: buffers changed beyond the limb, string and twisted-spring vertex buffers: {f['foreign']}"
        assert f["tex"] == 0, f"frame {f['k']}: texture uploads {f['tex']}"
        assert f["uploads"] <= f["changed"], f"frame {f['k']}: {f['uploads']} buffer uploads for {f['changed']} changed limb/string/spring buffers"
        assert f["compiles"] == 0 and f["programs"] == 0, f"frame {f['k']}: shader compiles {f['compiles']}, new programs {f['programs']}"
        assert f["geometries"] == 0 and f["textures"] == 0 and f["newMats"] == 0, f"frame {f['k']}: new geometries {f['geometries']}, textures {f['textures']}, materials {f['newMats']}"
        assert f["placed_not_moved"] == [], f"frame {f['k']}: re-placed without moving: {f['placed_not_moved']}"
        if not f["tick"]:
            assert sum(f["dom"].values()) == 0, f"frame {f['k']}: DOM mutations outside the read-out tick: {f['dom']}"
    assert any(f["tick"] for f in frames)
    assert sum(f["tick"] for f in frames) <= len(frames) * 0.05 / 0.1 + 2, "the read-out tick runs at 10 Hz at most (frames of 50 ms here)"
    for p in pic:
        assert p["mismatch"] == [], p
        assert p["dp"] <= POS_TOL_MM and p["dn"] <= NORMAL_TOL, p
    assert lite["level"] == "lite" and lite["pr"] <= 1.0 and lite["chip"]["on"] is True, lite
    assert unlite["level"] == "full" or unlite["level"] == "lite", unlite  # SwiftShader: the FE display's own rule says lite
    assert ft and ft.get("frame", {}).get("n") == 8 and "Play" in (ft.get("moving_frame") or ""), ft
    assert errs == [], errs
    assert phone["calls"] > 0
    print(f"draw calls in Play at 390x844: {phone['calls']} (target {DRAW_CALL_TARGET}); split {phone['split']}")
