"""Not in the merge suite (run by hand). PERF-5 break trials: each trial serves ONE deliberately broken JS file to the browser (CDP Fetch interception,
nothing on disk changes), runs the desktop perf harness, and feeds the result to test_perf._assert_report.
The gate must fail with a message naming the counter. Usage: python scratch/break_trials.py <base_url> <trial>...
"""
from __future__ import annotations

import base64
import json
import os
import sys
import time
import traceback
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
V3D = REPO / "px2_twin" / "web" / "3d"
sys.path.insert(0, str(V3D))
sys.path.insert(0, str(V3D / "checks"))
import test_perf  # noqa: E402
from browser_life import Headless  # noqa: E402
from headless_dump import alive, kill_profile  # noqa: E402
from render_checks import CDP, QUIET_FLAGS  # noqa: E402

TRIALS = {
    "hook_double": ("viewer.js", "refreshEffort({ hooks: !!S._legacyDoubleHook })", "refreshEffort({ hooks: true })"),
    "fe_upload": ("fe_stress.js", "      m.userData.fieldId = sum.id;\n",
                  "      m.userData.fieldId = sum.id;\n      { const _a = p.mesh?.geometry?.attributes?.position; if (_a) _a.needsUpdate = true; }\n"),
    "overlay_alloc": ("overlays.js", "        g.updateMatrixWorld(true);\n",
                      "        for (let _k = 0; _k < 10; _k++) g.add(new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial()));\n        g.updateMatrixWorld(true);\n"),
    "hidden_panel": ("viewer.js", '  perf.time("setU.renderLegend", () => renderLegend());\n',
                     '  perf.time("setU.renderLegend", () => renderLegend());\n  document.getElementById("tree")?.setAttribute("data-u", String(Math.random()));\n'),
    "contour_sig": ("ws/workstation.js", "|${!!sum?.stale}|${BANDS}`;", "|${!!sum?.stale}|${BANDS}|${fe.lastPaintMs}`;"),
    "orbit_shadow": ("viewer.js", "function drawNow() {\n  drawQueued = false;\n", "function drawNow() {\n  drawQueued = false;\n  shadowDirty();\n"),
    "fe_programs": ("fe_stress.js", "m.customProgramCacheKey = () => `px2-fe-${mode}`;", "m.customProgramCacheKey = () => `px2-fe-${mode}-${m.uuid}`;"),
    "draw_calls": ("viewer.js", "const scene = new THREE.Scene();\n",
                   "const scene = new THREE.Scene();\nfor (let _k = 0; _k < 30; _k++) { const _m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial()); _m.frustumCulled = false; scene.add(_m); }\n"),
}


class FetchCDP(CDP):
    """CDP that answers Fetch.requestPaused events (patched file body) while waiting for its own replies."""

    def __init__(self, ws_url, url_suffix, body):
        super().__init__(ws_url)
        self.url_suffix = url_suffix
        self.body = body
        self.served = 0

    def call(self, method, **params):
        self.i += 1
        my = self.i
        self.ws.send(json.dumps({"id": my, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("method") == "Fetch.requestPaused":
                self._paused(msg["params"])
                continue
            if msg.get("id") == my:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def _send(self, method, **params):
        self.i += 1
        self.ws.send(json.dumps({"id": self.i, "method": method, "params": params}))

    def _paused(self, p):
        url = p["request"]["url"].split("?")[0]
        if url.endswith(self.url_suffix):
            self.served += 1
            self._send("Fetch.fulfillRequest", requestId=p["requestId"], responseCode=200,
                       responseHeaders=[{"name": "Content-Type", "value": "text/javascript; charset=utf-8"},
                                        {"name": "Cache-Control", "value": "no-store"}],
                       body=base64.b64encode(self.body.encode("utf-8")).decode("ascii"))
        else:
            self._send("Fetch.continueRequest", requestId=p["requestId"])


def run_trial(base, name):
    rel, old, new = TRIALS[name]
    src = (V3D / rel).read_text(encoding="utf-8")
    assert src.count(old) == 1, f"{name}: patch anchor found {src.count(old)} times in {rel}"
    body = src.replace(old, new)
    gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server"]
    hb = Headless(test_perf.BROWSER, 1600, 1000, gpu, QUIET_FLAGS, tag="px2brk_")
    out = {"trial": name, "file": rel}
    t0 = time.time()
    try:
        hb.page()  # waits for the browser
        t = next(t for t in json.loads(__import__("urllib.request").request.urlopen(f"http://127.0.0.1:{hb.port}/json").read())
                 if t["type"] == "page")
        c = FetchCDP(t["webSocketDebuggerUrl"], "/web/3d/" + rel, body)
        c.call("Fetch.enable", patterns=[{"urlPattern": f"*/web/3d/{rel}*", "requestStage": "Request"}])
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.call("Page.navigate", url=f"{base}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=1")
        c.wait("document.getElementById('va-perf-check') && document.getElementById('va-perf-check').textContent.length > 0", 900)
        res = json.loads(c.js("document.getElementById('va-perf-check').textContent"))
        out["served_patched"] = c.served
        (REPO / "scratch" / f"brk_{name}.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
        try:
            test_perf._assert_report(res, test_perf._load_limits(), f"BREAK:{name}")
            out["gate"] = "PASSED (gate did not catch it)"
        except AssertionError as e:
            out["gate"] = "FAILED"
            out["message"] = str(e)[:400] or traceback.format_exc(limit=1)[-400:]
    except Exception as e:  # harness error
        out["error"] = repr(e)[:400]
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
        out["browser_left"] = len(alive(hb.prof))
        out["minutes"] = round((time.time() - t0) / 60, 1)
    return out




class MultiFetchCDP(FetchCDP):
    def __init__(self, ws_url, bodies):
        CDP.__init__(self, ws_url)
        self.bodies = bodies  # "/web/3d/<rel>" -> body
        self.served = 0

    def _paused(self, p):
        url = p["request"]["url"].split("?")[0]
        hit = next((k for k in self.bodies if url.endswith(k)), None)
        if hit:
            self.served += 1
            self._send("Fetch.fulfillRequest", requestId=p["requestId"], responseCode=200,
                       responseHeaders=[{"name": "Content-Type", "value": "text/javascript; charset=utf-8"},
                                        {"name": "Cache-Control", "value": "no-store"}],
                       body=base64.b64encode(self.bodies[hit].encode("utf-8")).decode("ascii"))
        else:
            self._send("Fetch.continueRequest", requestId=p["requestId"])


def run_combined(base):
    bodies = {}
    for name, (rel, old, new) in TRIALS.items():
        key = "/web/3d/" + rel
        src = bodies.get(key) or (V3D / rel).read_text(encoding="utf-8")
        assert src.count(old) == 1, (name, src.count(old))
        bodies[key] = src.replace(old, new)
    gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server"]
    hb = Headless(test_perf.BROWSER, 1600, 1000, gpu, QUIET_FLAGS, tag="px2brk_")
    t0 = time.time()
    try:
        hb.page()
        import urllib.request
        t = next(t for t in json.loads(urllib.request.urlopen(f"http://127.0.0.1:{hb.port}/json").read()) if t["type"] == "page")
        c = MultiFetchCDP(t["webSocketDebuggerUrl"], bodies)
        c.call("Fetch.enable", patterns=[{"urlPattern": f"*{k}*", "requestStage": "Request"} for k in bodies])
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.call("Page.navigate", url=f"{base}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=1")
        c.wait("document.getElementById('va-perf-check') && document.getElementById('va-perf-check').textContent.length > 0", 1500)
        res = json.loads(c.js("document.getElementById('va-perf-check').textContent"))
        print(json.dumps({"served_patched": c.served, "files": sorted(bodies), "minutes": round((time.time() - t0) / 60, 1)}), flush=True)
        (REPO / "scratch" / "brk_combined.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
        print(json.dumps({"browser_left": len(alive(hb.prof))}), flush=True)


if __name__ == "__main__":
    if sys.argv[2] == "combined":
        run_combined(sys.argv[1])
    else:
        for nm in sys.argv[2:]:
            print(json.dumps(run_trial(sys.argv[1], nm)), flush=True)
