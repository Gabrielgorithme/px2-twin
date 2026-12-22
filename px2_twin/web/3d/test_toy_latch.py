"""TOY-LATCH (Play mode, Gabriel 12-14): pull the lever all the way and the latch catches; the string is handed to the
nut; push the lever back to stow.

Model against model, every reference computed here from the packs the page itself loads (no number pinned):
1. the lever dragged to the rear stop and back: at 20 travels each way the page's nut, sear and trigger poses equal
   px2_twin.toy.toy_latch.latch_state computed here at the page's own travel, within the pack's T-grid bounds; the
   catch (latch_catch, with its step) at the pack's point of no return; the latch chip open -> closing -> latched;
2. the hand-over: the holder changes at STR-HAND's travels, the forces on the carriage and the nut equal latch_state's,
   the gauge falls to no load, the bow holds the timeline's latched state (string force within T-state); released at
   the rear stop with the sear in, the page's lever equals lever_model's step on px2_twin.toy.latch_lever's tables
   (T-port, every step) and reaches the stow stop with the reference's energy;
3. released before the sear is in: the lever stays on its free tables (TOY-LEVER) and the nut follows the reversal
   rule (latch_state with the turn travel); trigger held beyond the geometric limit: no catch, a marker, snap-back;
4. after the hand-over the lever is unloaded (gauge: no load, no-model marker); pushed to the stow stop the carriage
   tilts by the cocking pack's stow table (stow_kinematics) and the state is `cocked`; reset('cocked') equals it
   field by field; the cocked sample against the timeline's latched sample (T-state).
"""

from __future__ import annotations

import base64
import json
import math
import os
import re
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
T_STATE_REL = 1e-3
FLOORS = {"deg": 0.02, "mm": 0.02, "N": 0.1}


# ---------------------------------------------------------------------------------------------- static
def test_latch_file_is_pure():
    code = "\n".join(re.sub(r"//.*", "", ln) for ln in (TOY / "latch.js").read_text(encoding="utf-8").splitlines())
    imports = re.findall(r"^\s*import\b.*?from\s+\"([^\"]+)\"", code, re.M)
    assert imports == ["./lever.js"], imports
    assert not re.search(r"\bimport\(", code)
    for word in ("document", "window", "THREE", "requestAnimationFrame", "performance", "Date", "Math.random"):
        assert not re.search(rf"\b{re.escape(word)}\b", code), f"latch.js uses {word}"
    # the trigger's dynamics and the `released` state belong to toy/trigger.js (TOY-TRIG), in code or in a string
    for word in ("trigger.js", "released"):
        assert word not in code, f"latch.js uses {word}"


# ---------------------------------------------------------------------------------------------- helpers
def _theta_of_t(lv, rs, t):
    from px2_twin.twin import toy_pack as TP

    return TP.lever_closure(lv, rs + t)["lever_deg"]


def _bound(tab, col, unit="deg"):
    e = tab.get("error", {}).get(col)
    return e["bound"] if e else FLOORS[unit]


DRAG = r"""
((close, pull) => {
  const t = PX2V.toy, L = t.linkage;
  t.pause(true); t.reset('rest');
  const rd = () => { const s = t.sample(), lt = t.latch(), v = t.latchView();
    return { t: lt.t, dir: lt.dir, searIn: lt.searIn, tMin: lt.tMin, holder: lt.holder, latch: lt.latch,
             nut: -s.poses.nut.angle_deg, sear: -s.poses.sear.angle_deg, trig: -s.poses.trigger.angle_deg,
             Fc: s.scalars.string_on_carriage_N?.value ?? null, Fn: s.scalars.string_on_nut_N?.value ?? null,
             Fs: s.scalars.string_force_N.value, hoPhase: s.scalars.string_handover_phase?.value ?? null,
             holderC: s.string_holder, chipH: document.getElementById('toy-chip-holder').textContent,
             chipL: document.getElementById('toy-chip-latch').textContent, gauge: t.gauge(), noModel: v.no_model, marks: v.marks,
             F: t.state().parts.lever.tau / t.P.grip_m, set: t.state().parts.lever.set, theta: t.state().parts.lever.x }; };
  const goto = (deg, n = 40, settle = 3000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
  t.grab('lever'); t.step(1);
  const chips = [];
  const chip = () => { const c = document.getElementById('toy-chip-latch').textContent; if (!chips.length || chips.at(-1) !== c) chips.push(c); };
  for (let a = L.lo; a < close[0] - 1; a += 2) { goto(a, 10, 500); chip(); }
  const C = [], P = [];
  for (const a of close) { goto(a); chip(); C.push(rd()); }
  goto(L.hi + 3); chip(); const stop = rd();
  for (const a of pull) { goto(a); chip(); P.push(rd()); }
  return { C, P, stop, chips, happened: t.happened() };
})(%CLOSE%, %PULL%)
"""


# ---------------------------------------------------------------------------------------------- the browser test
PACK_BAKE_TIMEOUT_S = 1700  # a cold lever pack bakes in about 790 s and the latch pack in about 400 s (unloaded PC)


def _bake_play_packs(base: str) -> dict[str, float]:
    """Ask the server for Play's three packs once, before any page opens, and wait for them (in parallel: the latch
    pack does not need the lever pack). Play enters only once all three are served, and on a cold cache (the merge
    worktree after a build-key change) the lever and latch packs bake for longer than any page's ready wait (300 s);
    two pages asking at once would also bake the same pack twice. The server caches them beside the build, so the
    Play pages of this session (this test, then test_toy_lever, test_toy_perf, test_toy_shell in pytest's file order)
    find them on disk. Seconds per part."""
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor

    def one(part: str) -> float:
        t0 = time.time()
        with urllib.request.urlopen(f"{base}/api/twin/toy_pack?build={BUILD}&part={part}", timeout=PACK_BAKE_TIMEOUT_S) as r:
            assert r.status == 200, (part, r.status)
            r.read()
        return round(time.time() - t0, 1)

    with ThreadPoolExecutor(3) as ex:
        secs = dict(zip(("cocking", "lever", "latch"), ex.map(one, ("cocking", "lever", "latch"))))
    print(f"toy packs served (s): {secs}")
    return secs


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_latch(twin_server):
    from px2_twin.sims.toy_dynamics import lever_model as Lm
    from px2_twin.toy.latch_lever import latched_tables
    from px2_twin.toy.toy_latch import latch_state

    _bake_play_packs(twin_server)
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toylt_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 600)  # page boot into Play (harness time, not a gate): 600 s as test_toy_trigger/_loads/_shot; 300 s was short on a busy PC (P-E 12-21)
        get = lambda part: json.loads(c.js(f"fetch('/api/twin/toy_pack?build={BUILD}&part={part}').then(r => r.text())"))  # noqa: E731
        cpack, lpack, apack = get("cocking"), get("lever"), get("latch")
        lv, am = cpack["manifest"]["lever"], apack["manifest"]
        rs, near = am["rear_stop_x_B"], am["near_mm"]
        tr = {k: v - rs for k, v in am["handover"]["transitions_rear_pin_x_B"].items()}
        no_ret = am["reversal"]["no_return"]["last_catch_turn_mm"]
        # 20 travels each way: closing 7.9 .. 0.05 mm, pull-away 0.15 .. 11.5 mm (across the hand-over), as lever angles
        tc = [7.9 - (7.85 * k) / 19 for k in range(20)]
        tp = [0.15 + (11.35 * k) / 19 for k in range(20)]
        close_deg = [_theta_of_t(lv, rs, t) for t in tc]
        pull_deg = [_theta_of_t(lv, rs, t) for t in tp]

        # ---------------------------------------------------- 1 + 2. drag to the rear stop and back across the hand-over
        drag = c.js(DRAG.replace("%CLOSE%", json.dumps(close_deg)).replace("%PULL%", json.dumps(pull_deg)))

        # ---------------------------------------------------- 4. on to the stow stop: unloaded, tilt, cocked; reset('cocked')
        stow = c.js(r"""(() => {
            const t = PX2V.toy, L = t.linkage;
            const goto = (deg, n = 40, settle = 3000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
            const out = { unloaded: [], tilt: [] };
            for (const a of [110, 80, 50, 33]) { goto(a); out.unloaded.push({ a, x: t.state().parts.lever.x, F: t.state().parts.lever.tau / t.P.grip_m, gauge: t.gauge(), holder: t.latch().holder,
                                                                          Fs: t.sample().scalars.string_force_N.value, chipH: document.getElementById('toy-chip-holder').textContent }); }
            document.getElementById('toy-g-stow').click();
            out.note = document.getElementById('toy-g-note').textContent;
            for (const a of [30, 25, 20, 15, 10, 8]) { goto(a); out.tilt.push({ theta: t.state().parts.lever.x, tilt: t.sample().poses.carriage.angle_deg, xR: t.sample().poses.carriage.origin_B[0], chip: document.getElementById('toy-chip-latch').textContent }); }
            goto(L.lo - 3, 40, 6000);
            out.atStop = { x: t.state().parts.lever.x, chip: document.getElementById('toy-chip-latch').textContent, cocked: t.latch().cocked };
            t.release('lever'); t.step(20000);
            const strip = (s) => JSON.parse(JSON.stringify(s));
            const lvKeys = ['th', 'w', 'x', 'v', 'held', 'target', 'ramp', 'set', 'E'];
            const pick = (p) => Object.fromEntries(lvKeys.map(k => [k, p[k]]));
            out.hand = { lever: pick(t.state().parts.lever), latch: t.latch(), sample: strip(t.sample()), strip: t.strip() };
            out.happened = t.happened();
            t.reset('cocked'); t.step(1);
            out.preset = { lever: pick(t.state().parts.lever), latch: t.latch(), sample: strip(t.sample()), strip: t.strip() };
            // the timeline's latched state: its stow segment holds the bow and the latch parts (last stow sample); the
            // stowed geometry (lever at the stow stop, carriage tilted) is its first trigger_pull sample's
            const tl = PX2V.S.payload.samples.filter(q => q.phase === 'stow').at(-1), tg = PX2V.S.payload.samples.find(q => q.phase === 'trigger_pull');
            out.timeline = { poses: tl.poses, scalars: tl.scalars, holder: tl.string_holder, segment: tl.segment, geo: { lever: tg.poses.lever, carriage: tg.poses.carriage } };
            return out; })()""")

        # ---------------------------------------------------- 2b. kick: let go at the rear stop with the sear in
        kick = c.js(r"""(async () => {
            const t = PX2V.toy, L = t.linkage, Lv = await import('/web/3d/toy/lever.js');
            t.pause(true); t.reset('rest'); t.grab('lever'); t.step(1);
            const goto = (deg, n = 40, settle = 3000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
            for (let a = L.lo; a < L.hi + 3; a += 3) goto(a, 10, 300);
            goto(L.hi + 3);
            const p0 = t.state().parts.lever; const at = { th: p0.th, w: p0.w, set: p0.set, latch: t.latch() };
            t.release('lever');
            const n0 = t.state().step, hp0 = t.happened().length; let k = 0;
            while (!t.loop.model().asleep(t.state().parts.lever) && k < 40000) { t.step(1); k++; }
            const st = t.state().parts.lever, ev = t.events().lever;
            // the pure step on the page's latched tables from the same start, every step recorded
            const s = Lv.newState(t.PL, at.th, at.w), rec = new Float64Array(2 * k), evp = [];
            for (let n = 0; n < k; n++) { Lv.leverStep(t.PL, s, t.P.h, null, null, evp); rec[2 * n] = s.th; rec[2 * n + 1] = s.w; }
            const b64 = (f) => { const u = new Uint8Array(f.buffer); let r = ''; for (let i = 0; i < u.length; i += 0x8000) r += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(r); };
            const PL = t.PL, tab = (T) => ({ x0: T.x0, inv: T.inv, n: T.n, h: T.h, I: Array.from(T.I), Qc: Array.from(T.Qc), Qf: Array.from(T.Qf), U: Array.from(T.U) });
            const stopShown = !document.getElementById('toy-chip-stop').hidden ? document.getElementById('toy-chip-stop').textContent : null;
            return { at, steps: k, page: { th: st.th, w: st.w, E: st.E, ev: ev.filter(e => !(e[0].endsWith('_stop') && e[2] === 0)) }, pure: { th: s.th, w: s.w, ev: evp },
                     rec: b64(rec), PL: { th_catch: PL.th_catch, hooks: tab(PL.t.hooks), stow: tab(PL.t.stow) }, latch: t.latch(), stopShown,
                     happened: t.happened().slice(hp0), ledger: t.ledger() }; })()""")

        # ---------------------------------------------------- 3. released before the sear is in; trigger held
        early = c.js(r"""((thTurn) => {
            const t = PX2V.toy, L = t.linkage;
            t.pause(true); t.reset('rest'); t.grab('lever'); t.step(1);
            const goto = (deg, n = 40, settle = 3000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
            for (let a = L.lo; a < thTurn; a += 3) goto(a, 10, 300);
            goto(thTurn, 60, 6000);
            const turn = t.latch();
            t.release('lever');
            const rows = [];
            for (let k = 0; k < 4000 && !t.loop.model().asleep(t.state().parts.lever); k++) {
              t.step(5);
              const s = t.sample(), lt = t.latch(), v = t.latchView();
              if (lt.t < 12) rows.push({ t: lt.t, dir: lt.dir, tMin: lt.tMin, searIn: lt.searIn, nut: -s.poses.nut.angle_deg, sear: -s.poses.sear.angle_deg, trig: -s.poses.trigger.angle_deg, noModel: v.no_model, marks: v.marks, mark: !document.getElementById('toy-latch-mark').hidden });
            }
            for (let k = 0; k < 400 && !t.loop.model().asleep(t.state().parts.lever); k++) t.step(500);
            const p = t.state().parts.lever;
            document.getElementById('toy-latch-mark').click();
            return { turn, rows, end: { x: p.x, set: p.set, lo: L.lo, ev: t.events().lever.map(e => e[0]).filter((e, i, a) => a.indexOf(e) === i), latch: t.latch() } };
          })(%TH%)""".replace("%TH%", json.dumps(_theta_of_t(lv, rs, 1.0))))
        held = c.js(r"""((phis) => {
            const t = PX2V.toy, L = t.linkage, out = [];
            const goto = (deg, n = 40, settle = 3000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
            for (const phi of phis) {
              t.pause(true); t.reset('rest'); t.trigger(phi); t.grab('lever'); t.step(1);
              for (let a = L.lo; a < L.hi + 3; a += 3) goto(a, 10, 300);
              goto(L.hi + 3);
              const atStop = { latch: t.latch(), view: t.latchView(), chip: document.getElementById('toy-chip-latch').textContent, mark: !document.getElementById('toy-latch-mark').hidden,
                               trig: -t.sample().poses.trigger.angle_deg, happened: t.happened().map(h => h.kind) };
              let note = null;
              if (atStop.mark) { document.getElementById('toy-latch-mark').click(); note = document.getElementById('toy-note').textContent; document.getElementById('toy-latch-mark').click(); }
              t.release('lever');
              for (let k = 0; k < 400 && !t.loop.model().asleep(t.state().parts.lever); k++) t.step(500);
              const p = t.state().parts.lever;
              out.push({ phi, atStop, note, end: { x: p.x, set: p.set, lo: L.lo, ev: t.events().lever.map(e => e[0]) } });
              t.trigger(null); t.step(1);
            }
            return out; })(%PHIS%)""".replace("%PHIS%", json.dumps([am["trigger_held"]["no_catch_from_deg"], am["trigger_held"]["catches_up_to_deg"]])))
        replay = c.js("PX2V.toy.replayCheck()")
        schema_sample = c.js("(PX2V.toy.reset('cocked'), PX2V.toy.sample())")
        errors = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()

    import jsonschema

    report = {"travels": {}}
    T = apack["tables"]

    def bnd(col, table):
        return _bound(T[table], col)

    worst = {}

    def chk(name, got, want, b):
        d = abs(got - want)
        worst[name] = max(worst.get(name, 0.0), d / b)
        assert d <= b, (name, got, want, b)
        return d

    # ---- 1. closing: page poses = latch_state at the page's travel
    rows_c = []
    for r in drag["C"]:
        assert r["dir"] == "close" and r["t"] > 0
        ref = latch_state(apack, r["t"], "close", r["searIn"])
        for k, col in (("nut", "nut_deg"), ("sear", "sear_deg"), ("trig", "trigger_deg")):
            chk(f"close_{col}", r[k], ref[col], bnd(col, "close"))
        want_chip = "latched" if r["searIn"] else ("closing" if r["t"] <= next(e["travel_mm"] for e in am["events"] if "closer bushing" in e["event"]) else "open")
        assert r["chipL"] == f"latch: {want_chip}", (r["t"], r["chipL"], want_chip)
        assert r["searIn"] == (r["tMin"] <= no_ret), (r["t"], r["tMin"], r["searIn"])
        rows_c.append({"t": r["t"], "nut": [r["nut"], ref["nut_deg"]], "sear": [r["sear"], ref["sear_deg"]], "trig": [r["trig"], ref["trigger_deg"]], "chip": r["chipL"]})
    report["travels"]["close"] = rows_c
    assert drag["chips"][:3] == ["latch: open", "latch: closing", "latch: latched"], drag["chips"]
    catch = [h for h in drag["happened"] if h["kind"] == "latch_catch"]
    assert len(catch) == 1 and catch[0]["t_mm"] <= no_ret and isinstance(catch[0]["step"], int), catch
    closing_ev = [h for h in drag["happened"] if h["kind"] == "latch_closing"]
    assert closing_ev and closing_ev[0]["step"] < catch[0]["step"]
    # the catch happens at the substep the travel first reaches the point of no return: the lever moves < 0.01 mm a step here
    assert no_ret - catch[0]["t_mm"] < 0.01, catch
    assert drag["stop"]["t"] == pytest.approx(0.0, abs=1e-9) and drag["stop"]["set"] == "latched"
    report["catch"] = {"t_mm": catch[0]["t_mm"], "step": catch[0]["step"], "no_return_mm": no_ret, "lever_deg": catch[0].get("lever_deg")}

    # ---- 1 + 2. pull-away: poses, hand-over forces, holder, gauge
    rows_p = []
    for r in drag["P"]:
        assert r["dir"] == "pull_away" and r["searIn"]
        ref = latch_state(apack, r["t"], "pull_away", True, r["tMin"] if 0.0 < r["tMin"] <= near else None)
        for k, col in (("nut", "nut_deg"), ("sear", "sear_deg"), ("trig", "trigger_deg")):
            chk(f"pull_{col}", r[k], ref[col], bnd(col, "pull_away"))
        want_h = "hooks" if r["t"] < tr["nut_touch_x_B"] else ("hooks + nut" if r["t"] < tr["teeth_release_x_B"] else "nut")
        assert r["chipH"] == f"string: {want_h}", (r["t"], r["chipH"])
        hb_ = "handover_carriage" if r["t"] <= tr["nut_on_sear_x_B"] else "handover_shared"
        chk("F_carriage_N", r["Fc"], ref["F_carriage_N"], _bound(T[hb_], "F_carriage_N", "N"))
        chk("F_nut_N", r["Fn"], ref["F_nut_N"], _bound(T["handover_shared"], "F_nut_N", "N"))
        if want_h == "nut":
            assert not r["gauge"]["onHooks"] and "no load" in r["gauge"]["text"] and "no model here" in r["gauge"]["text"], r["gauge"]
            assert abs(r["F"]) < 1e-9, r["F"]  # held still, unloaded: the hand carries nothing
        else:
            assert r["gauge"]["onHooks"]
        rows_p.append({"t": r["t"], "holder": want_h, "nut": [r["nut"], ref["nut_deg"]], "sear": [r["sear"], ref["sear_deg"]], "trig": [r["trig"], ref["trigger_deg"]],
                       "Fc": [r["Fc"], ref["F_carriage_N"]], "Fn": [r["Fn"], ref["F_nut_N"]], "F_hand": r["F"], "Fs": r["Fs"]})
    report["travels"]["pull_away"] = rows_p
    hs = {h["kind"]: h for h in drag["happened"] if h["kind"] in ("handover_start", "handover_end")}
    assert set(hs) == {"handover_start", "handover_end"}, drag["happened"]
    assert 0 <= hs["handover_start"]["t_mm"] - tr["nut_touch_x_B"] < 0.01 and 0 <= hs["handover_end"]["t_mm"] - tr["teeth_release_x_B"] < 0.01, hs
    report["handover_events"] = {k: v["t_mm"] for k, v in hs.items()} | {"sim_nut_touch": tr["nut_touch_x_B"], "sim_teeth_release": tr["teeth_release_x_B"]}

    # ---- 4. unloaded, tilt, cocked, preset
    for u in stow["unloaded"]:
        assert u["holder"] == "nut" and u["chipH"] == "string: nut" and not u["gauge"]["onHooks"] and "no load" in u["gauge"]["text"]
        assert abs(u["F"]) < 1e-9
    assert "no model" in re.sub(r"\s+", " ", stow["note"]).lower(), stow["note"]
    st_tab = cpack["tables"]["stow"]
    sth, stilt, sx = (st_tab["columns"]["lever_deg"]["values"], st_tab["columns"]["carriage_tilt_deg"]["values"], st_tab["x"]["values"])
    order = sorted(range(len(sth)), key=lambda i: sth[i])
    import numpy as np

    b_tilt = _bound(st_tab, "carriage_tilt_deg")
    for r in stow["tilt"]:
        want = float(np.interp(r["theta"], [sth[i] for i in order], [stilt[i] for i in order]))
        wx = float(np.interp(r["theta"], [sth[i] for i in order], [sx[i] for i in order]))
        chk("stow_tilt_deg", r["tilt"], want, b_tilt)
        chk("stow_xR_mm", r["xR"], wx, _bound(st_tab, "rear_pin_x_B", "mm") if "rear_pin_x_B" in st_tab.get("error", {}) else 0.02)
        assert r["chip"] == "latch: latched"
    assert stow["atStop"]["chip"] == "latch: cocked" and stow["atStop"]["cocked"] and stow["atStop"]["x"] == pytest.approx(lv["stowed_deg"], abs=1e-9)
    assert any(h["kind"] == "cocked" for h in stow["happened"])
    for k in stow["hand"]["lever"]:
        assert stow["hand"]["lever"][k] == stow["preset"]["lever"][k], ("lever", k, stow["hand"]["lever"][k], stow["preset"]["lever"][k])
    diff = [k for k in set(stow["hand"]["latch"]) | set(stow["preset"]["latch"]) if stow["hand"]["latch"].get(k) != stow["preset"]["latch"].get(k)]
    assert not diff, [(k, stow["hand"]["latch"].get(k), stow["preset"]["latch"].get(k)) for k in diff]
    for part in ("poses", "scalars", "shapes", "string_holder", "forces", "contacts"):
        assert stow["hand"]["sample"][part] == stow["preset"]["sample"][part], part
    # the whole strip reads the same, but for the physics time per frame (device timing)
    strip = {k: re.sub(r"\bphys (–|[\d.]+ ms/frame)", "phys", stow[k]["strip"]) for k in ("hand", "preset")}
    assert "latch: cocked" in strip["hand"] and strip["hand"] == strip["preset"], strip
    # T-state: the cocked sample against the timeline's latched (stowed) sample
    tl, pl = stow["timeline"], stow["preset"]["sample"]
    tstate = {}
    for nm, got, want, unit, peak in (
            ("string_force_N", pl["scalars"]["string_force_N"]["value"], tl["scalars"]["string_force_N"]["value"], "N", 399.0),
            ("string_on_nut_N", pl["scalars"]["string_on_nut_N"]["value"], tl["scalars"]["string_on_nut_N"]["value"], "N", 400.0),
            ("nut_deg", pl["poses"]["nut"]["angle_deg"], tl["poses"]["nut"]["angle_deg"], "deg", 46.0),
            ("sear_deg", pl["poses"]["sear"]["angle_deg"], tl["poses"]["sear"]["angle_deg"], "deg", 31.06),
            ("trigger_deg", pl["poses"]["trigger"]["angle_deg"], tl["poses"]["trigger"]["angle_deg"], "deg", 15.5),
            ("carriage_tilt_deg", pl["poses"]["carriage"]["angle_deg"], tl["geo"]["carriage"]["angle_deg"], "deg", abs(min(stilt))),
            ("carriage_x_mm", pl["poses"]["carriage"]["origin_B"][0], tl["geo"]["carriage"]["origin_B"][0], "mm", 200.0),
            ("lever_deg", pl["poses"]["lever"]["angle_deg"], tl["geo"]["lever"]["angle_deg"], "deg", lv["rear_stop_deg"])):
        b = max(T_STATE_REL * peak, FLOORS[unit])
        tstate[nm] = {"play": got, "timeline": want, "diff": abs(got - want), "bound": b}
        assert abs(got - want) <= b, (nm, got, want, b)
    assert pl["string_holder"] == tl["holder"] == "nut"
    report["t_state_cocked"] = tstate

    # ---- 2b. kick: the page = lever_model on latch_lever's tables, every step
    P = Lm.Tables(lpack)
    PLp = latched_tables(P, lpack, apack, lv)
    for nm in ("hooks", "stow"):
        a, b = kick["PL"][nm], PLp.t[nm]
        for k in ("x0", "inv", "n", "h"):
            assert abs(a[k] - b[k]) <= 1e-12 * max(1.0, abs(b[k])), (nm, k, a[k], b[k])
        for k in ("I", "Qc", "Qf", "U"):
            sc = max(map(abs, b[k])) or 1.0
            assert max(abs(x - y) for x, y in zip(a[k], b[k])) <= 1e-12 * sc, (nm, k)
    assert abs(kick["PL"]["th_catch"] - PLp.th_catch) <= 1e-12
    at = kick["at"]
    assert at["set"] == "latched" and at["latch"]["searIn"] and at["th"] == P.th_rear and at["w"] == 0.0
    s = Lm.new_state(PLp, at["th"], at["w"])
    n = kick["steps"]
    rec = struct.unpack(f"<{2 * n}d", base64.b64decode(kick["rec"]))
    ths, ws = [], []
    for _ in range(n):
        Lm.lever_step(PLp, s, Lm.H_STEP_S, None)
        ths.append(s["th"])
        ws.append(s["w"])
    sw = max(map(abs, ws)) or 1.0
    wport = max(max(abs(rec[2 * i] - ths[i]) / P.th_rear, abs(rec[2 * i + 1] - ws[i]) / sw) for i in range(n))
    assert wport <= T_PORT, wport
    assert kick["page"]["th"] == kick["pure"]["th"] and kick["page"]["w"] == kick["pure"]["w"]
    pev = [e for e in s["events"] if not (e[0].endswith("_stop") and e[2] == 0.0)]
    kinds = [e[0] for e in pev]
    assert kinds[:2] == ["catch", "stow_stop"], kinds
    stop_py = next(e for e in pev if e[0] == "stow_stop")
    stop_js = next(e for e in kick["page"]["ev"] if e[0] == "stow_stop")
    assert abs(stop_js[2] - stop_py[2]) <= T_PORT * max(1.0, stop_py[2]), (stop_js, stop_py)
    assert kick["stopShown"] and "stow stop" in kick["stopShown"]
    assert kick["latch"]["cocked"] and any(h["kind"] == "cocked" for h in kick["happened"])
    assert kick["ledger"]["created_J"] <= 1e-6 and kick["ledger"]["residual_J"] <= 1e-6, kick["ledger"]
    teeth = next(e for e in pev if e[0] == "catch")
    report["kick"] = {"steps": n, "worst_rel_port": wport, "stow_arrival_J_page": stop_js[2], "stow_arrival_J_python": stop_py[2],
                      "teeth_release_t_ms": teeth[1] * 1e3, "bow_ke_dropped_J": teeth[4], "stow_t_ms": stop_py[1] * 1e3,
                      "friction_J": s["E_fric"], "potential_at_rear_stop_J": Lm.potential(PLp, P.th_rear),
                      "handover_work_J_pack": am["handover"]["work_on_carriage_J"]}

    # ---- 3. released before the sear is in: reversal rule
    turn = early["turn"]
    assert not turn["searIn"] and turn["tMin"] > no_ret
    rows_e = []
    for r in early["rows"]:
        assert not r["searIn"]
        if r["dir"] != "pull_away":
            continue
        ref = latch_state(apack, r["t"], "pull_away", False, r["tMin"])
        nm = set(ref["no_model"])
        assert set(r["noModel"]) == nm, (r["t"], r["noModel"], nm)
        if nm:
            assert r["mark"] and "sweep" in r["marks"]
        for k, col, tab in (("nut", "nut_deg", "close"), ("sear", "sear_deg", "close"), ("trig", "trigger_deg", "close")):
            chk(f"reversal_{col}", r[k], ref[col], bnd(col, tab))
        rows_e.append({"t": r["t"], "nut": [r["nut"], ref["nut_deg"]], "sear": [r["sear"], ref["sear_deg"]], "no_model": sorted(nm)})
    assert len(rows_e) >= 10, len(rows_e)
    assert early["end"]["set"] == "free" and early["end"]["x"] == early["end"]["lo"]
    assert "catch" in early["end"]["ev"] and "stow_stop" in early["end"]["ev"]
    assert early["end"]["latch"]["latch"] == "open" and not early["end"]["latch"]["searIn"]
    report["reversal"] = {"t_turn": turn["tMin"], "rows": rows_e[:: max(1, len(rows_e) // 12)], "n": len(rows_e)}

    # ---- 3. trigger held
    blocked, ok = held
    assert not blocked["atStop"]["latch"]["searIn"] and blocked["atStop"]["latch"]["blocked"]
    assert "no_catch_trigger" in blocked["atStop"]["happened"] and "latch_catch" not in blocked["atStop"]["happened"]
    assert blocked["atStop"]["mark"] and "trigger_blocks" in blocked["atStop"]["view"]["marks"] and "geometric rule" in re.sub(r"\s+", " ", blocked["note"])
    assert blocked["atStop"]["trig"] == pytest.approx(blocked["phi"], abs=1e-12)
    assert blocked["end"]["set"] == "free" and blocked["end"]["x"] == blocked["end"]["lo"] and "stow_stop" in blocked["end"]["ev"]
    assert ok["atStop"]["latch"]["searIn"] and "latch_catch" in ok["atStop"]["happened"]
    report["trigger_held"] = {"blocked_at_deg": blocked["phi"], "catches_at_deg": ok["phi"]}

    assert replay is None, replay
    jsonschema.validate(schema_sample, json.loads((REPO / "docs" / "core" / "cycle_contract.schema.json").read_text(encoding="utf-8"))["sample"])
    assert errors == [], errors
    report["worst_fraction_of_bound"] = worst
    out = REPO / "audit_out"
    out.mkdir(exist_ok=True)
    (out / "toy_latch_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8", newline="\n")
    print("TOY-LATCH report:", json.dumps({k: v for k, v in report.items() if k not in ("travels",)})[:4000])
