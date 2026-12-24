"""PLAY-DECOCK: letting a cocked bow down in Play, driven through the page's own frame loop (lever and trigger pointers).

A cocked bow, the lever pulled back to the rear stop, the trigger held past its break, the lever eased forward: the bow
comes to rest with no shot, the hand force is shown on the way, and what the bow held (draw_force's own stored energy)
is accounted for within 1 %. Also: the trigger pulled while nut and hooks share the string; let go again before going
forward (the nut keeps the string); the lever let go half way; pulled back in and caught again; and the shot of a cocked
bow, unchanged.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_toy_latch import BROWSER, BUILD, GPU, PAGE, QUIET_FLAGS, READY, Headless, _theta_of_t  # noqa: E402

PAGE_BUILDS = (BUILD,)  # conftest: the page's answer is solved before the browser's clock starts

LIB = r"""
window.DK = (() => {
  const t = PX2V.toy, L = t.linkage, DT = 1 / 60;
  const lever = (deg, dps = 40, rec = null) => { // the lever's pointer moved to deg at dps, then held a moment
    const from = t.state().parts.lever.x, n = Math.max(1, Math.ceil(Math.abs(deg - from) / dps / DT));
    for (let k = 1; k <= n + 12; k++) { t.frame(DT, from + (deg - from) * Math.min(1, k / n)); if (rec) rec.push(row()); }
  };
  const row = () => { const s = t.sample(), lt = t.latch(), g = t.gauge(), sc = s.scalars; return { t: lt.t, dec: lt.dec, holder: lt.holder, F: g.F, qs: g.qsReturn,
    shown: g.visible, Fs: sc.string_force_N?.value ?? null, Fc: sc.string_on_carriage_N?.value ?? null, Fn: sc.string_on_nut_N?.value ?? null, nut: -s.poses.nut.angle_deg, sear: -s.poses.sear.angle_deg }; };
  const trig = (deg) => { t.grab('trigger'); for (let k = 1; k <= 30; k++) t.frame(DT, null, deg * k / 20 > deg ? deg : deg * k / 20); };
  const trigGo = () => { t.release('trigger'); for (let k = 0; k < 90; k++) t.frame(DT); };
  const start = (name) => { t.pause(true); t.reset(name); t.tloop.setSlow(1); t.loop.setSlow(1); t.grab('lever'); t.frame(DT); };
  const settle = (n = 600) => { for (let k = 0; k < n; k++) t.frame(DT); };
  const end = () => { t.flushChips(); return { lever: t.state().parts.lever.x, latch: t.latch(), fired: t.fired(), d: t.decock(), kinds: t.happened().map((h) => h.kind), broken: t.trig().broken,
    say: t.say(), replay: t.replayCheck(), treplay: t.trigReplayCheck(), chipH: document.getElementById('toy-chip-holder').textContent, chipL: document.getElementById('toy-chip-latch').textContent,
    asleep: !!t.loop.model().asleep(t.state().parts.lever), marks: t.latchView().marks }; };
  return { t, L, lever, trig, trigGo, start, settle, end, row };
})(); true
"""


def _bal(d: dict) -> float:
    """The share of the cocked bow's stored energy the ledger leaves unexplained, re-added here from its entries."""
    q = d["ledger"]
    out = q["friction_J"] + q["nut_J"] + q["drop_J"] + q["stops_J"] + q["step_loss_J"] + q["now_J"]
    res = q["start_J"] + q["W_hand_J"] - out
    assert res == pytest.approx(q["residual_J"], abs=1e-9)
    return abs(res) / d["stored_J"]


def _at_rest_no_shot(e: dict, lo: float) -> None:
    assert e["fired"] is None and not e["broken"], e
    assert e["lever"] == pytest.approx(lo, abs=1e-6) and e["asleep"] and e["latch"]["holder"] == "brace"
    assert e["d"]["dec"] and e["d"]["atRest"] and abs(e["d"]["ledger"]["now_J"]) < 1e-9
    assert e["kinds"][-1] == "decock_rest" and e["kinds"].count("decock_start") == 1
    assert e["replay"] is None and e["treplay"] is None
    assert _bal(e["d"]) < 0.01, e["d"]["ledger"]


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_decock(twin_server):
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toydk_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 600)
        c.js_drained("PX2V.toy.pause(true); PX2V.toy.queueDraw(true)")  # scripted frames queue the drawing, as test_toy_shot (mode.js queueDraw)
        run_checks(c)
        no_jump_checks(c)
    finally:
        hb.close()


# BOW-JUMP: the bow as drawn (the cam's own mesh vertices, limb line, limb tip, cable, string) with the lever parked at each
# travel in turn, the hand pulling (sense 1) or holding back (-1)
PARK_JS = r"""(async (runs) => {
  const M = await import('/web/3d/toy/agree_walk.js'), K = window.DK, t = K.t, out = {};
  const drawn = () => { const s = t.sample(), S = s.shapes, me = PX2V.anim.rigid.cam_left.nodes[0].mesh, p = me.geometry.attributes.position, cam = [];
    me.updateMatrixWorld(true);
    for (let i = 0; i < p.count; i += 7) cam.push(me.position.clone().fromBufferAttribute(p, i).applyMatrix4(me.matrixWorld).toArray());
    const str = S.string_primary_left.points_B, lt = t.latch();
    return { t: lt.t, holder: lt.holder, dec: lt.dec, cam, 'limb tip': [s.poses.limb_tip_left.origin_B], limb: S.limb_left_upper.points_B, cable: S.cable_secondary_left.points_B, string: [str[0], str[str.length - 1]] }; };
  const step = (a, b) => { const o = { t: [a.t, b.t], holder: [a.holder, b.holder], dec: b.dec };
    for (const k of ['cam', 'limb tip', 'limb', 'cable', 'string']) o[k] = Math.max(...a[k].map((p, i) => Math.hypot(...p.map((v, j) => v - b[k][i][j])))); return o; };
  for (const [name, stop, trig, sense, ths] of runs) {
    K.start('cocked');
    if (stop) K.lever(K.L.hi + 3);
    if (trig) K.trig(8);
    let prev = null; out[name] = [];
    for (const th of ths) { M.leverTo(t, th, sense); t.frame(0); const d = drawn(); if (prev) out[name].push(step(prev, d)); prev = d; }
    if (trig) t.release('trigger');
  }
  t.release('lever'); t.reset('rest'); t.frame(0);
  return out;
})(%s)"""


def no_jump_checks(c) -> dict:
    """0.03 mm of carriage travel across each hand-over, against the same travel just before and just after it: the bow
    goes no further, by 0.1 mm at most (BOW-JUMP). Forward and back, and with the bow let down on a held trigger."""
    get = lambda part: json.loads(c.js(f"fetch('/api/twin/toy_pack?build={BUILD}&part={part}').then(r => r.text())"))  # noqa: E731
    lv, m = get("cocking")["manifest"]["lever"], get("latch")["manifest"]
    rs, tr = m["rear_stop_x_B"], m["handover"]["transitions_rear_pin_x_B"]
    touch, land, teeth = (tr[k] - rs for k in ("nut_touch_x_B", "nut_on_sear_x_B", "teeth_release_x_B"))
    w = 0.03
    a, b = 0.5 * (touch + land) - w / 2, teeth - w / 2
    ts = [a - w, a, a + w, a + 2 * w, b - w, b, b + w, b + 2 * w]  # steps 1 and 5 cross
    th = [_theta_of_t(lv, rs, t) for t in ts]
    got = c.js_drained(PARK_JS % json.dumps([["forward", True, False, -1, th], ["back", False, False, 1, th[::-1]],
                                     ["let down", True, True, -1, th]]))
    for name, S in got.items():
        for i in (1, 5):
            across = S[i]
            print(name, across["holder"], {k: round(across[k], 4) for k in ("cam", "limb tip", "limb", "cable", "string")})
            for k in ("cam", "limb tip", "limb", "cable", "string"):
                assert across[k] <= max(S[i - 1][k], S[i + 1][k]) + 0.1, (name, i, k, S[i - 1][k], across[k], S[i + 1][k])
    hold = lambda n, i: got[n][i]["holder"]  # noqa: E731
    assert hold("forward", 1) == ["hooks", "hooks+nut"] == hold("back", 5)[::-1]  # the steps did cross
    assert hold("forward", 5) == ["hooks+nut", "nut"] == hold("back", 1)[::-1]
    assert all(s["dec"] and s["holder"] == ["hooks", "hooks"] for s in got["let down"])
    return got


def run_checks(c) -> dict:
    get = lambda part: json.loads(c.js(f"fetch('/api/twin/toy_pack?build={BUILD}&part={part}').then(r => r.text())"))  # noqa: E731
    lv, am, dm = get("cocking")["manifest"]["lever"], get("latch")["manifest"], get("decock")["manifest"]
    at = lambda t: _theta_of_t(lv, am["rear_stop_x_B"], t)  # noqa: E731
    c.js(LIB)
    out: dict = {}

    # 1. cocked, lever back to the rear stop, trigger past its break, eased forward to the stow stop
    a = c.js_drained(r"""(() => { const K = window.DK, t = K.t, rec = []; K.start('cocked');
        K.lever(K.L.hi + 3); const stop = K.end(); K.trig(8); K.lever(K.L.lo - 3, 25, rec); t.release('lever'); K.trigGo(); K.settle();
        const e = K.end(); document.getElementById('toy-latch-mark').click(); return { stop, rec, e, lo: K.L.lo, note: t.note() }; })()""")
    out["ease"] = a
    assert a["stop"]["latch"]["searIn"] and a["stop"]["latch"]["holder"] == "hooks" and a["stop"]["fired"] is None
    _at_rest_no_shot(a["e"], a["lo"])
    on = [r for r in a["rec"] if r["dec"] and r["holder"] == "hooks"]
    assert len(on) > 100 and all(r["shown"] for r in on)
    # the string's force is shared: hooks + nut = the string; the nut's part peaks where the pack says
    for r in on:
        if r["Fc"] is not None:
            assert r["Fc"] + r["Fn"] == pytest.approx(r["Fs"], rel=1e-9)
    pk = next(q for q in dm["by_mu"] if q["mu"] == dm["mu"])
    assert 0.5 * pk["peak_nut_N"] < max(r["Fn"] or 0 for r in on) <= pk["peak_nut_N"]
    # eased slowly the hand holds the string back, near the statics' returning force, and never over the 120 N limit
    mid = [r for r in on if 15 < r["t"] < 60]
    assert mid and all(r["F"] > 0 and abs(r["F"] - r["qs"]) < 0.15 * max(x["qs"] for x in mid) for r in mid)
    assert max(abs(r["F"]) for r in on) < 120
    nuts = [r["nut"] for r in on]
    assert all(y >= x - 1e-9 for x, y in zip(nuts, nuts[1:]))  # the nut only opens
    assert f"{dm['hang']['same_everywhere']['mu']:.2f}" in a["note"]["text"] and not a["note"]["hidden"]
    assert "letting down" not in a["e"]["chipL"] and "brace" in a["e"]["chipH"]
    assert "roll the nut fully open" in a["e"]["say"] and a["stop"]["say"] is None  # TWIN-TRUTH-FIX: the hand's step before the next cocking

    # 2. the trigger pulled while nut and hooks share the string: it falls onto the hooks, still no shot
    b = c.js_drained("""((th) => { const K = window.DK, t = K.t; K.start('cocked'); K.lever(th); const h = t.latch().holder; K.trig(8);
        const d = t.decock(); K.lever(K.L.lo - 3, 25); t.release('lever'); K.trigGo(); K.settle(); return { h, d, e: K.end(), lo: K.L.lo }; })(%s)""" % json.dumps(at(6.0)))
    out["shared"] = b
    assert b["h"] == "hooks+nut" and b["d"]["dec"] and b["d"]["ledger"]["drop_J"] > 0.05
    _at_rest_no_shot(b["e"], b["lo"])

    # 3. pulled at the rear stop and let go again before going forward: the nut keeps the string, the bow stays cocked
    k = c.js_drained(r"""(() => { const K = window.DK, t = K.t; K.start('cocked'); K.lever(K.L.hi + 3); K.trig(8); K.trigGo(); K.lever(K.L.lo - 3); t.release('lever'); K.settle(60); return K.end(); })()""")
    out["kept"] = k
    assert k["say"] is None  # a cocked bow is not told to open its nut
    assert k["latch"]["cocked"] and k["latch"]["holder"] == "nut" and "decock_start" not in k["kinds"] and _bal(k["d"]) < 0.01

    # 4. half way down, trigger let go, pulled back in: it catches again and goes home cocked
    r = c.js_drained("""((th) => { const K = window.DK, t = K.t; K.start('cocked'); K.lever(K.L.hi + 3); K.trig(8); K.lever(th, 25); const half = K.end(); K.trigGo(); K.lever(K.L.hi + 3, 25);
        const stop = K.end(); K.lever(K.L.lo - 3); t.release('lever'); K.settle(60); return { half, stop, e: K.end() }; })(%s)""" % json.dumps(at(30.0)))
    out["recatch"] = r
    assert r["half"]["latch"]["dec"] and _bal(r["half"]["d"]) < 0.01
    assert r["stop"]["latch"]["searIn"] and not r["stop"]["latch"]["dec"] and "latch_catch" in r["stop"]["kinds"]
    assert r["e"]["latch"]["cocked"] and r["e"]["fired"] is None and r["e"]["replay"] is None and _bal(r["e"]["d"]) < 0.01

    # 5. from rest: cocked by hand, let down again, the lever let go at the rear stop (it flies home; nothing is shot)
    f = c.js_drained(r"""(() => { const K = window.DK, t = K.t; K.start('rest'); K.lever(K.L.hi + 3); K.lever(K.L.lo - 3); const ck = K.end(); K.lever(K.L.hi + 3); K.trig(8); t.release('lever'); K.settle(300); K.trigGo();
        return { ck, e: K.end(), lo: K.L.lo }; })()""")
    out["free"] = f
    assert f["ck"]["latch"]["cocked"] and _bal(f["ck"]["d"]) < 0.01
    _at_rest_no_shot(f["e"], f["lo"])

    # 6. the shot path: cocked, lever home, the trigger past its break fires as before
    s = c.js_drained(r"""(() => { const K = window.DK, t = K.t; t.pause(true); t.reset('cocked'); K.trig(8); const e = K.end(); t.reset('rest'); return e; })()""")
    out["shot"] = s
    assert s["fired"] and s["fired"]["record"]["blocked"] is None and not s["latch"]["dec"] and "decock_start" not in s["kinds"]
    assert math.isfinite(s["fired"]["record"]["F_string_N"])
    return out
