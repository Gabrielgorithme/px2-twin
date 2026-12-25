"""TWINCODE-2: numbers and words on the twin page that did not match what they stand for (each failed before its fix).

1. the strip and shot plots: a new answer (another bolt) never keeps the old bolt's dense curves, also when the dense
   answer does not come; the dense traces are asked for on the page's own timeline (``smooth``);
2. Play's 2D windows: a second shot after a reset draws its tension and speed again; the linkage and trigger windows give
   the lever angle, hand and finger forces the live sample has; the carriage and pins windows do not say the string is off
   the hooks while it is on them;
3. Play's force panel follows Play's arrows, and the timeline's again after leaving;
4. letting the bow down, hooks and nut share the string: the arrows are the two shares.
The nut's stress picture in the same states: test_nut_share.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
sys.path.insert(0, str(V3D))
from test_toy_2d import BROWSER, BUILD, GPU, QUIET_FLAGS, READY, Headless  # noqa: E402
from test_toy_decock import LIB  # noqa: E402

USES_TOY_PACKS = True
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&shadows=0"
READY_TL = "document.body && document.body.dataset.wsReady === '1' && document.body.dataset.wsDense === '1' && window.PX2V && PX2V.ready"
needs_browser = pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless check")


def _open(hb, url: str, ready: str):
    c = hb.page()
    c.call("Page.enable")
    c.call("Runtime.enable")
    c.keep_visible()
    c.goto(url)
    c.wait(ready, 900)
    return c


# ---------------------------------------------------------------------------------------------- 1. the dense traces
DENSE_JS = r"""(async () => {
  const W = PX2WS, S = PX2V.S, real = window.fetch, asked = [];
  const max = () => { const p = W.plots.strip.find((l) => l.key === 'v').plot, q = W.plots['ws-p-v']; const m = (pl) => Math.max(0, ...pl.series[0].y.filter(Number.isFinite)); return { strip: m(p), phys: m(q) }; };
  const old = max();
  // another bolt's answer: this one with every bolt speed halved, and a server that does not give its dense traces
  const P = JSON.parse(JSON.stringify(S.payload));
  P.twin_request.bolt_gr = 400;
  for (const s of P.samples) if (s.scalars.v_bolt_mps) s.scalars.v_bolt_mps.value /= 2;
  const want = Math.max(...P.samples.map((s) => s.scalars.v_bolt_mps?.value ?? 0));
  window.fetch = (u, o) => { if (String(u).includes('/api/twin/timeline')) { asked.push(JSON.parse(o.body)); return Promise.reject(new Error('test: no dense answer')); } return real(u, o); };
  try { for (const f of S.hooks.payload) f(P); await new Promise((r) => setTimeout(r, 600)); } finally { window.fetch = real; }
  return { old, now: max(), want, asked, smooth: S.payload.twin_request.smooth };
})()"""


@needs_browser
def test_dense_traces_are_this_answers(twin_server):
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2tc2a_")
    try:
        d = _open(hb, twin_server + PAGE, READY_TL).js(DENSE_JS)
    finally:
        hb.close()
    assert d["old"]["strip"] > 1.5 * d["want"], d
    assert d["now"]["strip"] == pytest.approx(d["want"]) and d["now"]["phys"] == pytest.approx(d["want"]), d
    assert d["smooth"] is True and [q["n"] for q in d["asked"]] == [None] and d["asked"][0].get("smooth") is True, d["asked"]


# ---------------------------------------------------------------------------------------------- 2-4. Play
PLAY_JS = r"""(async () => { const K = DK, t = K.t, W = PX2WS, S = PX2V.S, out = {};
  t.queueDraw(true); document.body.classList.add('open-left', 'open-right');
  PX2V.overlays.setEnabled('forces', true);
  const sc = () => { const s = t.sample(), q = {}; for (const k in s.scalars) q[k] = s.scalars[k].value; return { ...q, holder: s.string_holder }; };
  const title = (sec) => { if (!sec) return null; sec.draw(); return sec.host.title; };
  const words = (sec) => { const got = [], real = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (x, ...a) { got.push(String(x)); return real.call(this, x, ...a); };
    try { sec.draw(); } finally { CanvasRenderingContext2D.prototype.fillText = real; } return got.join(' | ') + ' | ' + sec.host.title; };
  const panel = () => ({ on: [...document.querySelectorAll('#force-families .ff')].filter((e) => !e.classList.contains('absent')).map((e) => e.querySelector('input').dataset.family).sort(),
    legend: document.getElementById('force-legend').textContent.slice(0, 60),
    na: document.querySelector('#overlay-toggles input[data-overlay="forces"]').closest('label').classList.contains('na') });
  const arrows = () => { const g = PX2V.overlays.groups.forces; return !g.visible ? {} : Object.fromEntries(g.children.filter((c) => c.userData.forceKey).map((c) => [c.userData.forceKey, c.userData.N])); };
  const fam = () => { const f = S.toyFrame; const keys = Object.keys(arrows()); return { keys, n: f.forces.length }; };
  // the string on the hooks, the hand pulling
  K.start('rest'); K.lever(K.L.lo + 0.6 * (K.L.hi - K.L.lo));
  out.hooks = { sc: sc(), theta: K.L.place(t.state().parts.lever.x).theta, link: title(W.sec.link), carriage: words(W.sec.carriage), pins: words(W.sec.pins), top: W.sec.pins.top ? words(W.sec.pins.top) : null, panel: panel(), fam: fam() };
  // the trigger pulled a little
  t.release('lever'); t.reset('cocked'); t.frame(1 / 60);
  t.grab('trigger'); for (let k = 0; k < 30; k++) t.frame(1 / 60, null, 2.0);
  out.trig = { sc: sc(), title: title(W.sec.trigger) };
  // letting the bow down: nut and hooks share the string
  t.release('trigger');
  K.start('cocked'); K.lever(K.L.hi, 40); K.trig(6);
  const rows = []; const from = t.state().parts.lever.x;
  for (let k = 1; k <= 240; k++) { t.frame(1 / 60, from + (K.L.lo - from) * k / 240); const q = sc(); if (q.string_on_nut_N > 0 && q.string_on_carriage_N > 0) {
    rows.push({ Fn: q.string_on_nut_N, Fc: q.string_on_carriage_N, F: q.string_force_N, a: arrows() }); } }
  out.down = rows;
  t.release('lever'); t.release('trigger');
  // two shots of the same bolt, a reset between
  const shoot = async () => { t.reset('cocked'); t.frame(0); t.selectBolt(250); if (!t.shot().loaded) t.loadBolt(); const w = t.shotWait(t.shot().loaded.key); if (w) await w; t.frame(1 / 60); t.grab('trigger');
    for (let j = 1; j <= 60 && !t.fired(); j++) t.frame(1 / 60, null, 4.2 * j / 40); t.release('trigger');
    for (let k = 0; k < 400 && !(t.shot().run?.t > 0.003); k++) t.frame(1 / 60);
    const pl = W.play.shown.plots; return { fired: !!t.fired(), t: t.shot().run?.t, T: pl['ws-p-shot'], v: pl['ws-p-v'] }; };
  out.shots = [await shoot(), await shoot()];
  t.reset('rest'); t.frame(1 / 60);
  t.leave(); await new Promise((r) => setTimeout(r, 300));
  out.after = panel(); S.lastIdx = null; PX2V.setU(S.u); out.fresh = panel(); // fresh: the panel written anew for the timeline's sample
  return out; })()"""


@pytest.fixture(scope="module")
def play(twin_server):
    if BROWSER is None:
        pytest.skip("no Edge/Chrome for the headless check")
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2tc2b_")
    try:
        c = _open(hb, f"{twin_server}{PAGE}&nodense=1&play=1", READY)
        c.js("PX2V.toy.pause(true)")
        c.js(LIB)
        return c.js(PLAY_JS)
    finally:
        hb.close()


def test_second_shot_draws_its_curves(play):
    a, b = play["shots"]
    assert a["fired"] and b["fired"], play["shots"]
    for s in (a, b):
        for k in ("T", "v"):
            assert s[k]["dim"] is None and s[k]["trails"] and s[k]["trails"][0] > 1, (k, s)


def test_windows_give_plays_own_forces(play):
    h, t = play["hooks"], play["trig"]
    assert h["sc"]["holder"] == "carriage" and h["sc"]["hand_force_N"] > 5, h["sc"]
    assert f"lever {h['theta']:.1f}°" in h["link"] and f"hand {h['sc']['hand_force_N']:.1f} N" in h["link"], h["link"]
    assert t["sc"]["trigger_finger_N"] > 1 and f"finger {t['sc']['trigger_finger_N']:.1f} N" in t["title"], (t["sc"], t["title"])


def test_carriage_windows_know_the_string_is_on_the_hooks(play):
    h = play["hooks"]
    said = " ".join(h[k] or "" for k in ("carriage", "pins", "top"))
    assert "string is not on the hooks" not in said and "no carriage load now" not in said and "pins unloaded" not in said, said
    assert "no slider pressure" in h["carriage"], h["carriage"]


def test_force_panel_follows_play(play):
    h = play["hooks"]
    assert {"string_tension_left", "string_on_hooks"} <= set(h["fam"]["keys"]), h["fam"]
    assert h["panel"]["on"] == ["hand", "hook_nut", "string"], h["panel"]  # the timeline's sample has axle, slot... too
    assert not h["panel"]["na"] and h["panel"]["legend"].startswith("One scale"), h["panel"]
    assert play["after"] == play["fresh"] and "axle" in play["fresh"]["on"], (play["after"], play["fresh"])


def test_letting_down_draws_both_shares(play):
    rows = [r for r in play["down"] if r["Fn"] >= 5 and r["Fc"] >= 5]
    assert len(rows) >= 5 and max(r["Fn"] for r in rows) > 20, play["down"][:5]
    for r in rows:
        assert r["a"].get("string_on_hooks") == pytest.approx(r["Fc"], rel=1e-9) and r["a"].get("string_on_nut") == pytest.approx(r["Fn"], rel=1e-9), r
