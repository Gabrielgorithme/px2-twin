"""Headless render checks for the latch layer view (VIS-07).

Starts the local app (uvicorn, the FastAPI server of the 2D app), opens it in headless Edge (or Chrome) through
the DevTools protocol, drives the layer view with real mouse clicks (Layers toggle, solo buttons, show checkboxes,
source select), saves one screenshot per feature under ``docs/show/checks/vis07_*.png`` and writes
``docs/show/checks/vis07_layer_checks.json``. Exit code 0 only if every step passed.

    python px2_twin/web/checks/latch_layers_checks.py [--url http://127.0.0.1:8765] [--out DIR]

Needs websocket-client and Edge or Chrome. The browser profile goes under ``scratch/`` (git-ignored).
"""

from __future__ import annotations

import argparse
import base64
import json
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import websocket  # websocket-client

REPO = Path(__file__).resolve().parents[3]
OUT_DEFAULT = REPO / "docs" / "show" / "checks"
DATA = REPO / "px2_twin" / "web" / "data" / "latch_layers.json"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
W, H = 1600, 1000


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_http(url: str, timeout: float = 90.0) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.3)
    raise TimeoutError(url)


class CDP:
    def __init__(self, ws_url: str):
        self.ws = websocket.create_connection(ws_url, timeout=300, suppress_origin=True)
        self.i = 0

    def call(self, method: str, **params):
        self.i += 1
        my = self.i
        self.ws.send(json.dumps({"id": my, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == my:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def js(self, expr: str):
        r = self.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise RuntimeError(f"JS error: {r['exceptionDetails']}")
        return r["result"].get("value")

    def wait(self, expr: str, timeout: float = 120.0):
        t0 = time.time()
        while time.time() - t0 < timeout:
            v = self.js(expr)
            if v:
                return v
            time.sleep(0.25)
        raise TimeoutError(expr)

    def click(self, x: float, y: float):
        for kind, b, bs in (("mouseMoved", "none", 0), ("mousePressed", "left", 1), ("mouseReleased", "left", 0)):
            self.call("Input.dispatchMouseEvent", type=kind, x=x, y=y, button=b, buttons=bs, clickCount=0 if kind == "mouseMoved" else 1)

    def click_el(self, selector: str):
        r = self.js(f"(()=>{{const e=document.querySelector({json.dumps(selector)});if(!e)return null;e.scrollIntoView({{block:'center'}});"
                    f"const b=e.getBoundingClientRect();return [b.left+b.width/2,b.top+b.height/2];}})()")
        if not r:
            raise RuntimeError(f"element not found: {selector}")
        self.click(*r)
        time.sleep(0.3)

    def shot(self, path: Path):
        time.sleep(0.5)
        path.write_bytes(base64.b64decode(self.call("Page.captureScreenshot", format="png")["data"]))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=None)
    ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
    ap.add_argument("--quick", action="store_true", help="do not wait for the twin run before the last screenshot (pytest)")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    cad, spec = data["views"]["cad"], data["views"]["spec"]

    server = None
    if a.url:
        base = a.url.rstrip("/")
    else:
        port = free_port()
        base = f"http://127.0.0.1:{port}"
        server = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)],
                                  cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not exe:
        print("no Edge/Chrome found", file=sys.stderr)
        return 3
    prof = REPO / "scratch" / "vis07_edge_profile"
    shutil.rmtree(prof, ignore_errors=True)
    prof.mkdir(parents=True, exist_ok=True)
    dport = free_port()
    browser = None
    res: dict = {"base": base, "browser": exe, "window": [W, H], "steps": []}
    ok_all = True
    try:
        wait_http(f"{base}/web/data/latch_layers.json")
        browser = subprocess.Popen([exe, "--headless=new", f"--remote-debugging-port={dport}", f"--user-data-dir={prof}",
                                    "--hide-scrollbars", f"--window-size={W},{H}", "--no-first-run", "about:blank"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wait_http(f"http://127.0.0.1:{dport}/json/version")
        page = next(t for t in json.loads(urllib.request.urlopen(f"http://127.0.0.1:{dport}/json").read()) if t["type"] == "page")
        c = CDP(page["webSocketDebuggerUrl"])
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
        t0 = time.time()

        def step(name, passed, **kw):
            nonlocal ok_all
            ok_all = ok_all and bool(passed)
            res["steps"].append({"step": name, "pass": bool(passed), "t_s": round(time.time() - t0, 1), **kw})
            print(("PASS " if passed else "FAIL ") + name + " " + json.dumps(kw)[:400])

        S = "window.__latchLayers.state"

        # 01 open the app, click the Layers toggle of the latch card (real click), CAD source, every layer
        c.call("Page.navigate", url=f"{base}/")
        c.wait("window.__latchLayers && window.__latchLayers.ready")
        c.click_el('.ll-toggle button[data-m="layers"]')
        c.wait(f"{S} && {S}.drawnSide")
        st = c.js(S)
        zoom = c.js("document.getElementById('cv-latch-xz').closest('.card').classList.contains('ll-zoom')")
        c.shot(a.out / "vis07_01_cad_all_layers.png")
        n = len(cad["layers"])
        step("01 Layers toggle opens the layer view, CAD source, every layer drawn", zoom and st["src"] == "cad" and len(st["drawnSide"]) == n == len(st["drawnStack"])
             and sorted(st["drawnContacts"]) == ["nut-sear", "sear-trigger"], layers=n, drawn=len(st["drawnSide"]), contacts=st["drawnContacts"],
             png="vis07_01_cad_all_layers.png")

        # 02/03 SUP check case: isolate the upper lobe band and the y 0 band of TriggerLeft, then TriggerRight
        for k, (lid, zmin) in enumerate([("TriggerLeft-1#band1", -17.67), ("TriggerLeft-1#band0", -42.94),
                                         ("TriggerRight-1#band1", -17.67), ("TriggerRight-1#band0", -42.94)]):
            c.click_el(f'tr[data-id="{lid}"] button[data-act="solo"]')
            st = c.js(S)
            lay = next(l for l in cad["layers"] if l["id"] == lid)
            png = f"vis07_{2 + k:02d}_solo_{lid.replace('#', '_')}.png"
            c.shot(a.out / png)
            step(f"{2 + k:02d} solo {lid}", st["solo"] == lid and st["drawnSide"] == [lid] and st["drawnStack"] == [lid] and abs(lay["extent"]["z"][0] - zmin) < 0.01,
                 y=[lay["y_from"], lay["y_to"]], z_min=lay["extent"]["z"][0], expected_z_min=zmin, png=png)
        c.click_el(f'tr[data-id="TriggerRight-1#band0"] button[data-act="solo"]')   # back to all

        # 06 hide the sear with its checkbox: the sear is not drawn and neither are its two contacts
        c.click_el('tr[data-id="Sear-1#band0"] input[data-act="vis"]')
        st = c.js(S)
        c.shot(a.out / "vis07_06_cad_sear_hidden.png")
        step("06 hide Sear-1 (checkbox): not drawn, its contacts gone", "Sear-1#band0" not in st["drawnSide"] and st["drawnContacts"] == [] and len(st["drawnSide"]) == n - 1,
             hidden=st["hidden"], contacts=st["drawnContacts"], png="vis07_06_cad_sear_hidden.png")
        c.click_el('tr[data-id="Sear-1#band0"] input[data-act="vis"]')

        # 07 every y face (dashed) on the trigger halves only: hide everything else
        for l in cad["layers"]:
            if not l["part"].startswith("Trigger"):
                c.js(f"window.__latchLayers.hide({json.dumps(l['id'])})")
        c.click_el('[data-ctl="faces"]')
        c.click_el('tr[data-id="TriggerLeft-1#band0"]')   # select: drawn with a heavy outline
        st = c.js(S)
        c.shot(a.out / "vis07_07_trigger_halves_faces.png")
        trig_ids = sorted(l["id"] for l in cad["layers"] if l["part"].startswith("Trigger"))
        step("07 trigger halves only, every y face dashed, y0 band selected", sorted(st["drawnSide"]) == trig_ids and st["sel"] == "TriggerLeft-1#band0",
             drawn=st["drawnSide"], faces_of_trigger=sum(1 for f in cad["faces"] if f["part"].startswith("Trigger")), png="vis07_07_trigger_halves_faces.png")
        c.click_el('[data-ctl="faces"]')

        # 08 v3 spec source through the select: sear centre plate, two cheeks, dowels, inserts
        c.js("(()=>{const s=document.querySelector('[data-ctl=\"src\"]');s.value='spec';s.dispatchEvent(new Event('change'));})()")
        st = c.js(S)
        c.shot(a.out / "vis07_08_spec_all_layers.png")
        sm = {"-".join(x["groups"]): x for x in spec["contact_summary"]}
        step("08 v3 spec: every layer, nut-sear on the catch insert x nose dowel, sear-trigger on the tail dowel x blade insert",
             st["src"] == "spec" and len(st["drawnSide"]) == len(spec["layers"]) and sorted(st["drawnContacts"]) == ["nut-sear", "sear-trigger"]
             and sm["nut-sear"]["carried_by"] == [["nut#insert", "sear#nose"]] and sm["sear-trigger"]["carried_by"] == [["sear#tail", "trig#insert"]],
             layers=len(spec["layers"]), contacts={k: [v["carried_by"], v["y_width_mm"]] for k, v in sm.items()}, png="vis07_08_spec_all_layers.png")

        # 09 spec sear stack alone (+ nut): hide the trigger and the pivot pins
        for l in spec["layers"]:
            if l["group"] == "trigger" or l["kind"] == "pin":
                c.click_el(f'tr[data-id="{l["id"]}"] input[data-act="vis"]')
        st = c.js(S)
        c.shot(a.out / "vis07_09_spec_sear_and_nut.png")
        want = sorted(l["id"] for l in spec["layers"] if l["group"] in ("nut", "sear"))
        step("09 spec: trigger and pins hidden; nut, sear centre plate, cheeks and dowels remain", sorted(st["drawnSide"]) == want, drawn=st["drawnSide"],
             png="vis07_09_spec_sear_and_nut.png")

        # 10 back to Motion: the card leaves the zoom, the latch simulation canvas is shown again
        c.click_el('.ll-toggle button[data-m="motion"]')
        zoom = c.js("document.getElementById('cv-latch-xz').closest('.card').classList.contains('ll-zoom')")
        vis_cv = c.js("getComputedStyle(document.getElementById('cv-latch-xz')).display")
        if not a.quick:
            c.wait("!/Running|Loading/.test(document.getElementById('status-badge').textContent)", timeout=600)
        c.shot(a.out / "vis07_10_motion_mode_2d_app.png")
        step("10 Motion toggle restores the 2D latch panel and the other panels", (not zoom) and vis_cv == "block",
             status=c.js("document.getElementById('status-badge').textContent"), png="vis07_10_motion_mode_2d_app.png")
    except Exception as e:  # noqa: BLE001
        ok_all = False
        res["error"] = repr(e)
        print("ERROR", repr(e))
    finally:
        if browser:
            browser.kill()
        if server:
            server.kill()
    res["all_pass"] = ok_all
    (a.out / "vis07_layer_checks.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
