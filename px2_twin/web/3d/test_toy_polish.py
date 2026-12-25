"""TOY-POLISH (Play mode, finishing, Gabriel 12-14): touch and the phone layout, keyboard, reset and start points, a
first-use hint, session replay, the haptic tick, the how-to.

- The same Play self-test (``_play_selftest``) at desktop size and at 390 x 844 (the existing phone emulation of
  render_checks.py --size 390x844: mobile metrics, touch, device scale 3): one-finger grab, drag and release of the
  lever (from a point of its 44 px pad off its pixels) and of the trigger, one-finger orbit off the parts, hit areas of
  44 px, the strip, its notes and the gauges inside the one-column layout, the start points, Escape / R / the
  timeline's keys, the first-use hint, a session saved and replayed bit for bit, a link that carries a start point and
  the settings only, leaving and re-entering Play restoring the timeline as it was.
- The haptic tick with a navigator.vibrate stub: off by default, once at the catch and once at the break with
  ?haptic=1, never without vibrate or with the option off.
- PLAY-CSS-WAIT: with toy.css a second late, Play places its hint and strip only once it is loaded; with toy.css missing
  or never answered, Play still starts.
- Static: the default page imports none of it, no new colour or font in toy.css, the how-to and the handoff.
Every reference is computed in the test from the page's own state: no number pinned.
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import threading
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
TOY = V3D / "toy"
sys.path.insert(0, str(V3D / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = gpu_flags("--no-proxy-server")  # PX2_WEBGL: the graphics card, SwiftShader where there is none
BUILD = "p2_sized"
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0"
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready"
PLAY_ON = "window.PX2V && PX2V.toy && PX2V.toy.on"
DESKTOP = (1600, 1000)
PHONE = (390, 844)
TOUCH_MIN_PX = 44.0
LINK_KEYS = {"build", "play", "toystart", "toytime", "ttime", "stime", "bolt", "ea", "haptic"}

# navigator.vibrate stub (installed before any page script): records every call
VIBRATE_STUB = """Object.defineProperty(navigator, 'vibrate', { configurable: true, writable: true,
  value: function (ms) { (window.__vib = window.__vib || []).push(ms); return true; } });"""

# grab the lever by pixels: the first point along the lever's own line whose pick is a lever node and reaches the view
GRIP_JS = """(() => {
  const t = PX2V.toy, L = t.linkage, s = t.state().parts.lever.x, a = -s * Math.PI / 180;
  const meshes = PX2V.anim.rigid.lever.nodes.map(p => p.mesh), cam = PX2V.camera;
  const r = PX2V.S.looks.renderer.domElement.getBoundingClientRect(), view = document.getElementById("view");
  for (let R = L.grip; R > 20; R -= 4) for (const y of [0, 8, -8, 14, -14]) {
    const v = meshes[0].position.clone().set(L.pivot[0] + R * Math.cos(a), y, L.pivot[1] + R * Math.sin(a)).project(cam);
    const x = r.left + (v.x + 1) / 2 * r.width, yy = r.top + (1 - v.y) / 2 * r.height;
    const hit = PX2V.pickAt(x, yy), el = document.elementFromPoint(x, yy);
    if (hit && PX2V.anim.rigid.lever.nodes.some(p => p.node === hit) && el && view.contains(el)) return [x, yy];
  }
  return null; })()"""

# the 44 px rule: from a part's pixel, 16 points at 21.5 px (a 43 px disc, 44 px with the pixel) all grab that part
PAD_JS = """((x, y, part) => { const out = [];
  for (let k = 0; k < 16; k++) { const a = 2 * Math.PI * k / 16; out.push(PX2V.toy.hitTest(x + 21.5 * Math.cos(a), y + 21.5 * Math.sin(a))); }
  return out.filter(h => h !== part).length; })"""

# a point of the lever's pad that is off its pixels (pick is not the lever) and still grabs it
PAD_POINT_JS = """((x, y) => { const isLever = (n) => !!n && PX2V.anim.rigid.lever.nodes.some(p => p.node === n);
  const view = document.getElementById("view");
  for (const r of [18, 15, 12, 20, 10]) for (let k = 0; k < 24; k++) { const a = 2 * Math.PI * k / 24, px = x + r * Math.cos(a), py = y + r * Math.sin(a);
    const el = document.elementFromPoint(px, py);
    if (!isLever(PX2V.pickAt(px, py)) && PX2V.toy.hitTest(px, py) === 'lever' && el === PX2V.S.looks.renderer.domElement) return [px, py]; }
  return null; })"""

# a point of the view on no part and on no grab area (one-finger orbit)
EMPTY_JS = """(() => { const r = PX2V.S.looks.renderer.domElement.getBoundingClientRect(), view = document.getElementById("view");
  for (let fy = 0.15; fy < 0.9; fy += 0.07) for (let fx = 0.1; fx < 0.9; fx += 0.07) { const x = r.left + fx * r.width, y = r.top + fy * r.height;
    const el = document.elementFromPoint(x, y);
    if (el === PX2V.S.looks.renderer.domElement && document.elementFromPoint(x + 70, y) === el && !PX2V.pickAt(x, y) && PX2V.toy.hitTest(x, y) === null && PX2V.toy.hitTest(x + 70, y) === null && x + 80 < r.right) return [x, y]; }
  return null; })()"""

# a scripted session through the frame loop: pull the lever to the rear stop (the catch), back to the stow stop
# (cocked), a trigger pull short of the break and its release, frame times of 1/60 s
SESSION_JS = """(() => {
  const t = PX2V.toy, L = t.linkage; t.pause(true); t.reset('rest'); t.frame(0);
  t.grab('lever');
  const n = 90;
  for (let k = 1; k <= n; k++) t.frame(1 / 60, L.lo + (L.hi + 2 - L.lo) * k / n);
  for (let k = 0; k < 20; k++) t.frame(1 / 60, L.hi + 2);
  for (let k = 1; k <= n; k++) t.frame(1 / 60, L.hi + 2 + (L.lo - 2 - L.hi - 2) * k / n);
  for (let k = 0; k < 20; k++) t.frame(1 / 60, L.lo - 2);
  t.release('lever');
  for (let k = 0; k < 30; k++) t.frame(1 / 60);
  const cocked = t.latch().cocked;
  t.grab('trigger');
  for (let k = 1; k <= 20; k++) t.frame(1 / 60, null, 0.5 * t.TT.breakDeg * k / 20);
  t.release('trigger');
  for (let k = 0; k < 60; k++) t.frame(1 / 60);
  const ev = t.events();
  return { cocked, catches: ev.happened.filter(h => h.kind === 'latch_catch').length, fired: t.fired(),
           nLever: ev.log.length, nTrig: t.tcore.log.length, step: t.state().step, tstep: t.tcore.state.step }; })()"""


def _browser(size: tuple[int, int], tag: str) -> Headless:
    return Headless(BROWSER, size[0], size[1], GPU, QUIET_FLAGS, tag=tag)


def _emulate(c, size: tuple[int, int]) -> None:
    """render_checks.py's emulation: the phone with mobile metrics, touch and a 3x screen; the desktop plain."""
    if size == PHONE:
        c.call("Emulation.setDeviceMetricsOverride", width=size[0], height=size[1], deviceScaleFactor=3, mobile=True)
        c.call("Emulation.setTouchEmulationEnabled", enabled=True, maxTouchPoints=5)
    else:
        c.call("Emulation.setDeviceMetricsOverride", width=size[0], height=size[1], deviceScaleFactor=1, mobile=False)


def _touch_drag(c, x0, y0, dx, dy, steps=12, pause=0.03):
    c.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x0, "y": y0}])
    for k in range(1, steps + 1):
        c.call("Input.dispatchTouchEvent", type="touchMove", touchPoints=[{"x": x0 + dx * k / steps, "y": y0 + dy * k / steps}])
        time.sleep(pause)


def _touch_end(c):
    c.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])


def _key(c, key: str, code: str | None = None, vk: int | None = None):
    text = key if len(key) == 1 else ""
    for t in ("keyDown", "keyUp"):
        kw = {"type": t if (t == "keyUp" or not text) else "keyDown", "key": key, "code": code or key}
        if vk is not None:
            kw["windowsVirtualKeyCode"] = vk
        if text and t == "keyDown":
            kw["text"] = text
        c.call("Input.dispatchKeyEvent", **kw)


def _frames(c, n=2):
    c.js(f"new Promise(r => {{ let k = {n}; const f = () => (--k > 0 ? requestAnimationFrame(f) : r(1)); requestAnimationFrame(f); }})")


def _grip(c):
    c.wait("PX2V.toy.placement() && Math.abs(PX2V.toy.placement().theta - PX2V.toy.state().parts.lever.x) < 1e-9", 30)
    _frames(c)
    return c.js(GRIP_JS)


# ---------------------------------------------------------------------------------------------- static
def test_polish_is_play_only_and_in_the_existing_style():
    for f in ("viewer.js", "ws/workstation.js", "ws_v/a/a.js"):
        s = (V3D / f).read_text(encoding="utf-8")
        assert "polish_play" not in s, f
    v = (V3D / "viewer.js").read_text(encoding="utf-8")
    assert "play" not in v[v.index("const PRESERVE_BUFFER_FLAGS"):v.index("const PRESERVE_BUFFER =")]
    css = (TOY / "toy.css").read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    colours = set(re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)", code))
    assert colours <= {"#fff", "#ccc"}, colours  # the page variables' own fallbacks, as before this task
    assert not re.search(r"font-family|font:\s", code), "no new font"
    # the hint is not always-visible text: created only while not yet seen, removed at the first grab and on leaving
    m = (TOY / "mode.js").read_text(encoding="utf-8")
    assert "hint.seen()" in m and "hint.remove()" in m
    pp = (TOY / "polish_play.js").read_text(encoding="utf-8")
    assert not re.search(r"^\s*import\b", pp, re.M), "polish_play.js imports nothing"


def test_howto_readme_and_handoff_describe_play():
    readme = (V3D / "README.md").read_text(encoding="utf-8")
    howto = (REPO / "docs" / "twin" / "HOWTO.md").read_text(encoding="utf-8")
    for doc, name in ((readme, "README"), (howto, "HOWTO")):
        assert "?play=1" in doc, name
        for word in ("Escape", "haptic", "test_toy_polish.py", "Reset", "Cocked", "Ready", "≈"):
            assert word in doc, (name, word)
    h = (REPO / "docs" / "handoffs" / "TOY-POLISH.md").read_text(encoding="utf-8")
    assert "## Decisions" in h and "default view is unchanged" in h and "## Options added" in h


# ---------------------------------------------------------------------------------------------- browser
def _play_selftest(base: str, size: tuple[int, int]) -> dict:
    out: dict = {"size": list(size)}
    hb = _browser(size, "px2toypo_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        _emulate(c, size)
        c.call("Page.addScriptToEvaluateOnNewDocument", source=VIBRATE_STUB)
        c.goto(f"{base}{PAGE}")
        c.wait(READY, 600)
        phone = size == PHONE

        # ------------------------------------------------ 1. the timeline before Play: u, and Play from the link
        u_tl = c.js("PX2V.setU(0.37), PX2V.S.u")
        c.js("document.getElementById('va-play-link').click()")
        c.wait(PLAY_ON, 600)
        c.js("localStorage.removeItem('px2.toy.hintSeen')")  # (a fresh profile: the hint was never seen)
        c.js("PX2V.toy.reset('rest')")
        _frames(c, 3)

        # ------------------------------------------------ 2. the hint, the strip, the gauges in the layout
        hint0 = c.js("PX2V.toy.hint()")
        lay = c.js("""(() => { const W = innerWidth, H = innerHeight, rect = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom, r.width, r.height]; };
          const strip = document.getElementById('toy-strip');
          const ctl = [...strip.querySelectorAll('button, .va-ib, input[type=range]')].filter(e => !e.hidden && getComputedStyle(e).display !== 'none' && !e.closest('[hidden]'));
          const g = document.getElementById('toy-gauge'), hint = document.getElementById('toy-hint');
          return { W, H, strip: rect(strip), stripScroll: [strip.scrollWidth, strip.clientWidth], ctl: ctl.map(e => [e.id || e.textContent.trim().slice(0, 16), rect(e)]),
                   gauge: g && g.style.visibility !== 'hidden' ? rect(g) : null, hint: hint ? rect(hint) : null, hintLine: hint ? parseFloat(getComputedStyle(hint).lineHeight) : null,
                   grip: PX2V.toy.gripScreen(),
                   starts: ['toy-reset', 'toy-half', 'toy-cocked', 'toy-ready'].map(id => !!document.getElementById(id) && !document.getElementById(id).hidden) }; })()""")
        out["layout"] = lay
        W = lay["W"]
        assert lay["strip"][0] >= -0.5 and lay["strip"][2] <= W + 0.5, ("strip inside the page width", lay["strip"], W)
        assert all(lay["starts"]), "Reset and the start points are in the strip"
        if phone:
            small = [(n, r[5]) for n, r in lay["ctl"] if r[5] < TOUCH_MIN_PX - 0.5]
            assert not small, ("strip touch targets under 44 px", small)
        # Gabriel 12-21: "I want the hand force and finger force windows to disappear when not grabbing actively"
        assert lay["gauge"] is None, ("the lever gauge shows with nothing grabbed", lay["gauge"])
        assert hint0["shown"] and hint0["visible"] and hint0["text"], hint0
        hr = lay["hint"]
        assert hr[4] > 0 and hr[5] < 2 * lay["hintLine"] + 10, ("the hint is one line", hr, lay["hintLine"])
        assert hr[0] >= -0.5 and hr[2] <= W + 0.5
        gx, gy = lay["grip"]
        out["hint_to_grip_px"] = math.dist(((hr[0] + hr[2]) / 2, (hr[1] + hr[3]) / 2), (gx, gy))
        assert out["hint_to_grip_px"] < 80, ("the hint is near the lever", out["hint_to_grip_px"])
        # the "?" note (Play's tools) inside the screen
        note = c.js("""(() => { document.getElementById('toy-why').click(); const n = document.getElementById('toy-note'), r = n.getBoundingClientRect();
          const tools = ['toy-save', 'toy-replay-lbl', 'toy-link'].map(id => !!n.querySelector('#' + id));
          const res = { r: [r.left, r.top, r.right, r.bottom], hidden: n.hidden, tools }; document.getElementById('toy-why').click(); return res; })()""")
        assert not note["hidden"] and all(note["tools"]), note
        assert note["r"][0] >= -0.5 and note["r"][2] <= W + 0.5 and note["r"][1] >= -0.5, ("the note inside the screen", note["r"], W)

        # ------------------------------------------------ 3. hit areas: 44 px around the lever's and the trigger's pixels
        g = _grip(c)
        assert g, "no screen point on the lever"
        out["lever_pad_misses"] = c.js(f"({PAD_JS})({g[0]}, {g[1]}, 'lever')")
        assert out["lever_pad_misses"] == 0, out["lever_pad_misses"]
        tc = c.js(f"""(() => {{ const r = PX2V.toy.trigRect(); return [(r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2]; }})()""")
        out["trigger_pad_misses"] = c.js(f"({PAD_JS})({tc[0]}, {tc[1]}, 'trigger')")
        assert out["trigger_pad_misses"] == 0, out["trigger_pad_misses"]

        # ------------------------------------------------ 4. one finger: the lever from its pad, the trigger, orbit off the parts
        cam0 = c.js("PX2V.camera.position.toArray()")
        th0 = c.js("PX2V.toy.state().parts.lever.x")
        pp = c.js(f"({PAD_POINT_JS})({g[0]}, {g[1]})") or g
        out["lever_press"] = {"pixel": g, "press": pp, "off_pixels": pp != g}
        _touch_drag(c, pp[0], pp[1], -150, 80)
        held = c.js("({ held: PX2V.toy.state().parts.lever.held, orbit: PX2V.controls.enabled, cursor: PX2V.S.looks.renderer.domElement.style.cursor })")
        _touch_end(c)
        try:
            c.wait(f"PX2V.toy.state().parts.lever.held === false && PX2V.toy.reach().start === {th0} && PX2V.toy.reach().max - {th0} > 1", 30)
        except TimeoutError:
            diag = c.js(f"({{ lever: PX2V.toy.state().parts.lever, reach: PX2V.toy.reach(), log: PX2V.toy.events().log.slice(-6), "
                        f"at: (e => e && (e.id || e.tagName + '.' + e.className))(document.elementFromPoint({pp[0]}, {pp[1]})), hit: PX2V.toy.hitTest({pp[0]}, {pp[1]}) }})")
            raise AssertionError(f"lever touch from {pp} (pixel {g}): {json.dumps(diag)[:1500]}; held during: {held}") from None
        after = c.js("({ orbit: PX2V.controls.enabled, cam: PX2V.camera.position.toArray(), hint: PX2V.toy.hint(), seen: localStorage.getItem('px2.toy.hintSeen'), reach: PX2V.toy.reach() })")
        out["lever_touch"] = {"held": held, "reach": after["reach"]}
        assert held["held"] is True and held["orbit"] is False, held
        assert after["orbit"] is True and max(abs(a - b) for a, b in zip(after["cam"], cam0)) < 1e-9, "the lever drag did not orbit"
        assert not after["hint"]["shown"] and not after["hint"]["el"] and after["seen"] == "1", ("the hint is gone for good", after)
        c.js("PX2V.toy.reset('rest')")
        _frames(c, 2)
        # the trigger, one finger, along its pull direction
        # a press point of the trigger's hit area that reaches the canvas (not under a gauge)
        tg = c.js("""(() => { const r = PX2V.toy.trigRect(), cv = PX2V.S.looks.renderer.domElement, cx = (r.x0 + r.x1) / 2, cy = (r.y0 + r.y1) / 2;
          for (const d of [0, 6, 12, 18]) for (let k = 0; k < (d ? 12 : 1); k++) { const a = 2 * Math.PI * k / 12, x = cx + d * Math.cos(a), y = cy + d * Math.sin(a);
            if (document.elementFromPoint(x, y) === cv && PX2V.toy.hitTest(x, y) === 'trigger') return [x, y, r.u[0], r.u[1]]; }
          return null; })()""")
        assert tg, "no press point on the trigger"
        _touch_drag(c, tg[0], tg[1], 60 * tg[2], 60 * tg[3])
        try:
            c.wait("PX2V.toy.trig().held === true && PX2V.toy.trig().x > 0", 60)
        except TimeoutError:
            diag = c.js(f"({{ trig: PX2V.toy.trig(), log: PX2V.toy.tcore.log.slice(-5), at: (e => e && (e.id || e.tagName))(document.elementFromPoint({tg[0]}, {tg[1]})), hit: PX2V.toy.hitTest({tg[0]}, {tg[1]}), orbit: PX2V.controls.enabled }})")
            _touch_end(c)
            raise AssertionError(f"trigger touch at {tg}: {json.dumps(diag)[:1500]}") from None
        tmid = c.js("({ x: PX2V.toy.trig().x, orbit: PX2V.controls.enabled })")
        _touch_end(c)
        c.wait("PX2V.toy.trig().held === false", 30)
        tlog = c.js("PX2V.toy.tcore.log.map(e => e.kind)")
        out["trigger_touch"] = {"x_held_deg": tmid["x"], "log": tlog[-4:]}
        assert tmid["orbit"] is False and "grab" in tlog and tlog[-1] == "release", (tmid, tlog[-6:])
        assert c.js("PX2V.controls.enabled") is True
        # orbit: one finger on no part
        e = c.js(EMPTY_JS)
        assert e, "no empty point in the view"
        cam1 = c.js("PX2V.camera.position.toArray()")
        nlog = c.js("[...PX2V.toy.events().log, ...PX2V.toy.tcore.log].filter(e => e.kind === 'grab').length")
        _touch_drag(c, e[0], e[1], 70, 0)
        _touch_end(c)
        _frames(c, 3)
        cam2 = c.js("PX2V.camera.position.toArray()")
        out["orbit_moved"] = math.dist(cam1, cam2)
        assert out["orbit_moved"] > 1e-3, ("one-finger orbit off the parts", cam1, cam2)
        assert c.js("[...PX2V.toy.events().log, ...PX2V.toy.tcore.log].filter(e => e.kind === 'grab').length") == nlog, "the orbit grabbed nothing"

        # ------------------------------------------------ 5. keyboard: Escape, R, the timeline's keys
        c.js("PX2V.toy.pause(true)")
        k0 = c.js("(PX2V.toy.reset('rest'), PX2V.toy.grab('lever'), PX2V.toy.step(5), PX2V.toy.state().parts.lever.held)")
        c.js("PX2V.toy.pause(false)"); _frames(c, 3); c.js("PX2V.toy.pause(true)")
        gheld = c.js("(() => { const g = document.getElementById('toy-gauge'), r = g.getBoundingClientRect(); return g.style.visibility !== 'hidden' ? [r.left, r.top, r.right, r.bottom] : null; })()")
        assert gheld and gheld[0] >= -0.5 and gheld[2] <= W + 0.5, ("lever gauge shown and inside the page while grabbed", gheld, W)
        _key(c, "Escape", "Escape", 27)
        esc = c.js("(PX2V.toy.step(1), { held: PX2V.toy.state().parts.lever.held, last: PX2V.toy.events().log.at(-1).kind })")
        c.js("PX2V.toy.grab('trigger'); PX2V.toy.tstep(5)")
        _key(c, "Escape", "Escape", 27)
        tesc = c.js("(PX2V.toy.tstep(1), PX2V.toy.trig().held)")
        c.js("PX2V.toy.reset('cocked')")
        _key(c, "r", "KeyR", 82)
        rr = c.js("({ last: PX2V.toy.events().log.at(-1), cocked: PX2V.toy.latch().cocked })")
        tl0 = c.js("({ u: PX2V.S.u, playing: PX2V.playback.playing })")
        _key(c, "ArrowRight", "ArrowRight", 39)
        _key(c, " ", "Space", 32)
        _key(c, "ArrowLeft", "ArrowLeft", 37)
        _frames(c, 2)
        tl1 = c.js("({ u: PX2V.S.u, playing: PX2V.playback.playing })")
        out["keys"] = {"escape_lever": esc, "escape_trigger_held": tesc, "r": rr, "timeline_in_play": [tl0, tl1]}
        assert k0 is True and esc["held"] is False and esc["last"] == "release", esc
        assert tesc is False
        assert rr["last"]["kind"] == "reset" and rr["last"]["name"] == "rest" and rr["cocked"] is False, rr
        assert tl1 == tl0, ("the timeline's keys do nothing in Play", tl0, tl1)

        # ------------------------------------------------ 6. a session: saved, replayed bit for bit, perturbed
        ses = c.js(SESSION_JS)
        out["session"] = ses
        assert ses["cocked"] and ses["catches"] == 1 and ses["fired"] is None, ses
        rep = c.js("""(() => { const s = PX2V.toy.session(); const r = PX2V.toy.replaySession(s);
          const j = JSON.parse(s); for (const e of j.lever.events) if (e.kind === 'ramp' && typeof e.to === 'number') e.to += 0.01; const p = PX2V.toy.replaySession(JSON.stringify(j));
          const before = s; const a = PX2V.toy.replaySession(s, { apply: true }); const after = PX2V.toy.session();
          return { r, p, a, bytes: s.length, same: JSON.stringify(JSON.parse(after).final) === JSON.stringify(JSON.parse(before).final),
                   step: PX2V.toy.state().step, vib: (window.__vib || []).length, hap: PX2V.toy.haptic.calls.length, hapOn: PX2V.toy.haptic.on }; })()""")
        out["replay"] = {k: rep[k] for k in ("r", "p", "a", "bytes", "same")}
        assert rep["r"]["lever"] is None and rep["r"]["trigger"] is None, rep["r"]
        assert rep["r"]["steps"]["lever"] == ses["step"] and rep["r"]["steps"]["trigger"] == ses["tstep"]
        assert rep["p"]["lever"] is not None, "a changed event list does not reproduce the state"
        assert rep["a"]["lever"] is None and rep["a"]["trigger"] is None and rep["same"], rep
        # off by default: the stub was never called (the catch happened above)
        assert rep["hapOn"] is False and rep["vib"] == 0 and rep["hap"] == 0, rep

        # ------------------------------------------------ 7. the link: a start point and the settings, nothing else
        c.js("PX2V.toy.reset('cocked'); document.getElementById('toy-chip-time').click()")
        link = c.js("PX2V.toy.link()")
        settings = c.js("PX2V.toy.settings()")
        q = dict(parse_qsl(urlsplit(link).query))
        out["link"] = link
        assert set(q) <= LINK_KEYS, set(q) - LINK_KEYS
        assert q["play"] == "1" and q["build"] == BUILD and q["toystart"] == "cocked", q
        assert all(re.fullmatch(r"[A-Za-z0-9_.]+", v) for v in q.values()), q
        assert "@" not in link and "localStorage" not in link

        # ------------------------------------------------ 8. leave, the timeline as it was, its keys again; re-enter
        c.js("PX2V.toy.pause(false); PX2V.toy.leave()")
        back = c.js("({ u: PX2V.S.u, playing: PX2V.playback.playing, strip: !!document.getElementById('toy-strip'), hint: !!document.getElementById('toy-hint') })")
        _key(c, "ArrowRight", "ArrowRight", 39)
        moved = c.js("PX2V.S.u")
        _key(c, " ", "Space", 32)
        playing = c.js("PX2V.playback.playing")
        c.js("PX2V.playback.pause(); PX2V.setU(0.37)")
        # re-enter with the timeline playing: Play pauses it, leaving puts it back at that u and playing
        c.js("PX2V.playback.play(); document.getElementById('va-play-link').click()")
        c.wait(PLAY_ON, 600)
        u_in = c.js("PX2V.S.u")
        hint_again = c.js("PX2V.toy.hint().shown")
        back2 = c.js("(() => { PX2V.toy.leave(); const r = { u: PX2V.S.u, playing: PX2V.playback.playing }; PX2V.playback.pause(); return r; })()")
        out["timeline"] = {"before": u_tl, "back": back, "after_arrow": moved, "space_plays": playing, "u_in": u_in, "back2": back2}
        assert back["u"] == u_tl and back["playing"] is False and not back["strip"] and not back["hint"], (u_tl, back)
        assert moved != u_tl and playing is True, ("the timeline's keys work again", moved, playing)
        assert back2["u"] == u_in and back2["playing"] is True, (u_in, back2)
        assert hint_again is False, "the hint is never shown again in this browser"

        # ------------------------------------------------ 9. the link opens Play at its start point with its settings
        c.goto(link)
        c.wait(READY, 600)
        c.wait(PLAY_ON + " && PX2V.toy.latch().cocked === true", 120)
        opened = c.js("PX2V.toy.settings()")
        out["link_opened"] = opened
        for k in ("toystart", "toytime", "ttime", "stime", "bolt", "ea"):
            assert str(opened[k]) == str(settings[k]), (k, opened[k], settings[k])
        assert c.js("PX2V.toy.hint().shown") is False
        errors = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()
    assert errors == [], errors
    return out


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
@pytest.mark.parametrize("size", [DESKTOP, PHONE], ids=["desktop", "390x844"])
def test_play_selftest(twin_server, size):
    out = _play_selftest(twin_server, size)
    print("TOY-POLISH self-test", json.dumps(out)[:4000])


# what Play has placed at the moment its strip enters the page (the observer runs before the browser draws a frame)
FIRST_PLACED_JS = """(() => { window.__first = null; new MutationObserver((_, o) => { const s = document.getElementById('toy-strip'); if (!s) return; o.disconnect();
  const h = document.getElementById('toy-hint'), r = h.getBoundingClientRect();
  window.__first = { sheet: !!document.getElementById('toy-css').sheet, hint: [r.left, r.right, r.width], hintPos: getComputedStyle(h).position, strip: getComputedStyle(s).display, W: innerWidth };
}).observe(document.body, { childList: true, subtree: true }); return true; })()"""


def _answer_css(f, how: str, asked: list) -> None:
    """On its own connection ``f`` to the page: every request for toy.css answered as ``how`` says: "late" (let through
    after 1 s), "missing" (fails), "never" (left waiting). Ends with the connection."""
    f.call("Fetch.enable", patterns=[{"urlPattern": "*/toy/toy.css*"}])

    def run():
        try:
            while True:
                m = json.loads(f.ws.recv())
                if m.get("method") != "Fetch.requestPaused":
                    continue
                asked.append(how)
                rid = m["params"]["requestId"]
                if how == "late":
                    time.sleep(1.0)
                    f.ws.send(json.dumps({"id": 10_000 + len(asked), "method": "Fetch.continueRequest", "params": {"requestId": rid}}))
                elif how == "missing":
                    f.ws.send(json.dumps({"id": 10_000 + len(asked), "method": "Fetch.failRequest", "params": {"requestId": rid, "errorReason": "Failed"}}))
        except Exception:  # noqa: BLE001  (the connection closed with the browser)
            return

    threading.Thread(target=run, daemon=True).start()


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
@pytest.mark.parametrize("how", ["late", "missing", "never"])
def test_play_waits_for_its_style_sheet(twin_server, how):
    hb = _browser(DESKTOP, "px2toycs_")
    asked: list = []
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        _emulate(c, DESKTOP)
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 600)
        _answer_css(hb.page(), how, asked)
        c.js(FIRST_PLACED_JS)
        c.js("document.getElementById('va-play-link').click()")
        c.wait(PLAY_ON, 120)
        first = c.js("window.__first")
        errors = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()
    print("PLAY-CSS-WAIT", how, json.dumps(first))
    assert asked == [how], "toy.css was asked for once, and answered by this test"
    assert errors == [], errors
    if how == "late":
        assert first["sheet"] and first["hintPos"] == "absolute" and first["strip"] == "flex", first
        assert first["hint"][2] < 0.5 * first["W"] and first["hint"][1] <= first["W"] + 0.5, first
    else:
        assert first["hintPos"] != "absolute", ("this test did not keep toy.css away", first)


HAPTIC_JS = """(() => {
  const t = PX2V.toy, L = t.linkage;
  const cock = () => { t.reset('rest'); t.frame(0); t.grab('lever');
    for (let k = 1; k <= 60; k++) t.frame(1 / 60, L.lo + (L.hi + 2 - L.lo) * k / 60);
    for (let k = 0; k < 20; k++) t.frame(1 / 60, L.hi + 2);
    t.release('lever'); for (let k = 0; k < 120; k++) t.frame(1 / 60);
    return t.events().happened.filter(h => h.kind === 'latch_catch').length; };
  const brk = () => { t.reset('cocked'); t.frame(0); t.grab('trigger');
    for (let k = 1; k <= 40; k++) t.frame(1 / 60, null, 1.2 * t.TT.breakDeg * k / 40);
    const f = t.fired(); t.release('trigger'); return !!f; };
  const vib = () => (window.__vib || []).slice();
  t.pause(true);
  const r = { on0: t.haptic.on, available: t.haptic.available };
  r.catches = cock(); r.afterCatch = vib();
  r.broke = brk(); r.afterBreak = vib(); r.kinds = t.haptic.calls.map(c => c[0]);
  // a device without navigator.vibrate: nothing is called
  const nav = t.haptic.nav; t.haptic.nav = {};
  r.availableWithout = t.haptic.available; r.catches2 = cock(); r.broke2 = brk(); r.afterNoVibrate = vib();
  // the option off: nothing is called
  t.haptic.nav = nav; t.haptic.on = false;
  r.catches3 = cock(); r.broke3 = brk(); r.afterOff = vib();
  t.reset('rest');
  return r; })()"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_haptic_tick_with_a_stub(twin_server):
    hb = _browser(DESKTOP, "px2toyha_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.call("Page.addScriptToEvaluateOnNewDocument", source=VIBRATE_STUB)
        c.goto(f"{twin_server}{PAGE}&play=1&haptic=1")
        c.wait(READY, 600)
        c.wait(PLAY_ON, 600)
        c.js("PX2V.toy.queueDraw(true)")
        r = c.js(HAPTIC_JS)
        errors = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()
    print("TOY-POLISH haptic", json.dumps(r))
    assert r["on0"] is True and r["available"] is True
    assert r["catches"] == 1 and r["afterCatch"] == [12], r
    assert r["broke"] is True and r["afterBreak"] == [12, 12] and r["kinds"] == ["catch", "break"], r
    assert r["availableWithout"] is False and r["catches2"] == 1 and r["broke2"] and r["afterNoVibrate"] == [12, 12], r
    assert r["catches3"] == 1 and r["broke3"] and r["afterOff"] == [12, 12], r
    assert errors == [], errors
