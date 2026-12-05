"""TWIN-UI4-C: screenshots of the motion in the main 3D view of the workstation (/web/3d/ws_v/a/index.html, p2_pick):
the trigger at Safe, Fire and release (Trigger cut-away camera, the trigger section beside it) and HandleSwivel while
cocking (Side camera). One headless Edge/Chrome, closed with its process tree whatever happens (browser_life.py).
No video. Run from PowerShell with the app server up (``python -m px2_twin.cli serve --port 8795``):

    python px2_twin/web/3d/checks/ui4c_shots.py --url http://127.0.0.1:8795 --prefix after

Writes docs/twin_ui/ui4_c/<prefix>_<shot>.png and prints PX2V.motion() at each shot.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from browser_life import Headless, leftovers  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS, REPO, wait_http  # noqa: E402

PAGE = "/web/3d/ws_v/a/index.html?build=p2_pick&shadows=0"
# name, js giving the sample index (P = payload samples), camera preset
FIRST = "PX2V.S.payload.samples.findIndex((x) => x.phase === '{ph}')"
LAST = "PX2V.S.payload.samples.reduce((j, x, i) => (x.phase === '{ph}' ? i : j), -1)"
LEVER = "PX2V.S.payload.samples.findIndex((x) => (x.poses?.lever?.angle_deg ?? 0) <= {a})"
SHOTS = [
    ("trigger_safe", FIRST.format(ph="trigger_pull") + " - 1", "trigger"),
    ("trigger_fire", FIRST.format(ph="release"), "trigger"),
    ("trigger_release", LAST.format(ph="release"), "trigger"),
    ("swivel_lever_-95", LEVER.format(a=-95), "side"),
    ("swivel_lever_-125", LEVER.format(a=-125), "side"),
    ("swivel_lever_-135", LEVER.format(a=-135), "side"),
    ("swivel_rear_stop", LEVER.format(a=-139.6), "side"),
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8795")
    ap.add_argument("--out", default=str(REPO / "docs" / "twin_ui" / "ui4_c"))
    ap.add_argument("--prefix", default="after")
    ap.add_argument("--only", default=None)
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not exe:
        print("no Edge/Chrome found", file=sys.stderr)
        return 3
    gpu = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]
    wait_http(f"{a.url}/web/3d/ws_v/a/index.html")
    shots = [s for s in SHOTS if not a.only or s[0] in a.only.split(",")]
    with Headless(exe, 1920, 1080, gpu, QUIET_FLAGS, tag="px2u4c_") as hb:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.call("Emulation.setDeviceMetricsOverride", width=1920, height=1080, deviceScaleFactor=1, mobile=False)
        c.goto(f"{a.url}{PAGE}")
        c.wait("document.body && window.PX2V && PX2V.ready && document.body.dataset.wsReady === '1'", 300)
        for name, idx_js, cam in shots:
            i = c.js(f"({idx_js})")
            c.js(f"(PX2V.setSample({i}), true)")
            c.js(f"(PX2V.setCameraPreset('{cam}', 0), true)")
            time.sleep(1.5)
            c.js(f"(PX2V.setSample({i}), PX2V.draw(), true)")
            time.sleep(0.5)
            m = c.js("JSON.stringify(PX2V.motion ? PX2V.motion() : null)")
            status = c.js("document.getElementById('anim-status')?.innerText || ''")
            path = out / f"{a.prefix}_{name}.png"
            c.shot(path)
            print(json.dumps({"shot": name, "i": i, "bytes": path.stat().st_size, "motion": json.loads(m) if m else None, "status": status}))
    left = leftovers("px2u4c_")
    if left:
        print(json.dumps({"warning": "capture browsers still alive", "pids": left}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
