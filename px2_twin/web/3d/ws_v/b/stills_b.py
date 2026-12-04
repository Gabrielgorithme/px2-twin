"""TWIN-UI3-B: the three screenshots of the instrument-grid page and a layout self-check, from one headless Edge/Chrome
closed with its whole process tree in a finally (checks/browser_life.py, shared, read-only). Run from PowerShell:

    python px2_twin/web/3d/ws_v/b/stills_b.py --url http://127.0.0.1:8792 --out docs/twin_ui/v_b

Writes desktop.png (1920 x 1080), desktop_focus.png (the trigger section enlarged, cursor in the trigger pull) and
phone.png (375 x 812, mobile emulation), and prints one JSON line per shot with the self-check: page booted, every
tile has its headline, no tile or window overflows the viewport sideways, the console has no errors.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

CHECKS = Path(__file__).resolve().parents[2] / "checks"
sys.path.insert(0, str(CHECKS))
from browser_life import Headless, leftovers  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS, wait_http  # noqa: E402

PAGE = "/web/3d/ws_v/b/index.html?build=p2_pick"

# in-page check: the ids the shared modules draw into exist, every tile shows a headline, nothing spills sideways
SELF = """(() => {
  const need = ['view','ws-section','ws-m-carriage','ws-m-pins','ws-m-cam','ws-m-link','ws-p-draw','ws-p-hand','ws-p-igl',
    'ws-p-strain','ws-p-latch','ws-p-shot','ws-p-v','ws-energy','ws-matrix','ws-readouts','ws-contour','ws-strip','tl-slider',
    'tl-play','shot-bar','tl-chips','build-3d','cam-presets','follow-bolt','tree','part-info','force-scale','geom-badge','run-badge'];
  const missing = need.filter((id) => !document.getElementById(id));
  const W = innerWidth;
  const spill = [...document.querySelectorAll('.tile, .tile > .win.on, .vb-top, .vb-foot')].filter((e) => {
    const r = e.getBoundingClientRect(); return r.width > 0 && (r.left < -1 || r.right > W + 1); }).map((e) => e.id || e.className);
  const heads = PX2B.tiles.map((t) => ({ tile: t.el.id, label: t.kEl.textContent, big: t.big.textContent, unit: t.unit.textContent, sub: t.sub.textContent }));
  const small = [...document.querySelectorAll('.vb-top *, .th *, #w-now *')].filter((e) => e.childElementCount === 0 && e.textContent.trim()
    && e.getClientRects().length && parseFloat(getComputedStyle(e).fontSize) < 13).map((e) => e.textContent.trim().slice(0, 24));
  return { missing, spill, heads, small_text: small.slice(0, 10), docW: document.documentElement.scrollWidth, W,
    errors: (PX2V.S.consoleErrors || []).slice(-5), phase: document.getElementById('vb-phase').textContent };
})()"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8792")
    ap.add_argument("--out", default="docs/twin_ui/v_b")
    ap.add_argument("--settle", type=float, default=2.0)
    ap.add_argument("--modes", action="store_true", help="also the presentation and record modes (present*.png, record.png)")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not exe:
        print("no Edge/Chrome found", file=sys.stderr)
        return 3
    gpu = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]
    shots = [
        # name, width, height, scale, mobile, where (payload sample / phase), js after placing
        ("desktop", 1920, 1080, 1.0, False, "draw", "true"),
        ("desktop_focus", 1920, 1080, 1.0, False, "trigger_pull", "(PX2B.focus('trig'), true)"),
        ("phone", 375, 812, 2.0, True, "draw", "true"),
    ]
    if a.modes:
        shots += [(q.replace("=", "_"), 1920, 1080, 1.0, False, "draw", "true", q) for q in ("present", "present=shot", "present=trigger")]
        shots += [("present_45", 1080, 1350, 1.0, False, "draw", "true", "present=45"),
                  ("record", 1920, 1080, 1.0, False, "trigger_pull", "(PX2WS.record.at(25), true)", "record&grab")]
    place = ("(()=>{const b=PX2V.S.bands.find(x=>x.key===%s);if(!b)return false;"
             "PX2V.setU(PX2V.uOfFrame(PX2V.S.bands,%s,Math.floor(b.n*%s)));return true})()")
    ok = True
    hb = Headless(exe, 1920, 1080, gpu, QUIET_FLAGS, tag="px2ws_vb_")
    try:
        wait_http(f"{a.url}{PAGE}")
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        for name, w, h, scale, mobile, phase, js, *q in shots:
            c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=scale, mobile=mobile)
            c.call("Emulation.setTouchEmulationEnabled", enabled=mobile)
            c.goto(f"{a.url}{PAGE}" + (f"&{q[0]}" if q else ""))
            c.wait("document.body && document.body.dataset.wsReady === '1' && document.body.dataset.vbReady === '1' && window.PX2V && PX2V.ready", 300)
            c.wait("document.body.dataset.wsDense === '1'", 120)
            frac = "0.6" if phase == "draw" else "0.7"
            c.js(place % (json.dumps(phase), json.dumps(phase), frac))
            c.js(js)
            time.sleep(a.settle)
            c.js("PX2V.draw(), true")
            path = out / f"{name}.png"
            c.shot(path)
            r = c.js(SELF)
            good = not r["missing"] and not r["spill"] and not r["errors"] and r["docW"] <= r["W"] + 1 \
                and all(x["big"] not in ("", "loading") for x in r["heads"])
            ok &= good
            print(json.dumps({"shot": name, "file": str(path), "bytes": path.stat().st_size, "pass": good, **r}))
    finally:
        hb.close()
    left = leftovers("px2ws_vb_")
    if left:
        print(json.dumps({"warning": "capture browsers still alive", "pids": left}), file=sys.stderr)
        ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
