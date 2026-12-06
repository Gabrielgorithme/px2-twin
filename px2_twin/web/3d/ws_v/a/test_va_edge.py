"""TWIN-EDGE: thin part outlines, in numbers (ws_v/a/edge_check.js). Browser self-check on the folder's one app server.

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


def test_files_lf_no_external_urls():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    for p in [HERE / "edge_check.js", HERE / "theme_check.js", V3D / "ws" / "theme.js", V3D / "looks.js"]:
        b = p.read_bytes()
        assert b"\r\n" not in b, p.name
        assert not pat.search(b.decode("utf-8")), p.name


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_outlines_tell_same_colour_parts_apart(tmp_path, twin_server):
    r = _run(tmp_path, twin_server, "edgecheck=1", "va-edge-check")
    assert set(r) == {"light/effort", "light/materials", "dark/effort", "dark/materials"}
    for k, v in r.items():
        assert v["joints_px"] > 500, (k, v)
        assert v["told_apart_pct"] >= 85 and v["plain_told_apart_pct"] >= 85, (k, v)  # on by default, no toggle pressed
        assert v["inner_px_changed_pct"] <= 8, (k, v)  # quiet: little drawn inside a part, away from every joint
