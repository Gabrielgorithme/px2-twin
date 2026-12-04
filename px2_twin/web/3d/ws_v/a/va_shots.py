"""TWIN-UI3-A: the three review screenshots of /web/3d/ws_v/a/index.html (desktop, desktop with a section focused,
phone 375 px), from one headless Edge/Chrome closed with its process tree whatever happens (checks/browser_life.py).
Run from PowerShell with the app server up (``python -m px2_twin.cli serve --port 8795``):

    python px2_twin/web/3d/ws_v/a/va_shots.py --url http://127.0.0.1:8795

No video. Writes docs/twin_ui/v_a/{desktop,desktop_focus_trigger,phone}.png and prints each page's ?vacheck result.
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
from render_checks import BROWSERS, QUIET_FLAGS, REPO, wait_http  # noqa: E402

PAGE = "/web/3d/ws_v/a/index.html?build=p2_pick"
# name, width, height, scale, mobile, extra query, cursor sample, js after placing the cursor
SHOTS = [
    ("desktop", 1920, 1080, 1.0, False, "", 100, None),
    ("desktop_focus_trigger", 1920, 1080, 1.0, False, "", 205, "document.querySelector('#w-sec .wt').click(), true"),
    ("phone", 375, 812, 2.0, True, "", 100, None),
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8795")
    ap.add_argument("--out", default=str(REPO / "docs" / "twin_ui" / "v_a"))
    ap.add_argument("--backend", default="d3d11", choices=["d3d11", "swiftshader"])
    ap.add_argument("--only", default=None, help="comma list of shot names")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not exe:
        print("no Edge/Chrome found", file=sys.stderr)
        return 3
    gpu = (["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if a.backend == "swiftshader"
           else ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"])
    wait_http(f"{a.url}/web/3d/ws_v/a/index.html")
    shots = [s for s in SHOTS if not a.only or s[0] in a.only.split(",")]
    with Headless(exe, 1920, 1080, gpu, QUIET_FLAGS, tag="px2va_") as hb:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        for name, w, h, scale, mobile, q, sample, js in shots:
            c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=scale, mobile=mobile)
            c.goto(f"{a.url}{PAGE}&vacheck=1{q}")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 300)
            c.wait("document.getElementById('va-check').textContent.length > 0", 120)
            check = json.loads(c.js("document.getElementById('va-check').textContent"))
            c.wait("document.body.dataset.wsDense === '1'", 120)
            c.js(f"(PX2V.setSample({sample}), true)")
            if js:
                c.js(js)
            time.sleep(2.0)
            c.js("PX2V.draw(), true")
            time.sleep(0.4)
            path = out / f"{name}.png"
            c.shot(path)
            print(json.dumps({"shot": name, "bytes": path.stat().st_size, "check_pass": check.get("pass"), "check": check}))
    left = leftovers("px2va_")
    if left:
        print(json.dumps({"warning": "capture browsers still alive", "pids": left}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
