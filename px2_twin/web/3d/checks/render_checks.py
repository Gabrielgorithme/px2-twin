"""Headless render checks for the 3D viewer (VIS-01; step 14: TWIN-7, the parts move; step 15: TWIN-9, shot mode;
step 16: TWIN-10, effort colours and the complete force arrows; step 17: TWIN-11, camera presets, follow the bolt,
first load, plain-words errors, phone layout, frame time).

Starts the local app (uvicorn, the same FastAPI server the 2D app uses), opens it in headless
Microsoft Edge (or Chrome) through the DevTools protocol, drives it with real mouse events
(clicks on buttons, drag to orbit, click on a part), saves one screenshot per feature under
``docs/show/checks/`` and writes ``docs/show/checks/render_checks.json`` with what each step
measured. Exit code 0 only if every step passed.

    python px2_twin/web/3d/checks/render_checks.py [--url http://127.0.0.1:8765] [--out DIR] [--only 14] [--size 390x844]

``--size 390x844`` (TWIN-11) runs the same steps on a phone-sized page: mobile emulation, touch, device pixel ratio
3 (the viewer caps it at 2); clicks on controls inside a closed drawer open that drawer first, as a user would.

Needs: websocket-client (pip), Edge or Chrome installed. WebGL runs on SwiftShader (CPU) by
default; ``--backend d3d11`` uses the PC's GPU.

Why the browser is started with ``QUIET_FLAGS`` (measured on Winder, 2026-12-01). A headless
Edge with a new profile signs in with the Windows account, and 10 to 25 s after start it opens
tabs of its own (``edge://sync-confirmation-dialog/``, then the sign-in page of a synced
extension). The viewer's tab is then in the background: ``document.visibilityState`` is
``hidden``, no animation frame is produced, and every ``Input.dispatchMouseEvent`` of type
mouseMoved returns after exactly 5.0 s (a 12-move drag: 65.2 s) while the page sits idle. That
was the "timeout under load" of the earlier runs; load had nothing to do with it. With sync,
implicit sign-in and extensions off, the browser keeps its single tab (checked for 100 s). As
a second guard the harness turns on CDP focus emulation and records, at every step, the page's
visibility and the number of tabs: a step taken on a hidden page fails, whatever it measured.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import websocket  # websocket-client

REPO = Path(__file__).resolve().parents[4]
OUT_DEFAULT = REPO / "docs" / "show" / "checks"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
WIN_W, WIN_H = 1600, 1000
# No account sign-in, no sync, no extensions: nothing but our tab (see the module docstring).
QUIET_FLAGS = ["--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
               "--no-default-browser-check"]


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_http(url: str, timeout: float = 60.0) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.3)
    raise TimeoutError(url)


def post_json(url: str, body: dict, timeout: float = 300.0) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def cpu_load() -> int | None:
    """System CPU load in percent (recorded with the result, so a run says under which load it was taken)."""
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor | Measure-Object LoadPercentage -Average).Average"],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return int(float(out))
    except Exception:
        return None


class CDP:
    def __init__(self, ws_url: str):
        self.ws = websocket.create_connection(ws_url, timeout=600, suppress_origin=True)  # transport only: software WebGL on a loaded PC
        self.i = 0
        self.focus_emulation = False

    def keep_visible(self):
        """Keep the headless page visible and focused (see the module docstring)."""
        try:
            self.call("Emulation.setFocusEmulationEnabled", enabled=True)
            self.focus_emulation = True
        except Exception:
            self.focus_emulation = False

    def visibility(self) -> str:
        return self.js("document.visibilityState")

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

    def js(self, expr: str, await_promise: bool = True):
        r = self.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=await_promise)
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

    def mouse(self, kind: str, x: float, y: float, buttons: int = 0, button: str = "none"):
        self.call("Input.dispatchMouseEvent", type=kind, x=x, y=y, button=button, buttons=buttons, clickCount=1 if kind != "mouseMoved" else 0)

    def click(self, x: float, y: float):
        self.mouse("mouseMoved", x, y)
        self.mouse("mousePressed", x, y, 1, "left")
        self.mouse("mouseReleased", x, y, 0, "left")

    def drag(self, x0: float, y0: float, x1: float, y1: float, steps: int = 12):
        self.mouse("mouseMoved", x0, y0)
        self.mouse("mousePressed", x0, y0, 1, "left")
        for k in range(1, steps + 1):
            f = k / steps
            self.mouse("mouseMoved", x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 1, "left")
        self.mouse("mouseReleased", x1, y1, 0, "left")

    def click_el(self, selector: str):
        # TWIN-11: on a phone-sized page a control may sit in a closed drawer or in a header that scrolls
        # sideways: open the drawer with its button and scroll the control into view first, as a user would.
        drawer = self.js(f"""(()=>{{const e=document.querySelector({json.dumps(selector)});if(!e)return null;
            const a=e.closest('aside.left,aside.right');if(!a||innerWidth>767)return null;
            const side=a.classList.contains('left')?'left':'right';return document.body.classList.contains('open-'+side)?null:side}})()""")
        if drawer:
            self.click_el(f"#btn-{drawer}")
            time.sleep(0.35)
        # page coordinates to screen coordinates: a page without a viewport tag (the main app) is shown zoomed out
        # on a phone (visualViewport.scale < 1); on a desktop the scale is 1 and nothing changes
        r = self.js(f"(()=>{{const e=document.querySelector({json.dumps(selector)});if(!e)return null;e.scrollIntoView({{block:'nearest',inline:'nearest'}});const b=e.getBoundingClientRect();const v=window.visualViewport||{{scale:1,offsetLeft:0,offsetTop:0}};return [(b.left+b.width/2-v.offsetLeft)*v.scale,(b.top+b.height/2-v.offsetTop)*v.scale];}})()")
        if not r:
            raise RuntimeError(f"element not found: {selector}")
        self.click(*r)
        if drawer:  # close it again (the scrim), so the next step sees the view
            self.js("document.getElementById('scrim').click()")
            time.sleep(0.3)

    def tap(self, x: float, y: float):
        self.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x, "y": y}])
        self.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])

    def touch_drag(self, x0: float, y0: float, x1: float, y1: float, steps: int = 12):
        self.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x0, "y": y0}])
        for k in range(1, steps + 1):
            f = k / steps
            self.call("Input.dispatchTouchEvent", type="touchMove", touchPoints=[{"x": x0 + (x1 - x0) * f, "y": y0 + (y1 - y0) * f}])
        self.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])

    def shot(self, path: Path, scale: float | None = None):
        time.sleep(0.4)
        if scale:  # a phone screen (3x) saved at a smaller scale, so each file stays well under 1 MB
            m = self.call("Page.getLayoutMetrics")["cssVisualViewport"]
            data = self.call("Page.captureScreenshot", format="png", clip={"x": 0, "y": 0, "width": m["clientWidth"], "height": m["clientHeight"], "scale": scale})["data"]
        else:
            data = self.call("Page.captureScreenshot", format="png")["data"]
        path.write_bytes(base64.b64decode(data))

    def goto(self, url: str):
        self.call("Page.navigate", url=url)
        time.sleep(0.5)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=None, help="use a running app instead of starting one")
    ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
    ap.add_argument("--lite", action="store_true",
                    help="cheaper rendering for a loaded PC: 1280x800 window and ?aa=0 (no MSAA); pass criteria unchanged")
    ap.add_argument("--backend", choices=("swiftshader", "d3d11"), default="swiftshader",
                    help="WebGL backend: swiftshader = CPU rasteriser (default), d3d11 = the PC's GPU")
    ap.add_argument("--only", default=None,
                    help="comma-separated step numbers to run (e.g. 14); results go to render_checks_<steps>.json")
    ap.add_argument("--size", default=None, help="WxH of the page, e.g. 390x844 (phone: mobile emulation, touch, 3x screen)")
    ap.add_argument("--shots17", type=Path, default=None, help="where step 17 saves its screenshots (default --out)")
    a = ap.parse_args(argv)
    only = {int(x) for x in a.only.split(",")} if a.only else None

    def want(k: int) -> bool:
        return only is None or k in only
    W, H = (1280, 800) if a.lite else (WIN_W, WIN_H)
    if a.size:
        W, H = (int(v) for v in a.size.lower().split("x"))
    phone = W < 768
    a.out.mkdir(parents=True, exist_ok=True)
    t_run = time.time()

    server = None
    if a.url:
        base = a.url.rstrip("/")
    else:
        port = free_port()
        base = f"http://127.0.0.1:{port}"
        server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)],
            cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    browser_exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser_exe:
        print("no Edge/Chrome found", file=sys.stderr)
        return 3
    # Throw-away browser profile, inside the repository's git-ignored scratch/ (not in %TEMP%).
    (REPO / "scratch").mkdir(exist_ok=True)
    prof = tempfile.mkdtemp(prefix="px2v_", dir=str(REPO / "scratch"))
    dport = free_port()
    browser = None
    from browser_lock import browser_lock  # BROWSER-LOCK: one browser at a time machine-wide (checks/browser_lock.py)
    blk = browser_lock("render_checks")
    results: dict = {"base": base, "browser": browser_exe, "window": [W, H], "phone": phone, "lite": a.lite, "backend": a.backend,
                     "cpu_load_pct_start": cpu_load(), "steps": []}
    ok_all = True
    try:
        wait_http(f"{base}/web/3d/index.html")
        results["browser_lock_waited_s"] = round(blk.acquire().waited_s, 1)
        browser = subprocess.Popen(
            [browser_exe, "--headless=new", f"--remote-debugging-port={dport}", f"--user-data-dir={prof}",
             *(["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if a.backend == "swiftshader"
               else ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"]), "--hide-scrollbars",
             *QUIET_FLAGS, f"--window-size={W},{H}", "--no-first-run", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        wait_http(f"http://127.0.0.1:{dport}/json/version")
        targets = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{dport}/json").read())
        page = next(t for t in targets if t["type"] == "page")
        c = CDP(page["webSocketDebuggerUrl"])
        c.call("Page.enable")
        c.call("Runtime.enable")
        if phone:  # TWIN-11: a phone (390 x 844 CSS px at 3x), touch screen
            c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=3, mobile=True)
            c.call("Emulation.setTouchEmulationEnabled", enabled=True, maxTouchPoints=5)
        else:
            c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
        c.keep_visible()
        results["focus_emulation"] = c.focus_emulation

        t_start = time.time()

        def step(name: str, passed: bool, **data):
            nonlocal ok_all
            vis = c.visibility()
            tabs = sum(1 for t in json.loads(urllib.request.urlopen(f"http://127.0.0.1:{dport}/json").read())
                       if t["type"] == "page")
            passed = bool(passed) and vis == "visible"  # nothing measured on a hidden page counts
            ok_all = ok_all and bool(passed)
            rec = {"step": name, "pass": bool(passed), "t_s": round(time.time() - t_start, 1), "page": vis,
                   "tabs": tabs, **data}
            results["steps"].append(rec)
            print(("PASS " if passed else "FAIL ") + name + " " + json.dumps(data)[:300])

        def load(q: str):
            if a.lite:
                q = q + ("&" if q else "?") + "aa=0"
            c.goto(f"{base}/web/3d/index.html{q}")
            c.wait("document.body && document.body.dataset.ready")
            st = c.js("document.body.dataset.ready")
            if st != "1":
                raise RuntimeError(f"viewer failed to load: {c.js('document.getElementById(\"notes\").innerText')}")
            time.sleep(0.6)

        if want(1) or want(2) or want(3) or want(4):
            # 1. part tree loads, default realistic look, iso view
            load("")
            n_tree = c.js("document.querySelectorAll('#tree li').length")
            n_man = c.js("PX2V.S.manifest.n_parts")
            c.shot(a.out / "01_part_tree_realistic.png")
            step("01 part tree loads (realistic look)", n_tree == n_man == 191, tree_items=n_tree, manifest_parts=n_man,
                 look=c.js("PX2V.S.look"), png="01_part_tree_realistic.png")

        if want(2):
            # 2. orbit with a real mouse drag
            cam0 = c.js("PX2V.camera.position.toArray()")
            view = c.js("(()=>{const b=document.getElementById('view').getBoundingClientRect();return [b.left,b.top,b.width,b.height]})()")
            cx, cy = view[0] + view[2] * 0.5, view[1] + view[3] * 0.5
            c.drag(cx, cy, cx + 260, cy - 90)
            cam1 = c.js("PX2V.camera.position.toArray()")
            moved = sum((p - q) ** 2 for p, q in zip(cam0, cam1)) ** 0.5
            tgt_dist0 = c.js("PX2V.camera.position.distanceTo(PX2V.controls.target)")
            c.shot(a.out / "02_orbit_drag.png")
            step("02 orbit by mouse drag", moved > 50, camera_before=[round(v, 1) for v in cam0],
                 camera_after=[round(v, 1) for v in cam1], moved_mm=round(moved, 1),
                 orbit_radius_mm=round(tgt_dist0, 1), png="02_orbit_drag.png")

        if want(3):
            # 3. select a part by clicking it in the view (find a pixel the raycaster maps to it)
            target = "LeftCam#1"
            c.js("PX2V.setView('iso')")
            pix = c.js(f"""(()=>{{const r=document.getElementById('view').getBoundingClientRect();
                for(const st of [24,6])for(let y=r.top+10;y<r.bottom-10;y+=st)for(let x=r.left+10;x<r.right-10;x+=st)
                  if(PX2V.pickAt(x,y)==={json.dumps(target)}&&!(PX2V.pickForceAt&&PX2V.pickForceAt(x,y)))return [x,y]; return null;}})()""")  # coarse grid first: picks are slow in software WebGL; a pixel under a force arrow pins the arrow (TWIN-2), not the part
            c.js("PX2V.select(null)")
            c.click(*pix)
            time.sleep(0.3)
            sel = c.js("PX2V.S.selected")
            info = c.js("document.querySelector('#part-info .pi-name')?.innerText")
            tree_sel = c.js("document.querySelector('#tree li.sel')?.dataset.node")
            c.shot(a.out / "03_select_by_click.png")
            step("03 select part by mouse click in view", sel == target and info == target and tree_sel == target,
                 clicked_px=[round(v) for v in pix], selected=sel, info_panel=info, tree_highlight=tree_sel,
                 png="03_select_by_click.png")

        if want(4):
            # 4. look switch: click the Engineering button
            mat_r = c.js(f"PX2V.S.byNode['RiserLeft#1'].mesh.material.type")
            c.click_el("[data-look=engineering]")
            time.sleep(0.3)
            mat_e = c.js(f"PX2V.S.byNode['RiserLeft#1'].mesh.material.type")
            edges = c.js("PX2V.S.parts.filter(p=>p.edges&&p.edges.visible).length")
            bg = c.js("document.body.dataset.look")
            c.shot(a.out / "04_look_engineering.png")
            step("04 look switch realistic -> engineering (button click)", mat_r != mat_e and edges > 0 and bg == "engineering",
                 realistic_material=mat_r, engineering_material=mat_e, parts_with_edges=edges, png="04_look_engineering.png")
            c.click_el("[data-look=realistic]")
            time.sleep(0.3)
            back = c.js(f"PX2V.S.byNode['RiserLeft#1'].mesh.material.type")
            step("04b look switch back to realistic", back == mat_r, material=back)

        if want(5):
            # 5. timeline: click the Trigger pull band, then contacts + forces overlays on, zoom on the latch
            # these steps compare the draft reader's frames with /api/run's raw sim samples: the page is loaded with
            # contract=draft (README "Checks"); contract v1 is checked against its payload in step 10's self-test.
            load("?contract=draft&look=engineering&view=side&zoom=NutV2%231&pad=35&hide=A.%20Arm,SliderBody_MidPlateV2,SliderBody_OutPlateV2,MirrorSliderBody_MidPlateV2,MirrorSliderBody_OutPlateV2,SliderBody_MidPlate2,IgliCoating,HandleLeft,TriggerLeft,PlateSliderV3,2x2%20Oblong%20Slider,2x1%20Oblong%20Slider,2x1%20Oblong%20Slider%20Trimmed,3x27%20Dowel,M3x35-23")
            c.click_el("#tl-bands .band[data-phase=trigger_pull]")
            time.sleep(0.3)
            for k in ("contacts", "forces", "simlines"):
                if not c.js(f"PX2V.overlays.state['{k}'].enabled"):
                    c.click_el(f"#overlay-toggles input[data-overlay={k}]")
                    time.sleep(0.2)
            fr = c.js("(()=>{const f=PX2V.S.cur.frame;return {phase:f.phase,sim:f.sim,sample:f.sample,N_ns:f.scalars.N_nut_sear_N.v,contacts:f.contacts.length,forces:f.forces.length}})()")
            run_ns = c.js(f"PX2V.S.run.sims.latch_contact.frames[{fr['sample']}].N_ns_N")
            # contact labels plus force arrows drawn: since TWIN-2 a force's label shows only on hover or pin
            n_labels = c.js("document.querySelectorAll('.ov-label.contact').length + PX2V.overlays.groups.forces.children.filter(o=>o.userData.forceKey).length")
            readout = c.js("document.getElementById('tl-readout').innerText")
            c.shot(a.out / "05_timeline_trigger_pull_contacts_forces.png")
            step("05 timeline band click -> trigger pull frame; contact + force overlays", fr["phase"] == "trigger_pull"
                 and fr["N_ns"] == run_ns and fr["contacts"] == 2 and n_labels >= 4 and "not validated" in readout
                 and "not audited" in readout,
                 frame=fr, run_N_ns_N=run_ns, overlay_labels=n_labels, png="05_timeline_trigger_pull_contacts_forces.png")

        if want(6) or want(7) or want(8):
            # 6. scrub with the slider (real drag) inside the Draw band; simulated limb and string lines
            load("?contract=draft&look=engineering&view=top&ov=frame,forces,simlines,checks,provenance")
            band = c.js("(()=>{const b=document.querySelector('#tl-bands .band[data-phase=draw]').getBoundingClientRect();return [b.left,b.right]})()")
            sl = c.js("(()=>{const b=document.getElementById('tl-slider').getBoundingClientRect();return [b.left,b.right,b.top+b.height/2]})()")
            x0 = band[0] + 3
            x1 = band[0] + 0.95 * (band[1] - band[0])
            c.drag(x0, sl[2], x1, sl[2], steps=20)
            time.sleep(0.3)
            fr = c.js("(()=>{const f=PX2V.S.cur.frame;return {phase:f.phase,sim:f.sim,sample:f.sample,draw_mm:f.scalars.draw_mm.v,hook_N:f.scalars.hook_N.v,lines:Object.keys(f.polylines).length}})()")
            run_pt = c.js(f"(()=>{{const p=PX2V.S.run.sims.draw_force.points[{fr['sample']}];return [p.draw_mm,p.hook_N]}})()")
            c.shot(a.out / "06_scrub_draw_simulated_lines.png")
            step("06 slider drag scrubs the Draw phase; values are the raw draw_force sample", fr["phase"] == "draw"
                 and [fr["draw_mm"], fr["hook_N"]] == run_pt and fr["lines"] >= 4, frame=fr, run_sample=run_pt,
                 png="06_scrub_draw_simulated_lines.png")

        if want(7) or want(8):
            # 7. overlay framework: toggles off, unavailable overlay shows its reason
            c.click_el("#overlay-toggles input[data-overlay=provenance]")
            c.click_el("#overlay-toggles input[data-overlay=checks]")
            time.sleep(0.3)
            prov_vis = c.js("[...document.querySelectorAll('.prov')].some(e=>e.offsetParent!==null)")
            chk_hidden = c.js("document.getElementById('checks-panel').hidden")
            stress_na = c.js("document.querySelector('#overlay-toggles input[data-overlay=stress]').closest('label').classList.contains('na')")
            toggles = c.js("[...document.querySelectorAll('#overlay-toggles input')].map(i=>i.dataset.overlay+':'+(i.checked?'on':'off'))")
            c.shot(a.out / "07_overlays_toggled_off.png")
            step("07 overlay toggles hide provenance chips and check badges; stress marked n/a", (not prov_vis) and chk_hidden
                 and stress_na, toggles=toggles, png="07_overlays_toggled_off.png")

        if want(8):
            # 8. empty phase shows "no simulation"
            c.click_el("#tl-bands .band[data-phase=launch]")
            time.sleep(0.2)
            ro = c.js("document.getElementById('tl-readout').innerText")
            c.shot(a.out / "08_empty_phase_launch.png")
            step("08 a phase with no simulation is shown as such", "no simulation" in ro, readout=ro[:120],
                 png="08_empty_phase_launch.png")

        if want(9):
            # 9. served by the existing local app: the 2D page, switch to 3D, 2D panels still render
            c.goto(f"{base}/")
            c.wait("document.getElementById('status-badge') && !/Loading|Running/.test(document.getElementById('status-badge').innerText)")
            time.sleep(1.0)
            c.shot(a.out / "09a_main_app_2d_panels.png")
            badge2d = c.js("document.getElementById('status-badge').innerText")
            c.click_el("#btn-view-3d")
            c.wait("(()=>{const f=document.getElementById('view3d-frame');return f.contentDocument&&f.contentDocument.body&&f.contentDocument.body.dataset.ready})()")
            time.sleep(1.0)
            ready3d = c.js("document.getElementById('view3d-frame').contentDocument.body.dataset.ready")
            src = c.js("document.getElementById('view3d-frame').src")
            c.shot(a.out / "09b_main_app_3d_view.png")
            c.click_el("#btn-view-2d")
            time.sleep(0.6)
            grid_vis = c.js("!document.querySelector('.panels-grid').hidden")
            # the 2D panels are painted: each canvas holds more than a flat fill
            painted = c.js("""(()=>{const o={};for(const id of ['cv-top-xy','cv-latch-xz']){const cv=document.getElementById(id);
                const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;const s=new Set();
                for(let i=0;i<d.length;i+=4*53)s.add((d[i]<<16)|(d[i+1]<<8)|d[i+2]);o[id]=s.size;}return o})()""")
            run_done = bool(__import__("re").fullmatch(r"\d+ (FAIL|WARN), \d+ (FAIL|WARN)", badge2d.strip()))
            ext = c.js("[...document.querySelectorAll('script[src],link[href],iframe[src]')].map(e=>e.src||e.href).filter(u=>!u.startsWith(location.origin))")
            # The 2D run finished (the badge shows its counts, whatever they are) and both canvases are drawn.
            step("09 3D view served by the existing app (same origin), 2D panels still work", ready3d == "1" and grid_vis
                 and not ext and run_done and all(v >= 4 for v in painted.values()), iframe_src=src, ready=ready3d,
                 status_2d=badge2d, canvas_colours=painted, external_urls=ext,
                 png=["09a_main_app_2d_panels.png", "09b_main_app_3d_view.png"])

        if want(10):
            # 10. in-page self-test
            load("?selftest=1")
            st = json.loads(c.js("document.getElementById('selftest').textContent"))
            step("10 in-page self-test", st.get("pass") is True, **{k: st.get(k) for k in (
                "parts_loaded", "frames_total", "frames_expected", "phases", "overlays", "not_audited", "pass_inputs",
                "pass_truth", "orbit_moved_mm", "click_selected", "toggle_simlines", "slider_unreachable",
                "scale_contrast", "return_chips_simulated", "mirror_labels", "ui_validated_claims")})
        if want(11):
            # 11. pose check: simulated full-draw cam axle vs the CAD Load axle, for two presets
            # The page's number must equal the one recomputed here from /api/run and the mesh manifest,
            # the Notes panel must show it, and the warning badge must be on exactly when d > 1.0 mm.
            pc, ref, shown, ok11 = {}, {}, {}, True
            man = json.loads(urllib.request.urlopen(f"{base}{c.js('PX2V.S.meshBase')}parts.json").read())
            ax = next(p for p in man["parts"] if p["product"] == "6X25" and p["bbox_B"][0][1] > 0)["bbox_B"]
            cad_xy = [(ax[0][0] + ax[1][0]) / 2, (ax[0][1] + ax[1][1]) / 2]
            for pre in ("cad_baseline", "frozen_2026_11_29"):
                # the recomputation reads /api/run's last draw_force point: the draft reader's pose check (README)
                load(f"?preset={pre}&contract=draft")
                pc[pre] = c.js("PX2V.S.poseCheck")
                run = post_json(f"{base}/api/run", {"preset": pre, "overrides": {}})
                sim_xy = run["sims"]["draw_force"]["points"][-1]["axle_xy"]
                ref[pre] = math.hypot(sim_xy[0] - cad_xy[0], sim_xy[1] - cad_xy[1])
                notes = c.js("document.getElementById('notes').innerText")
                warn = c.js("!!document.querySelector('#notes .badge.warn')")
                bar = c.js("document.getElementById('run-badge').innerText")
                shown[pre] = {"in_notes": f"{ref[pre]:.2f} mm" in notes, "warn_badge": warn, "bar_names_preset": f"preset {pre}" in bar}
                ok11 = ok11 and bool(pc[pre]) and abs(pc[pre]["d_mm"] - ref[pre]) < 1e-6 and shown[pre]["in_notes"] \
                    and warn == (ref[pre] > 1.0) and shown[pre]["bar_names_preset"]
                if pre == "frozen_2026_11_29":
                    c.shot(a.out / "11_pose_check_frozen_preset.png")
            step("11 pose check equals an independent recomputation and is shown (sim full-draw cam axle vs CAD Load axle)",
                 ok11, d_mm={k: round(v["d_mm"], 3) for k, v in pc.items()}, d_mm_recomputed={k: round(v, 3) for k, v in ref.items()},
                 shown=shown, png="11_pose_check_frozen_preset.png")

        if want(12):
            # 12. Return is not simulated: every value assumed, flagged; mirrored halves dashed and labelled
            # Return replayed and marked assumed is the draft reader's (contract v1 counts catch.unstow as sim, README)
            load("?contract=draft&look=engineering&view=side&phase=return&k=0&ov=frame,simlines,checks,provenance")
            ret = c.js("""(()=>{const r=document.getElementById('tl-readout');return {text:r.innerText.slice(0,200),
                simulated:r.querySelectorAll('.prov-simulated').length,assumed:r.querySelectorAll('.prov-assumed').length,
                basis:PX2V.S.cur.frame.basis,phase:PX2V.S.cur.frame.phase}})()""")
            c.shot(a.out / "12a_return_phase_assumed.png")
            load("?look=realistic&view=top&phase=draw&k=200&ov=frame,simlines,provenance")
            mir = c.js("""(()=>{const g=PX2V.overlays.groups.simlines.children.filter(o=>o.isLine&&o.name.startsWith('simline:'));
                return {lines:g.length,dashed:g.filter(l=>l.userData.dashed).map(l=>l.name.slice(8)).sort(),
                derived:Object.keys(PX2V.S.cur.frame.derived.polylines).sort(),
                labels:[...document.querySelectorAll('.ov-label.derived')].filter(e=>/mirror/.test(e.innerText)&&e.querySelector('.prov-assumed')).length,
                readout:/mirrored/.test(document.getElementById('tl-readout').innerText)}})()""")
            c.shot(a.out / "12b_mirrored_half_dashed_assumed.png")
            step("12 Return shown as assumed (not simulated); mirrored -Y half dashed and labelled assumed",
                 ret["phase"] == "return" and ret["basis"] == "reversed" and ret["simulated"] == 0 and ret["assumed"] >= 5
                 and "ASSUMED" in ret["text"] and mir["dashed"] == mir["derived"] and len(mir["derived"]) >= 3
                 and mir["labels"] == len(mir["derived"]) and mir["readout"], return_readout=ret, mirror=mir,
                 png=["12a_return_phase_assumed.png", "12b_mirrored_half_dashed_assumed.png"])

        if want(13):
            # 13. embedded in the main app: a sidebar override reaches the 3D view and is named there
            c.goto(f"{base}/")
            idle = "document.getElementById('status-badge') && !/Loading|Running/.test(document.getElementById('status-badge').innerText)"
            c.wait(idle)
            time.sleep(0.5)
            w0 = c.js("Number(document.querySelector('#controls-container .ctrl-row input').value)")
            w1 = 25 if w0 != 25 else 22
            c.js(f"(()=>{{const i=document.querySelector('#controls-container .ctrl-row input');i.value='{w1}';i.dispatchEvent(new Event('change',{{bubbles:true}}));}})()")
            time.sleep(0.5)
            c.wait(idle, timeout=300)
            peak2d = c.js("[...document.querySelectorAll('#summary-metrics .k')].find(e=>e.innerText==='Peak hook').nextElementSibling.innerText")
            c.click_el("#btn-view-3d")
            c.wait("(()=>{const f=document.getElementById('view3d-frame');return f.contentWindow&&f.contentWindow.PX2V&&f.contentWindow.PX2V.ready&&f.contentDocument.body.dataset.ready})()", timeout=300)
            time.sleep(1.0)
            emb = c.js("""(()=>{const w=document.getElementById('view3d-frame').contentWindow;const S=w.PX2V.S;
                return {overrides:S.overrides,limb_width:S.run.design.limbs_strings.limb_width_mm,
                peak:S.run.summary.peak_hook_N.toFixed(0)+' N',bar:w.document.getElementById('run-badge').innerText,
                notes:w.document.getElementById('notes').innerText.slice(0,160),preset:S.run.preset_name}})()""")
            preset2d = c.js("document.getElementById('preset-select').value")
            c.shot(a.out / "13_embed_override_reaches_3d.png")
            step("13 embedded: sidebar override reaches the 3D view and is named there",
                 emb["limb_width"] == w1 and emb["overrides"] == {"limbs_strings.limb_width_mm": w1} and emb["peak"] == peak2d
                 and "+ 1 override" in emb["bar"] and "limbs_strings.limb_width_mm" in emb["notes"] and emb["preset"] == preset2d,
                 limb_width_before=w0, limb_width_set=w1, peak_hook_2d=peak2d, view3d=emb, preset_2d=preset2d,
                 png="13_embed_override_reaches_3d.png")
        # 14. TWIN-7: the CAD parts move with the contract. Brace, half draw, full draw, latched and
        # stowed (the page's own named samples), then the whole cycle played: no console error.
        if want(14):
            load("?look=realistic&view=iso")
            named = c.js("PX2V.namedSamples()")
            shots, states, ok14 = [], {}, True
            for k, (name, i) in enumerate(named.items()):
                c.js(f"PX2V.setSample({i})")
                time.sleep(0.3)
                st14 = c.js(f"""(()=>{{const P=PX2V.S.payload.samples[{i}];const A=PX2V.anim;
                    const M=PX2V.partMatrix('cam_left');const lev=PX2V.partMatrix('lever');
                    return {{idx:PX2V.sampleIndex(),phase:P.phase+'.'+P.segment,holder:P.string_holder,
                    draw_mm:P.scalars.draw_mm?P.scalars.draw_mm.value:null,
                    cam_payload_deg:P.poses.cam_left?P.poses.cam_left.angle_deg:null,cam_held:A.rigid.cam_left.held,
                    lever_payload_deg:P.poses.lever.angle_deg,
                    cam_M:M,lever_M:lev,status:document.getElementById('anim-status').innerText,
                    badge:document.getElementById('mesh-badge').innerText,
                    tubes:Object.values(A.tubes).filter(t=>t.mesh.visible).length,
                    string_cad_visible:PX2V.S.partmap.string.nodes.some(n=>PX2V.S.byNode[n].mesh.visible)}}}})()""")
                png = f"14{chr(97 + k)}_{name}.png"
                c.shot(a.out / png)
                shots.append(png)
                states[name] = {kk: v for kk, v in st14.items() if kk not in ("cam_M", "lever_M")}
                states[name]["lever_matrix_row0"] = [round(v, 4) for v in st14["lever_M"][:4]]
                ok14 = ok14 and st14["idx"] == i and st14["tubes"] == 4 and not st14["string_cad_visible"]
            # the states differ on screen (the lever moves between every pair of them)
            rows = [tuple(s_["lever_matrix_row0"]) for s_ in states.values()]
            ok14 = ok14 and len(set(rows)) == len(rows)
            # play the whole cycle with the Play button (4x), then every sample once; count console errors
            e0 = c.js("PX2V.S.consoleErrors.length")
            c.js("PX2V.setU(0)")
            c.js("(()=>{const s=document.getElementById('tl-speed');s.value='4';s.dispatchEvent(new Event('change',{bubbles:true}));})()")
            c.click_el("#tl-play")
            t_play = time.time()
            while time.time() - t_play < 8:
                time.sleep(0.5)
            u_played = c.js("PX2V.S.u")
            c.click_el("#tl-play")
            n_s = c.js("PX2V.S.payload.samples.length")
            c.js(f"(()=>{{for(let i=0;i<{n_s};i++){{PX2V.setSample(i);}}PX2V.draw();return true}})()")
            errs = c.js(f"PX2V.S.consoleErrors.slice({e0})")
            ok14 = ok14 and errs == [] and u_played > 0
            step("14 parts move with the contract: brace, half draw, full draw, latched, stowed; the cycle plays with no console error",
                 ok14, named=named, states=states, u_after_8s_play=u_played, console_errors=errs, png=shots)
        # 15. TWIN-9: shot mode on the picked build. 154 gr, 400 gr (reference-bolt buttons, real clicks) and dry
        # fire (the switch): release, mid-stroke, exit and stop peak, with the HUD values of each screen.
        if want(15):
            t_w = time.time()
            while True:  # the server warms p2_pick in the background (TWIN-6); the page waits on 202 too
                try:
                    with urllib.request.urlopen(f"{base}/api/twin/run_info?build=p2_pick", timeout=30) as r_:
                        if r_.status == 200:
                            break
                except Exception:
                    pass
                if time.time() - t_w > 600:
                    raise TimeoutError("p2_pick did not warm")
                time.sleep(2)
            load("?build=p2_pick&look=realistic&view=top")
            shots, states, ok15 = [], {}, True
            e0 = c.js("PX2V.S.consoleErrors.length")
            settings = [("154gr", "#bolt-refs button[data-gr='154']", "PX2V.S.payload.shot.bolt_gr===154"),
                        ("400gr", "#bolt-refs button[data-gr='400']", "PX2V.S.payload.shot.bolt_gr===400"),
                        ("dryfire", "#dry-fire", "PX2V.S.payload.shot.mode==='dry_fire'")]
            k = 0
            for tag, sel, done in settings:
                calls0 = c.js("PX2V.shot.apiCalls")
                c.click_el(sel)
                c.wait(f"!PX2V.shot.pending && {done}", timeout=300)
                calls = c.js("PX2V.shot.apiCalls") - calls0
                named = c.js("PX2V.shot.shotSamples()")
                st_set = {"api_calls": calls, "samples": named, "screens": {}}
                for name, i in named.items():
                    if i is None:
                        ok15 = False
                        continue
                    c.js(f"PX2V.setSample({i})")
                    time.sleep(0.3)
                    st = c.js("""(()=>{const h=PX2V.hud();const r=h.rows;const v=(o)=>o&&!o.absent?o.value:null;
                        return {idx:PX2V.sampleIndex(),phase:PX2V.S.payload.samples[PX2V.sampleIndex()].phase,
                        t_ms:(PX2V.S.payload.samples[PX2V.sampleIndex()].scalars.time_s||{}).value*1e3,
                        speed_now:v(r.bolt_speed.now),speed_shot:v(r.bolt_speed.peak),Tp_now:v(r.Tp.now),Tp_peak:v(r.Tp.peak),
                        axle_now:v(r.axle.now),tip_now:v(r.tip.now),bolt_visible:PX2V.shot.boltVisible,
                        clock:document.getElementById('shot-clock').innerText,
                        dry_chip:!!document.getElementById('chip-dry')}})()""")
                    png = f"15{chr(97 + k)}_{tag}_{name}.png"
                    k += 1
                    c.shot(a.out / png)
                    shots.append(png)
                    st_set["screens"][name] = st
                    bolt_ok = (not st["bolt_visible"]) if tag == "dryfire" else st["bolt_visible"]
                    ok15 = ok15 and st["idx"] == i and bolt_ok and "since release" in st["clock"] and st["dry_chip"] == (tag == "dryfire")
                ok15 = ok15 and calls == 1
                states[tag] = st_set
            errs = c.js(f"PX2V.S.consoleErrors.slice({e0})")
            ok15 = ok15 and errs == []
            step("15 shot mode: release, mid-stroke, exit, stop peak for 154 gr, 400 gr and dry fire; one API call per setting",
                 ok15, states=states, console_errors=errs, png=shots)
        # 16. TWIN-10: effort colours and the complete arrows on the picked build: full draw (both looks), the 154 gr
        # stop peak (peak of this shot, cam selected), the EA 1200 dry fire (cam over 1) and a no-model part selected.
        if want(16):
            t_w = time.time()
            while True:
                try:
                    with urllib.request.urlopen(f"{base}/api/twin/run_info?build=p2_pick", timeout=30) as r_:
                        if r_.status == 200:
                            break
                except Exception:
                    pass
                if time.time() - t_w > 600:
                    raise TimeoutError("p2_pick did not warm")
                time.sleep(2)
            load("?build=p2_pick&look=engineering&view=side&ov=frame,forces,provenance,stress")
            e0 = c.js("PX2V.S.consoleErrors.length")
            shots, states, ok16 = [], {}, True
            state_js = """(()=>{const S=PX2V.S;const i=PX2V.sampleIndex();const cam=S.parts.find(p=>p.product==='LeftCam');
                const st=PX2V.effortState();const E=S.payload.effort;
                const fam={};const grp=PX2V.overlays.groups.forces;
                for(const a of [...grp.children.filter(x=>x.userData.forceKey),...(grp.getObjectByName('force-extra')?.children||[])]){
                  const k=a.userData.family||a.userData.forceKey;fam[k]=(fam[k]||0)+1;}
                return {idx:i,phase:S.payload.samples[i].phase,mode:PX2V.effort.mode,look:S.look,shot:S.payload.shot.mode,
                  bolt_gr:S.payload.shot.bolt_gr,ea_kN:S.payload.shot.ea_kN,selected:S.selected,
                  cam:st[cam.node],sel:S.selected?st[S.selected]:null,
                  peak_cams:E.peaks.cams?{u:E.peaks.cams.u,row:E.peaks.cams.row}:null,
                  panel:(document.getElementById('effort-panel')||{}).innerText||'',arrows:fam,
                  no_model:Object.values(st).filter(x=>x.kind==='no_model').length}})()"""

            def snap16(png: str, tag: str):
                nonlocal ok16
                time.sleep(0.4)
                st = c.js(state_js)
                st["panel"] = st["panel"][:400]
                c.shot(a.out / png)
                shots.append(png)
                states[tag] = st
                return st

            # a: full draw, engineering look (flat colour map); b: the same in the realistic look (tinted PBR)
            c.js("(()=>{const S=PX2V.S;const d=S.payload.samples.map((x,i)=>[x,i]).filter(([x])=>x.phase==='draw');PX2V.setSample(d[d.length-1][1]);return true})()")
            st = snap16("16a_full_draw_engineering.png", "full_draw_engineering")
            ok16 = ok16 and st["phase"] == "draw" and st["cam"]["kind"] == "value" and st["arrows"].get("hand", 0) == 1
            c.click_el("[data-look='realistic']")
            st = snap16("16b_full_draw_realistic.png", "full_draw_realistic")
            ok16 = ok16 and st["look"] == "realistic" and st["cam"]["kind"] == "value"
            # c: 154 gr (reference button, a real click), peak of this shot, at the stop-peak sample, cam selected
            c.click_el("#bolt-refs button[data-gr='154']")
            c.wait("!PX2V.shot.pending && PX2V.S.payload.shot.bolt_gr===154", timeout=300)
            c.js("PX2V.setEffortMode('peak')")
            c.js("(()=>{const S=PX2V.S;const u=S.payload.effort.peaks.cams.at.u;let b=0;S.payload.samples.forEach((x,i)=>{if(Math.abs(x.u-u)<Math.abs(S.payload.samples[b].u-u))b=i});PX2V.setSample(b);PX2V.select(S.parts.find(p=>p.product==='LeftCam').node);return true})()")
            c.js("PX2V.fitSelected('iso', 70)")
            st = snap16("16c_stop_peak_154gr_cam.png", "stop_peak_154gr")
            ok16 = ok16 and st["bolt_gr"] == 154 and st["mode"] == "peak" and abs(st["cam"]["u"] - st["peak_cams"]["u"]) < 1e-12 and "cam_post_root" in st["peak_cams"]["row"]
            # d: dry fire at EA 1200 (the EA select and the dry-fire switch), peak of this shot: the cam over 1
            c.js("(()=>{const e=document.getElementById('ea-kn');e.value='1200';e.dispatchEvent(new Event('change',{bubbles:true}));return true})()")
            c.wait("!PX2V.shot.pending && PX2V.S.payload.shot.ea_kN===1200", timeout=300)
            c.click_el("#dry-fire")
            c.wait("!PX2V.shot.pending && PX2V.S.payload.shot.mode==='dry_fire' && PX2V.S.payload.shot.ea_kN===1200", timeout=300)
            c.js("(()=>{const S=PX2V.S;const u=S.payload.effort.peaks.cams.at.u;let b=0;S.payload.samples.forEach((x,i)=>{if(Math.abs(x.u-u)<Math.abs(S.payload.samples[b].u-u))b=i});PX2V.setSample(b);PX2V.select(S.parts.find(p=>p.product==='LeftCam').node);return true})()")
            c.js("PX2V.fitSelected('iso', 70)")
            st = snap16("16d_dryfire_ea1200_cam_over.png", "dryfire_ea1200")
            ok16 = ok16 and st["shot"] == "dry_fire" and st["ea_kN"] == 1200 and st["cam"]["u"] > 1 and st["cam"]["colour"].lower() == "#8b0000"
            # e: a no-model part selected (BoltGuide), now mode, trigger pull (latch contacts and the finger arrow)
            c.js("PX2V.setEffortMode('now')")
            c.js("(()=>{const S=PX2V.S;const t=S.payload.samples.map((x,i)=>[x,i]).filter(([x])=>x.phase==='trigger_pull');PX2V.setSample(t[Math.floor(t.length/2)][1]);PX2V.select(S.parts.find(p=>p.product==='BoltGuide').node);return true})()")
            c.js("PX2V.fitSelected('iso', 70)")
            st = snap16("16e_no_model_part_selected.png", "no_model_selected")
            ok16 = ok16 and st["sel"]["kind"] == "no_model" and "no model" in st["panel"] and st["arrows"].get("latch", 0) == 2 and st["arrows"].get("finger", 0) == 1
            errs = c.js(f"PX2V.S.consoleErrors.slice({e0})")
            ok16 = ok16 and errs == []
            step("16 effort colours: full draw (engineering, realistic), 154 gr stop peak, dry fire EA 1200 over 1, no-model part; every force family",
                 ok16, states=states, console_errors=errs, png=shots)

        # 17. TWIN-11: camera presets (eased moves), follow the bolt, phase colours and event marks, first-load card,
        # errors in plain words, panels / drawers, touch on a phone, and the frame time measured in the page.
        if want(17):
            t_w = time.time()
            while True:
                try:
                    with urllib.request.urlopen(f"{base}/api/twin/run_info?build=p2_pick", timeout=30) as r_:
                        if r_.status == 200:
                            break
                except Exception:
                    pass
                if time.time() - t_w > 600:
                    raise TimeoutError("p2_pick did not warm")
                time.sleep(2)
            sdir = a.shots17 or a.out
            sdir.mkdir(parents=True, exist_ok=True)
            pre = "phone" if phone else "desktop"
            sc = 0.5 if phone else None
            shots, info, ok17 = [], {}, True

            def snap17(name: str):
                png = f"{pre}_{name}.png"
                c.shot(sdir / png, scale=sc)
                shots.append(png)
                return png

            t_load = time.time()
            load("?build=p2_pick")
            info["first_load"] = c.js("""({card_hidden:document.getElementById('load-card').hidden,state:document.getElementById('load-card').dataset.state,
                page_ms:Math.round(PX2V.loadMs),steps:PX2V.loadSteps,small:PX2V.small,shadows:PX2V.stage.shadows,
                msaa:PX2V.S&&document.querySelector('#view canvas').getContext('webgl2').getContextAttributes().antialias,
                pixel_ratio:window.devicePixelRatio,renderer_ratio:PX2V.camera&&document.querySelector('#view canvas').width/document.querySelector('#view canvas').clientWidth,
                view_css:[document.getElementById('view').clientWidth,document.getElementById('view').clientHeight],viewport:[innerWidth,innerHeight],
                scroll_w:document.documentElement.scrollWidth,preset:PX2V.rig.preset})""")
            info["first_load"]["wall_s"] = round(time.time() - t_load, 1)
            fl = info["first_load"]
            ok17 = ok17 and fl["card_hidden"] and fl["state"] == "done" and len(fl["steps"]) >= 3 and fl["preset"] == "hero" \
                and fl["scroll_w"] <= fl["viewport"][0] and fl["small"] == phone and fl["renderer_ratio"] <= 2.0001
            if phone:  # no MSAA, pixel ratio capped at 2 on a 3x screen, the view keeps most of the screen
                ok17 = ok17 and fl["msaa"] is False and abs(fl["renderer_ratio"] - 2) < 0.01 and fl["view_css"][1] >= 0.35 * fl["viewport"][1]
            snap17("17a_hero")
            e0 = c.js("PX2V.S.consoleErrors.length")

            # camera presets: a real click, the camera eases there (positions part way), and ends on the preset's pose
            presets = {}
            for name in ("side", "top", "trigger", "cam", "hero"):
                p0 = c.js("PX2V.camera.position.toArray()")
                c.click_el(f"[data-cam='{name}']")
                mids = []
                t0 = time.time()
                while time.time() - t0 < 4:
                    st = c.js("""(()=>{const m=PX2V.rig.move;if(!m)return null;const p=PX2V.camera.position;
                        const f=p.distanceTo(m.p0)/Math.max(1e-9,m.p1.distanceTo(m.p0));return {f,t:(performance.now()-m.t0)/m.ms}})()""")
                    if st is None:
                        break
                    mids.append([round(st["f"], 3), round(st["t"], 3)])
                    time.sleep(0.05)
                end = c.js(f"""(()=>{{const want=PX2V.rig.poseOf('{name}');return {{d_pos:PX2V.camera.position.distanceTo(want.pos),
                    d_target:PX2V.controls.target.distanceTo(want.target),on:document.querySelector("[data-cam='{name}']").classList.contains('on')}}}})()""")
                part_way = any(0.01 < f < 0.99 for f, _ in mids)
                moved = sum((x - y) ** 2 for x, y in zip(p0, c.js("PX2V.camera.position.toArray()"))) ** 0.5
                presets[name] = {"mid_samples": mids[:8], "part_way": part_way, "moved_mm": round(moved, 1), **{k: (round(v, 6) if isinstance(v, float) else v) for k, v in end.items()}}
                ok17 = ok17 and part_way and end["d_pos"] < 1e-3 and end["d_target"] < 1e-3 and end["on"]
                if name in ("trigger", "cam", "side"):
                    time.sleep(0.2)
                    snap17(f"17b_preset_{name}")
            info["presets"] = presets

            # follow the bolt: through the launch, the orbit target sits on the bolt's middle at every sample
            c.click_el("#follow-bolt")
            launch = c.js("PX2V.S.payload.samples.map((s,i)=>[s.phase,i]).filter(x=>x[0]==='launch').map(x=>x[1])")
            fol = []
            for i in launch[:: max(1, len(launch) // 12)]:
                c.js(f"PX2V.setSample({i})")
                c.wait("!PX2V.rig.move", timeout=10)
                c.js(f"PX2V.setSample({i})")
                d = c.js("(()=>{const b=PX2V.boltPoint();if(!b)return null;return PX2V.controls.target.distanceTo({x:b[0],y:b[1],z:b[2],isVector3:true})})()")
                fol.append([i, d])
            mid_i = c.js("PX2V.shot.shotSamples().mid_stroke")
            c.js(f"PX2V.setSample({mid_i})")
            c.wait("!PX2V.rig.move", timeout=10)
            snap17("17c_follow_bolt_mid_stroke")
            c.click_el("#follow-bolt")
            info["follow_bolt"] = {"samples": fol, "follow_off_after": c.js("!PX2V.rig.follow")}
            ok17 = ok17 and len(fol) >= 5 and all(d is not None and d < 1e-6 for _, d in fol) and info["follow_bolt"]["follow_off_after"]

            # timeline: one colour per phase, event marks
            tl = c.js("""(()=>{const b=[...document.querySelectorAll('#tl-bands .band')];const cols=b.map(x=>getComputedStyle(x).getPropertyValue('--ph').trim());
                return {bands:b.length,colours:cols,distinct:new Set(cols).size,marks:[...document.querySelectorAll('#tl-bands .ev-mark')].map(m=>m.dataset.ev)}})()""")
            info["timeline"] = tl
            ok17 = ok17 and tl["distinct"] == tl["bands"] == 9 and len(tl["marks"]) >= 5

            # layout: side panels (desktop: collapse; phone: drawers), the HUD folds
            if phone:
                c.click_el("#btn-right")
                time.sleep(0.4)
                dr = c.js("""(()=>{const r=document.querySelector('aside.right').getBoundingClientRect();return {left:r.left,right:r.right,w:innerWidth,
                    open:document.body.classList.contains('open-right'),scrim:!document.getElementById('scrim').hidden}})()""")
                snap17("17d_drawer_panels")
                c.js("document.getElementById('scrim').click()")
                time.sleep(0.4)
                dr["closed_after_scrim"] = c.js("(()=>{const r=document.querySelector('aside.right').getBoundingClientRect();return r.left>=innerWidth-1&&!document.body.classList.contains('open-right')})()")
                c.click_el("#btn-left")
                time.sleep(0.4)
                dr["left_open"] = c.js("(()=>{const r=document.querySelector('aside.left').getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth&&document.body.classList.contains('open-left')})()")
                snap17("17e_drawer_parts")
                c.js("document.getElementById('scrim').click()")
                time.sleep(0.4)
                dr["hud_folded"] = c.js("document.getElementById('hud').classList.contains('folded')")
                c.click_el("#hud .fold")
                dr["hud_unfolds"] = c.js("!document.getElementById('hud').classList.contains('folded')")
                snap17("17f_hud_unfolded")
                c.click_el("#hud .fold")
                # touch: one-finger drag orbits, a tap on a part selects it
                c.js("PX2V.camPreset('hero',0)")
                cam0 = c.js("PX2V.camera.position.toArray()")
                v = c.js("(()=>{const b=document.getElementById('view').getBoundingClientRect();return [b.left,b.top,b.width,b.height]})()")
                cx, cy = v[0] + v[2] * 0.5, v[1] + v[3] * 0.5
                c.touch_drag(cx - 60, cy, cx + 60, cy - 30)
                time.sleep(0.3)
                cam1 = c.js("PX2V.camera.position.toArray()")
                dr["touch_orbit_mm"] = round(sum((x - y) ** 2 for x, y in zip(cam0, cam1)) ** 0.5, 1)
                c.js("PX2V.camPreset('hero',0)")
                tgt = "LeftCam#1"
                pix = c.js(f"""(()=>{{const r=document.getElementById('view').getBoundingClientRect();
                    for(const st of [12,4])for(let y=r.top+6;y<r.bottom-6;y+=st)for(let x=r.left+6;x<r.right-6;x+=st)
                      if(PX2V.pickAt(x,y)==={json.dumps(tgt)}&&!PX2V.pickForceAt(x,y))return [x,y]; return null;}})()""")
                c.js("PX2V.select(null)")
                if pix:
                    c.tap(*pix)
                    time.sleep(0.3)
                dr["tap_selected"] = c.js("PX2V.S.selected")
                c.js("PX2V.select(null)")
                info["phone"] = dr
                ok17 = ok17 and dr["left"] >= -1 and dr["right"] <= dr["w"] + 1 and dr["open"] and dr["scrim"] and dr["closed_after_scrim"] \
                    and dr["left_open"] and dr["hud_folded"] and dr["hud_unfolds"] and dr["touch_orbit_mm"] > 20 and dr["tap_selected"] == tgt
            else:
                w0 = c.js("document.getElementById('view').clientWidth")
                c.click_el("#btn-right")
                c.click_el("#btn-left")
                time.sleep(0.5)
                w1 = c.js("document.getElementById('view').clientWidth")
                snap17("17d_panels_collapsed")
                c.click_el("#btn-right")
                c.click_el("#btn-left")
                time.sleep(0.5)
                w2 = c.js("document.getElementById('view').clientWidth")
                info["panels"] = {"view_w": [w0, w1, w2]}
                ok17 = ok17 and w1 > w0 + 400 and abs(w2 - w0) <= 1

            # frame time, measured in the page: render + one-pixel read-back (waits for the GPU) per frame, the
            # cursor moving through the cycle (every part re-placed each frame), 120 frames after 10 warm-up frames
            c.js("PX2V.camPreset('hero',0)")
            ft = c.js("PX2V.frameTime(120)")
            ft["still"] = c.js("PX2V.frameTime(120,false)")
            info["frame_time"] = ft
            ok17 = ok17 and ft["frame"]["n"] == 120 and ft["frame"]["median_ms"] > 0

            # errors in plain words: the mapping, and a real failed load (a build that does not exist)
            kinds = c.js("""(()=>{const o={};for(const [k,m] of [['server','TypeError: Failed to fetch'],['mesh','No mesh set served. Run: python -m tools.mesh_pipeline --mirror-only'],
                ['warm','/api/twin/timeline: still warming after 300 s'],['build','/api/twin/run_info?build=x failed: 400 {"detail":"unknown build \\'x\\'"}'],
                ['sim','/api/twin/timeline failed: 500 boom'],['webgl','WebGL: Error creating WebGL context.']])o[k]=PX2V.plainError(m).kind===k;return o})()""")
            errs = c.js(f"PX2V.S.consoleErrors.slice({e0})")
            c.goto(f"{base}/web/3d/index.html?build=no_such_build")
            c.wait("document.body && document.body.dataset.ready", timeout=120)
            card = c.js("({ready:document.body.dataset.ready,state:document.getElementById('load-card').dataset.state,text:document.getElementById('load-card').innerText})")
            snap17("17g_error_unknown_build")
            info["errors"] = {"kinds": kinds, "unknown_build": {k: (v[:300] if isinstance(v, str) else v) for k, v in card.items()}}
            ok17 = ok17 and all(kinds.values()) and card["ready"] == "error" and card["state"] == "error" and "No such build" in card["text"]
            ok17 = ok17 and errs == []
            sizes = {p_: (sdir / p_).stat().st_size for p_ in shots}
            ok17 = ok17 and all(v < 1_000_000 for v in sizes.values())
            step("17 TWIN-11: camera presets (eased), follow the bolt, phase colours and marks, first-load card, panels"
                 + (" as drawers, touch" if phone else " collapse") + ", plain-words errors, frame time",
                 ok17, **info, console_errors=errs, png=shots, png_bytes=sizes)
        c.ws.close()
    except Exception as exc:  # report, never hide
        ok_all = False
        results["error"] = repr(exc)
        print("ERROR", repr(exc))
    finally:
        if browser:  # Browser.close over CDP, then kill every process of this run's profile (the msedge.exe that
            # Popen started hands over to a browser that outlives it; terminate() alone leaked whole browsers)
            try:
                ver = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{dport}/json/version", timeout=2).read())
                bc = CDP(ver["webSocketDebuggerUrl"])
                bc.ws.settimeout(3)
                bc.call("Browser.close")
            except Exception:
                pass
            from headless_dump import alive, kill_profile
            results["browser_procs_killed"] = kill_profile(prof, wait_s=5.0)
            if browser.poll() is None:
                browser.kill()
            results["browser_procs_left"] = len(alive(prof))
        blk.release()
        if server:  # the venv's python.exe is a launcher: kill the server's whole process tree
            from headless_dump import kill_tree
            results["server_procs_killed"] = kill_tree(server)
        for _ in range(10):  # the browser's child processes release the profile a moment after it exits
            shutil.rmtree(prof, ignore_errors=True)
            if not Path(prof).exists():
                break
            time.sleep(1.0)
        results["profile_removed"] = not Path(prof).exists()
    results["pass"] = ok_all
    results["cpu_load_pct_end"] = cpu_load()
    results["elapsed_s"] = round(time.time() - t_run, 1)
    name = f"render_checks_{a.only.replace(',', '_')}.json" if a.only else "render_checks.json"
    if a.size:
        name = name.replace(".json", f"_{W}x{H}.json")
    (a.out / name).write_text(json.dumps(results, indent=1), encoding="utf-8", newline="\n")
    print("ALL PASS" if ok_all else "SOME FAILED")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
