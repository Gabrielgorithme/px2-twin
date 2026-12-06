"""TWIN-EDGE: the dark theme on every sub-window, by numbers (ws_v/a/theme_check.js, ws/theme.js).

Run from PowerShell, not Git Bash (docs/twin_ui/README.md).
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
from headless_dump import dump_dom  # noqa: E402

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


def _run(tmp_path, base: str, query: str, pre_id: str, size: str = "1600,1000") -> dict:
    out = dump_dom(
        [BROWSER, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", f"--window-size={size}", "--virtual-time-budget=120000",
         "--dump-dom", f"{base}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&{query}"],
        tmp_path / "prof", timeout=420,
    )
    m = re.search(rf'<pre id="{pre_id}"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), f"{pre_id} did not run (page failed to load?)"
    return json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


def test_light_colours_are_kept_and_dark_map_is_complete():
    t = (V3D / "ws" / "theme.js").read_text(encoding="utf-8")
    assert "return c;" in t and "if (!state.dark" in t  # light: the colour is handed on as it was
    for f in ("sec2d.js", "plot.js"):
        assert "themedContext" in (V3D / "ws" / f).read_text(encoding="utf-8")


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_dark_everything(tmp_path, twin_server):
    r = _run(tmp_path, twin_server, "themecheck=1", "va-theme-check")
    assert r["canvas_offenders"] == [] and r["dom"]["offenders"] == [] and r["dom"]["light"] == [], {
        "canvas": r["canvas_offenders"], "dom": r["dom"]["offenders"], "light": r["dom"]["light"], "canvases": r["canvases_after"]
    }
    assert r["unmapped"] == [] and r["effort"]["unchanged"] and r["effort"]["collide"] == [], r
    assert r["paint"]["min_text"] >= 4.5 and r["paint"]["min_series"] >= 3, r["paint"]
    assert r["paint"]["hatch_on_plate"] >= r["paint"]["hatch_on_plate_light"], r["paint"]
    assert r["dom"]["min_contrast"] >= 4.5 and r["dom"]["texts"] > 500
    assert r["pass"] is True, r
