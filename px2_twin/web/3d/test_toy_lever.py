"""TOY-LEVER (Play mode, step 3, Gabriel 12-14): pull the lever and the bow follows with the sims' forces; let go
and it snaps back, in slow motion.

Model against model, every reference computed here from the pack the page itself loads (no number pinned):
- T-port: the browser's lever step (toy/lever.js) against lever_model.simulate_lever on the same served pack, same
  event list, after every step (four scripts: slow pull to 100 deg and release, release from full draw, re-grab in
  mid flight, slow let-down), plus the Play core's own lever model against the pure step;
- a held lever does not creep or buzz (speed exactly 0); the ledger never shows created energy beyond 1e-6 J;
- the page's frame loop driven by a test clock at 60 Hz and at 30 Hz ends in the same state; physics time per frame
  measured and shown;
- 20 lever angles dragged from the catch to the rear stop: every shared scalar and pose read back from the page equals
  the sims solved here at that angle (draw_force on the hooks, carriage_statics, the closure) within T-grid;
- release: slow motion 1/20 in the time chip (changeable), catch, string at brace, rest at the stow stop with the
  arrival energy shown and the not-modelled marker; gauge with its three values and provenances, lag through the
  virtual hand, the hand arrow following the live force, no load and no model on the stow range.
"""

from __future__ import annotations

import base64
import json
import math
import os
import re
import statistics
import struct
import sys
import time
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
TOY = V3D / "toy"
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server"]
if os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1":
    GPU.append("--no-sandbox")
BUILD = "p2_sized"
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0&play=1"
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on"
T_PORT = 1e-9
LEDGER_J = 1e-6
PHYS_MS_TARGET = 0.2
# Physics time per held 60 Hz frame (PERF-LEVER, 12-18). The PC is shared: other processes only ever add time to a
# batch, so the uncontended cost is the fastest batch. Three batches of 600 frames (~0.1 s each) timed right after the
# reset rarely found a quiet slice under load (0.18-0.67 ms on main while the same code ran 0.06-0.08 ms quiet), and the
# first one carried the reset's own aftermath (re-optimisation, the page redrawing the new pose: timing straight after
# a reset read about 2x high even on a quiet PC). Rule, fixed before the final runs: PHYS_PREP pauses the page's clock,
# resets to the half-draw hold and steps one untimed warm-up batch; after PHYS_SETTLE_S, PHYS_ROUNDS calls of PHYS_JS
# each time PHYS_BATCHES batches of PHYS_FRAMES held frames (7200 timed frames, the lever still: every frame the same
# work); msPerFrame = (fastest batch + one tick of the page timer, 0.1 ms in a headless browser) / PHYS_FRAMES, so the
# timer's coarsening can only read high. Same step, same frame, same 0.2 ms target: only the batching changed.
PHYS_SETTLE_S, PHYS_ROUNDS, PHYS_BATCHES, PHYS_FRAMES, PHYS_TICK_MS = 2.0, 3, 40, 60, 0.1
PHYS_PREP = """(() => { const t = PX2V.toy; t.pause(true); t.reset('half_draw'); const n = Math.round(1 / 60 / t.h);
    for (let k = 0; k < %B%; k++) t.core.step(n);
    return n; })()""".replace("%B%", str(PHYS_FRAMES))
PHYS_JS = """(() => { const t = PX2V.toy, n = Math.round(1 / 60 / t.h), B = %B%, NB = %NB%, batches = [];
    let t0 = performance.now();
    for (let b = 0; b < NB; b++) { for (let k = 0; k < B; k++) t.core.step(n); const t1 = performance.now(); batches.push(t1 - t0); t0 = t1; }
    return { batches, B, n, w: t.state().parts.lever.w }; })()""".replace("%B%", str(PHYS_FRAMES)).replace("%NB%", str(PHYS_BATCHES))


def _phys_ms(rounds: list[dict]) -> dict:
    """The rule above, from the rounds PHYS_JS returned."""
    allb = sorted(x for r in rounds for x in r["batches"])
    B, n = rounds[0]["B"], rounds[0]["n"]
    ms = (allb[0] + PHYS_TICK_MS) / B
    return {"msPerFrame": ms, "runs": [min(r["batches"]) / B for r in rounds], "medianBatchMsPerFrame": allb[len(allb) // 2] / B,
            "batches": len(allb), "framesPerBatch": B, "nsPerStep": ms * 1e6 / n, "substeps": n, "w": rounds[-1]["w"]}


# ---------------------------------------------------------------------------------------------- static
def test_step_files_are_pure_and_step_allocates_nothing():
    for f in ("lever.js", "tables.js"):
        code = "\n".join(re.sub(r"//.*", "", ln) for ln in (TOY / f).read_text(encoding="utf-8").splitlines())
        assert not re.search(r"^\s*import\b|\bimport\(", code, re.M), f"{f} imports nothing"
        for word in ("document", "window", "THREE", "requestAnimationFrame", "performance", "Date", "Math.random"):
            assert not re.search(rf"\b{re.escape(word)}\b", code), f"{f} uses {word}"
    src = (TOY / "lever.js").read_text(encoding="utf-8")
    body = src[src.index("export function leverStep("):src.index("export function ledgerResidual(")]
    body = "\n".join(re.sub(r"//.*", "", ln) for ln in body.splitlines())
    # the only allocation in a step is the event record, pushed only when an event happens
    stripped = re.sub(r"ev\.push\(\[[^\]]*\]\)", "", body)
    assert not re.search(r"\bnew\b|=>|\[\s*\]|\{\s*\w+\s*:", stripped), "leverStep allocates"


def test_default_page_still_names_no_toy_file():
    v = (V3D / "viewer.js").read_text(encoding="utf-8")
    assert v.count('import("./toy/') == 1 and 'import("./toy/mode.js")' in v
    assert "play" not in v[v.index("const PRESERVE_BUFFER_FLAGS"):v.index("const PRESERVE_BUFFER =")]


# ---------------------------------------------------------------------------------------------- helpers
def _scripts(L, P):
    """Four step-stamped event scripts (lever_model's simulate_lever format), radians."""
    h = L.H_STEP_S
    s = {}
    # a slow pull from the stow stop to 100 deg in 1.5 s (one target every 20 steps), hold 0.2 s, release, 0.5 s free
    n_pull, every = int(1.5 / h), 20
    ev = [(0, "grab", None)]
    th1 = math.radians(100.0)
    for k in range(every, n_pull + 1, every):
        ev.append((k, "target", P.th_stow + (th1 - P.th_stow) * k / n_pull))
    ev.append((n_pull + int(0.2 / h), "release", None))
    s["slow_pull_100_release"] = {"th0": P.th_stow, "events": ev, "n": n_pull + int(0.7 / h)}
    full = math.radians(134.02190708679365)  # replaced below by the pack's full draw
    s["release_full_draw"] = {"th0": full, "events": [], "n": int(0.25 / h)}
    # released at full draw, grabbed again 12 ms later where it is, held 0.1 s, eased to 120 deg, released again
    g = int(0.012 / h)
    ev = [(g, "grab", None)]
    for k in range(1, 101):
        ev.append((g + int(0.1 / h) + 20 * k, "target", None))  # filled below with the hold angle -> 120 deg
    ev.append((g + int(0.1 / h) + 2000 + int(0.1 / h), "release", None))
    s["regrab_mid_flight"] = {"th0": full, "events": ev, "n": g + int(0.1 / h) + 2000 + int(0.35 / h), "ease_to": math.radians(120.0)}
    # a slow let-down from 120 deg to 20 deg in 2 s, then let go
    t0, t1 = math.radians(120.0), math.radians(20.0)
    n_down = int(2.0 / h)
    ev = [(0, "grab", None)] + [(k, "target", t0 + (t1 - t0) * k / n_down) for k in range(every, n_down + 1, every)]
    ev.append((n_down + 1, "release", None))
    s["slow_let_down"] = {"th0": t0, "events": ev, "n": n_down + int(0.3 / h)}
    return s


def _finish_scripts(L, P, scripts, full_rad):
    """Resolve the re-grab script's targets: from where the Python lever is held to 120 deg (computed here)."""
    scripts["release_full_draw"]["th0"] = full_rad
    rg = scripts["regrab_mid_flight"]
    rg["th0"] = full_rad
    g = rg["events"][0][0]
    s = L.new_state(P, full_rad)
    for _ in range(g):
        L.lever_step(P, s, L.H_STEP_S, None)
    held = s["th"]
    ev = [(g, "grab", None)]
    tg = [e for e in rg["events"] if e[1] == "target"]
    for k, e in enumerate(tg, start=1):
        ev.append((e[0], "target", held + (rg["ease_to"] - held) * k / len(tg)))
    ev.append([e for e in rg["events"] if e[1] == "release"][0])
    rg["events"] = ev
    del rg["ease_to"]


JS_PORT = r"""
(async () => {
  const L = await import('/web/3d/toy/lever.js'), Tb = await import('/web/3d/toy/tables.js');
  const pack = await (await fetch('/api/twin/toy_pack?build=%BUILD%&part=lever')).json();
  const P = Tb.leverTables(pack);
  const scripts = %SCRIPTS%;
  const b64 = (f) => { const u = new Uint8Array(f.buffer); let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
  const out = {};
  for (const [name, sc] of Object.entries(scripts)) {
    const s = L.newState(P, sc.th0);
    const evs = [...sc.events].sort((a, b) => a[0] - b[0]);
    const ev = [];
    const rec = new Float64Array(3 * sc.n);
    let k = 0, target = null, holding = false, maxLedger = -Infinity;
    for (let n = 0; n < sc.n; n++) {
      while (k < evs.length && evs[k][0] <= n) {
        const kind = evs[k][1], val = evs[k][2];
        if (kind === 'grab') { holding = true; target = val === null ? s.th : val; }
        else if (kind === 'target') target = val;
        else if (kind === 'release') holding = false;
        k++;
      }
      L.leverStep(P, s, P.h, holding ? target : null, null, ev);
      rec[3 * n] = s.th; rec[3 * n + 1] = s.w; rec[3 * n + 2] = s.tau;
      const r = L.ledgerResidual(s); if (r > maxLedger) maxLedger = r;
    }
    // the same driver as lever.js simulateLever (checked equal below on the first script)
    out[name] = { state: s, events: ev, rec: b64(rec), maxLedger };
  }
  const first = Object.keys(scripts)[0], sc = scripts[first];
  const sim = L.simulateLever(P, sc.events, P.h, sc.n, sc.th0);
  out.simulateLeverSame = JSON.stringify(sim.state) === JSON.stringify(out[first].state);
  return out;
})()
"""


def _rel(a, b, scale):
    return abs(a - b) / max(abs(scale), 1e-300)


def _sims_at(xRs):
    """The sims at rear-pin x on the straight slots, string on the hooks: draw_force solved there (TOY-TAB's call,
    the hook-held seat), the pose closure and carriage_statics in the pulling and returning senses."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import DrawForceSim
    from px2_twin.twin import toy_pack as TP
    from px2_twin.twin.build import _v, cam_polylines, load_definition, run_build

    raw = TP.solve_cocking(BUILD)
    defn = load_definition(BUILD)
    design = run_build(BUILD).design
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    hx = float(design.carriage.hx)
    post = tuple(float(v) for v in design.limbs_strings.secondary_post_B)
    sxs = [float(x + hx) for x in xRs]
    _, probes = DrawForceSim().solve_at_string_x(design, cad, sxs, length_kink_y=float(_v(defn, "length_kink_y")),
                                                 cam_polylines=cam_polylines(defn, design), points_seat=raw["seat"],
                                                 hook_seat=raw["seat"])
    rows = []
    for x, sx, p in zip(xRs, sxs, probes):
        assert p is not None, f"draw_force did not converge at rear pin x {x}"
        d = p.model_dump()
        r = TP._bow_row(d, sx, raw["seat"], post)
        r.update(TP._pose_row(TP.upright_pose(design, float(x))))
        r.update(TP._statics_row(design, float(x), float(d.get("hook_N", 0.0))))
        rows.append(r)
    return rows


def _xR_of_theta(lv, th_deg):
    """Invert the sims' closure (toy_pack.lever_closure: rear-pin x -> lever angle) by bisection."""
    from px2_twin.twin import toy_pack as TP

    lo, hi = lv["rear_stop_xR_B"] - 1.0, lv["catch_xR_B"] + 1.0  # angle falls as x rises
    for _ in range(200):
        m = 0.5 * (lo + hi)
        if TP.lever_closure(lv, m)["lever_deg"] > th_deg:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------------------------- the browser test
@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_lever(twin_server):
    from px2_twin.sims.toy_dynamics import lever_model as L
    from px2_twin.twin.build import build_design, load_definition

    lims = build_design(load_definition(BUILD)).limits
    HAND_LIMIT, HAND_CAP = lims.hand_force_target.value, L.HAND_LIMIT_N  # the design limit the gauge marks; the hand model's own cap
    assert (HAND_LIMIT, HAND_CAP) == (120.0, 150.0)  # DESIGN_LOCK: 120 N at the ArmSpacer grip (TWIN-LABELS)

    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toylv_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 600)  # page boot into Play (harness time, not a gate): 600 s as test_toy_trigger/_loads/_shot; 300 s was short on a busy PC (P-E 12-21)
        lpack = json.loads(c.js(f"fetch('/api/twin/toy_pack?build={BUILD}&part=lever').then(r => r.text())"))
        cpack = json.loads(c.js(f"fetch('/api/twin/toy_pack?build={BUILD}&part=cocking').then(r => r.text())"))
        P = L.Tables(lpack)
        lv = cpack["manifest"]["lever"]
        full = math.radians(lv["full_draw_deg"])
        scripts = _scripts(L, P)
        _finish_scripts(L, P, scripts, full)

        # ------------------------------------------------------------ 1. T-port, four scripts, every step
        js_scripts = {k: {"th0": v["th0"], "n": v["n"], "events": [list(e) for e in v["events"]]} for k, v in scripts.items()}
        port = c.js(JS_PORT.replace("%BUILD%", BUILD).replace("%SCRIPTS%", json.dumps(js_scripts)))

        # ------------------------------------------------------------ 2. the Play core's lever model = the pure step
        core_vs_pure = c.js("""(async () => {
            const L = await import('/web/3d/toy/lever.js');
            const t = PX2V.toy; t.pause(true); t.reset('rest');
            const s0 = t.state().step, D = L.DEG;
            const ev = [[0, 'grab', null]];
            t.grab('lever'); t.step(1);
            for (let k = 1; k <= 300; k++) { t.target('lever', 7.0025 + 0.3 * k); t.step(20); ev.push([1 + 20 * (k - 1), 'target', (7.0025 + 0.3 * k) * D]); }
            t.release('lever'); ev.push([1 + 20 * 300, 'release', null]);
            t.step(6000);
            const st = t.state().parts.lever;
            const sim = L.simulateLever(t.P, ev, t.P.h, 1 + 20 * 300 + 6000, t.P.th_stow);
            const keys = ['th', 'w', 'E', 'W_hand', 'E_fric', 'E_stop', 'E_bow', 'E_pick', 'E_num', 'tau'];
            return { same: keys.every(k => Object.is(st[k], sim.state[k])), core: keys.map(k => st[k]), pure: keys.map(k => sim.state[k]),
                     replay: t.replayCheck() };
        })()""")

        # ------------------------------------------------------------ 3. held lever: no creep, no buzz (pure step, 5 angles)
        held = c.js("""(async () => {
            const L = await import('/web/3d/toy/lever.js'); const P = PX2V.toy.P, D = L.DEG, out = [];
            for (const deg of [20, 45, 80, 110, 134]) {
              // grabbed at rest with the spring slack (the worst start: the lever first sinks into the hand), 0.5 s to settle
              const s = L.newState(P, deg * D);
              let settle = 0;
              for (let n = 0; n < 10000; n++) { L.leverStep(P, s, P.h, deg * D); if (s.w !== 0) settle = n + 1; }
              const th = s.th; let maxW = 0, moved = 0;
              for (let n = 0; n < 20000; n++) { L.leverStep(P, s, P.h, deg * D); maxW = Math.max(maxW, Math.abs(s.w)); moved = Math.max(moved, Math.abs(s.th - th)); }
              out.push({ deg, maxW, moved, settle_s: settle * P.h, lagDeg: deg - s.th / D, F: s.tau / P.grip_m, created: s.E_created });
            }
            return out; })()""")

        # ------------------------------------------------------------ 4. frame loop with a test clock, 60 Hz and 30 Hz
        frames = c.js("""(() => {
            const t = PX2V.toy, out = {};
            t.pause(true);
            for (const fps of [60, 30]) {
              t.reset('rest');
              const dt = 1 / fps, lo = t.linkage.lo, nF = Math.round(5.6 * fps), ms = [];
              for (let k = 1; k <= nF; k++) {
                const tw = k * dt;
                if (Math.abs(tw - 0.1) < 1e-9) t.grab('lever');
                let ptr = null;
                if (tw > 0.1 && tw <= 2.1) ptr = tw < 1.6 ? lo + (100 - lo) * (tw - 0.1) / 1.5 : 100;
                const r = t.frame(dt, ptr);
                if (r.n > 0 && t.state().parts.lever.held) ms.push(t.perf().lastMs);
                if (Math.abs(tw - 2.1) < 1e-9) t.release('lever');
              }
              const st = t.state().parts.lever, ev = t.events().lever;
              out[fps] = { th: st.th, w: st.w, E: st.E, held: st.held, x: st.x, kinds: [...new Set(ev.map(e => e[0]))],
                           stopJ: (ev.find(e => e[0] === 'stow_stop') || [])[2] ?? null, catchT: (ev.find(e => e[0] === 'catch') || [])[1] ?? null,
                           ledger: t.ledger(), ms, chip: document.getElementById('toy-chip-phys').textContent,
                           sleeping: t.loop.sleeping };
            }
            return out; })()""")

        # ------------------------------------------------------------ 5. drag from the catch to the rear stop, 20 angles
        drag = c.js("""(() => {
            const t = PX2V.toy, L = t.linkage, out = [];
            t.pause(true); t.reset('rest');
            t.grab('lever'); t.step(1);
            for (let a = L.lo; a < L.catchDeg + 1; a += 1) { t.target('lever', a); t.step(200); }
            const n = 20, a0 = L.catchDeg + 0.7, a1 = L.hi;
            for (let k = 0; k < n; k++) {
              const tgt = k === n - 1 ? a1 + 2 : a0 + (a1 - a0) * k / (n - 1) + 0.137;
              const st = t.state().parts.lever.x;
              for (let j = 1; j <= 40; j++) { t.target('lever', st + (tgt - st) * j / 40); t.step(100); }
              t.step(4000);
              const s = t.sample(), p = t.state().parts.lever;
              out.push({ target: tgt, theta: p.x, F: p.tau / t.P.grip_m, sc: s.scalars, poses: s.poses, shapes: { limb: s.shapes.limb_left_upper.points_B, limbR: s.shapes.limb_right_upper.points_B, str: s.shapes.string_primary_left.points_B },
                         pl: t.placement(), holder: s.string_holder, gauge: t.gauge(), strip: t.strip(), forces: s.forces,
                         extra: (PX2V.S.toyExtraForces || []).map(f => ({ key: f.key, N: f.N })),
                         drawn: { limbTip: PX2V.anim.limbs.limb_left_upper?.posed?.C.at(-1) || null,
                                  str: (PX2V.anim.tubes.string_primary_left?.points || []).map(p => [p[0], p[1], p[2]]),
                                  camM: PX2V.anim.rigid.cam_left ? PX2V.anim.rigid.cam_left.M.elements.slice() : null } });
            }
            return out; })()""")
        # physics time per frame, held (333 substeps = one 60 Hz frame): the core's own step, best batch (PHYS_PREP)
        c.js(PHYS_PREP)
        time.sleep(PHYS_SETTLE_S)
        phys = _phys_ms([c.js(PHYS_JS) for _ in range(PHYS_ROUNDS)])
        stow_view = c.js("""(() => { const t = PX2V.toy; t.reset('rest'); t.grab('lever'); t.target('lever', 20); t.step(4000);
            return { gauge: t.gauge(), holder: t.sample().string_holder, strip: t.strip(), F: t.sample().scalars.string_force_N.value,
                     forces: t.sample().forces.length }; })()""")
        hand_note = c.js("""(() => { document.getElementById('toy-g-hand').click(); const n = document.getElementById('toy-g-note');
            return { hidden: n.hidden, text: n.textContent }; })()""")

        # ------------------------------------------------------------ 6. release from half draw: slow motion, catch, stow stop
        rel = c.js("""(() => {
            const t = PX2V.toy; t.pause(true); t.reset('half_draw'); t.frame(1 / 60);
            const theta0 = t.state().parts.lever.x;
            t.release('lever');
            const scale0 = t.loop.scale;
            t.frame(1 / 60); t.flushChips();  // the chip's write waiting for the read-out tick (its phase moves with the frames run before)
            const chip0 = document.getElementById('toy-chip-time').textContent;
            const trace = []; let k = 1, tCatch = null, tFlight = null;
            for (; k < 60 * 20; k++) {
              t.frame(1 / 60);
              const p = t.state().parts.lever;
              trace.push([k, p.x, t.loop.scale]);
              if (tCatch === null && p.x < t.linkage.catchDeg) tCatch = (k + 1) / 60;
              if (t.loop.sleeping) { tFlight = (k + 1) / 60; break; }
            }
            const st = t.state().parts.lever, ev = t.events().lever;
            const stop = document.getElementById('toy-chip-stop'), mark = document.getElementById('toy-stop-mark');
            const r = { theta0, chip0, scale0, tCatch, tFlight, x: st.x, w: st.w, lo: t.linkage.lo, kinds: ev.map(e => e[0]),
                        stopJ: (ev.find(e => e[0] === 'stow_stop') || [])[2], stopShown: !stop.hidden, stopText: stop.textContent,
                        stopData: Number(stop.dataset.J), markShown: !mark.hidden, holder: t.sample().string_holder,
                        strip: t.strip(), ledger: t.ledger(), simT: st.t };
            mark.click();
            r.note = document.getElementById('toy-note').textContent; r.noteShown = !document.getElementById('toy-note').hidden;
            document.getElementById('toy-chip-time').click();
            r.slowAfterClick = t.loop.slow;
            r.replay = t.replayCheck();
            return r; })()""")
        schema_sample = c.js("(PX2V.toy.reset('half_draw'), PX2V.toy.sample())")
        errors = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()

    import jsonschema

    report = {}
    # ---- 1. T-port
    for name, sc in scripts.items():
        r = L.simulate_lever(P, sc["events"], L.H_STEP_S, sc["n"], sc["th0"], record_every=1)
        js = port[name]
        rec = struct.unpack(f"<{3 * sc['n']}d", base64.b64decode(js["rec"]))
        sth, sw, stau = max(map(abs, r["rec"]["th"])), max(map(abs, r["rec"]["w"])) or 1.0, max(map(abs, r["rec"]["tau"])) or 1.0
        worst = 0.0
        for n in range(sc["n"]):
            worst = max(worst, _rel(rec[3 * n], r["rec"]["th"][n], sth), _rel(rec[3 * n + 1], r["rec"]["w"][n], sw),
                        _rel(rec[3 * n + 2], r["rec"]["tau"][n], stau))
        s = r["state"]
        for k in ("th", "w", "E", "W_hand", "E_fric", "E_stop", "E_bow", "E_pick", "E_num", "E_created", "tau", "t"):
            worst = max(worst, _rel(js["state"][k], s[k], max(abs(s[k]), abs(s["E0"]), 1e-12)))
        pe = [list(e) for e in s["events"]]
        assert len(pe) == len(js["events"]), (name, len(pe), len(js["events"]))
        for a, b in zip(pe, js["events"]):
            assert a[0] == b[0], (name, a, b)
            for x, y in zip(a[1:], b[1:]):
                worst = max(worst, _rel(y, x, max(abs(x), 1e-12)))
        py_ledger = max(r["rec"]["ledger"])
        kinds = [e[0] for e in pe if not (e[0].endswith("_stop") and e[2] == 0.0)]
        report[name] = {"worst_rel": worst, "steps": sc["n"], "ledger_max_J": max(py_ledger, js["maxLedger"]),
                        "created_J": js["state"]["E_created"], "events": kinds[:6], "th_end_deg": math.degrees(s["th"])}
        assert worst <= T_PORT, (name, worst)
        assert py_ledger <= LEDGER_J and js["maxLedger"] <= LEDGER_J, (name, py_ledger, js["maxLedger"])
        assert js["state"]["E_created"] <= LEDGER_J
    assert port["simulateLeverSame"] is True
    assert "catch" in report["release_full_draw"]["events"] and "stow_stop" in report["release_full_draw"]["events"]
    assert "catch" in report["slow_pull_100_release"]["events"]
    assert "pickup" in report["slow_pull_100_release"]["events"]
    # ---- 2. core = pure, replay
    assert core_vs_pure["same"], core_vs_pure
    assert core_vs_pure["replay"] is None
    # ---- 3. held
    for hrow in held:
        assert hrow["maxW"] == 0.0 and hrow["moved"] == 0.0, hrow
        assert hrow["created"] <= LEDGER_J and hrow["settle_s"] < 0.45, hrow
    # ---- 4. frames 60 / 30 Hz
    a, b = frames["60"], frames["30"]
    for k in ("th", "w", "E", "x"):
        assert a[k] == b[k], (k, a[k], b[k])
    assert not a["held"] and not b["held"] and a["sleeping"] and b["sleeping"]
    assert a["x"] == pytest.approx(math.degrees(P.th_stow), abs=1e-12)
    assert a["kinds"] == b["kinds"] and "catch" in a["kinds"] and "stow_stop" in a["kinds"], (a["kinds"], b["kinds"])
    for fr in (a, b):
        assert fr["ledger"]["created_J"] <= LEDGER_J and fr["ledger"]["residual_J"] <= LEDGER_J, fr["ledger"]
    med60 = statistics.mean(a["ms"])
    assert re.search(r"phys \d+\.\d+ ms/frame", a["chip"]), a["chip"]
    report["frames"] = {"stopJ_60": a["stopJ"], "stopJ_30": b["stopJ"], "catch_t_60": a["catchT"], "catch_t_30": b["catchT"],
                        "phys_ms_mean_60Hz_frames_timer_0.1ms": med60, "chip": a["chip"], "batch": phys}
    report["frames"]["phys_ms_target"] = PHYS_MS_TARGET
    print(f"TOY-LEVER phys {phys['msPerFrame']:.4f} ms/frame (best batch of {phys['batches']}, per-round best "
          f"{[round(x, 4) for x in phys['runs']]}, median batch {phys['medianBatchMsPerFrame']:.4f}), "
          f"target {PHYS_MS_TARGET} ms")
    assert phys["msPerFrame"] <= PHYS_MS_TARGET, phys
    assert phys["w"] == 0.0, "the half-draw preset holds still"
    # ---- 5. 20 angles against the sims solved here
    hooks = cpack["tables"]["hooks"]
    bound = {k: e["bound"] for k, e in hooks["error"].items()}
    xRs = [_xR_of_theta(lv, r["theta"]) for r in drag]
    sims = _sims_at(xRs)
    rows = []
    worst_frac = {}

    def chk(name, got, want, bnd):
        d = abs(got - want)
        worst_frac[name] = max(worst_frac.get(name, 0.0), d / bnd)
        return d

    for r, xR, sm in zip(drag, xRs, sims):
        sc, po = r["sc"], r["poses"]
        th = r["theta"]
        assert r["holder"] == "carriage" and "string: hooks" in r["strip"]
        chk("string_force_N", sc["string_force_N"]["value"], sm["string_force_N"], bound["string_force_N"])
        chk("Tp_N", sc["Tp_N"]["value"], sm["Tp_N"], bound["Tp_N"])
        chk("Ts_N", sc["Ts_N"]["value"], sm["Ts_N"], bound["Ts_N"])
        chk("limb_strain_pct", sc["limb_strain_pct"]["value"], sm["limb_strain_pct"], bound["limb_strain_pct"])
        chk("cam_phi_deg", sc["cam_phi_deg"]["value"], sm["cam_phi_deg"], bound["cam_phi_deg"])
        chk("cam_pose_angle", po["cam_left"]["angle_deg"], sm["cam_phi_deg"], bound["cam_phi_deg"])
        chk("cam_right_angle", -po["cam_right"]["angle_deg"], sm["cam_phi_deg"], bound["cam_phi_deg"])
        chk("axle_x_mm", po["cam_left"]["origin_B"][0], sm["axle_x_mm"], bound["axle_x_mm"])
        chk("axle_y_mm", po["cam_left"]["origin_B"][1], sm["axle_y_mm"], bound["axle_y_mm"])
        chk("limb_tip_deg", po["limb_tip_left"]["angle_deg"], sm["limb_tip_deg"], bound["limb_tip_deg"])
        chk("hand_force_qs_N", sc["hand_force_qs_pull_N"]["value"], sm["pull_hand_N"], bound["pull_hand_N"])
        chk("hand_force_qs_return_N", sc["hand_force_qs_return_N"]["value"], sm["return_hand_N"], bound["return_hand_N"])
        lim = [(p[0], p[1]) for p in r["shapes"]["limb"]]
        sl = sm["limb_left_xy"]
        dl = max(math.hypot(x - sl[2 * i], y - sl[2 * i + 1]) for i, (x, y) in enumerate(lim))
        worst_frac["limb_left_xy"] = max(worst_frac.get("limb_left_xy", 0.0), dl / bound["limb_left_xy"])
        dr = max(abs(p[1] + q[1]) + abs(p[0] - q[0]) for p, q in zip(r["shapes"]["limb"], r["shapes"]["limbR"]))
        assert dr == 0.0, "right limb = left mirrored"
        ss = sm["string_primary_left_xy"]
        dstr = max(math.hypot(p[0] - ss[2 * i], p[1] - ss[2 * i + 1]) for i, p in enumerate(r["shapes"]["str"][1:]))
        worst_frac["string_primary_left_xy"] = max(worst_frac.get("string_primary_left_xy", 0.0), dstr / bound["string_primary_left_xy"])
        # poses: lever (contract angle -theta), carriage at the sims' rear pin x, midarm from the sims' joint to q
        chk("lever_pose_deg", -po["lever"]["angle_deg"], sm["lever_deg"], bound["lever_deg"])
        chk("carriage_x_mm", po["carriage"]["origin_B"][0], xR, 0.02)
        J = sm["lever_joint_xz"]
        q = (xR + lv["qx_mm"], lv["zR_mm"] + lv["qz_mm"])
        chk("midarm_origin_mm", math.hypot(po["midarm"]["origin_B"][0] - J[0], po["midarm"]["origin_B"][2] - J[1]), 0.0, bound["lever_joint_xz"])
        chk("midarm_angle_deg", po["midarm"]["angle_deg"], math.degrees(math.atan2(q[1] - J[1], q[0] - J[0])), 0.02)
        # what the Animator drew is the live sample: the limb centreline it bent, the string tube it laid
        dtip = r["drawn"]["limbTip"]
        assert dtip is not None and math.hypot(dtip[0] - lim[-1][0], dtip[1] - lim[-1][1]) < 1e-9, (dtip, lim[-1])
        ds = r["drawn"]["str"]
        assert len(ds) >= len(r["shapes"]["str"]) and all(math.dist(a_, b_) < 1e-9 for a_, b_ in zip(ds, r["shapes"]["str"])), (ds[:3], r["shapes"]["str"][:3])
        # the gauge and the arrow follow the live hand force
        F = r["F"]
        assert r["gauge"]["onHooks"] and r["gauge"]["F"] == pytest.approx(F, abs=1e-12) and f"limit {HAND_LIMIT:.0f} N" in r["gauge"]["text"]
        assert f"{HAND_CAP:.0f} N" not in r["gauge"]["text"], "the model's cap is not the gauge's limit"
        assert "simulated" in r["gauge"]["text"] and "requirement" in r["gauge"]["text"] and "assumed" in r["gauge"]["text"]
        hand = [f for f in r["forces"] if f["id"] == "hand_on_lever"]
        ex = [f for f in r["extra"] if f["key"] == "hand_on_lever"]
        if F > 0:
            assert hand and hand[0]["value_N"] == F and ex and ex[0]["N"] == F, (hand, ex, F)
        rows.append({"theta": th, "target": r["target"], "lag_deg": r["target"] - th, "F": F,
                     "Fs_play": sc["string_force_N"]["value"], "Fs_sim": sm["string_force_N"],
                     "qs_play": sc["hand_force_qs_pull_N"]["value"], "qs_sim": sm["pull_hand_N"],
                     "phi_play": sc["cam_phi_deg"]["value"], "phi_sim": sm["cam_phi_deg"],
                     "strain_play": sc["limb_strain_pct"]["value"], "strain_sim": sm["limb_strain_pct"],
                     "Tp_play": sc["Tp_N"]["value"], "Tp_sim": sm["Tp_N"], "Ts_play": sc["Ts_N"]["value"], "Ts_sim": sm["Ts_N"]})
    report["angles"] = {"worst_fraction_of_T_grid": worst_frac, "theta_range": [drag[0]["theta"], drag[-1]["theta"]],
                        "max_lag_deg": max(r["lag_deg"] for r in rows[:-1]), "rows": rows}
    assert drag[-1]["theta"] == pytest.approx(lv["rear_stop_deg"], abs=1e-9), "the drag reaches the rear stop"
    assert all(v <= 1.0 for v in worst_frac.values()), worst_frac
    Fs = [r["F"] for r in rows]
    assert len({round(f, 6) for f in Fs}) > 15, "the hand force changes with the angle"
    assert all(r["lag_deg"] > 0 for r in rows[:-1]), "the lever lags the cursor while the bow pulls back"
    # stow range: no load, no model
    assert not stow_view["gauge"]["onHooks"] and "no load" in stow_view["gauge"]["text"] and "no model here" in stow_view["gauge"]["text"]
    assert stow_view["holder"] == "brace" and "string: brace" in stow_view["strip"] and stow_view["F"] == 0 and stow_view["forces"] == 0
    assert not hand_note["hidden"] and "assumed" in hand_note["text"]
    assert f"harder than {HAND_CAP:.0f} N" in hand_note["text"] and f"not the {HAND_LIMIT:.0f} N design limit" in hand_note["text"]
    # ---- 6. release
    assert rel["scale0"] == pytest.approx(1 / 20) and "1/20×" in rel["chip0"] and "slow motion" in rel["chip0"], rel["chip0"]
    assert rel["x"] == rel["lo"] and rel["w"] == 0.0 and rel["holder"] == "brace"
    assert rel["kinds"][0] == "catch" and "stow_stop" in rel["kinds"], rel["kinds"]
    assert rel["stopShown"] and rel["markShown"] and rel["stopData"] == rel["stopJ"] and rel["stopJ"] > 0
    assert rel["noteShown"] and "not modelled" in rel["note"]
    assert rel["slowAfterClick"] == pytest.approx(1 / 10)
    assert rel["replay"] is None
    assert rel["ledger"]["created_J"] <= LEDGER_J and rel["ledger"]["residual_J"] <= LEDGER_J
    report["release_half_draw"] = {k: rel[k] for k in ("theta0", "tCatch", "tFlight", "stopJ", "stopText", "simT")}
    jsonschema.validate(schema_sample, json.loads((REPO / "docs" / "core" / "cycle_contract.schema.json").read_text(encoding="utf-8"))["sample"])
    assert errors == [], errors
    out = REPO / "audit_out"
    out.mkdir(exist_ok=True)
    (out / "toy_lever_report.json").write_text(json.dumps({"held": held, **report}, indent=1), encoding="utf-8", newline="\n")
    print("TOY-LEVER report:", json.dumps({k: v for k, v in report.items() if k != "angles"}),
          "| angles:", json.dumps(report["angles"]["worst_fraction_of_T_grid"]), "| held:", json.dumps(held))
