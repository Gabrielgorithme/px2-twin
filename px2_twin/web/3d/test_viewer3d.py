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


def test_step_structure_resolves_names():
    """Runs only on the very STEP file the committed mesh set was made from (same sha256).

    The file lives outside the repository; another export at that path must not turn the
    shared suite red, it is simply not the file these numbers describe.
    """
    step = mp.default_step_path()
    if not step.exists():
        pytest.skip("PX2.STEP not available on this PC")
    src = manifest()["source"]
    if mp.sha256(step) != src["sha256"]:
        pytest.skip("the STEP at the default path is not the one the committed mesh set was made from")
    st = mp.parse_step_structure(step)
    assert st["n_products"] == src["n_products"] == 92
    assert len(st["occurrences"]) == 197
    prods = {o["product"] for o in st["occurrences"].values()}
    assert {"NutV2", "Sear", "LeftCam", "A. Cam"} <= prods
    assert st["header_time"] == src["step_header_time"]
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

    # No mirror step here: the served copy is committed, a fresh clone must answer 200.
    c = TestClient(app)
    for url in ("/web/3d/index.html", "/web/3d/viewer.js", "/web/3d/cycle.js",
                "/web/3d/vendor/three/three.module.min.js", "/web/3d/meshes/index.json",
                f"/web/3d/meshes/{MESH_ID}/parts.json", f"/web/3d/meshes/{MESH_ID}/px2.glb"):
        assert c.get(url).status_code == 200, url
    main = c.get("/").text
    assert 'id="btn-view-3d"' in main and "/web/3d/index.html" in main
    assert 'id="cv-top-xy"' in main and 'id="cv-latch-xz"' in main, "2D panels must stay"
    idx = c.get("/web/3d/meshes/index.json").json()
    assert idx["default"] == MESH_ID and MESH_ID in idx["ids"]


def test_served_mesh_copy_is_tracked_and_identical():
    """The copy the app serves is in git (works on a clone) and equals data/meshes byte for byte."""
    assert mp.mirror_differences() == []
    tracked = subprocess.run(["git", "ls-files", "px2_twin/web/3d/meshes"], cwd=str(REPO), capture_output=True,
                             text=True).stdout.split()
    if not tracked and not (REPO / ".git").exists():
        pytest.skip("not a git checkout")
    for f in ("index.json", f"{MESH_ID}/parts.json", f"{MESH_ID}/px2.glb"):
        assert f"px2_twin/web/3d/meshes/{f}" in tracked, f"{f} must be committed, not generated"
    ignored = subprocess.run(["git", "check-ignore", "-q", "px2_twin/web/3d/meshes/index.json"], cwd=str(REPO))
    assert ignored.returncode == 1, "the served mesh copy must not be git-ignored"


def test_default_preset_of_the_app_and_api_unchanged():
    """The 3D view opens on cad_baseline; the twin's default stays frozen_2026_11_29."""
    from px2_twin.api.server import CycleRequest, RunRequest

    assert RunRequest().preset == "frozen_2026_11_29" and CycleRequest().preset == "frozen_2026_11_29"
    app_js = (WEB / "app.js").read_text(encoding="utf-8")
    assert 'currentPreset: "frozen_2026_11_29"' in app_js


def test_overrides_are_passed_to_the_3d_view():
    """Static half of the check (the running half is in the browser test and render step 12)."""
    app_js = (WEB / "app.js").read_text(encoding="utf-8")
    sw = (WEB / "view_switch.js").read_text(encoding="utf-8")
    assert "PX2_APP" in app_js and '"px2:run"' in app_js
    assert "lastRun" in sw and "overrides=" in sw and '"px2:run"' in sw
    assert "Sidebar overrides are not passed" not in sw


def test_lane_text_files_have_lf_endings():
    files = [p for p in _own_web_files()] + [WEB / "app.js", WEB / "styles.css", V3D / "README.md",
                                             V3D / "test_viewer3d.py", V3D / "checks" / "render_checks.py",
                                             REPO / "tools" / "mesh_pipeline.py"]
    bad = [p.name for p in files if b"\r\n" in p.read_bytes()]
    assert not bad, f"CRLF line endings in {bad}"


def test_no_validated_badge_in_the_viewer_source():
    """'Validated' is for physical tests: no badge may read 'validated' or 'all sims validated'.

    (What the running page shows is checked in the browser test: ui_validated_claims == 0.)
    """
    for name in ("viewer.js", "overlays.js", "cycle.js", "index.html"):
        txt = (V3D / name).read_text(encoding="utf-8")
        assert not re.search(r">\s*validated\s*<", txt, re.I), name
        assert "all sims validated" not in txt.lower(), name
        assert ".validated" not in txt, f"{name}: audit state is read through auditState() only"


# ------------------------------------------------------------------ in-browser self-test
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)
OVERRIDE_Q = "%7B%22limbs_strings.limb_width_mm%22%3A22%7D"  # {"limbs_strings.limb_width_mm":22}


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
def test_viewer_selftest_in_headless_browser(tmp_path):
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
             # no account sign-in, sync or extensions in the throw-away profile (render_checks.py docstring)
             "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
             f"--user-data-dir={tmp_path / 'prof'}", "--window-size=1400,900", "--virtual-time-budget=60000",
             "--dump-dom", f"http://127.0.0.1:{port}/web/3d/index.html?selftest=1&overrides={OVERRIDE_Q}"],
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
    # the real UI paths, driven by events through the page's own listeners
    assert res["orbit_moved_mm"] > 50 and res["orbit_radius_change_mm"] < 0.01, "pointer drag must orbit the camera"
    assert res["orbit_selected_nothing"] is True, "a drag is not a click"
    assert res["click_selected"] == res["click_tree"] == res["click_info"] == res["click_target"], "click must pick the part"
    assert res["look_click_engineering"] != res["look_click_realistic"]
    assert res["toggle_simlines"][0] is False and res["toggle_simlines"][1] is True and res["toggle_simlines"][2] > 0 \
        and res["toggle_simlines"][3] is False, "overlay checkbox must show and hide its overlay"
    assert res["toggle_provenance"] == [False, True, False]
    assert res["slider_unreachable"] == 0 and res["slider_input"][1] == res["slider_input"][2]
    assert res["slider_key"][1] == res["slider_key"][2]
    assert res["scale_contrast"]["engineering"] >= 3 and res["scale_contrast"]["realistic"] >= 3
    # truthfulness
    assert res["audit_no_registry"] is False and res["audit_missing_entry"] is False
    assert res["audit_truthy_not_true"] is False and res["audit_true"] is True
    assert "not audited" in res["badge_missing_entry"]
    assert res["ui_validated_claims"] == 0
    assert res["simulated_in_nonsim_frames"] == 0
    assert res["return_basis"] == "reversed" and res["return_chips_simulated"] == 0 and res["return_flagged"] is True
    assert res["return_band_assumed"] is True and res["other_bands_assumed"] == 0
    assert res["mirror_derived"] > 0 and res["mirror_dashed"] is True and res["mirror_labels"] == res["mirror_derived"]
    # overrides given in the URL (as the 2D app passes them) are run and named
    assert res["overrides"] == {"limbs_strings.limb_width_mm": 22}
    assert res["design_limb_width_mm"] == 22
    assert "+ 1 override" in res["run_badge"]
    assert res["pass"] is True, res
