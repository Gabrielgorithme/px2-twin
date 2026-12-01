"""Tests for the 3D viewer (VIS-01) and the mesh pipeline. Owned by VIS.

Fast tests check the committed mesh set, the pipeline's name/frame/material logic, that the
viewer is served by the existing app with no external URL, and that the vendored three.js is
complete. The browser test runs the viewer's in-page self-test in headless Edge/Chrome and is
skipped when no browser is installed.
"""

from __future__ import annotations

import copy
import json
import re
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import mesh_pipeline as mp  # noqa: E402

WEB = REPO / "px2_twin" / "web"
V3D = WEB / "3d"
MESH_ID = "px2_2026-11-15"
MESH = REPO / "data" / "meshes" / MESH_ID


def manifest() -> dict:
    return json.loads((MESH / "parts.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ pipeline output
def test_manifest_is_frame_b_and_named():
    m = manifest()
    assert m["frame"] == "B" and m["units"] == "mm"
    assert m["frame_check"]["status"] == "PASS"
    assert m["frame_check"]["distance_mm"] <= mp.FRAME_TOL_MM
    assert m["n_parts"] == len(m["parts"]) == 191
    nodes = [p["node"] for p in m["parts"]]
    assert len(set(nodes)) == len(nodes), "node names must be unique"
    for p in m["parts"]:
        assert p["node"] == f"{p['product']}#{p['occurrence']}"
        assert not p["product"].startswith("NAUO"), "CAD product name not resolved"
        assert p["material_class"] != "unassigned", p["node"]
        assert p["material_provenance"] == "assumed"
    assert set(m["assemblies"]) == {"PX2", "A. Arm", "A. Cam", "A. Handles", "A. Riser_Load", "A. Slider", "MirrorA. Cam"}


def test_glb_matches_manifest_mm_with_normals():
    trimesh = pytest.importorskip("trimesh")
    m = manifest()
    s = trimesh.load(str(MESH / "px2.glb"), force="scene", process=False)
    names = {s.graph[n][1] for n in s.graph.nodes_geometry}
    assert names == {p["node"] for p in m["parts"]}
    lo, hi = s.bounds
    assert 370 < hi[0] - lo[0] < 390, "x span must be ~378 mm (mm, not m)"
    for n in s.graph.nodes_geometry:
        T, _ = s.graph[n]
        assert abs(T - __import__("numpy").eye(4)).max() < 1e-9, "vertices must be baked in frame B"
    raw = (MESH / "px2.glb").read_bytes()
    n = int.from_bytes(raw[12:16], "little")
    gj = json.loads(raw[20:20 + n])
    assert all("NORMAL" in pr["attributes"] for me in gj["meshes"] for pr in me["primitives"])


def test_frame_check_fails_on_preload_frame():
    """The check must fail if the export were in P (x shifted by 5.24 mm)."""
    m = manifest()
    parts = copy.deepcopy(m["parts"])
    snap = REPO / "data" / "cad_snapshots" / "2026-11-29_baseline.json"
    assert mp.frame_check(parts, snap)["status"] == "PASS"
    for p in parts:
        for corner in p["bbox_B"]:
            corner[0] -= 5.24
    assert mp.frame_check(parts, snap)["status"] == "FAIL"


def test_material_rules():
    assert mp.material_for("Sear")[0] == "steel"
    assert mp.material_for("25mm Limb") == ("gfrp", "GFRP UD glass-epoxy (bow limb)")
    assert mp.material_for("LoadPrimaryString^PX2")[0] == "dyneema"
    assert mp.material_for("Mirror6X25")[0] == "steel"
    assert mp.material_for("PlateMidarmV2")[0] == "aluminium"
    assert mp.material_for("Widget")[0] == "unassigned"


@pytest.mark.skipif(not mp.default_step_path().exists(), reason="PX2.STEP not available on this PC")
def test_step_structure_resolves_names():
    st = mp.parse_step_structure(mp.default_step_path())
    assert st["n_products"] == 92
    assert len(st["occurrences"]) == 197
    prods = {o["product"] for o in st["occurrences"].values()}
    assert {"NutV2", "Sear", "LeftCam", "A. Cam"} <= prods
    assert st["header_time"].startswith("2026-11-15")


# ------------------------------------------------------------------ served offline by the app
def _own_web_files():
    for p in list(V3D.glob("*.js")) + list(V3D.glob("*.html")) + list(V3D.glob("*.css")) + [
        WEB / "index.html", WEB / "view_switch.js"]:
        yield p


def test_no_external_urls():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    for p in _own_web_files():
        txt = p.read_text(encoding="utf-8")
        assert not pat.search(txt), f"external URL in {p.name}"
        assert "cdn" not in txt.lower(), f"CDN reference in {p.name}"


def test_importmap_points_at_vendored_three():
    html = (V3D / "index.html").read_text(encoding="utf-8")
    im = json.loads(re.search(r'<script type="importmap">(.*?)</script>', html, re.S).group(1))["imports"]
    assert (REPO / "px2_twin" / im["three"].lstrip("/")).exists()
    addons = REPO / "px2_twin" / im["three/addons/"].lstrip("/")
    for f in ("OrbitControls.js", "GLTFLoader.js", "BufferGeometryUtils.js", "RoomEnvironment.js"):
        assert (addons / f).exists(), f
    # the minified build declares the revision under a short name and exports it as REVISION
    src = (V3D / "vendor" / "three" / "three.module.min.js").read_text(encoding="utf-8")
    alias = re.search(r"\b(\w+) as REVISION\b", src).group(1)
    assert re.search(rf"\b{re.escape(alias)}\s*=\s*[\"']170[\"']", src), "vendored three.js must be r170"
    # every relative import inside the viewer resolves to a file
    for js in V3D.glob("*.js"):
        for rel in re.findall(r'from\s+"(\./[^"]+)"', js.read_text(encoding="utf-8")):
            assert (V3D / rel).exists(), f"{js.name} imports missing {rel}"


def test_served_by_existing_app():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app

    mp.mirror(MESH_ID)
    c = TestClient(app)
    for url in ("/web/3d/index.html", "/web/3d/viewer.js", "/web/3d/cycle.js",
                "/web/3d/vendor/three/three.module.min.js", "/web/3d/meshes/index.json",
                f"/web/3d/meshes/{MESH_ID}/parts.json", f"/web/3d/meshes/{MESH_ID}/px2.glb"):
        assert c.get(url).status_code == 200, url
    main = c.get("/").text
    assert 'id="btn-view-3d"' in main and "/web/3d/index.html" in main
    assert 'id="cv-top-xy"' in main and 'id="cv-latch-xz"' in main, "2D panels must stay"


# ------------------------------------------------------------------ in-browser self-test
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
def test_viewer_selftest_in_headless_browser(tmp_path):
    mp.mirror(MESH_ID)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1",
                            "--port", str(port)], cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        t0 = time.time()
        while True:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/web/3d/index.html", timeout=2)
                break
            except Exception:
                if time.time() - t0 > 60:
                    raise
                time.sleep(0.3)
        out = subprocess.run(
            [BROWSER, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
             f"--user-data-dir={tmp_path / 'prof'}", "--window-size=1400,900", "--virtual-time-budget=60000",
             "--dump-dom", f"http://127.0.0.1:{port}/web/3d/index.html?selftest=1"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240,
        ).stdout
    finally:
        srv.terminate()
    m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "self-test did not run (viewer failed to load?)"
    res = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&"))
    assert res["parts_loaded"] == res["parts_in_manifest"] == 191
    assert res["frames_total"] == res["frames_expected"]
    assert res["draw100_hook_N"] == res["draw100_hook_N_run"]
    assert res["trig0_N_ns"] == res["trig0_N_ns_run"]
    assert [p.split(":")[0] for p in res["phases"]] == [
        "return", "catch", "draw", "latch", "stow", "trigger_pull", "release", "launch", "after_shot"]
    assert res["external_scripts"] == 0
    assert res["pass"] is True, res
