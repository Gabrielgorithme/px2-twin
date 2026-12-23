"""TOY-SAFE: the cross-bolt safety in Play and on the timeline.

- trigger.js on Safe reproduces trigger_model.py within T-port, as one run and through the frame loop at 60 and 30 Hz: the
  45 N finger stops at the pack's Safe angle, nothing breaks, let go it comes back to rest.
- The switch goes to Safe only where the bolt could go in and says why when it does not; Fire shoots as before.
- The bolt's own mesh slides by its groove pitch, in Play and in the timeline's step, which is off by default and only
  ever on while the trigger is at rest.
Model against model; the stop angle is read from the pack (its own tests hold it to SAFE-REAL)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

V3D = Path(__file__).resolve().parent
sys.path[:0] = [str(V3D), str(V3D / "checks")]
import test_toy_trigger as TTR  # noqa: E402  (its page, its helpers)
from browser_life import Headless  # noqa: E402

JS_SIM = r"""(async (ev, tEnd) => {
  const M = await import('/web/3d/toy/trigger.js'); const T = PX2V.toy.TT; %B64%
  const r = M.simulateTrigger(T, ev, T.h, tEnd, 0, null, 1, true), n = r.rec.length;
  const col = (k) => { const a = new Float64Array(n); for (let i = 0; i < n; i++) a[i] = r.rec[i][k]; return b64(a); };
  return { phi: col(1), w: col(2), F: col(3), events: r.events, broken: r.state.broken };
})(%EV%, %TEND%)"""

# the finger pulls to 20 deg in 0.1 s, holds, lets go; every substep recorded
JS_FRAMES = r"""((fps) => {
  const t = PX2V.toy, M = t.tcore.model('trigger'), dt = 1 / fps; %B64%
  t.pause(true); t.reset('cocked'); t.frame(0);
  document.getElementById('toy-safe').click();
  for (let k = 0; k < fps; k++) t.frame(dt);
  const cap = 200000; M.rec = { cap, n: 0, tgt: new Float64Array(cap), phi: new Float64Array(cap), w: new Float64Array(cap), lat: new Float64Array(cap) };
  t.grab('trigger');
  for (let s = 0; s < 0.3; s += dt) t.frame(dt, null, Math.min(20, 200 * s));
  t.flushChips();
  const p = t.trig(), held = { phi: p.phi, w: p.w, broken: p.broken, F: p.tau / t.TT.r_m, gauge: t.tgauge(), read: t.trigRead(), latch: t.latch(), fired: t.fired(), ev: t.events().trigger.map(e => e[0]) };
  t.release('trigger');
  let frames = 0; while (frames < 5 * fps && !(t.trig().x === 0 && t.trig().w === 0)) { t.frame(dt); frames++; }
  const r = M.rec, n = r.n; M.rec = null;
  return { n, tgt: b64(r.tgt.subarray(0, n)), phi: b64(r.phi.subarray(0, n)), w: b64(r.w.subarray(0, n)), lat: Array.from(r.lat.subarray(0, n)).every(v => v === 1),
           held, end: t.trig(), ev: t.events().trigger.map(e => e[0]), fired: t.fired(), safety: t.safety(), replay: t.trigReplayCheck() };
})(%FPS%)"""

BOLT = """((node) => { const q = PX2V.S.byNode[node].mesh, b = q.geometry.boundingBox || (q.geometry.computeBoundingBox(), q.geometry.boundingBox);
  const v = q.position.clone(); return ['min', 'max'].map(k => v.copy(b[k]).applyMatrix4(q.matrixWorld).toArray()); })('SafetyBolt#1')"""


def test_the_slide_is_a_display_rule_outside_plays_code():
    """The timeline's page must not load Play for it, and the option starts off."""
    v = (V3D / "viewer.js").read_text(encoding="utf-8")
    assert re.search(r'from "\./safety_bolt\.js"', v) and 'params.get("safety") === "1"' in v
    s = re.sub(r"//.*", "", (V3D / "safety_bolt.js").read_text(encoding="utf-8"))
    assert "import" not in s and "three" not in s
    assert not re.search(r'id="safety-step"[^>]*checked', (V3D / "ws_v" / "a" / "index.html").read_text(encoding="utf-8"))


@pytest.mark.skipif(TTR.BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_safety(twin_server):
    from px2_twin.toy import trigger_model as TM

    TTR._bake_packs(twin_server)
    hb = Headless(TTR.BROWSER, 1600, 1000, TTR.GPU, TTR.QUIET_FLAGS, tag="px2toysf_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}{TTR.PAGE}")
        c.wait(TTR.READY, 600)
        pack = json.loads(c.js("fetch('/api/twin/toy_pack?build=p2_sized&part=trigger').then(r => r.text())"))
        sf = pack["manifest"]["safety"]
        T = TM.tables_from_pack(pack)
        scheme, r_m = T.meta["scheme"], pack["manifest"]["finger_radius_mm"] * 1e-3
        assert c.js("PX2V.toy.TT.x_safe") == T.x_safe and T.x_safe < T.x_break

        # ---------------------------------------------------- the step on Safe, T-port
        ev, te = [(0.0, 0.0), (0.05, 20.0), (0.07, 20.0), (0.07, None)], 0.09
        ref = TM.simulate_trigger(T, ev, TM.DT, scheme=scheme, t_end=te, safe=True)
        got = c.js(JS_SIM.replace("%B64%", TTR.B64).replace("%EV%", json.dumps(ev)).replace("%TEND%", json.dumps(te)))
        for k, r in (("phi", ref["phi_deg"][1:]), ("w", ref["omega"][1:]), ("F", ref["finger_N"][1:])):
            a, peak = TTR._b64f(got[k]), float(np.max(np.abs(r)))
            assert len(a) == len(r) and float(np.max(np.abs(a - r))) <= TTR.T_PORT * peak, k
        assert [e[0] for e in got["events"]] == [e["event"] for e in ref["events"]] == ["safe_stop", "rest"]
        assert not got["broken"]

        # ---------------------------------------------------- the page: 45 N on the trigger, then let go
        for fps in (60, 30):
            r = c.js(JS_FRAMES.replace("%B64%", TTR.B64).replace("%FPS%", str(fps)))
            h = r["held"]
            assert r["lat"] and h["phi"] == T.x_safe and h["w"] == 0 and not h["broken"], h
            assert h["F"] == pytest.approx(45.0, abs=1e-9) and "45.0" in h["gauge"]["text"]
            assert h["read"]["state"] == "finger · stopped by the safety"
            assert h["latch"]["holder"] == "nut" and h["fired"] is None and r["fired"] is None
            assert h["ev"] == ["safe_stop"] and r["ev"] == ["safe_stop", "rest"]
            assert r["end"]["phi"] == 0 and r["safety"]["safe"] is True and r["replay"] is None
            tg, phi, w = (TTR._b64f(r[k]) for k in ("tgt", "phi", "w"))
            s = TM.State(safe=True)
            pp, pw = np.empty(r["n"]), np.empty(r["n"])
            for i in range(r["n"]):
                TM.step(T, s, TM.DT, None if np.isnan(tg[i]) else float(tg[i]), scheme)
                pp[i], pw[i] = s.x, s.v
            assert np.max(np.abs(phi - pp)) <= TTR.T_PORT * np.max(np.abs(pp))
            assert np.max(np.abs(w - pw)) <= TTR.T_PORT * np.max(np.abs(pw))

        # ---------------------------------------------------- the drawn bolt, its marker, and Fire again
        s = c.js("""(() => { const t = PX2V.toy, B = () => %B%, q = {}, mark = document.getElementById('toy-safe-mark'), sw = document.getElementById('toy-safe');
          t.reset('cocked'); t.frame(0); q.fire = B(); q.mark0 = mark.hidden; q.text0 = sw.textContent;
          sw.click(); t.frame(0.05); q.mid = B(); for (let k = 0; k < 20; k++) t.frame(0.02); q.safe = B(); q.text1 = sw.textContent; q.mark1 = mark.hidden;
          mark.click(); q.note = t.note(); mark.click(); q.closed = t.note().hidden;
          sw.click(); for (let k = 0; k < 20; k++) t.frame(0.02); q.back = B(); q.text2 = sw.textContent; q.mark2 = mark.hidden;
          t.grab('trigger'); for (let k = 0; k < 60 && !t.fired(); k++) t.frame(1 / 60, null, 0.5 * k); q.fired = t.fired(); q.ev = t.events().trigger.map(e => e[0]);
          sw.click(); q.after = t.safety(); q.afterNote = t.note(); t.release('trigger');
          return q; })()""".replace("%B%", BOLT))
        dy = lambda k: [s[k][i][1] - s["fire"][i][1] for i in (0, 1)]  # noqa: E731
        assert dy("safe") == pytest.approx([-3.0, -3.0], abs=0.01) and dy("back") == [0, 0]
        assert dy("safe")[0] == pytest.approx(-sf["slide_mm"], abs=1e-9) and -3.0 < dy("mid")[0] < 0.0
        assert all(s["safe"][i][j] == s["fire"][i][j] for i in (0, 1) for j in (0, 2)), "along its own axis only"
        assert (s["text0"], s["text1"], s["text2"]) == ("Safety: Fire", "Safety: Safe", "Safety: Fire")
        assert s["mark0"] and not s["mark1"] and s["mark2"] and s["closed"]
        for t in (f"{sf['stop_deg']:.2f}", f"{sf['band_deg'][0]:.2f}", f"{sf['band_deg'][1]:.2f}", "own motion is not modelled"):
            assert t in s["note"]["text"], t
        assert s["fired"] and "break" in s["ev"] and "safe_stop" not in s["ev"]
        assert s["after"]["safe"] is False and s["after"]["refused"] == "shot" and not s["afterNote"]["hidden"]

        # ---------------------------------------------------- refused where the bolt cannot go in
        q = c.js("""(() => { const t = PX2V.toy, out = {}, sw = document.getElementById('toy-safe'), F = t.safety().block;
          const go = (k) => { sw.click(); const n = t.note(); out[k] = { ...t.safety(), block: null, noteHidden: n.hidden, text: n.text, mark: document.getElementById('toy-safe-mark').hidden }; };
          t.reset('rest'); t.frame(0); go('open');
          t.reset('cocked'); t.frame(0); out.cleared = t.note().hidden; t.grab('trigger');
          for (let k = 0; k < 60; k++) t.frame(1 / 60, null, Math.min(2.5, 0.1 * k)); out.x = t.trig().x; go('pulled');
          t.release('trigger'); for (let k = 0; k < 120; k++) t.frame(1 / 60); out.gone = { ...t.safety(), block: null, noteHidden: t.note().hidden };
          const w = F.window_deg; F.window_deg = [0.2, w[1]]; go('rest'); F.window_deg = w;
          t.reset('cocked'); const xs = t.TT.x_safe; t.TT.x_safe = null; go('none'); t.TT.x_safe = xs;
          t.reset('cocked'); return out; })()""")
        assert sf["stop_deg"] < q["x"] < T.x_break / TM.D2R
        for k in ("open", "pulled", "rest", "none"):
            assert q[k]["safe"] is False and q[k]["refused"] == k and q[k]["drawn_mm"] == 0, (k, q[k])
            assert not q[k]["noteHidden"] and not q[k]["mark"] and len(q[k]["text"]) > 40, (k, q[k])
        assert q["cleared"] and q["gone"]["refused"] is None and q["gone"]["noteHidden"]

        # ---------------------------------------------------- the timeline: off by default, then its step
        line = c.js("""(() => { const t = PX2V.toy; t.reset('cocked'); document.getElementById('toy-safe').click(); for (let k = 0; k < 20; k++) t.frame(0.02);
          const y = () => PX2V.S.byNode['SafetyBolt#1'].mesh.matrixWorld.elements[13]; const out = { play: y() }; t.leave(); out.left = y();
          const ss = PX2V.S.payload.samples, walk = () => ss.map((s, i) => { PX2V.setSample(i); return [s.phase, y(), s.poses.trigger ? s.poses.trigger.angle_deg : null]; });
          const box = document.getElementById('safety-step'); out.box = box.checked; out.off = walk().filter(r => r[1] !== 0).length;
          box.click(); out.on = walk(); box.click(); out.again = walk().filter(r => r[1] !== 0).length; return out; })()""")
        errors = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()
    assert line["play"] == pytest.approx(-3.0, abs=0.01) and line["left"] == 0
    assert line["box"] is False and line["off"] == 0 and line["again"] == 0
    moved = [r for r in line["on"] if r[1] != 0]
    assert moved and {r[0] for r in moved} == {"stow"} and min(r[1] for r in moved) == -3.0
    # the real bolt goes in only there: the trigger inside the pocket's window (contract angle = - trigger angle)
    assert all(sf["window_deg"][0] <= -r[2] <= sf["stop_deg"] for r in moved), moved
    assert errors == [], errors
