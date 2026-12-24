"""TWIN-CLEAN-UI (Gabriel 12-13): the saved settings are applied at load, and the view cube gives the clicked views.

Gabriel: "at startup the settings aren't respected, like it starts in dark mode but the background is white, starts
with black mesh but it displays white, gets only updated when I click the option again". The page's ?bootcheck probe
(boot_check.js) reads, per setting, the control and the scene's own value (3D background colour, FE mesh line colour
drawn, effort / FE / outline state, FE picture options). Visit 1 clicks the controls (remembered); visit 2, same
browser profile, phone size and the run held back 70 s (?slowload, beyond the old 60 s wait), only reads. Then
?bootcheck=cube clicks faces, edges and corners and reads the camera direction. Headless Edge/Chrome via dump_dom.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "checks"))
from headless_dump import dump_dom  # noqa: E402

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
PAGE_BUILDS = ("p2_sized",)  # conftest: the page's answer is solved before the browser's clock starts (no ?build=: the default)
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


def _visit(tmp_path, base: str, q: str, size: str = "1600,1000", budget: int = 120000) -> dict:
    out = dump_dom(
        [BROWSER, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--disable-sync",
         "--disable-extensions", "--disable-features=msImplicitSignin", f"--user-data-dir={tmp_path / 'prof'}",
         f"--window-size={size}", f"--virtual-time-budget={budget}", "--dump-dom",
         f"{base}/web/3d/ws_v/a/index.html?{q}&nodense=1&shadows=0"],
        tmp_path / "prof", timeout=400,
    )
    m = re.search(r'<pre id="va-boot-check"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "boot check did not run (page failed to load?)"
    return json.loads(html.unescape(m.group(1)))


def test_a_profile_stays_with_one_browser(tmp_path, monkeypatch):
    """GH-TESTS-GREEN: Edge prints nothing on visit 1 (Chrome takes it) and would print on visit 2: visit 2 still runs on
    the profile visit 1 saved in. A profile Edge printed for stays Edge's."""
    import headless_dump as hd

    ran, edge_prints = [], [False]

    def once(args, profile, timeout):
        name = Path(args[0]).name
        ran.append((name, Path(profile).name))
        assert f"--user-data-dir={profile}" in args
        if name == "msedge.exe" and not edge_prints[0]:
            return ""
        Path(profile).mkdir(exist_ok=True)
        return "<html>"

    monkeypatch.setattr(hd, "_dump_once", once)
    monkeypatch.setattr(hd, "CHROME", str(tmp_path / "chrome.exe"))
    (tmp_path / "chrome.exe").write_bytes(b"")

    def visit(name):
        assert hd.dump_dom(["msedge.exe", f"--user-data-dir={tmp_path / name}"], tmp_path / name, 1) == "<html>"

    visit("p")
    edge_prints[0] = True
    visit("p")
    visit("q")
    visit("q")
    assert ran == [("msedge.exe", "p"), ("chrome.exe", "p_chrome"), ("chrome.exe", "p_chrome"), ("msedge.exe", "q"), ("msedge.exe", "q")]


def test_probe_is_lf_and_local():
    for p in (HERE / "boot_check.js", HERE.parents[1] / "viewcube.js"):
        b = p.read_bytes()
        assert b"\r\n" not in b and b"http" not in b, p.name


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless check")
def test_settings_applied_at_load_slow_and_phone(tmp_path, twin_server):
    r = _visit(tmp_path, twin_server, "bootcheck=set:theme=dark,colour=fe,mesh=black,outlines=off,feedge=on,fetrue=on")
    assert r["pass"] is True, r
    r2 = _visit(tmp_path, twin_server, "bootcheck=read&slowload=70000", size="390,844", budget=240000)
    assert r2["controls"]["theme"] == "dark" and r2["controls"]["mesh"] == "black" and r2["controls"]["outlines"] == "off", r2
    assert r2["scene"]["bg"] == "#1e2227" and r2["scene"]["mesh_line"] == "#000000" and r2["scene"]["fe_on"], r2
    assert r2["match"] == {k: True for k in ("theme", "colour", "mesh", "outlines", "feedge", "fetrue")}, r2
    assert r2["scene"]["ws_ready"] == "1", r2  # the workstation panels boot on a slow start too


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless check")
def test_view_cube_views_and_removed_controls(tmp_path, twin_server):
    r = _visit(tmp_path, twin_server, "bootcheck=cube")
    assert r["pass"] is True, r
    assert len(r["rows"]) == 12 and all(x["deg"] < 0.5 and x["reachable"] for x in r["rows"]), r["rows"]
    assert r["home"]["deg"] < 0.5 and r["home"]["view"] == "hero", r["home"]
    assert r["drag"]["pass"] is True, r["drag"]  # Gabriel 12-21: a drag on the cube orbits, a still click picks
    assert r["cam_buttons"] == ["trigger"] and r["look_buttons"] == 0, r
    cp = r["controls_present"]
    assert cp["viewcube"] and cp["cube-home"] and not cp["build-3d"] and not cp["va-feheld"] and not cp["btn-fit-sel"], cp
