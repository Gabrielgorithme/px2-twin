"""TWIN-UI4-A: before / after pictures of the workstation's section content (items 2-5 of run2/specs/TWIN-UI4.md),
from one headless Edge/Chrome closed with its process tree whatever happens (browser_life.Headless). No video.
Run from PowerShell with the app server up (``python -m px2_twin.cli serve --port 8795``):

    python px2_twin/web/3d/checks/ui4a_shots.py --url http://127.0.0.1:8795 --tag after

Each shot opens "/" (the front page: variation A on p2_pick since TWIN-UI4-A; before it, ws_v/a directly), places
the cursor on one payload sample, focuses one panel (a click on its title, as a user does) and saves that panel.
Writes docs/twin_ui/ui4_a/<tag>_<name>.png.
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from browser_life import Headless, leftovers  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS, REPO, wait_http  # noqa: E402

# name, panel id to focus and save, payload sample, extra js after the focus
SHOTS = [
    ("item2_trigger_closing", "w-sec", 108, None),
    ("item3_cam_latch_overtravel", "w-cam", 115, None),
    ("item4_cam_outline", "w-cam", 60, None),
    ("item5_top_view", "w-pins", 100, None),
    ("item5_pin_loads", "w-pins", 100, "(document.querySelector('#ws-m-pins .va-swap') || {click(){}}).click(), true"),
    ("desktop", None, 100, None),
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8795")
    ap.add_argument("--tag", default="after", choices=["before", "after"])
    ap.add_argument("--only", default=None, help="comma list of shot names")
    ap.add_argument("--out", default=str(REPO / "docs" / "twin_ui" / "ui4_a"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not exe:
        print("no Edge/Chrome found", file=sys.stderr)
        return 3
    page = "/web/3d/ws_v/a/index.html?build=p2_pick" if a.tag == "before" else "/"
    wait_http(f"{a.url}/web/3d/ws_v/a/index.html")
    shots = [s for s in SHOTS if not a.only or s[0] in a.only.split(",")]
    gpu = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]
    with Headless(exe, 1920, 1080, gpu, QUIET_FLAGS, tag="px2u4a_") as hb:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.call("Emulation.setDeviceMetricsOverride", width=1920, height=1080, deviceScaleFactor=1, mobile=False)
        for name, panel, sample, js in shots:
            c.goto(f"{a.url}{page}")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 300)
            c.wait("document.body.dataset.wsDense === '1'", 120)
            c.js(f"(PX2V.setSample({sample}), true)")
            if panel:
                c.js(f"document.querySelector('#{panel} .wt').click(), true")
            time.sleep(1.5)
            if js:
                c.js(js)
                time.sleep(0.6)
            c.js("PX2V.draw(), true")
            time.sleep(0.5)
            path = out / f"{a.tag}_{name}.png"
            if panel:
                r = json.loads(c.js(f"JSON.stringify(document.getElementById('{panel}').getBoundingClientRect())"))
                clip = {"x": r["x"], "y": r["y"], "width": r["width"], "height": r["height"], "scale": 1}
                data = c.call("Page.captureScreenshot", format="png", clip=clip)["data"]
                path.write_bytes(base64.b64decode(data))
            else:
                c.shot(path)
            loc = c.js("location.pathname + location.search")
            print(json.dumps({"shot": name, "sample": sample, "page": loc, "bytes": path.stat().st_size}))
    left = leftovers("px2u4a_")
    if left:
        print(json.dumps({"warning": "capture browsers still alive", "pids": left}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
