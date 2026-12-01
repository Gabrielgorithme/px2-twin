"""Headless render checks for the latch layer view (VIS-07).

Starts the local app (uvicorn, the FastAPI server of the 2D app), opens it in headless Edge (or Chrome) through
the DevTools protocol, drives the layer view with real mouse clicks (Layers toggle, solo buttons, show checkboxes,
source select), saves one screenshot per feature under ``docs/show/checks/vis07_*.png`` and writes
``docs/show/checks/vis07_layer_checks.json``. Exit code 0 only if every step passed.

    python px2_twin/web/checks/latch_layers_checks.py [--url http://127.0.0.1:8765] [--out DIR]

Each step tests what is on the canvases, read back pixel by pixel through ``window.__latchLayers.probePx``: points
inside a layer that must be drawn are painted, points inside a hidden layer and outside every visible one are blank
(on both the side and the stack canvas). Labels are read as drawn and tested for overprint.

The pixel position of every probe is computed here, from frame B and the JSON, not taken from the page: the side
view is seen from -y, so screen x rises with B x and screen y falls with B z; the stack view is seen from +x, so
screen x rises with B y and screen y falls with B z. A drawing that is mirrored, flipped or framed on other bounds
puts its paint where the probes do not look (audit VIS-07.2 finding 1). The y boundaries the ruler must label are
likewise taken from the JSON y_from / y_to of the visible layers (audit VIS-07.2 finding 2).

Needs Edge or Chrome and shapely; the DevTools WebSocket is spoken by ``cdp_ws.py`` (standard library). The browser
profile goes under ``scratch/`` (git-ignored).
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

import numpy as np
from shapely.affinity import scale as shp_scale
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cdp_ws  # noqa: E402  (standard-library WebSocket client)

REPO = Path(__file__).resolve().parents[3]
OUT_DEFAULT = REPO / "docs" / "show" / "checks"
DATA = REPO / "px2_twin" / "web" / "data" / "latch_layers.json"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
W, H = 1600, 1000
# A fresh Edge profile on a PC whose Windows account is signed in to Edge signs in by itself, syncs that account's
# extensions, and one of them opened a sign-in tab about 15 s into the run on WINDER: our tab became hidden
# (document.visibilityState "hidden", no frames), clicks timed out and screenshots waited minutes. InPrivate, no
# sync, no extensions keeps the run isolated from the user's browser data.
ISOLATE = ["--inprivate", "--disable-sync", "--disable-extensions", "--disable-component-extensions-with-background-pages",
           "--no-default-browser-check", "--no-first-run"]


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
        self.ws = cdp_ws.create_connection(ws_url, timeout=300)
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
        vis = self.js("document.visibilityState")
        if vis != "visible":   # a hidden tab renders no frames: fail now rather than wait minutes for a screenshot
            raise RuntimeError(f"page is {vis!r}, not visible; another tab or window took over the headless browser")
        time.sleep(0.5)
        path.write_bytes(base64.b64decode(self.call("Page.captureScreenshot", format="png")["data"]))


# ------------------------------------------------------------------ pixel checks
# The side canvas draws each layer's rings in (x, z); the stack canvas draws its y band x z extent. The checks build
# the same shapes from the JSON, in canvas pixels (the page reports its scales), and ask the page for the painted
# fraction of a 5 x 5 px patch at points chosen away from grid lines, labels and markers.

ERODE_PX = 4.0          # stay this far inside a region, clear of anti-aliasing and 1-2 px outlines
BLANK_MAX = 0.08        # a hidden layer's patch: at most 2 of 25 pixels painted
DRAWN_MIN = 0.9         # a drawn plate/pin/insert/dowel: median patch at least 90 % painted
DRAWN_MIN_VOID = 0.1    # a drawn void is hatched, not filled
MAX_PROBES = 40


def side_shape(layer):
    return unary_union([Polygon(r["outer"], r["holes"]) for r in layer["rings"]]).buffer(0)


def stack_shape(layer):
    return box(layer["y_from"], layer["extent"]["z"][0], layer["y_to"], layer["extent"]["z"][1])


def lattice(region, sx: float, sz: float, grid_x, grid_z, erode: float = ERODE_PX, step: float = 6.0):
    """Model points inside ``region`` (in model units), at least ``erode`` px inside it and 4 px off the grid lines.
    sx, sz: canvas px per model unit along each axis. grid_x / grid_z: grid spacing in model units or None."""
    if region.is_empty:
        return []
    px = shp_scale(region, xfact=sx, yfact=sz, origin=(0, 0)).buffer(-erode)
    if px.is_empty:
        return []
    x0, z0, x1, z1 = px.bounds
    pts = []
    for X in np.arange(x0 + step / 2, x1, step):
        for Z in np.arange(z0 + step / 2, z1, step):
            mx, mz = X / sx, Z / sz
            if grid_x and abs(mx / grid_x - round(mx / grid_x)) * grid_x * sx < 4:
                continue
            if grid_z and abs(mz / grid_z - round(mz / grid_z)) * grid_z * sz < 4:
                continue
            if px.contains(Point(X, Z)):
                pts.append([float(mx), float(mz)])
    if len(pts) > MAX_PROBES:
        idx = np.linspace(0, len(pts) - 1, MAX_PROBES).round().astype(int)
        pts = [pts[i] for i in idx]
    return pts


def _excluded(pr, st, cv):
    for t in (st.get("text") or {}).get(cv, []):
        b = t["box"]
        if b[0] - 4 <= pr["sx"] <= b[2] + 4 and b[1] - 4 <= pr["sy"] <= b[3] + 4:
            return True
    if cv == "side":
        for mx, my in st.get("sideMarks") or []:
            if abs(pr["sx"] - mx) < 10 and abs(pr["sy"] - my) < 10:
                return True
    return False


# Layout of the two canvases, as panels/latch_layers.js and canvas_util.makeViewport lay them out. These are only
# margins: the orientation and the framed bounds are fixed here from frame B and the JSON.
SIDE_PAD_MM, SIDE_PAD_PX = 2.0, 20.0                  # renderSide: bounds +- 2 mm, makeViewport(..., 20)
STACK_PAD_Y_MM, STACK_PAD_Z_MM = 1.0, 3.0              # renderStack: y0 -= 1, y1 += 1, z0 -= 3, z1 += 3
STACK_PAD_L, STACK_PAD_R, STACK_PAD_T = 34.0, 10.0, 22.0
XF_TOL_PX = 1.0                                        # page transform against ours (second line of evidence)


def expected_xf(c, layers, vis_ids):
    """Model -> CSS px for both canvases, computed here. Side: seen from -y, +x right, +z up, one scale fitted to the
    visible layers' x/z extent. Stack: seen from +x, +y right, +z up. Only the canvas size and the ruler height
    (text measurement) come from the page."""
    vis = [l for l in layers if l["id"] in set(vis_ids)]
    if not vis:
        return None
    x0 = min(l["extent"]["x"][0] for l in vis) - SIDE_PAD_MM
    x1 = max(l["extent"]["x"][1] for l in vis) + SIDE_PAD_MM
    z0 = min(l["extent"]["z"][0] for l in vis) - SIDE_PAD_MM
    z1 = max(l["extent"]["z"][1] for l in vis) + SIDE_PAD_MM
    w, h = c.js("window.__latchLayers.canvasSize('side')")
    k = min(max(10, w - 2 * SIDE_PAD_PX) / (x1 - x0), max(10, h - 2 * SIDE_PAD_PX) / (z1 - z0))
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2

    def side(pts):
        return [[w / 2 + (x - cx) * k, h / 2 - (z - cz) * k] for x, z in pts]

    y0 = min(l["y_from"] for l in vis) - STACK_PAD_Y_MM
    y1 = max(l["y_to"] for l in vis) + STACK_PAD_Y_MM
    s0 = min(l["extent"]["z"][0] for l in vis) - STACK_PAD_Z_MM
    s1 = max(l["extent"]["z"][1] for l in vis) + STACK_PAD_Z_MM
    w2, h2 = c.js("window.__latchLayers.canvasSize('stack')")
    pad_b = c.js("window.__latchLayers.stackPadB()")
    ky = (w2 - STACK_PAD_L - STACK_PAD_R) / (y1 - y0)
    kz = (h2 - STACK_PAD_T - pad_b) / (s1 - s0)

    def stack(pts):
        return [[STACK_PAD_L + (y - y0) * ky, h2 - pad_b - (z - s0) * kz] for y, z in pts]

    return {"side": (k, k, side), "stack": (ky, kz, stack), "stack_ruler_top": h2 - pad_b}


def probe(c, cv, pts, xf):
    """Painted fraction at model points, at pixel positions computed here (expected_xf), not by the page."""
    return c.js(f"window.__latchLayers.probePx({json.dumps(cv)}, {json.dumps(xf[cv][2](pts))})") if pts else []


def xf_deviation(c, cv, pts, xf):
    """Largest |dx| + |dy|, px, between where the page maps the points and where frame B puts them."""
    if not pts:
        return 0.0
    page = c.js(f"window.__latchLayers.probe({json.dumps(cv)}, {json.dumps(pts)})")
    ours = xf[cv][2](pts)
    return max((abs(p["sx"] - q[0]) + abs(p["sy"] - q[1])) if p else float("inf") for p, q in zip(page, ours))


def pixel_check(c, layers, drawn_ids, hidden_ids):
    """For both canvases: every layer in drawn_ids is painted; every layer in hidden_ids is blank wherever no drawn
    layer covers it. Probe positions come from expected_xf (frame B and the JSON). Returns (ok, summary)."""
    st = c.js("window.__latchLayers.state")
    xf = expected_xf(c, layers, drawn_ids)
    by_id = {l["id"]: l for l in layers}
    out = {"drawn_bad": [], "hidden_painted": [], "n_drawn_probes": 0, "n_blank_probes": 0, "page_xf_dev_px": {}}
    if xf is None:
        return False, out
    for cv, shape, grid in (("side", side_shape, (5, 5)), ("stack", stack_shape, (None, 10))):
        sx, sz = xf[cv][0], xf[cv][1]
        shp = {i: shape(by_id[i]) for i in by_id}
        # every point of this canvas in one page call: one read-back of the canvas per check
        jobs = []
        for i in drawn_ids:
            # a drawn layer is painted wherever it is: grid lines, labels and markers only add paint, so no exclusions,
            # and a finer lattice reaches the small sections (pins, inserts)
            pts = lattice(shp[i], sx, sz, None, None, erode=2.5, step=3.0)
            need = DRAWN_MIN_VOID if by_id[i]["kind"] == "void" else DRAWN_MIN
            if not pts:   # thinner than 5 px on this canvas (the 0.65 mm inserts): its inner point, half the patch
                rp = shp[i].representative_point()
                pts, need = [[rp.x, rp.y]], min(need, 0.4)
            jobs.append(("drawn", i, pts, need))
        cover = unary_union([shp[i] for i in drawn_ids]) if drawn_ids else Polygon()
        for i in hidden_ids:
            jobs.append(("hidden", i, lattice(shp[i].difference(cover), sx, sz, *grid), None))
        flat = [p for j in jobs for p in j[2]]
        res = probe(c, cv, flat, xf)
        # second line: the page's own transform agrees with frame B
        dev = xf_deviation(c, cv, [p for j in jobs if j[0] == "drawn" for p in j[2]][:200], xf)
        out["page_xf_dev_px"][cv] = round(dev, 3)
        if dev > XF_TOL_PX:
            out["drawn_bad"].append([cv, "page transform differs from frame B (px)", round(dev, 1)])
        k = 0
        for kind, i, pts, need in jobs:
            prs = [p for p in res[k:k + len(pts)] if p]
            k += len(pts)
            if kind == "drawn":
                out["n_drawn_probes"] += len(prs)
                med = float(np.median([p["fill"] for p in prs])) if prs else 0.0
                if not prs or med < need:
                    out["drawn_bad"].append([cv, i, round(med, 2), len(prs)])
            else:
                prs = [p for p in prs if not _excluded(p, st, cv)]
                out["n_blank_probes"] += len(prs)
                bad = [p for p in prs if p["fill"] > BLANK_MAX]
                if bad:
                    out["hidden_painted"].append([cv, i, len(bad), len(prs), round(max(p["fill"] for p in bad), 2)])
    ok = not out["drawn_bad"] and not out["hidden_painted"] and out["n_drawn_probes"] > 0 and (not hidden_ids or out["n_blank_probes"] > 0)
    return ok, out


def label_overprint(st, cv):
    """Pairs of labels on a canvas whose boxes overlap by more than 1 px, and labels that leave the canvas."""
    t = (st.get("text") or {}).get(cv, [])
    bad = [[x["text"], "outside the canvas"] for x in t
           if x.get("canvas") and (x["box"][0] < -0.5 or x["box"][2] > x["canvas"][0] + 0.5 or x["box"][1] < -0.5 or x["box"][3] > x["canvas"][1] + 0.5)]
    for i in range(len(t)):
        for j in range(i + 1, len(t)):
            a, b = t[i]["box"], t[j]["box"]
            if min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1:
                bad.append([t[i]["text"], t[j]["text"]])
    return bad


def ruler_complete(c, st, layers, vis_ids):
    """The y boundaries of the visible layers, from the JSON y_from / y_to (not from the page's ruler list), must
    each be labelled in the ruler zone under the stack, and within each ruler row the labels must rise in y from
    left to right. Returns (missing, n_wanted, out_of_order)."""
    vis = [l for l in layers if l["id"] in set(vis_ids)]
    ys = sorted({round(v, 3) + 0.0 for l in vis for v in (l["y_from"], l["y_to"])})
    want = [f"{y:.2f}" for y in ys]
    top = expected_xf(c, layers, vis_ids)["stack_ruler_top"]
    ruler = [t for t in (st.get("text") or {}).get("stack", []) if t["box"][1] >= top - 0.5 and t["text"] in set(want)]
    have = {t["text"] for t in ruler}
    missing = [w for w in want if w not in have]
    rows: dict = {}
    for t in ruler:
        rows.setdefault(round(t["box"][1]), []).append(t)
    bad = []
    for r in rows.values():
        r.sort(key=lambda t: t["box"][0])
        vals = [float(t["text"]) for t in r]
        bad += [[a, b] for a, b in zip(vals, vals[1:]) if b <= a]
    return missing, len(want), bad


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
                                    "--hide-scrollbars", *ISOLATE, f"--window-size={W},{H}", "about:blank"],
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
            print(("PASS " if passed else "FAIL ") + name + " " + json.dumps(kw)[:600])

        S = "window.__latchLayers.state"

        def ids(view):
            return [l["id"] for l in view["layers"]]

        # 01 open the app, click the Layers toggle of the latch card (real click), CAD source, every layer
        c.call("Page.navigate", url=f"{base}/")
        c.wait("window.__latchLayers && window.__latchLayers.ready")
        c.click_el('.ll-toggle button[data-m="layers"]')
        c.wait(f"{S} && {S}.drawnSide && {S}.drawnSide.length")
        st = c.js(S)
        zoom = c.js("document.getElementById('cv-latch-xz').closest('.card').classList.contains('ll-zoom')")
        c.shot(a.out / "vis07_01_cad_all_layers.png")
        n = len(cad["layers"])
        px_ok, px = pixel_check(c, cad["layers"], ids(cad), [])
        # side view seen from -y: the near (-y) layers are drawn last. Draw order as recorded by the draw loop.
        yc = {l["id"]: l["y_from"] + l["y_to"] for l in cad["layers"]}
        order_ok = all(yc[p] >= yc[q] - 1e-9 for p, q in zip(st["drawnSide"], st["drawnSide"][1:]))
        cap_ok = "seen from −y" in st["sideCaption"] and "+x forward to the right" in st["sideCaption"]
        over_cad = label_overprint(st, "stack") + label_overprint(st, "side")
        miss_cad, nr_cad, ord_cad = ruler_complete(c, st, cad["layers"], ids(cad))
        step("01 Layers toggle opens the layer view, CAD source, every layer painted on both canvases; side view from -y with -y on top; "
             "labels not overprinted (stack and side), every y boundary labelled",
             zoom and st["src"] == "cad" and len(st["drawnSide"]) == n == len(st["drawnStack"]) and px_ok and order_ok and cap_ok
             and not over_cad and not miss_cad and not ord_cad and sorted(st["drawnContacts"]) == ["nut-sear", "sear-trigger"],
             layers=n, pixels=px, side_order_near_last=order_ok, caption=st["sideCaption"], stack_overprint=over_cad,
             ruler_missing=miss_cad, ruler_n=nr_cad, ruler_out_of_order=ord_cad, contacts=st["drawnContacts"], png="vis07_01_cad_all_layers.png")

        # 02-05 SUP check case: isolate the upper lobe band and the y 0 band of TriggerLeft, then TriggerRight
        for k, (lid, zmin) in enumerate([("TriggerLeft-1#band1", -17.67), ("TriggerLeft-1#band0", -42.94),
                                         ("TriggerRight-1#band1", -17.67), ("TriggerRight-1#band0", -42.94)]):
            c.click_el(f'tr[data-id="{lid}"] button[data-act="solo"]')
            st = c.js(S)
            lay = next(l for l in cad["layers"] if l["id"] == lid)
            png = f"vis07_{2 + k:02d}_solo_{lid.replace('#', '_')}.png"
            c.shot(a.out / png)
            px_ok, px = pixel_check(c, cad["layers"], [lid], [i for i in ids(cad) if i != lid])
            step(f"{2 + k:02d} solo {lid}: only it is painted, on both canvases",
                 st["solo"] == lid and px_ok and abs(lay["extent"]["z"][0] - zmin) < 0.01,
                 y=[lay["y_from"], lay["y_to"]], z_min=lay["extent"]["z"][0], expected_z_min=zmin, pixels=px, png=png)
        c.click_el('tr[data-id="TriggerRight-1#band0"] button[data-act="solo"]')   # back to all

        # 06 hide the sear with its checkbox: the sear is not painted and neither are its two contacts
        c.click_el('tr[data-id="Sear-1#band0"] input[data-act="vis"]')
        st = c.js(S)
        c.shot(a.out / "vis07_06_cad_sear_hidden.png")
        rest = [i for i in ids(cad) if i != "Sear-1#band0"]
        px_ok, px = pixel_check(c, cad["layers"], rest, ["Sear-1#band0"])
        step("06 hide Sear-1 (checkbox): not painted, its contacts gone", px_ok and st["drawnContacts"] == [] and "Sear-1#band0" not in st["drawnSide"],
             hidden=st["hidden"], contacts=st["drawnContacts"], pixels=px, png="vis07_06_cad_sear_hidden.png")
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
        px_ok, px = pixel_check(c, cad["layers"], trig_ids, [i for i in ids(cad) if i not in trig_ids])
        step("07 trigger halves only, every y face dashed, y0 band selected", sorted(st["drawnSide"]) == trig_ids and st["sel"] == "TriggerLeft-1#band0" and px_ok,
             drawn=st["drawnSide"], faces_of_trigger=sum(1 for f in cad["faces"] if f["part"].startswith("Trigger")), pixels=px,
             png="vis07_07_trigger_halves_faces.png")
        c.click_el('[data-ctl="faces"]')
        c.click_el('tr[data-id="TriggerLeft-1#band0"]')   # deselect

        # 08 contact with some carriers hidden: sear + TriggerLeft y 0 band only. The marker must state the y width
        #    the visible pair carries (from contacts[], per pair), and the stack bar must cover only that width.
        c.click_el('[data-ctl="all"]')
        keep = {"Sear-1#band0", "TriggerLeft-1#band0"}
        for l in cad["layers"]:
            if l["id"] not in keep:
                c.js(f"window.__latchLayers.hide({json.dumps(l['id'])})")
        st = c.js(S)
        c.shot(a.out / "vis07_08_cad_partial_carriers.png")
        pair = next(p for p in cad["contacts"] if p["a"] == "Sear-1#band0" and p["b"] == "TriggerLeft-1#band0")
        summ = next(x for x in cad["contact_summary"] if x["groups"] == ["sear", "trigger"])
        side_txt = [t["text"] for t in st["text"].get("side", [])]
        stack_txt = [t["text"] for t in st["text"].get("stack", [])]
        want_side = f"y +0.00..+3.75 ({pair['y_width_mm']:.2f} of {summ['y_width_mm']:.2f} mm"
        want_stack = f"sear–trigger {pair['y_width_mm']:.2f} of {summ['y_width_mm']:.2f} mm"
        bad = c.js("(()=>{const k=document.createElement('canvas');k.width=k.height=1;const g=k.getContext('2d');"
                   "g.fillStyle=window.__latchLayers.theme().bad;g.fillRect(0,0,1,1);return Array.from(g.getImageData(0,0,1,1).data);})()")
        zc = summ["point_B"][1]
        pr_in, pr_out = probe(c, "stack", [[1.9, pair["point_a_B"][1]], [-2.6, pair["point_a_B"][1]]],
                              expected_xf(c, cad["layers"], sorted(keep)))

        def reddish(p):
            return p["rgba"][3] > 200 and sum(abs(p["rgba"][j] - bad[j]) for j in range(3)) < 90

        over8 = label_overprint(st, "side") + label_overprint(st, "stack")
        step("08 contact with carriers hidden: label and bar give the visible pair's y width only; labels inside the canvas, not overprinted",
             any(want_side in t for t in side_txt) and want_stack in stack_txt and reddish(pr_in) and not reddish(pr_out) and not over8,
             overprint=over8,
             visible_pair=[pair["a"], pair["b"], pair["y_intervals"], pair["y_width_mm"]], full_width=summ["y_width_mm"],
             side_labels=side_txt, stack_contact_label=[t for t in stack_txt if "sear" in t], bar_at_y_plus_1_9=pr_in["rgba"],
             bar_at_y_minus_2_6=pr_out["rgba"], bad_colour=bad, z_contact=zc, png="vis07_08_cad_partial_carriers.png")
        c.click_el('[data-ctl="all"]')

        # 09 v3 spec source through the select: sear centre plate, two cheeks, dowels, inserts; every layer painted,
        #    no label printed over another, every y boundary on the ruler
        c.js("(()=>{const s=document.querySelector('[data-ctl=\"src\"]');s.value='spec';s.dispatchEvent(new Event('change'));})()")
        st = c.js(S)
        c.shot(a.out / "vis07_09_spec_all_layers.png")
        sm = {"-".join(x["groups"]): x for x in spec["contact_summary"]}
        px_ok, px = pixel_check(c, spec["layers"], ids(spec), [])
        over = label_overprint(st, "stack") + label_overprint(st, "side")
        miss, nr, ordr = ruler_complete(c, st, spec["layers"], ids(spec))
        step("09 v3 spec: every layer painted, nut-sear on the catch insert x nose dowel, sear-trigger on the tail dowel x blade insert; "
             "labels not overprinted (stack and side), every y boundary labelled",
             st["src"] == "spec" and len(st["drawnSide"]) == len(spec["layers"]) and sorted(st["drawnContacts"]) == ["nut-sear", "sear-trigger"]
             and sm["nut-sear"]["carried_by"] == [["nut#insert", "sear#nose"]] and sm["sear-trigger"]["carried_by"] == [["sear#tail", "trig#insert"]]
             and px_ok and not over and not miss and not ordr,
             layers=len(spec["layers"]), contacts={k: [v["carried_by"], v["y_width_mm"]] for k, v in sm.items()}, pixels=px,
             stack_overprint=over, ruler_missing=miss, ruler_n=nr, ruler_out_of_order=ordr, thickness_in_table_only=st["stackSkipped"], png="vis07_09_spec_all_layers.png")

        # 10 spec sear stack alone (+ nut): hide the trigger and the pivot pins with their checkboxes
        for l in spec["layers"]:
            if l["group"] == "trigger" or l["kind"] == "pin":
                c.click_el(f'tr[data-id="{l["id"]}"] input[data-act="vis"]')
        st = c.js(S)
        c.shot(a.out / "vis07_10_spec_sear_and_nut.png")
        want = sorted(l["id"] for l in spec["layers"] if l["group"] in ("nut", "sear"))
        px_ok, px = pixel_check(c, spec["layers"], want, [i for i in ids(spec) if i not in want])
        step("10 spec: trigger and pins hidden; nut, sear centre plate, cheeks and dowels remain", sorted(st["drawnSide"]) == want and px_ok,
             drawn=st["drawnSide"], pixels=px, png="vis07_10_spec_sear_and_nut.png")

        # 11 back to Motion: the card leaves the zoom, the latch simulation canvas is shown again
        c.click_el('.ll-toggle button[data-m="motion"]')
        zoom = c.js("document.getElementById('cv-latch-xz').closest('.card').classList.contains('ll-zoom')")
        vis_cv = c.js("getComputedStyle(document.getElementById('cv-latch-xz')).display")
        info = c.js("getComputedStyle(document.getElementById('latch-info')).display")
        if not a.quick:
            c.wait("!/Running|Loading/.test(document.getElementById('status-badge').textContent)", timeout=600)
        c.shot(a.out / "vis07_11_motion_mode_2d_app.png")
        step("11 Motion toggle restores the 2D latch panel and the other panels", (not zoom) and vis_cv == "block" and info != "none",
             status=c.js("document.getElementById('status-badge').textContent"), png="vis07_11_motion_mode_2d_app.png")
    except Exception as e:  # noqa: BLE001
        ok_all = False
        res["error"] = repr(e)
        print("ERROR", repr(e))
    finally:
        if browser:
            browser.kill()
        if server:
            server.kill()
        if browser:
            try:
                browser.wait(timeout=20)
            except subprocess.TimeoutExpired:
                pass
        shutil.rmtree(prof, ignore_errors=True)   # throw-away browser profile, never kept
    res["all_pass"] = ok_all
    (a.out / "vis07_layer_checks.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
