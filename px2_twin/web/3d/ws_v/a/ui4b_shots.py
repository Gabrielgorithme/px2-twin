"""TWIN-UI4-B: before / after screenshots of the workstation look (light, dark, effort colours off, phone), from one
headless Edge/Chrome closed with its process tree whatever happens (checks/browser_life.py). No video.
Run from PowerShell with the app server up (``python -m px2_twin.cli serve --port 8795``):

    python px2_twin/web/3d/ws_v/a/ui4b_shots.py --url http://127.0.0.1:8795 --out docs/twin_ui/ui4_b/after
    python px2_twin/web/3d/ws_v/a/ui4b_shots.py --url http://127.0.0.1:8796 --out docs/twin_ui/ui4_b/before --before

``--before`` points at a server of the code before this task: no theme toggle there, so only light, effort off
(the Inspect drawer's overlay switched off) and phone are taken. Prints each page's ?vacheck result.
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
EFFORT_OFF = "(PX2V.overlays.setEnabled('stress', false), PX2V.setLook('realistic'), true)"
# name, width, height, scale, mobile, extra query (after), js (before), in the before set
SHOTS = [
    ("light", 1920, 1080, 1.0, False, "&theme=light&colour=effort", None, True),
    ("dark", 1920, 1080, 1.0, False, "&theme=dark&colour=effort", None, False),
    ("effort_off", 1920, 1080, 1.0, False, "&theme=light&colour=materials", EFFORT_OFF, True),
    ("effort_off_dark", 1920, 1080, 1.0, False, "&theme=dark&colour=materials", None, False),
    ("phone", 375, 812, 2.0, True, "&theme=light&colour=effort", None, True),
    ("phone_dark", 375, 812, 2.0, True, "&theme=dark&colour=effort", None, False),
    ("phone_effort_off", 375, 812, 2.0, True, "&theme=dark&colour=materials", EFFORT_OFF, True),
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8795")
    ap.add_argument("--out", default=str(REPO / "docs" / "twin_ui" / "ui4_b" / "after"))
    ap.add_argument("--before", action="store_true")
    ap.add_argument("--sample", type=int, default=100)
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
    shots = [s for s in SHOTS if (not a.only or s[0] in a.only.split(",")) and (s[7] or not a.before)]
    rc = 0
    with Headless(exe, 1920, 1080, gpu, QUIET_FLAGS, tag="px2u4b_") as hb:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        for name, w, h, scale, mobile, q, js, _ in shots:
            c.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=scale, mobile=mobile)
            c.goto(f"{a.url}{PAGE}&vacheck=1{'' if a.before else q}")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 300)
            c.wait("document.getElementById('va-check').textContent.length > 0", 120)
            check = json.loads(c.js("document.getElementById('va-check').textContent"))
            c.wait("document.body.dataset.wsDense === '1'", 120)
            c.js(f"(PX2V.setSample({a.sample}), true)")
            if a.before and js:
                c.js(js)
            time.sleep(2.0)
            c.js("PX2V.draw(), true")
            time.sleep(0.4)
            look = json.loads(c.js("JSON.stringify({dark: document.body.classList.contains('va-dark'), effort: PX2V.S.effortOn, look: PX2V.S.look})"))
            path = out / f"{name}.png"
            c.shot(path)
            rc |= 0 if check.get("pass") else 2
            print(json.dumps({"shot": name, "bytes": path.stat().st_size, "look": look, "check_pass": check.get("pass"),
                              "min_text_px": check.get("min_text_px"), "overlaps": check.get("overlaps")}))
    left = leftovers("px2u4b_")
    if left:
        print(json.dumps({"warning": "capture browsers still alive", "pids": left}), file=sys.stderr)
        return 1
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
