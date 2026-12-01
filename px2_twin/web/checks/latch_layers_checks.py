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

Every statement the view makes (where each contact is, which layers carry it, how wide, how thick, which y and z,
where each pin bears, the scale, which table row is which shape) is checked against a value computed from the JSON
alone (``latch_layers_expect.py``) and, for positions, from frame B (audit VIS-07.3): see "statements of the view"
below. The effect of a toggle (contacts, faces, voids) is tested on the difference of two read-backs of the canvas.

Needs Edge or Chrome, shapely and Pillow; the DevTools WebSocket is spoken by ``cdp_ws.py`` (standard library). The browser
profile goes under ``scratch/`` (git-ignored).
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

import numpy as np
import shapely
from PIL import Image
from shapely.affinity import scale as shp_scale
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cdp_ws  # noqa: E402  (standard-library WebSocket client)
import latch_layers_expect as E  # noqa: E402  (what the view must state, from the JSON only)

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

    return {"side": (k, k, side), "stack": (ky, kz, stack), "stack_ruler_top": h2 - pad_b,
            "side_size": (w, h), "stack_size": (w2, h2), "stack_z": (s0, s1)}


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


# ------------------------------------------------------------------ statements of the view (audit VIS-07.3)
# Every statement the view makes is checked against a value computed from the JSON (latch_layers_expect.py) and,
# for positions, from frame B (expected_xf). The page supplies only pixels, label texts with their boxes as drawn,
# and the DOM text of the table and lists.
#
#   side    where each contact is        marker colour at the B point; the paint the 'contacts' toggle adds lies
#                                        only on the expected markers, crosses and their labels   side_marks_check
#           which layers carry it        second label line, exact text from the visible carriers  side_marks_check
#           how wide, which y, gap       first label line, exact text                              side_marks_check
#           where each pin bears         a cross at each pin centre of a visible bearing pair      side_marks_check
#           scale                        5 mm bar = 5 k px, k from frame B                          scale_bar_check
#           every y face (step 07)       dashed paint only on the face outlines of shown parts      faces_check
#           voids (step 01)              hatch paint removed by the toggle only inside void outlines  voids_check
#   both    which shape is which row     table swatch RGB = drawn RGB, each layer alone too     colour_check, colour_every_layer_check
#   stack   how thick                    a label y_to - y_from inside / next to each layer box      stack_check
#           which y                      ruler: every boundary once, nothing else; ticks at X(y)    stack_check
#           which z                      z grid labels at Z(z)                                       stack_check
#           which contact, how wide      label text and place; bar colour over the visible y only   stack_check
#   table   y from/to, t, z, area, kind, provenance, tooltip, shown/hidden per row                   table_check
#   lists   carried-by, widths, gaps; bearing lengths; notes; source badge                          lists_check

DEBUG_DIR = None         # set by --debug-dir: images of a toggle that did not restore the canvas
COLOUR_TOL = 40          # sum |dRGB| for "this pixel is that opaque colour" (the colours compared are far apart)


def canvas_rgba(c, cv):
    """The canvas as drawn (device pixels, RGBA) and device px per CSS px."""
    url = c.js(f"document.querySelector('[data-cv=\"{cv}\"]').toDataURL('image/png')")
    a = np.asarray(Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGBA")).astype(np.int32)
    w, _ = c.js(f"window.__latchLayers.canvasSize({json.dumps(cv)})")
    return a, a.shape[1] / w


def hex_rgb(s: str):
    s = s.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)])


def is_colour(a, rgb):
    return (np.abs(a[..., :3] - rgb).sum(axis=-1) <= COLOUR_TOL) & (a[..., 3] >= 250)


def px_centres(a, s):
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww]
    return (xx + 0.5) / s, (yy + 0.5) / s


def box_dist(b, x, y):
    dx = max(b[0] - x, 0, x - b[2])
    dy = max(b[1] - y, 0, y - b[3])
    return float(np.hypot(dx, dy))


def rect_gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0)
    dy = max(a[1] - b[3], b[1] - a[3], 0)
    return float(np.hypot(dx, dy))


def toggle_diff(c, ctl, cv):
    """Canvas with a bar toggle on, then off, then on again (real clicks). Returns (on, off, s, restored, state_off).
    The reference 'on' image is taken after one off/on cycle: Chrome moves a canvas from GPU to CPU raster after
    repeated getImageData reads, and the two rasterise anti-aliased edges a few levels apart (seen on WINDER: every
    edge pixel of the first render of step 01 differed by a median 3/255 from later renders of the same state)."""
    c.click_el(f'input[data-ctl="{ctl}"]')
    c.click_el(f'input[data-ctl="{ctl}"]')
    on, s = canvas_rgba(c, cv)
    c.click_el(f'input[data-ctl="{ctl}"]')
    off, _ = canvas_rgba(c, cv)
    st_off = c.js("window.__latchLayers.state")
    c.click_el(f'input[data-ctl="{ctl}"]')
    again, _ = canvas_rgba(c, cv)
    if DEBUG_DIR and not np.array_equal(on, again):
        for n, im in (("on", on), ("off", off), ("again", again)):
            Image.fromarray(im.astype(np.uint8)).save(DEBUG_DIR / f"toggle_{ctl}_{cv}_{n}_{time.time():.0f}.png")
    return on, off, s, bool(np.array_equal(on, again)), st_off


def side_marks_check(c, view, vis, st, xf):
    """Contacts and pin crosses on the side view. Where: the marker's colour fills a 3 px disc at the contact point
    of the visible carriers (B, mapped by frame B), and no marker colour lies 8.5-16 px around it. Which / how wide:
    the two label lines equal the texts built from the JSON, once each, within 16 px of that point. Nothing else:
    every pixel that the 'contacts' toggle changes lies on an expected marker (7.5 px), an expected pin cross
    (plus-shaped, 5 px arms) or an expected label (box + 5 px)."""
    on, off, s, restored, st_off = toggle_diff(c, "contacts", "side")
    diff = np.any(on != off, axis=2)
    cx, cy = px_centres(on, s)
    zone = np.zeros(diff.shape, bool)
    th = c.js("window.__latchLayers.theme()")
    texts = st["text"].get("side", [])
    to_px = xf["side"][2]
    out = {"contacts": [], "crosses": [], "restored": restored, "contacts_off_drawn": st_off["drawnContacts"]}
    ok = restored and st_off["drawnContacts"] == []
    exp = E.contacts(view, vis)
    for ec in exp:
        sx, sy = to_px([ec["point_B"]])[0]
        r2 = (cx - sx) ** 2 + (cy - sy) ** 2
        zone |= r2 <= 7.5 ** 2
        col = is_colour(on, hex_rgb(th["bad"] if ec["contact"] else th["muted"]))
        core = float(col[r2 <= 3.0 ** 2].mean())
        ring = int(col[(r2 >= 8.5 ** 2) & (r2 <= 16 ** 2)].sum())
        rec = {"name": ec["name"], "point_B": ec["point_B"], "px": [round(sx, 1), round(sy, 1)], "core_marker_frac": round(core, 3),
               "ring_marker_px": ring}
        for key in ("side_line1", "side_line2"):
            hits = [t for t in texts if t["text"] == ec[key]]
            d = [round(box_dist(t["box"], sx, sy), 1) for t in hits]
            rec[key] = {"want": ec[key], "n": len(hits), "dist_px": d}
            ok = ok and len(hits) == 1 and d[0] <= 16
            for t in hits:
                b = t["box"]
                zone |= (cx >= b[0] - 5) & (cx <= b[2] + 5) & (cy >= b[1] - 5) & (cy <= b[3] + 5)
        ok = ok and core == 1.0 and ring == 0
        out["contacts"].append(rec)
    for bx, bz in E.bearing_centres(view, vis):
        sx, sy = to_px([[bx, bz]])[0]
        dx, dy = cx - sx, cy - sy
        zone |= ((np.abs(dx) <= 5.1) & (np.abs(dy) <= 1.6)) | ((np.abs(dy) <= 5.1) & (np.abs(dx) <= 1.6))
        arms = [int((diff & (np.abs(dy) <= 1.1) & (dx >= 1.9) & (dx <= 4.1)).sum()), int((diff & (np.abs(dy) <= 1.1) & (dx <= -1.9) & (dx >= -4.1)).sum()),
                int((diff & (np.abs(dx) <= 1.1) & (dy >= 1.9) & (dy <= 4.1)).sum()), int((diff & (np.abs(dx) <= 1.1) & (dy <= -1.9) & (dy >= -4.1)).sum())]
        out["crosses"].append({"centre_B": [bx, bz], "px": [round(sx, 1), round(sy, 1)], "arm_px": arms})
        ok = ok and min(arms) >= 2
    stray = diff & ~zone
    out["stray_px"] = int(stray.sum())
    if out["stray_px"]:
        ys, xs = np.nonzero(stray)
        out["stray_bbox_css"] = [round(float(xs.min()) / s, 1), round(float(ys.min()) / s, 1), round(float(xs.max()) / s, 1), round(float(ys.max()) / s, 1)]
    out["absent"] = ["-".join(a["groups"]) for a in E.absent_contacts(view, vis)]
    out["drawn_page"] = st["drawnContacts"]
    ok = ok and out["stray_px"] == 0 and sorted(st["drawnContacts"]) == sorted(e["name"] for e in exp)
    return ok, out


def scale_bar_check(c, xf):
    """The 5 mm bar at the foot of the side view runs from x 14 to 14 + 5 k (k from frame B), 2 px thick on y h - 12:
    the run of ink pixels on that row starting at x 14 must end in the pixel that holds 14 + 5 k (the last, partly
    covered pixel may or may not read as ink)."""
    a, s = canvas_rgba(c, "side")
    th = c.js("window.__latchLayers.theme()")
    k = xf["side"][0]
    _, h = xf["side_size"]
    row = int(np.floor((h - 12.5) * s))
    ink = is_colour(a[row], hex_rgb(th["ink"]))
    x = int(round(14 * s))
    n = 0
    while x + n < ink.shape[0] and ink[x + n]:
        n += 1
    end = (14 + 5 * k) * s
    lo, hi = int(np.floor(end)) - x, int(np.ceil(end)) - x
    return lo <= n <= hi, {"ink_run_px": round(n / s, 1), "expected_px": round(5 * k, 2), "allowed_run_px": [lo, hi], "k_px_per_mm": round(k, 3)}


def faces_check(c, view, vis, xf):
    """'every y face (dashed)': the paint the toggle adds lies within 2.2 px of a face outline (frame B) of a part
    that has a visible layer, and every ring of those faces gets dashes along at least 20 % of its length (dash 2 px
    on, 3 px off: 40 % when drawn, 0 when not)."""
    on, off, s, restored, _ = toggle_diff(c, "faces", "side")
    diff = np.any(on != off, axis=2)
    to_px = xf["side"][2]
    parts = {l["part"] for l in view["layers"] if l["id"] in set(vis)}
    lines, cover = [], []
    for f in view["faces"]:
        if f["part"] not in parts:
            continue
        for r in f["rings"]:
            for ring in [r["outer"], *r["holes"]]:
                ls = LineString(to_px(ring + [ring[0]]))
                lines.append(ls)
                pts = [ls.interpolate(d) for d in np.arange(0, ls.length, 1.0)]
                cover.append((f["id"], pts))
    zone_geom = unary_union(lines).buffer(2.2) if lines else Polygon()
    ys, xs = np.nonzero(diff)
    inside = shapely.contains_xy(zone_geom, (xs + 0.5) / s, (ys + 0.5) / s) if len(xs) else np.array([], bool)
    stray = int((~inside).sum())
    # dilate the changed pixels by 2 px, then read each ring's samples on it
    dil = diff.copy()
    for _ in range(2):
        d2 = dil.copy()
        d2[1:] |= dil[:-1]; d2[:-1] |= dil[1:]; d2[:, 1:] |= dil[:, :-1]; d2[:, :-1] |= dil[:, 1:]
        dil = d2
    cov = []
    for fid, pts in cover:
        hit = [dil[min(dil.shape[0] - 1, int(p.y * s)), min(dil.shape[1] - 1, int(p.x * s))] for p in pts]
        cov.append([fid, round(float(np.mean(hit)) if hit else 0.0, 2)])
    low = [x for x in cov if x[1] < 0.2]
    ok = restored and stray == 0 and bool(cov) and not low
    return ok, {"restored": restored, "changed_px": int(diff.sum()), "stray_px": stray, "rings": len(cov),
                "min_ring_cover": min((x[1] for x in cov), default=None), "rings_under_20pct": low, "parts": sorted(parts)}


def _match(cands):
    """Maximum bipartite matching; cands: {left: [right, ...]}. Returns {left: right}."""
    match_r: dict = {}

    def aug(u, seen):
        for v in cands[u]:
            if v in seen:
                continue
            seen.add(v)
            if v not in match_r or aug(match_r[v], seen):
                match_r[v] = u
                return True
        return False

    for u in cands:
        aug(u, set())
    return {u: v for v, u in match_r.items()}


def stack_check(c, view, vis, st, xf):
    """Stack view. Thickness: every visible non-void layer has its own label reading y_to - y_from (JSON), inside
    its box or within 8 px of it (box from frame B); a layer without one must be listed by the page as sent to the
    table; no other number is printed above the ruler. Ruler: exactly the JSON boundaries, once each, plus the axis
    legend; a tick at X(y) for each and no other tick. z grid labels at Z(z). Contacts: the label text from the JSON,
    just above its bar; the bar colour over the visible carriers' y intervals at the contact z, not 0.6 mm outside
    them, and nowhere else on the canvas."""
    ky, kz, to_px = xf["stack"]
    w2, _ = xf["stack_size"]
    top = xf["stack_ruler_top"]
    texts = st["text"].get("stack", [])
    a, s = canvas_rgba(c, "stack")
    th = c.js("window.__latchLayers.theme()")
    out: dict = {}
    by_id = {l["id"]: l for l in view["layers"]}

    # thickness
    lay = [l for l in view["layers"] if l["id"] in set(vis) and l["kind"] != "void"]
    nums = [i for i, t in enumerate(texts) if re.fullmatch(r"\d+\.\d\d", t["text"]) and t["box"][1] < top - 0.5]

    def lbox(l):
        (x0, y0), (x1, y1) = to_px([[l["y_from"], l["extent"]["z"][1]], [l["y_to"], l["extent"]["z"][0]]])
        return [x0, y0, x1, y1]

    cands = {l["id"]: [i for i in nums if texts[i]["text"] == E.thickness(l) and rect_gap(texts[i]["box"], lbox(l)) <= 8.0] for l in lay}
    m = _match(cands)
    unlabelled = [l["id"] for l in lay if l["id"] not in m]
    not_sent = [i for i in unlabelled if i not in set(st.get("stackSkipped") or [])]
    stray_nums = [texts[i]["text"] for i in nums if i not in set(m.values())]
    note_ok = True
    if st.get("stackSkipped"):
        note_ok = any(t["text"] == f"thickness of {len(st['stackSkipped'])} narrow layer(s): see the table" for t in texts)
    out["thickness"] = {"layers": len(lay), "labelled": len(m), "sent_to_table": [i for i in unlabelled if i not in not_sent],
                        "unlabelled_not_sent": not_sent, "numbers_matching_no_layer": stray_nums}
    ok = not not_sent and not stray_nums and note_ok

    # ruler: labels and ticks
    want = E.ruler_values(view, vis)
    legend = "y (mm) →  +y = LeftCam side"
    zone_txt = [t["text"] for t in texts if t["box"][1] >= top - 0.5]
    have = Counter(x for x in zone_txt if x != legend)
    extra = sorted((have - Counter(want)).elements())
    missing = sorted((Counter(want) - have).elements())
    ys = sorted({round(v, 3) + 0.0 for l in view["layers"] if l["id"] in set(vis) for v in (l["y_from"], l["y_to"])})
    tick_x = np.array([to_px([[y, 0.0]])[0][0] for y in ys])
    cols_bad, ticks_missing = [], []
    for r in range(int(np.ceil((top + 1.5) * s)), int(np.floor((top + 5.5) * s))):
        painted = np.nonzero(a[r, :, 3] > 8)[0]
        pc = (painted + 0.5) / s
        pc = pc[pc >= STACK_PAD_L - 1]
        cols_bad += [round(float(x), 1) for x in pc if np.min(np.abs(tick_x - x)) > 1.5]
        ticks_missing += [round(float(x), 1) for x in tick_x if not len(pc) or np.min(np.abs(pc - x)) > 1.0]
    out["ruler"] = {"n": len(want), "extra_labels": extra, "missing_labels": missing, "legend": legend in zone_txt,
                    "paint_off_ticks_px": sorted(set(cols_bad))[:10], "ticks_without_paint_px": sorted(set(ticks_missing))[:10]}
    ok = ok and not extra and not missing and legend in zone_txt and not cols_bad and not ticks_missing

    # z grid labels
    zbad = []
    s0, s1 = xf["stack_z"]
    zl = [t for t in texts if re.fullmatch(r"z-?\d+", t["text"])]
    for z, txt in E.z_grid(s0, s1):
        zy = to_px([[0.0, z]])[0][1]
        hits = [t for t in zl if t["text"] == txt and t["box"][1] - 0.5 <= zy <= t["box"][3] + 0.5]
        if len(hits) != 1:
            zbad.append([txt, round(zy, 1), [t["box"] for t in zl if t["text"] == txt]])
    zextra = sorted(set(t["text"] for t in zl) - {txt for _, txt in E.z_grid(s0, s1)})
    out["z_labels"] = {"n": len(E.z_grid(s0, s1)), "misplaced": zbad, "extra": zextra}
    ok = ok and not zbad and not zextra

    # contacts: label and bar
    bad_rgb = hex_rgb(th["bad"])
    allowed = np.zeros(a.shape[:2], bool)
    cx, cy = px_centres(a, s)
    crec = []
    for ec in E.contacts(view, vis):
        zc = to_px([[0.0, ec["point_B"][1]]])[0][1]
        col = is_colour(a, hex_rgb(th["bad"] if ec["contact"] else th["muted"]))
        hits = [t for t in texts if t["text"] == ec["stack_label"]]
        rec = {"name": ec["name"], "label": ec["stack_label"], "n_labels": len(hits), "z_px": round(zc, 1)}
        lab_ok = len(hits) == 1
        if hits:
            b = hits[0]["box"]
            lx = max(2.0, min(to_px([[ec["iv"][0][0], 0.0]])[0][0], w2 - 4 - (b[2] - b[0])))
            rec["label_box"] = [round(v, 1) for v in b]
            rec["label_left_expected"] = round(lx, 1)
            lab_ok = lab_ok and abs(b[0] - lx) <= 1.0 and zc - 10 <= b[3] <= zc - 2
        bar_in, bar_out = [], []
        row = int(zc * s)
        for y_a, y_b in ec["iv"]:
            xa, xb = to_px([[y_a, 0.0]])[0][0], to_px([[y_b, 0.0]])[0][0]
            allowed |= (cx >= xa - 1.5) & (cx <= xb + 1.5) & (np.abs(cy - zc) <= 2.6)
            for f in (0.1, 0.25, 0.5, 0.75, 0.9):
                bar_in.append(bool(col[row, int((xa + f * (xb - xa)) * s)]))
        for yo in (ec["iv"][0][0] - 0.6, ec["iv"][-1][1] + 0.6):
            xo = to_px([[yo, 0.0]])[0][0]
            if STACK_PAD_L < xo < w2 - STACK_PAD_R:
                bar_out.append(bool(col[row, int(xo * s)]))
        rec["bar_colour_inside"] = bar_in
        rec["bar_colour_0_6mm_outside"] = bar_out
        lab_ok = lab_ok and all(bar_in) and not any(bar_out)
        ok = ok and lab_ok
        crec.append(rec)
    stray_bar = int((is_colour(a, bad_rgb) & ~allowed).sum())
    out["contacts"] = crec
    out["bar_colour_elsewhere_px"] = stray_bar
    ok = ok and stray_bar == 0 and sorted(r["name"] for r in crec) == sorted(st["drawnContacts"])
    return ok, out


def voids_check(c, view, vis, xf):
    """'voids (slots, counterbores)' toggle on the side view: the paint it removes lies inside the void outlines
    (frame B, + 2.5 px for the dashed outline) and nowhere else, and every void loses hatch paint over at least 10 %
    of its area (hatch 1.2 px every 8 px diagonally, about 30 % when drawn, 0 when not)."""
    on, off, s, restored, _ = toggle_diff(c, "voids", "side")
    diff = np.any(on != off, axis=2)
    to_px = xf["side"][2]
    voids = [l for l in view["layers"] if l["id"] in set(vis) and l["kind"] == "void"]
    polys = {l["id"]: unary_union([Polygon(to_px(r["outer"]), [to_px(h) for h in r["holes"]]) for r in l["rings"]]).buffer(0) for l in voids}
    zone = unary_union(list(polys.values())).buffer(2.5) if polys else Polygon()
    ys, xs = np.nonzero(diff)
    X, Y = (xs + 0.5) / s, (ys + 0.5) / s
    stray = int((~shapely.contains_xy(zone, X, Y)).sum()) if len(X) else 0
    per = {i: round(float(shapely.contains_xy(P, X, Y).sum()) / max(P.area * s * s, 1.0), 3) for i, P in polys.items()}
    ok = restored and stray == 0 and bool(per) and all(v >= 0.1 for v in per.values())
    return ok, {"restored": restored, "changed_px": int(diff.sum()), "stray_px": stray, "changed_fraction_per_void": per}


def colour_check(c, view, vis, st, xf):
    """Which shape is which row: the table swatch of a layer has the RGB the canvases draw that layer in. Read where
    the layer is the only one painted (its shape minus every other visible layer, 4 px inside, off the grid lines,
    labels and markers), on both canvases; median RGB within COLOUR_TOL of the swatch. Hatched voids are skipped.
    Layers with no such region (identical outlines, fully covered) are counted, not tested."""
    sw = c.js("Object.fromEntries([...document.querySelectorAll('.ll-table tbody tr')].map(tr=>[tr.dataset.id,"
              "getComputedStyle(tr.querySelector('.ll-sw')).backgroundColor]))")
    by_id = {l["id"]: l for l in view["layers"]}
    bar_z = [xf["stack"][2]([[0.0, ec["point_B"][1]]])[0][1] for ec in E.contacts(view, vis)]   # stack contact bars
    out = {"checked": [], "no_free_region": [], "bad": []}
    for cv, shape, grid in (("side", side_shape, (5, 5)), ("stack", stack_shape, (None, 10))):
        a, s = canvas_rgba(c, cv)
        sx, sz = xf[cv][0], xf[cv][1]
        shp = {i: shape(by_id[i]) for i in vis}
        for i in vis:
            if by_id[i]["kind"] == "void":
                continue
            others = unary_union([shp[j] for j in vis if j != i]) if len(vis) > 1 else Polygon()
            pts = lattice(shp[i].difference(others), sx, sz, *grid)
            pix = [q for q in xf[cv][2](pts) if not _excluded({"sx": q[0], "sy": q[1]}, st, cv)
                   and not (cv == "stack" and any(abs(q[1] - zc) < 5 for zc in bar_z))]
            if len(pix) < 3:
                out["no_free_region"].append([cv, i])
                continue
            rgb = np.median(np.array([a[int(y * s), int(x * s), :3] for x, y in pix]), axis=0)
            want = np.array([int(v) for v in re.findall(r"[\d.]+", sw[i])[:3]])
            d = int(np.abs(rgb - want).sum())
            out["checked"].append([cv, i, d])
            if d > COLOUR_TOL:
                out["bad"].append([cv, i, rgb.tolist(), want.tolist()])
    ok = not out["bad"] and bool(out["checked"])
    out["n_checked"] = len(out["checked"])
    out["max_diff"] = max((x[2] for x in out["checked"]), default=None)
    out["checked"] = out["checked"][:6]
    return ok, out


def colour_every_layer_check(c, data, src):
    """colour_check for every non-void layer of a source, each shown alone through the page API (solo by click is
    steps 02-05), so layers that others cover everywhere in the full view are tested too. Restores 'show all'."""
    view = data["views"][src]
    out = {"layers": 0, "bad": [], "max_diff": 0}
    try:
        for l in view["layers"]:
            if l["kind"] == "void":
                continue
            c.js(f"window.__latchLayers.solo({json.dumps(l['id'])})")
            st = c.js("window.__latchLayers.state")
            o, d = colour_check(c, view, [l["id"]], st, expected_xf(c, view["layers"], [l["id"]]))
            out["layers"] += 1
            out["max_diff"] = max(out["max_diff"], d["max_diff"] or 0)
            if not o or d["no_free_region"]:
                out["bad"].append([l["id"], d["bad"], d["no_free_region"]])
    finally:
        c.js("window.__latchLayers.solo(null)")
    return not out["bad"] and out["layers"] > 0, out


def table_check(c, view, vis, hidden):
    """Every row of the layer table against the JSON: id order, label, kind, y from, y to, thickness (y_to - y_from),
    z min, z max, area, provenance, and the tooltip (outline, source, provenance, note); the show box and the greyed
    state against the step's hidden / visible set."""
    rows = c.js("[...document.querySelectorAll('.ll-table tbody tr')].map(tr=>({id:tr.dataset.id,"
                "cells:[...tr.cells].map(td=>td.textContent.trim()),checked:!!tr.querySelector('input[data-act=\"vis\"]').checked,"
                "off:tr.classList.contains('off'),title:tr.title}))")
    want = E.table_rows(view, vis, hidden)
    bad = []
    if [r["id"] for r in rows] != [w["id"] for w in want]:
        bad.append(["row ids", [r["id"] for r in rows][:5]])
    by = {l["id"]: l for l in view["layers"]}
    for r, w in zip(rows, want):
        lab = w["label"] + (" ⚠" if by[w["id"]].get("note") else "")
        l = by[w["id"]]
        tip = (f"{l['outline']}\nsource: {l['source']}\nprovenance: {l['provenance']}" + (f"\n{l['note']}" if l.get("note") else "")
               + (f"\n{l['exception']}" if l.get("exception") else ""))
        got = [r["cells"][2], r["cells"][3], *r["cells"][4:10], r["cells"][10], r["checked"], r["off"], r["title"]]
        exp = [lab, w["kind"], *w["cells"], w["provenance"], w["checked"], w["off"], tip]
        if got != exp:
            bad.append([w["id"], got, exp])
    return not bad, {"rows": len(rows), "mismatch": bad[:6]}


def lists_check(c, view, data, src):
    """The contact list, the bearing list and the notes under the table, and the source badge, against the JSON."""
    items = [E.norm(x) for x in c.js("[...document.querySelectorAll('.ll-contacts li')].map(li=>li.textContent)")]
    want = E.contact_list_items(view) + E.bearing_list_items(view) + E.note_items(view, data["provenance_note"])
    missing = [w for w in want if items.count(w) != 1]
    extra = [i for i in items if i not in want]
    status = E.norm(c.js("document.querySelector('.ll-bar [data-ctl=\"status\"]').textContent"))
    badge = "CAD geometry · nominal" if src == "cad" else "spec · NOT BUILT · not validated"
    badge_ok = status.startswith(badge) and E.norm(view["label"]) in status and E.norm(view["pose"]) in status
    if src == "cad":
        badge_ok = badge_ok and "not validated" not in status
    return not missing and not extra and badge_ok, {"items": len(items), "missing": missing[:4], "extra": extra[:4], "status": status[:160]}


def statements_check(c, data, src, vis, hidden=()):
    """All of the above for one state of the view. Returns (ok, details)."""
    view = data["views"][src]
    st = c.js("window.__latchLayers.state")
    xf = expected_xf(c, view["layers"], vis)
    res = {}
    ok = True
    for name, (o, d) in (("side_marks", side_marks_check(c, view, vis, st, xf)), ("scale_bar", scale_bar_check(c, xf)),
                         ("stack", stack_check(c, view, vis, st, xf)), ("table", table_check(c, view, vis, hidden)),
                         ("lists", lists_check(c, view, data, src)), ("colour", colour_check(c, view, vis, st, xf))):
        res[name] = {"pass": o, **d}
        ok = ok and o
    return ok, res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=None)
    ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
    ap.add_argument("--quick", action="store_true", help="do not wait for the twin run before the last screenshot (pytest)")
    ap.add_argument("--debug-dir", type=Path, default=None)
    a = ap.parse_args(argv)
    global DEBUG_DIR
    DEBUG_DIR = a.debug_dir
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
            sm = kw.get("statements") or {}
            failed = {k: v for k, v in sm.items() if not v.get("pass")}
            brief = {k: v for k, v in kw.items() if k != "statements"}
            print(("PASS " if passed else "FAIL ") + name + " " + json.dumps(brief)[:400]
                  + (" statements failed: " + json.dumps(failed, ensure_ascii=False)[:1500] if failed else ""))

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
        sm_ok, sm = statements_check(c, data, "cad", ids(cad))
        voids = [l["id"] for l in cad["layers"] if l["kind"] == "void"]
        vd_ok, vd = voids_check(c, cad, ids(cad), expected_xf(c, cad["layers"], ids(cad)))
        c.click_el('input[data-ctl="voids"]')
        vo_ok, vo = statements_check(c, data, "cad", [i for i in ids(cad) if i not in voids])
        c.click_el('input[data-ctl="voids"]')
        sm["voids_toggle"] = {"pass": vd_ok and vo_ok and bool(voids), "voids": voids, "diff": vd,
                              "voids_off_statements": {k: v["pass"] for k, v in vo.items()}}
        sm_ok = sm_ok and sm["voids_toggle"]["pass"]
        ce_ok, ce = colour_every_layer_check(c, data, "cad")
        sm["colour_every_layer"] = {"pass": ce_ok, **ce}
        sm_ok = sm_ok and ce_ok
        step("01 Layers toggle opens the layer view, CAD source, every layer painted on both canvases; side view from -y with -y on top; "
             "labels not overprinted (stack and side), every y boundary labelled; markers, carrier lines, thickness labels, ruler, table and lists as the JSON states",
             zoom and st["src"] == "cad" and len(st["drawnSide"]) == n == len(st["drawnStack"]) and px_ok and order_ok and cap_ok
             and not over_cad and not miss_cad and not ord_cad and sorted(st["drawnContacts"]) == ["nut-sear", "sear-trigger"] and sm_ok,
             layers=n, pixels=px, statements=sm, side_order_near_last=order_ok, caption=st["sideCaption"], stack_overprint=over_cad,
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
            sm_ok, sm = statements_check(c, data, "cad", [lid])
            step(f"{2 + k:02d} solo {lid}: only it is painted, on both canvases; its thickness and y boundaries, no contact or cross",
                 st["solo"] == lid and px_ok and abs(lay["extent"]["z"][0] - zmin) < 0.01 and sm_ok,
                 y=[lay["y_from"], lay["y_to"]], z_min=lay["extent"]["z"][0], expected_z_min=zmin, pixels=px, statements=sm, png=png)
        c.click_el('tr[data-id="TriggerRight-1#band0"] button[data-act="solo"]')   # back to all

        # 06 hide the sear with its checkbox: the sear is not painted and neither are its two contacts
        c.click_el('tr[data-id="Sear-1#band0"] input[data-act="vis"]')
        st = c.js(S)
        c.shot(a.out / "vis07_06_cad_sear_hidden.png")
        rest = [i for i in ids(cad) if i != "Sear-1#band0"]
        px_ok, px = pixel_check(c, cad["layers"], rest, ["Sear-1#band0"])
        sm_ok, sm = statements_check(c, data, "cad", rest, ["Sear-1#band0"])
        step("06 hide Sear-1 (checkbox): not painted, its contacts and its pivot cross gone",
             px_ok and st["drawnContacts"] == [] and "Sear-1#band0" not in st["drawnSide"] and sm_ok,
             hidden=st["hidden"], contacts=st["drawnContacts"], pixels=px, statements=sm, png="vis07_06_cad_sear_hidden.png")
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
        fc_ok, fc = faces_check(c, cad, trig_ids, expected_xf(c, cad["layers"], trig_ids))
        sm_ok, sm = statements_check(c, data, "cad", trig_ids, [i for i in ids(cad) if i not in trig_ids])
        step("07 trigger halves only, every y face dashed (on the face outlines of the shown parts only), y0 band selected",
             sorted(st["drawnSide"]) == trig_ids and st["sel"] == "TriggerLeft-1#band0" and px_ok and fc_ok and sm_ok,
             drawn=st["drawnSide"], faces_of_trigger=sum(1 for f in cad["faces"] if f["part"].startswith("Trigger")), pixels=px,
             faces=fc, statements=sm, png="vis07_07_trigger_halves_faces.png")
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
        sm_ok, sm = statements_check(c, data, "cad", sorted(keep), [i for i in ids(cad) if i not in keep])
        step("08 contact with carriers hidden: label and bar give the visible pair's y width only, the carrier line names the visible pair only; "
             "labels inside the canvas, not overprinted",
             any(want_side in t for t in side_txt) and want_stack in stack_txt and reddish(pr_in) and not reddish(pr_out) and not over8 and sm_ok,
             overprint=over8, statements=sm,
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
        st_ok, stm = statements_check(c, data, "spec", ids(spec))
        ce_ok, ce = colour_every_layer_check(c, data, "spec")
        stm["colour_every_layer"] = {"pass": ce_ok, **ce}
        st_ok = st_ok and ce_ok
        step("09 v3 spec: every layer painted, nut-sear on the catch insert x nose dowel, sear-trigger on the tail dowel x blade insert; "
             "labels not overprinted (stack and side), every y boundary labelled; markers, carrier lines, thickness labels, ruler, table, lists and badge as the JSON states",
             st["src"] == "spec" and len(st["drawnSide"]) == len(spec["layers"]) and sorted(st["drawnContacts"]) == ["nut-sear", "sear-trigger"]
             and sm["nut-sear"]["carried_by"] == [["nut#insert", "sear#nose"]] and sm["sear-trigger"]["carried_by"] == [["sear#tail", "trig#insert"]]
             and px_ok and not over and not miss and not ordr and st_ok,
             layers=len(spec["layers"]), contacts={k: [v["carried_by"], v["y_width_mm"]] for k, v in sm.items()}, pixels=px, statements=stm,
             stack_overprint=over, ruler_missing=miss, ruler_n=nr, ruler_out_of_order=ordr, thickness_in_table_only=st["stackSkipped"], png="vis07_09_spec_all_layers.png")

        # 10 spec sear stack alone (+ nut): hide the trigger and the pivot pins with their checkboxes
        for l in spec["layers"]:
            if l["group"] == "trigger" or l["kind"] == "pin":
                c.click_el(f'tr[data-id="{l["id"]}"] input[data-act="vis"]')
        st = c.js(S)
        c.shot(a.out / "vis07_10_spec_sear_and_nut.png")
        want = sorted(l["id"] for l in spec["layers"] if l["group"] in ("nut", "sear"))
        px_ok, px = pixel_check(c, spec["layers"], want, [i for i in ids(spec) if i not in want])
        sm_ok, sm = statements_check(c, data, "spec", want, [i for i in ids(spec) if i not in want])
        step("10 spec: trigger and pins hidden; nut, sear centre plate, cheeks and dowels remain; nut-sear contact only, no pin cross",
             sorted(st["drawnSide"]) == want and px_ok and sm_ok,
             drawn=st["drawnSide"], pixels=px, statements=sm, png="vis07_10_spec_sear_and_nut.png")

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
