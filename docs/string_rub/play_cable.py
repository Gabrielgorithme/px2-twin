"""STRING-RUB: the cable at the left cam as Play draws the shot, read from the page (numbers, no picture): distance of the
cable's drawn end from the cam's axle, which is the disc's radius when the cable lies on its groove floor.

    python -m docs.string_rub.play_cable      -> audit_out/string_rub_play.json
"""
import importlib.util
import inspect
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
V3D = REPO / "px2_twin/web/3d"
sys.path[:0] = [str(V3D), str(V3D / "checks")]
JS = r"""(async () => {
  const t = PX2V.toy, rows = []; t.pause(true); t.queueDraw(true); t.reset('cocked'); t.frame(0);
  t.selectBolt(250); t.loadBolt(); const w = t.shotWait(t.shot().loaded.key); if (w) await w; t.frame(1 / 60);
  t.grab('trigger'); for (let k = 1; k <= 40 && !t.fired(); k++) t.frame(1 / 60, null, 4.2 * k / 40);
  t.release('trigger');
  for (let ms = 0; ms <= 40; ms += 0.25) { t.shotAt(ms / 1e3); const tb = PX2V.S.anim.tubes.cable_secondary_left, w = Object.values(PX2V.S.anim.wraps).find((q) => q.part === 'cam' && q.kind === 'cable' && q.side === 'left') || Object.values(PX2V.S.anim.wraps).find((q) => q.part === 'cam' && q.tb === tb);
    rows.push([ms, tb.points[tb.points.length - 1], w?.pose?.origin_B ?? null, tb.basis]); }
  return { rows, wraps: Object.keys(PX2V.S.anim.wraps) };
})()"""


def main():
    from browser_flags import gpu_flags
    from browser_life import Headless
    from render_checks import BROWSERS, QUIET_FLAGS
    spec = importlib.util.spec_from_file_location("px2_web_conftest", V3D / "conftest.py")
    cf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cf)
    gen = inspect.unwrap(cf.twin_server)()
    hb = None
    try:
        base = next(gen)
        print("server", base, flush=True)
        hb = Headless(next(b for b in BROWSERS if Path(b).exists()), 1200, 800, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2rub_")
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{base}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0&play=1")
        c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on", 900)
        print("page ready", flush=True)
        d = c.js_drained(JS)
    finally:
        if hb:
            hb.close()
        gen.close()
    rows = [r for r in d["rows"] if r[2]]
    R = [math.dist(r[1][:2], r[2][:2]) for r in rows]
    held = [x for x, r in zip(R, rows) if r[3] == "held"]
    out = {"label": "simulated poses, read from Play's page, 250 gr", "samples": len(rows), "past_brace": len(held), "radius_mm": [min(R), max(R)],
           "radius_past_brace_mm": [min(held), max(held)] if held else None, "disc_mm": 10.621, "rows": d["rows"] if not rows else None, "wraps": d["wraps"]}
    (REPO / "audit_out").mkdir(exist_ok=True)
    (REPO / "audit_out/string_rub_play.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(out)[:1500], flush=True)


if __name__ == "__main__":
    main()
