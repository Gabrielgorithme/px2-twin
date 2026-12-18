"""TOY-2D (Play mode, Gabriel 12-14: "the 2D views follow your hand"): the workstation's 2D windows in Play.

Model against model, every reference computed here from the page's own state (no number pinned):

1. at ten Play states (rest, lever placed at three angles, half draw held, lever in free flight, cocked, trigger held
   at 2 deg, the shot running at two instants), every 2D section that is on screen (trigger section, carriage, pins or
   top view, cam, linkage) drew with part poses equal to the 3D view's within 0.01 mm and 0.01 deg: the section's own
   record of the poses it drew (Section2D.begin) against the pose read back from the 3D view's placement matrix
   (Animator rigid M times the part's CAD pose);
2. the draw-force, hand-force and limb-strain plots carry a live dot at the live sample's draw (the shot's nock draw s
   during a shot) and value, and a trail since the last reset; in the snap-back the hand dot is the live model's (zero
   on a released lever) where the sims' static curve is not; in the shot the strain dot is the shot sim's at s;
   tension and bolt speed fill live during a shot from the shot pack's own records up to the replay's clock; the latch
   plot runs against the trigger angle with the live finger force, the trigger pull limit and the break marked;
3. every index-bound element of the windows (read-outs, contour legend, plot cursors; layout b's tiles) shows the live
   sample's value or nothing, also after a stray run of the timeline's frame hooks; leaving Play gives the timeline's
   values back;
4. over a run of Play frames: no element is added to the windows, no plot redraws its base layer, the plots redraw
   their cursor layer only, the sections redraw in place.
Layouts a, b, c with Play off are covered by test_ws2d.py and the layouts' own tests (unchanged).
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server"]
if os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1":
    GPU.append("--no-sandbox")
BUILD = "p2_sized"
PAGE_A = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0&play=1"
PAGE_B = f"/web/3d/ws_v/b/index.html?build={BUILD}&nodense=1&shadows=0&play=1"
READY = "document.body && document.body.dataset.wsReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on && window.PX2WS && PX2WS.play && PX2WS.play.on"
TOL_MM = 0.01
TOL_DEG = 0.01
PACK_TIMEOUT_S = 1700


# ---------------------------------------------------------------------------------------------- static
def test_play2d_files_lf_and_lazy():
    files = [V3D / "ws" / "play2d.js", V3D / "ws" / "workstation.js", V3D / "ws" / "plot.js", V3D / "ws" / "sec2d.js",
             V3D / "ws_v" / "b" / "b.js", V3D / "ws_v" / "c" / "c.js", Path(__file__)]
    for p in files:
        assert b"\r\n" not in p.read_bytes(), p
    # play2d.js is imported only by import() inside the live hook: no static import, no page names it
    ws = (V3D / "ws" / "workstation.js").read_text(encoding="utf-8")
    assert not re.search(r"^import[^\n]*play2d", ws, re.M)
    assert 'import("./play2d.js")' in ws
    for f in list((V3D / "ws_v").glob("*/index.html")) + [V3D / "ws.html", V3D / "index.html"]:
        assert "play2d" not in f.read_text(encoding="utf-8"), f
    # the toy files are not imported by the 2D windows (Play hands its sample over through the viewer's hook)
    for f in ("play2d.js", "workstation.js", "plot.js", "sec2d.js", "section.js", "mech.js"):
        code = (V3D / "ws" / f).read_text(encoding="utf-8")
        assert not re.search(r"(from\s+|import\(\s*)[\"'][^\"']*toy/", code), f


# ---------------------------------------------------------------------------------------------- page side
# One state: the sections' drawn poses against the 3D view's, the plots' cursors, the read-outs and the contour, each
# against the live sample read here (PX2V.toy.sample(): a copy of the sample Play handed to the viewer).
STATE_JS = r"""(() => {
  const W = PX2WS, S = PX2V.S, A = S.anim, toy = PX2V.toy;
  const s = toy.sample();
  const LIVE_FIELD = { hand: 'hand_force_N', finger: 'trigger_finger_N' };
  const CH = { F: ['string_force_N'], draw: ['draw_mm'], hand: ['hand_force_N'], Tp: ['Tp_N'], Ts: ['Ts_N'], strain: ['limb_strain_pct'],
    E: ['limb_energy_J'], t: ['time_s'], v: ['v_bolt_mps'], pF: ['carriage_p1_MPa'], pR: ['carriage_p2_MPa'] };
  const val = (k) => { const f = CH[k]; const v = f && s.scalars[f[0]]; return v && typeof v.value === 'number' ? v.value : null; };
  // ---- poses: section record vs the 3D view's placement matrix
  const rod = (a, deg) => { const n = Math.hypot(...a); const [x, y, z] = a.map((q) => q / n); const t = deg * Math.PI / 180, c = Math.cos(t), sn = Math.sin(t), C = 1 - c;
    return [[c + x * x * C, x * y * C - z * sn, x * z * C + y * sn], [y * x * C + z * sn, c + y * y * C, y * z * C - x * sn], [z * x * C - y * sn, z * y * C + x * sn, c + z * z * C]]; };
  const mul = (P, Q) => P.map((r, i) => [0, 1, 2].map((j) => r[0] * Q[0][j] + r[1] * Q[1][j] + r[2] * Q[2][j]));
  const mv = (P, v) => P.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]);
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const wrap = (d) => ((d + 540) % 360) - 180;
  const secs = { trigger: W.sec.trigger, carriage: W.sec.carriage, pins: W.sec.pins?.pins || W.sec.pins, top: W.sec.pins?.top || null, cam: W.sec.cam, link: W.sec.link };
  const poses = [], skipped = [], draws = {};
  for (const [name, sec] of Object.entries(secs)) {
    if (!sec) continue;
    draws[name] = sec.draws || 0;
    const visible = !!(sec.host && sec.host.clientWidth && sec.host.clientHeight && sec.host.offsetParent !== null);
    if (!visible) { skipped.push({ sec: name, why: 'not on screen' }); continue; }
    for (const [id, d] of Object.entries(sec.drawn || {})) {
      const r = A.rigid[id];
      if (!r) { skipped.push({ sec: name, id, why: 'no rigid part in the 3D view' }); continue; }
      if (!r.animated && !r.display) { skipped.push({ sec: name, id, why: 'the 3D view does not move this part (static in the part map)' }); continue; }
      const lp = s.poses[id];
      if (name === 'trigger' && id === 'carriage' && sec._viewReady && lp && lp.origin_B[0] - 6 > sec.view.a1 && d.origin_B[0] - 6 > sec.view.a1) {
        skipped.push({ sec: name, id, why: 'outside the section view on both sides (the section skips the redraw: same picture, PERF-W2D)' }); continue; }
      const cad = r.display ? r.display.cad : r.cad;
      const e = r.M.elements; // column-major
      const M3 = [[e[0], e[4], e[8]], [e[1], e[5], e[9]], [e[2], e[6], e[10]]];
      const tr = [e[12], e[13], e[14]];
      const o3 = mv(M3, cad.origin_B).map((q, i) => q + tr[i]);
      const R3 = mul(M3, rod(cad.axis_B, cad.angle_deg));
      const a = d.axis_B.length === 3 ? d.axis_B : cad.axis_B;
      const n = Math.hypot(...a); const ax = a.map((q) => q / n);
      const v0 = Math.abs(ax[0]) < 0.9 ? cross(ax, [1, 0, 0]) : cross(ax, [0, 1, 0]);
      const v1 = mv(R3, v0);
      const ang3 = Math.atan2(dot(ax, cross(v0, v1)), dot(v0, v1)) * 180 / Math.PI;
      const live = s.poses[id];
      poses.push({ sec: name, id, d_mm: Math.hypot(o3[0] - d.origin_B[0], o3[1] - d.origin_B[1], o3[2] - d.origin_B[2]), d_deg: Math.abs(wrap(ang3 - d.angle_deg)),
        live_mm: live ? Math.hypot(live.origin_B[0] - d.origin_B[0], live.origin_B[1] - d.origin_B[1], live.origin_B[2] - d.origin_B[2]) : null,
        live_deg: live ? Math.abs(wrap(live.angle_deg - d.angle_deg)) : null, angle: d.angle_deg, origin: d.origin_B });
    }
  }
  // ---- read-outs: what each shows against the live sample, formatted as the windows format
  const fmt = (v, dd = null) => { if (typeof v !== 'number' || !Number.isFinite(v)) return '—'; const a = Math.abs(v);
    const d = dd !== null ? dd : a >= 1000 ? 0 : a >= 100 ? 1 : a >= 10 ? 1 : a >= 1 ? 2 : 3; return v.toFixed(d); };
  const ro = [];
  for (const el of document.querySelectorAll('#ws-readouts .ro')) {
    const k = el.dataset.k, shown = el.querySelector('.v').textContent;
    if (k === 'phase') { ro.push({ k, shown, want: 'live', ok: shown === 'live' }); continue; }
    let w = val(k); if (k === 't' && w !== null) w *= 1000;
    const want = fmt(w, k === 'strain' ? 3 : null);
    ro.push({ k, shown, want, ok: shown === want });
  }
  // ---- plots: the cursor layer each plot was last handed
  const sh = W.play.shown;
  const plots = {};
  for (const [id, c] of Object.entries(sh.plots || {})) plots[id] = c;
  const eff = S.effort?.live?.samples?.[0] || null;
  const best = eff ? Object.entries(eff).filter(([, x]) => x && typeof x.u === 'number').sort((a, b) => b[1].u - a[1].u)[0] : null;
  const ce = document.getElementById('ws-contour');
  const cmax = ce?.querySelector('.cmax')?.textContent ?? null;
  const contour = { hidden: ce ? getComputedStyle(ce).visibility === 'hidden' : null, cmax,
    want: best ? `max ${fmt(best[1].u, 2)} ${best[0].replace(/_/g, ' ')} (Play, now)` : 'Play: no load value now' };
  const strip = (W.plots.strip || []).map(({ plot }) => plot.cursor);
  return { poses, skipped, draws, ro, plots, contour, strip, live: { F: val('F'), draw: val('draw'), hand: val('hand'), strain: val('strain'), t: val('t'), Tp: val('Tp'), Ts: val('Ts'), v: val('v'),
    s_mm: s.scalars.s_mm?.value ?? null, trig: s.scalars.trigger_deg?.value ?? null, finger: s.scalars.trigger_finger_N?.value ?? null, holder: s.string_holder },
    lever: toy.state().parts.lever, shot: toy.shot().run, resetGen: toy.live.payload.resetGen ?? 0 };
})()"""

# counters: plots' base and cursor redraws, sections' draws, elements added to the windows
COUNT_ON_JS = r"""(() => {
  const W = PX2WS;
  const plots = Object.entries(W.plots).filter(([k]) => k !== 'strip').map(([k, p]) => [k, p]).concat((W.plots.strip || []).map((l, i) => [`strip${i}`, l.plot]));
  window.__c2d = { base: 0, cursor: 0, added: 0 };
  for (const [, p] of plots) {
    if (p.__wrapped) continue;
    p.__wrapped = true;
    const b = p.drawBase.bind(p), c = p.drawCursor.bind(p);
    p.drawBase = () => { window.__c2d.base++; return b(); };
    p.drawCursor = () => { window.__c2d.cursor++; return c(); };
  }
  const hosts = ['ws-readouts', 'ws-contour', 'ws-section', 'ws-m-carriage', 'ws-m-pins', 'ws-m-cam', 'ws-m-link', 'ws-p-draw', 'ws-p-hand', 'ws-p-strain', 'ws-p-igl', 'ws-p-latch', 'ws-p-shot', 'ws-p-v', 'ws-strip']
    .map((id) => document.getElementById(id)).filter(Boolean);
  window.__mo && window.__mo.disconnect();
  window.__mo = new MutationObserver((recs) => { for (const r of recs) for (const n of r.addedNodes) if (n.nodeType === 1) window.__c2d.added++; });
  for (const h of hosts) window.__mo.observe(h, { childList: true, subtree: true });
  const secs = Object.values(W.sec).flatMap((x) => (x && x.top ? [x.top, x.pins] : [x])).filter(Boolean);
  window.__secs0 = secs.map((x) => x.draws || 0);
  window.__secs = secs;
  return plots.length;
})()"""
COUNT_READ_JS = r"""(() => { const c = { ...window.__c2d }; c.sectionDraws = window.__secs.reduce((a, x, i) => a + (x.draws || 0) - window.__secs0[i], 0);
  c.ws2d_ms = null; return c; })()"""

# the static curve of a physical plot (its base series) at x: linear between the series' points (test-side reading)
STATIC_AT_JS = r"""((id, x) => { const p = PX2WS.plots[id]; const s = p && p.series[0]; if (!s || !s.x.length) return null;
  let best = null; for (let i = 1; i < s.x.length; i++) { const a = s.x[i - 1], b = s.x[i]; if ((x - a) * (x - b) <= 0 && a !== b) { const y = s.y[i - 1] + (s.y[i] - s.y[i - 1]) * (x - a) / (b - a); if (best === null || Math.abs(y) > Math.abs(best)) best = y; } }
  return best; })"""


def _get(base: str, path: str, timeout: float = PACK_TIMEOUT_S) -> bytes:
    t0 = time.time()
    while True:
        with urllib.request.urlopen(f"{base}{path}", timeout=timeout) as r:
            if r.status == 202:
                if time.time() - t0 > timeout:
                    raise TimeoutError(path)
                time.sleep(2)
                continue
            assert r.status == 200, (path, r.status)
            return r.read()


def _check_state(name: str, st: dict, errs: list[str]) -> None:
    for p in st["poses"]:
        if not (p["d_mm"] <= TOL_MM and p["d_deg"] <= TOL_DEG):
            errs.append(f"{name}: {p['sec']} {p['id']} 2D vs 3D {p['d_mm']:.4g} mm {p['d_deg']:.4g} deg")
        if p["live_mm"] is None or p["live_mm"] > 1e-9 or p["live_deg"] > 1e-9:
            errs.append(f"{name}: {p['sec']} {p['id']} drawn pose is not the live sample's ({p['live_mm']}, {p['live_deg']})")
    for r in st["ro"]:
        if not r["ok"]:
            errs.append(f"{name}: read-out {r['k']} shows {r['shown']!r}, live sample {r['want']!r}")
    c = st["contour"]
    if c["hidden"] is False and c["cmax"] is not None and c["cmax"] != c["want"]:
        errs.append(f"{name}: contour max {c['cmax']!r}, live block {c['want']!r}")
    for k, cur in enumerate(st["strip"]):
        if cur is not None:
            errs.append(f"{name}: strip lane {k} still has a timeline cursor {cur}")
    L = st["live"]
    shot = L["t"] is not None
    xd = L["s_mm"] if shot else L["draw"]
    for pid, key in (("ws-p-draw", "F"), ("ws-p-hand", "hand"), ("ws-p-strain", "strain")):
        c = st["plots"].get(pid)
        if c is None:
            errs.append(f"{name}: {pid} not drawn")
            continue
        want = L[key] if (xd is not None and L[key] is not None and not (shot and key != "strain")) else None
        if want is None:
            if c["dots"]:
                errs.append(f"{name}: {pid} has a dot where the live sample has no value")
        elif not c["dots"] or abs(c["dots"][0]["y"] - want) > 1e-9 or abs(c["dots"][0]["x"] - xd) > 1e-9:
            errs.append(f"{name}: {pid} dot {c['dots']} != live ({xd}, {want})")
    c = st["plots"].get("ws-p-latch")
    if c is not None and L["trig"] is not None and L["finger"] is not None:
        if not c["dots"] or abs(c["dots"][0]["x"] - L["trig"]) > 1e-12 or abs(c["dots"][0]["y"] - L["finger"]) > 1e-12:
            errs.append(f"{name}: latch plot dot {c['dots']} != live finger ({L['trig']}, {L['finger']})")


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless check")
def test_toy_2d(twin_server):
    base = twin_server
    info = json.loads(_get(base, f"/api/twin/run_info?build={BUILD}"))
    ea = float(info["ea_kN"]["default"])
    for part in ("cocking", "lever", "latch", "bolt_rail", "trigger", "trigger_loads"):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part={part}")
    _get(base, f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr=250&ea_kN={ea:g}")
    report: dict = {"states": {}}
    errs: list[str] = []
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toy2d_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{base}{PAGE_A}")
        c.wait(READY, 900)
        c.js("PX2V.toy.pause(true); PX2V.toy.queueDraw(true); document.body.classList.add('open-left', 'open-right')")
        c.js("PX2V.toy.frame(0.05)")
        report["play2d_loaded"] = c.js("performance.getEntriesByType('resource').some((r) => /ws\\/play2d\\.js/.test(r.name))")
        halfDeg = c.js("PX2V.toy.halfDeg")
        lo, hi = c.js("[PX2V.toy.linkage.lo, PX2V.toy.linkage.hi]")
        static_at = lambda pid, x: c.js(f"({STATIC_AT_JS})({json.dumps(pid)}, {json.dumps(x)})")  # noqa: E731

        def state(name, js=None, frames=(0.05,)):
            if js:
                c.js(js)
            for dt in frames:
                c.js(f"PX2V.toy.frame({dt})")
            st = c.js(STATE_JS)
            _check_state(name, st, errs)
            report["states"][name] = {"live": st["live"], "lever": {k: st["lever"].get(k) for k in ("x", "v", "held")},
                                      "worst_mm": max((p["d_mm"] for p in st["poses"]), default=None),
                                      "worst_deg": max((p["d_deg"] for p in st["poses"]), default=None),
                                      "n_poses": len(st["poses"]), "parts": sorted({f"{p['sec']}:{p['id']}" for p in st["poses"]}),
                                      "skipped": st["skipped"], "plots": st["plots"], "readouts": {r["k"]: r["shown"] for r in st["ro"]},
                                      "contour": st["contour"], "shot": st["shot"], "resetGen": st["resetGen"]}
            return st

        # ---------------------------------------------------- 1-3: ten states
        state("rest", "PX2V.toy.reset('rest')")
        for k, f in enumerate((0.25, 0.6, 0.9)):
            th = lo + f * (hi - lo)
            state(f"lever_{k + 1}_{th:.1f}deg", f"PX2V.toy.pose({th})")
        state("half_draw_held", "PX2V.toy.reset('half_draw')", frames=(1 / 60,) * 4)
        st = state("lever_free_flight", "PX2V.toy.release('lever')", frames=(1 / 60,) * 6)
        hand = st["plots"].get("ws-p-hand")
        report["snap_back_hand"] = {"dot": hand and hand["dots"], "static_at_x": static_at("ws-p-hand", st["live"]["draw"]) if st["live"]["draw"] is not None else None,
                                    "trail_points": hand and hand["trails"]}
        state("cocked", "PX2V.toy.reset('cocked')")
        c.js("PX2V.toy.grab('trigger')")
        state("trigger_2deg", None, frames=(1 / 60,) * 1)
        for _ in range(30):
            c.js("PX2V.toy.frame(1/60, null, 2.0)")
        state("trigger_2deg", None)
        # stray timeline frame hooks during Play (an effort toggle runs them): nothing turns back to the timeline
        c.js("PX2V.S.hooks.frame.forEach((f) => f(PX2V.S))")
        state("trigger_2deg_after_frame_hooks", None, frames=())
        # fire with a 250 gr bolt (its pack served above)
        fired = c.js("""(async () => { const t = PX2V.toy; t.release('trigger'); t.reset('cocked'); t.frame(0); t.selectBolt(250); t.loadBolt();
                 const k = t.shot().loaded.key; const w = t.shotWait(k); if (w) await w; t.frame(1/60); t.grab('trigger');
                 for (let j = 1; j <= 40 && !t.fired(); j++) t.frame(1/60, null, 4.2 * j / 40); t.release('trigger'); return t.fired() !== null; })()""")
        assert fired, "the trigger did not break"
        shot_states = []
        for k in range(400):
            if c.js("(() => { const s = PX2V.toy.shot(); return !!(s.run && s.run.phase === 'run' && s.run.t > 0.0012); })()"):
                break
            c.js("PX2V.toy.frame(1/60)")
        shot_states.append(state("shot_running_1", None, frames=()))
        for k in range(400):
            if c.js("(() => { const s = PX2V.toy.shot(); return !!(s.run && s.run.phase === 'run' && s.run.t > 0.004); })()"):
                break
            c.js("PX2V.toy.frame(1/60)")
        shot_states.append(state("shot_running_2", None, frames=()))
        # the shot plots: the shot pack's records up to the replay's clock
        T = c.js("Array.from(PX2V.toy.shotCtl.pack().R.T)")
        for k, sst in enumerate(shot_states):
            tms = sst["live"]["t"] * 1e3
            n_want = sum(1 for t in T if t * 1e3 <= tms)
            for pid in ("ws-p-shot", "ws-p-v"):
                cur = sst["plots"].get(pid)
                if cur is None:
                    continue
                if not cur["trails"] or cur["trails"][0] != n_want:
                    errs.append(f"shot_running_{k + 1}: {pid} trail {cur['trails']} != the pack's {n_want} records up to {tms:.4f} ms")
                if not cur["dots"] or abs(cur["x"] - tms) > 1e-9:
                    errs.append(f"shot_running_{k + 1}: {pid} cursor {cur['x']} != {tms}")
            sp = sst["plots"].get("ws-p-strain")
            report[f"shot_strain_{k + 1}"] = {"dot": sp and sp["dots"], "static_at_s": static_at("ws-p-strain", sst["live"]["s_mm"])}
        report["shot_trails"] = [s["plots"].get("ws-p-shot", {}).get("trails") for s in shot_states]
        if report["shot_trails"][0] and report["shot_trails"][1] and not report["shot_trails"][1][0] > report["shot_trails"][0][0]:
            errs.append(f"the tension trail did not grow: {report['shot_trails']}")
        report["latch_plot"] = c.js("""(() => { const p = PX2WS.plots['ws-p-latch']; return { xLabel: p.o.xLabel, x: p.o.x, limits: p.limits.map((l) => l.label), marks: p.marks.map((m) => [m.label, m.x]),
                                       breakDeg: PX2V.toy.TT.breakDeg, bandLo: PX2V.toy.band.lo }; })()""")
        lp = report["latch_plot"]
        if not any("trigger pull limit" in s for s in lp["limits"]) or ["break", lp["breakDeg"]] not in lp["marks"]:
            errs.append(f"latch plot limit / break not marked: {lp}")

        # ---------------------------------------------------- 4: counters over a run of frames (lever pulled and let go)
        c.js("PX2V.toy.reset('rest')")
        c.js("PX2V.toy.frame(0.05)")
        c.js(COUNT_ON_JS)
        n_frames = 40
        c.js(f"""(() => {{ const t = PX2V.toy; t.grab('lever', t.state().parts.lever.x);
                   for (let j = 1; j <= {n_frames // 2}; j++) t.frame(1/60, t.linkage.lo + ({halfDeg} - t.linkage.lo) * j / {n_frames // 2});
                   t.release('lever'); for (let j = 0; j < {n_frames // 2}; j++) t.frame(1/60); }})()""")
        cnt = c.js(COUNT_READ_JS)
        cnt["frames"] = n_frames
        cnt["play_frames"] = c.js("PX2WS.play.counts.frames")
        report["counters"] = cnt
        if cnt["base"] != 0:
            errs.append(f"plots redrew their base layer {cnt['base']} times in {n_frames} Play frames")
        if cnt["added"] != 0:
            errs.append(f"{cnt['added']} elements added to the windows in {n_frames} Play frames")
        if not cnt["sectionDraws"] > 0:
            errs.append("the sections did not follow the lever")
        if not 0 < cnt["cursor"]:
            errs.append("no cursor redraw in Play frames")

        # ---------------------------------------------------- leaving Play: the timeline's values again
        c.js("PX2V.toy.leave()")
        time.sleep(0.5)
        back = c.js("""(() => { const W = PX2WS, S = PX2V.S; const i = S.cur.frameIndex; const out = [];
          const fmt = (v, dd = null) => { if (typeof v !== 'number' || !Number.isFinite(v)) return '—'; const a = Math.abs(v); const d = dd !== null ? dd : a >= 1000 ? 0 : a >= 100 ? 1 : a >= 10 ? 1 : a >= 1 ? 2 : 3; return v.toFixed(d); };
          const F = W.P.samples[i].scalars.string_force_N?.value ?? W.P.samples[i].scalars.string_force_overtravel_N?.value;
          const ro = [...document.querySelectorAll('#ws-readouts .ro')];
          return { live: W.live, playOn: W.play.on, nRo: ro.length, F: ro[1]?.querySelector('.v').textContent, Fwant: fmt(F ?? null), latchBands: !!W.plots['ws-p-latch'].o.bands,
                   latchX: W.plots['ws-p-latch'].o.xLabel || null, strip: (W.plots.strip || []).map(({ plot }) => !!plot.cursor) }; })()""")
        report["after_leave"] = back
        if back["live"] is not None or back["playOn"] or back["F"] != back["Fwant"] or not back["latchBands"]:
            errs.append(f"after leaving Play the windows are not the timeline's: {back}")
        report["console_a"] = c.js("(window.PX2V && PX2V.consoleErrors) ? PX2V.consoleErrors.slice(0, 10) : []")

        # ---------------------------------------------------- layout b: its tiles from the live sample
        c.goto(f"{base}{PAGE_B}")
        c.wait(READY, 900)
        c.js("PX2V.toy.pause(true); PX2V.toy.queueDraw(true)")
        tiles = {}
        for name, js in (("rest", "PX2V.toy.reset('rest')"), ("half_draw", "PX2V.toy.reset('half_draw')")):
            c.js(js)
            c.js("PX2V.toy.frame(0.05)")
            c.js("PX2V.toy.frame(0.05)")
            tiles[name] = c.js("""(() => { const s = PX2V.toy.sample(); const out = [];
              const map = { F: 'string_force_N', hand: 'hand_force_N', strain: 'limb_strain_pct', Tp: 'Tp_N', Ts: 'Ts_N', E: 'limb_energy_J', v: 'v_bolt_mps' };
              const pick = { F: 'string_force_N', hand: 'hand_force_N', strain: 'limb_strain_pct', Tp: 'Tp_N', Ts: 'Ts_N', E: 'limb_energy_J', v: 'v_bolt_mps', finger: 'trigger_finger_N' };
              for (const el of document.querySelectorAll('.tile[data-pages]')) {
                const key = el.dataset.pages.split('|')[0].split(':')[2];
                const big = el.querySelector('.th-big b')?.textContent;
                let want = null;
                if (key === 'pos') want = s.scalars.time_s ? s.scalars.time_s.value * 1000 : s.scalars.draw_mm?.value ?? null;
                else if (pick[key]) want = s.scalars[pick[key]]?.value ?? null;
                else { out.push({ key, big, skip: true }); continue; }
                const dec = big && big.includes('.') ? big.split('.')[1].length : 0;
                const ok = want === null ? big === '—' : Math.abs(parseFloat(big) - want) <= 0.5 * 10 ** -dec + 1e-12;
                out.push({ key, big, want, ok });
              }
              return { phase: document.getElementById('vb-phase')?.textContent, sub: document.getElementById('vb-phase-sub')?.textContent, bigs: out,
                       F: s.scalars.string_force_N?.value ?? null, draw: s.scalars.draw_mm?.value ?? null }; })()""")
            for t in tiles[name]["bigs"]:
                if not t.get("skip") and not t["ok"]:
                    errs.append(f"layout b {name}: tile {t['key']} shows {t['big']!r}, live sample {t['want']}")
            if tiles[name]["phase"] != "Play":
                errs.append(f"layout b {name}: phase tile {tiles[name]['phase']!r} (timeline phase shown in Play)")
        report["layout_b"] = tiles
        report["console_b"] = c.js("(window.PX2V && PX2V.consoleErrors) ? PX2V.consoleErrors.slice(0, 10) : []")
    finally:
        hb.close()
    out = REPO / "audit_out" / "toy_2d_report.json"
    out.parent.mkdir(exist_ok=True)
    report["errors"] = errs[:60]
    out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8", newline="\n")
    print(json.dumps({k: report[k] for k in ("counters", "snap_back_hand", "latch_plot", "after_leave")}, indent=1, default=str))
    for name, s in report["states"].items():
        print(f"{name}: {s['n_poses']} poses, worst {s['worst_mm']} mm {s['worst_deg']} deg, skipped {len(s['skipped'])}")
    assert report["play2d_loaded"] is True
    assert errs == [], errs[:20]
    n_compared = [s["n_poses"] for s in report["states"].values()]
    assert len(report["states"]) >= 10 and min(n_compared) > 0, n_compared
    assert report["console_a"] == [] and report["console_b"] == [], (report["console_a"], report["console_b"])
