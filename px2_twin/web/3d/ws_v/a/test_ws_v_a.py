"""TWIN-UI3-A: the "one canvas" workstation variation (/web/3d/ws_v/a/index.html).

Static: the page keeps every control id of ws.html (so viewer.js and ws/workstation.js run unchanged), loads the
shared modules read-only, no external URL, LF endings. Browser: the page's own ?vacheck=1 self-check in headless
Edge/Chrome on the folder's one app server (conftest.py), at 1920 x 1080 and at 375 px wide. Run from PowerShell,
not Git Bash (docs/twin_ui/README.md: --dump-dom returns empty under Git Bash).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
V3D = HERE.parents[1]
sys.path.insert(0, str(V3D / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from headless_dump import dump_dom  # noqa: E402

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)
OWN = [HERE / "index.html", HERE / "a.css", HERE / "a.js", HERE / "va_shots.py", HERE / "test_ws_v_a.py"]


def test_page_keeps_every_control_of_the_workstation():
    ws = (V3D / "ws.html").read_text(encoding="utf-8")
    page = (HERE / "index.html").read_text(encoding="utf-8")
    ids_ws = set(re.findall(r'\bid="([^"]+)"', ws))
    ids_a = set(re.findall(r'\bid="([^"]+)"', page))
    # the old layout's containers are the only ids that may go (the stage, rails and tray replace them)
    gone = ids_ws - ids_a
    assert gone <= {"ws-sub", "ws-view-src"}, sorted(gone)
    # TWIN-CLEAN-UI (Gabriel 12-13): "remove the "engineering" display mode", "orthographic views menu should be a little
    # cube instead like in fusion", "Trigger close up button I really want to keep, but that's the only one I use", and
    # the build picker ("I'm not sure if I need it"): those controls are gone from both pages; the cube is drawn by viewer.js
    for sel in ('data-look=', 'data-view=', 'data-cam="hero"', 'data-cam="side"', 'data-cam="top"', 'data-cam="cam"',
                'id="btn-fit-sel"', 'id="build-3d"'):
        assert sel not in page and sel not in ws, sel
    for sel in ('data-cam="trigger"',
                'data-drawer="left"', 'data-drawer="right"', 'href="/panels"', "present=trigger", "present=shot", "present=45", "record"):
        assert sel in page, sel


def test_page_loads_the_shared_modules_unchanged():
    page = (HERE / "index.html").read_text(encoding="utf-8")
    assert '<script type="module" src="/web/3d/viewer.js"></script>' in page
    assert '<script type="module" src="/web/3d/ws/workstation.js"></script>' in page
    assert 'searchParams.set("build", "p2_sized")' in page  # default build as ws.html (TWIN-FIX3: was p2_pick)
    im = json.loads(re.search(r'<script type="importmap">(.*?)</script>', page, re.S).group(1))["imports"]
    assert im["three"] == "/web/3d/vendor/three/three.module.min.js"


def test_no_external_urls_and_lf():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    for p in OWN:
        b = p.read_bytes()
        assert b"\r\n" not in b, f"CRLF in {p.name}"
        t = b.decode("utf-8")
        if p.suffix in (".html", ".js", ".css"):
            assert not pat.search(t), f"external URL in {p.name}"
            assert "cdn" not in t.lower(), p.name


def _check(tmp_path, base: str, size: str) -> dict:
    out = dump_dom(
        [BROWSER, "--headless=new", *gpu_flags(),
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", f"--window-size={size}", "--virtual-time-budget=90000",
         "--dump-dom", f"{base}/web/3d/ws_v/a/index.html?build=p2_pick&vacheck=1&nodense=1&shadows=0"],
        tmp_path / "prof", timeout=300,
    )
    m = re.search(r'<pre id="va-check"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "va self-check did not run (page failed to load?)"
    return json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_one_canvas_desktop(tmp_path, twin_server):
    r = _check(tmp_path, twin_server, "1920,1080")
    assert r["missing_ids"] == [] and r["has_looks"], r
    assert r["sections_visible"] == 5 and r["curves_visible"] == 7, "2D and 3D together by default"
    assert not r["phone"] and r["view_css"] == r["inner"], "the 3D view fills the page"
    assert all(n > 0 for n in r["inked"].values()), r["inked"]
    assert r["min_text_px"] >= 13, r["min_text_where"]
    assert r["overlaps"] == [] and r["view_offset"] and r["leaders"] >= 3
    assert r["focus_width"][1] > 1.5 * r["focus_width"][0] and r["focus_cam_on"] and r["focus_others_hidden"] and r["unfocus_ok"]
    assert r["matrix_opens"] and r["scrub_moved"]
    assert r["pass"] is True, r


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_one_canvas_phone(tmp_path, twin_server):
    r = _check(tmp_path, twin_server, "375,812")
    assert r["missing_ids"] == []
    # a headless window is at least ~480 px wide: still the phone layout (up to 767 px); the 375 px picture is va_shots.py
    assert r["phone"] and r["view_css"][0] == r["inner"][0] and r["sections_visible"] == 5 and all(n > 0 for n in r["inked"].values())
    assert r["min_text_px"] >= 13, r["min_text_where"]
    assert r["pass"] is True, r
