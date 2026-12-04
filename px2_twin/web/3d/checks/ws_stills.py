"""TWIN-UI: screenshots of the workstation page from a headless Edge/Chrome (GPU by default), for the design review,
the hero stills and the self-review. Reuses render_checks' browser plumbing (quiet profile, CDP, focus emulation).

    python -m px2_twin.web.3d.checks.ws_stills --url http://127.0.0.1:8792 --out docs/twin_ui \
        --shot a_full:"ws=a"@draw:-1 --shot b_full:"ws=b"@sample:200

A shot is ``name:query@where``: ``query`` is added to ``ws.html?build=p2_pick&``; ``where`` is ``sample:<i>`` (a payload
sample index), ``u:<u>`` or ``phase:<key>:<k>`` (k-th sample of a phase, negative from the end). Optional
``|js:<expression>`` runs after the cursor is placed (camera presets, selections); an optional trailing
``|crop:<css selector>`` saves only that element (TWIN-UI2 before/after pictures of one window). Size: ``--size 1920x1080``.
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


def parse_shot(spec: str) -> dict:
    name, rest = spec.split(":", 1)
    js = None
    crop = None
    if "|crop:" in rest:
        rest, crop = rest.split("|crop:", 1)
    if "|js:" in rest:
        rest, js = rest.split("|js:", 1)
    query, where = (rest.split("@", 1) + [""])[:2]
    return {"name": name, "query": query.strip('"'), "where": where, "js": js, "crop": crop}


def place_js(where: str) -> str:
    if not where:
        return "true"
    kind, _, arg = where.partition(":")
    if kind == "sample":
        return f"(PX2V.setSample({int(arg)}), true)"
    if kind == "u":
        return f"(PX2V.setU({float(arg)}), true)"
    if kind == "phase":
        key, k = arg.split(":")
        return (f"(()=>{{const b=PX2V.S.bands.find(x=>x.key==={json.dumps(key)});const k={int(k)};"
                f"PX2V.setU(PX2V.uOfFrame(PX2V.S.bands,{json.dumps(key)},k<0?b.n+k:k));return true}})()")
    raise ValueError(where)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8792")
    ap.add_argument("--out", default=str(REPO / "docs" / "twin_ui"))
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--scale", type=float, default=1.0, help="device scale factor (2 for crisp stills)")
    ap.add_argument("--backend", default="d3d11", choices=["d3d11", "swiftshader"])
    ap.add_argument("--shot", action="append", required=True)
    ap.add_argument("--settle", type=float, default=1.5)
    a = ap.parse_args(argv)
    W, H = (int(x) for x in a.size.lower().split("x"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not exe:
        print("no Edge/Chrome found", file=sys.stderr)
        return 3
    gpu = (["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if a.backend == "swiftshader"
           else ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"])
    results = []
    # one browser for the whole batch of shots; closed with its process tree whatever happens (browser_life)
    with Headless(exe, W, H, gpu, QUIET_FLAGS, tag="px2ws_") as hb:
        wait_http(f"{a.url}/web/3d/ws.html")
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=a.scale, mobile=False)
        c.keep_visible()
        last_q = None
        for spec in a.shot:
            sh = parse_shot(spec)
            if sh["query"] != last_q:
                c.goto(f"{a.url}/web/3d/ws.html?build=p2_pick&{sh['query']}")
                c.wait("document.body && document.body.dataset.wsReady === '1' && window.PX2V && PX2V.ready", 300)
                c.wait("document.body.dataset.wsDense === '1'", 120)
                last_q = sh["query"]
            c.js(place_js(sh["where"]))
            if sh["js"]:
                c.js(sh["js"])
            time.sleep(a.settle)
            c.js("PX2V.draw(), true")
            path = out / f"{sh['name']}.png"
            if sh["crop"]:  # one element only, at the device scale
                import base64

                r = c.js(f"(()=>{{const b=document.querySelector({json.dumps(sh['crop'])}).getBoundingClientRect();return {{x:b.left,y:b.top,width:b.width,height:b.height}}}})()")
                time.sleep(0.4)
                data = c.call("Page.captureScreenshot", format="png", clip={**r, "scale": 1})["data"]
                path.write_bytes(base64.b64decode(data))
            else:
                c.shot(path)
            errs = c.js("(PX2V.S.consoleErrors||[]).slice(-5)")
            info = c.js("({u: PX2V.S.u, sample: PX2V.sampleIndex()})")
            results.append({"shot": sh["name"], "file": str(path), "bytes": path.stat().st_size, **info, "errors": errs})
            print(json.dumps(results[-1]))
    left = leftovers("px2ws_")
    if left:
        print(json.dumps({"warning": "capture browsers still alive", "pids": left}), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
