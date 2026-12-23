"""TWIN-7: the CAD parts move with the simulation (px2_twin/web/3d/animate.js).

Expected positions are computed here in Python with the contract's own placement function
(``px2_twin.core.cycle.place_rigid``): a mesh point p of a rigid part is taken back to the part's
reference frame with ``cad_pose`` (the part map, TWIN-3) and placed again with the payload pose at
sample u, i.e. ``pose(u) o cad_pose^-1``. The headless page reports, through
``window.PX2V.partMatrix(id)``, the matrix it applies to the part's meshes; both must agree within
0.01 mm on the corners of every node's bounding box. The same page run reports the limb, string,
badge, static-part and play-through checks of the TWIN-7 acceptance.
"""

from __future__ import annotations

import json
import math
import re
import sys
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from headless_dump import dump_dom  # noqa: E402  (browser and server shut down with their whole process trees, TWIN-11)

from px2_twin.core.cycle import RigidPose, place_rigid  # noqa: E402

V3D = REPO / "px2_twin" / "web" / "3d"
MESH_ID = "px2_2026-11-15"
PARTMAP = V3D / "twin" / f"partmap_{MESH_ID}.json"
MANIFEST = REPO / "data" / "meshes" / MESH_ID / "parts.json"
TOL_MM = 0.01

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


def _map() -> dict:
    return json.loads(PARTMAP.read_text(encoding="utf-8"))


def _corners(bbox: list[list[float]]) -> list[tuple[float, float, float]]:
    (x0, y0, z0), (x1, y1, z1) = bbox
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def _pose(d: dict) -> RigidPose:
    return RigidPose(origin_B=tuple(d["origin_B"]), axis_B=tuple(d["axis_B"]), angle_deg=d["angle_deg"], source="test")


def expected_positions(cad_pose: dict, pose: dict, pts: list[tuple[float, float, float]]) -> list[tuple[float, float, float]]:
    """pose(u) o cad_pose^-1 applied to mesh points, with place_rigid doing both rotations.

    The part's plane is that of its rotation axis: XZ parts (axis +-Y) keep their y, XY parts (axis Z)
    keep their z. cad_pose^-1 is place_rigid with the opposite angle about the same axis, origin 0,
    applied to p - cad origin.
    """
    ax = cad_pose["axis_B"]
    plane = "XY" if abs(ax[2]) > 0.5 else "XZ"
    o = cad_pose["origin_B"]
    inv = RigidPose(origin_B=(0.0, 0.0, 0.0), axis_B=tuple(ax), angle_deg=-cad_pose["angle_deg"], source="test")
    P = _pose(pose)
    out = []
    for p in pts:
        d = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
        if plane == "XZ":
            loc = place_rigid(inv, [(d[0], d[2])], "XZ")[0]
            w = place_rigid(P, [(loc[0], loc[2])], "XZ")[0]
            out.append((w[0], w[1] + d[1], w[2]))
        else:
            loc = place_rigid(inv, [(d[0], d[1])], "XY")[0]
            w = place_rigid(P, [(loc[0], loc[1])], "XY")[0]
            out.append((w[0], w[1], w[2] + d[2]))
    return out


def apply_rowmajor(M: list[float], p: tuple[float, float, float]) -> tuple[float, float, float]:
    return tuple(M[4 * r] * p[0] + M[4 * r + 1] * p[1] + M[4 * r + 2] * p[2] + M[4 * r + 3] for r in range(3))


def held_pose(samples: list[dict], pid: str, i: int) -> dict | None:
    """The pose the viewer must draw at sample i: the payload's, or the last one before i (hold)."""
    for j in range(i, -1, -1):
        if pid in samples[j]["poses"]:
            return samples[j]["poses"][pid]
    return None


# ------------------------------------------------------------------ fast checks
def test_reference_maths_is_identity_at_the_cad_pose_and_rigid():
    """At pose == cad_pose every node stays put; at another pose distances between points are kept."""
    m = _map()
    man = {p["node"]: p for p in json.loads(MANIFEST.read_text(encoding="utf-8"))["parts"]}
    for pid, part in m["parts"].items():
        cad = part["cad_pose"]
        pts = [c for n in part["nodes"] for c in _corners(man[n]["bbox_B"])]
        same = expected_positions(cad, cad, pts)
        assert max(math.dist(a, b) for a, b in zip(pts, same)) < 1e-9, pid
        moved = expected_positions(cad, {**cad, "origin_B": [cad["origin_B"][0] + 3.0, cad["origin_B"][1], cad["origin_B"][2] - 2.0],
                                         "angle_deg": cad["angle_deg"] + 17.0}, pts)
        for k in range(0, len(pts) - 1, 3):
            assert abs(math.dist(pts[k], pts[k + 1]) - math.dist(moved[k], moved[k + 1])) < 1e-9, pid


def test_viewer_wires_the_animator():
    v = (V3D / "viewer.js").read_text(encoding="utf-8")
    assert 'import { Animator } from "./animate.js"' in v
    assert "partMatrix" in v and "selftestAnim" in v
    html = (V3D / "index.html").read_text(encoding="utf-8")
    assert 'id="mesh-badge"' in html and 'id="anim-status"' in html
    a = (V3D / "animate.js").read_text(encoding="utf-8")
    assert "deltaMatrix" in a and "pose(u) o cad_pose^-1" in a
    assert b"\r\n" not in (V3D / "animate.js").read_bytes()


def test_partmap_is_served_by_the_app():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app

    r = TestClient(app).get(f"/web/3d/twin/partmap_{MESH_ID}.json")
    assert r.status_code == 200 and r.json()["mesh"]["id"] == MESH_ID


# ------------------------------------------------------------------ headless page
def _v1_request() -> dict:
    src = (V3D / "cycle.js").read_text(encoding="utf-8")
    m = re.search(r"// V1_READS-BEGIN\s*export const V1_READS = (\{.*?\});\s*// V1_READS-END", src, re.S)
    return json.loads(m.group(1))["request"]


@pytest.fixture(scope="module")
def page_run(tmp_path_factory, request):
    if BROWSER is None:
        pytest.skip("no Edge/Chrome for the headless self-test")
    base = request.getfixturevalue("twin_server")  # the folder's one app server (conftest.py)
    # the payload the page loads by default (cad_baseline, no overrides); also warms the engine cache
    body = json.dumps({"preset": "cad_baseline", "overrides": {}, **_v1_request()}).encode()
    req = urllib.request.Request(f"{base}/api/cycle", data=body, headers={"Content-Type": "application/json"})
    payload = json.loads(urllib.request.urlopen(req, timeout=600).read())
    n = len(payload["samples"])
    gap = [i for i, s in enumerate(payload["samples"]) if "cam_left" not in s["poses"]]
    picks = sorted(set(range(0, n, 12)) | {n - 1} | set(gap[:1] + gap[len(gap) // 2:len(gap) // 2 + 1] + gap[-1:]))
    prof = tmp_path_factory.mktemp("prof")
    out = dump_dom(
        [BROWSER, "--headless=new", *gpu_flags(), "--disable-sync",
         "--disable-extensions", "--disable-features=msImplicitSignin", f"--user-data-dir={prof}",
         "--window-size=1400,900", "--virtual-time-budget=60000", "--dump-dom",
         f"{base}/web/3d/index.html?selftest=anim&anim_samples={','.join(map(str, picks))}&shadows=0"],  # shadows=0: as SwiftShader, which draws none by itself
        prof, timeout=400,
    )
    m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "self-test did not run (viewer failed to load?)"
    res = json.loads(m.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))
    return res, payload, picks


def test_rigid_parts_follow_place_rigid(page_run):
    res, payload, picks = page_run
    a = res["anim"]
    m = _map()
    man = {p["node"]: p for p in json.loads(MANIFEST.read_text(encoding="utf-8"))["parts"]}
    S = payload["samples"]
    animated = [k for k, v in m["parts"].items() if v["animated"]]
    assert sorted(a["rigid_parts"]) == sorted(animated)
    assert set(map(int, a["samples"])) >= set(picks)
    worst, n_checked, n_held = 0.0, 0, 0
    for si, rec in a["samples"].items():
        i = int(si)
        assert rec["idx"] == i
        for pid in animated:
            got = rec["parts"][pid]
            pose = held_pose(S, pid, i)
            if pid in S[i]["poses"]:
                assert got["angle_deg"] == S[i]["poses"][pid]["angle_deg"], "the page read another payload"
            else:
                n_held += 1
                assert got["held"] is True, (pid, i)
            cad = m["parts"][pid]["cad_pose"]
            pts = [c for nd in m["parts"][pid]["nodes"] for c in _corners(man[nd]["bbox_B"])]
            exp = expected_positions(cad, pose, pts) if pose else pts
            for p, e in zip(pts, exp):
                worst = max(worst, math.dist(apply_rowmajor(got["M"], p), e))
                n_checked += 1
    assert n_held > 0, "no held sample was checked"
    assert worst <= TOL_MM, f"page vs place_rigid: {worst:.6f} mm"
    assert n_checked > 5000
    assert a["mesh_vs_partMatrix_max"] < 1e-9, "the meshes do not carry the matrix partMatrix reports"


def test_named_samples_and_full_draw_features(page_run):
    res, payload, _ = page_run
    a = res["anim"]
    S = payload["samples"]
    nm = a["named"]
    assert S[nm["brace"]]["phase"] == "draw" and S[nm["half_draw"]]["phase"] == "draw"
    assert S[nm["full_draw"]]["string_holder"] == "carriage" and S[nm["latched"]]["string_holder"] == "nut"
    assert S[nm["stowed"]]["phase"] == "stow" and S[nm["stowed"] + 1]["phase"] != "stow"
    dm = [s["scalars"].get("draw_mm", {}).get("value") for s in S]
    full = max((i for i, s in enumerate(S) if s["poses"].get("cam_left", {}).get("basis") == "sim" and isinstance(dm[i], (int, float))),
               key=lambda i: dm[i])
    assert nm["full_draw"] == full
    # each rigid part's mesh features on the sim's points at full draw (part map tolerance 0.5 mm)
    assert a["features_max_mm"] <= 0.5 and len(a["features_full_draw_mm"]) == len(a["rigid_parts"])
    # at brace the cams' angle on screen equals the payload's
    assert abs(a["cam_brace"]["diff_deg"]) < 1e-6 and abs(a["cam_right_brace"]["diff_deg"]) < 1e-6
    assert a["cam_brace"]["payload_deg"] == S[nm["brace"]]["poses"]["cam_left"]["angle_deg"]


def test_limbs_bend_on_the_sim_centreline(page_run):
    a = page_run[0]["anim"]
    assert sorted(a["limbs"]) == sorted(_map()["limbs"]["shapes"])
    for sid, lb in a["limb"].items():
        assert lb["n_root_vertices"] > 0 and lb["n_tip_vertices"] > 0, sid
        assert lb["root_static_max_mm"] <= 0.05, sid
        assert lb["full_draw_midsurface_max_mm"] <= 0.5, sid
        lo, hi = lb["full_draw_thickness_mm"]
        assert abs(lo - lb["thickness_cad_mm"]) < 0.05 and abs(hi - lb["thickness_cad_mm"]) < 0.05, sid
        assert lb["cad_centreline_to_contract_root_mm"] < 0.2 and lb["cad_centreline_to_tip_start_mm"] < 0.2, sid
        assert abs(lb["cad_free_length_mm"] - lb["sim_length_mm"]) < 0.1, sid


def test_strings_are_tubes_with_marks(page_run):
    a = page_run[0]["anim"]
    assert a["cad_string_hidden"] is True
    assert sorted(a["tube_shapes"]) == sorted(s for b in _map()["string"]["bodies"] for s in b["contract_shapes"])
    for sid, t in a["tubes"].items():
        assert t["points_vs_shape_mm"] < 1e-9, sid
        sim = t["shape_basis"] in ("sim", "derived")
        assert t["dashed"] is (not sim) and t["translucent"] is (not sim), sid
    assert any(t["shape_basis"] == "mirrored" for t in a["tubes"].values())
    assert a["status_marks_mirrored"] is True


def test_badge_and_static_parts(page_run):
    a = page_run[0]["anim"]
    assert a["badge_should_match"] is True and "matches this build" in a["badge"] and MESH_ID in a["badge"]
    assert a["static_ok"] is True and a["static_part"]["mark"] == "not animated"
    assert a["na_marked"] is True


def test_cycle_plays_without_error_or_unreported_jump(page_run):
    res = page_run[0]
    a = res["anim"]
    assert a["console_errors"] == []
    assert a["unexplained_jumps"] == [], a["unexplained_jumps"]
    assert a["blend_ok"] is True, a["blend_checks"]
    assert a["play_steps"] >= 200
    assert res["pass"] is True


# ------------------------------------------------------------------ PLAY-SMALL-FAULTS (12-23): the self-test on both builds
@pytest.mark.slow
@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
@pytest.mark.parametrize("build", ["p2_sized", "p2_pick"])
def test_anim_selftest_passes(twin_server, build):
    """The page's own animation self-test (viewer.js selftestAnim, its own limits) on the builds the twin shows. No test ran it
    on them before, so it stayed red unseen. Its main rows are held again here, so a loosened verdict shows."""
    from browser_life import Headless
    from render_checks import QUIET_FLAGS

    hb = Headless(BROWSER, 1400, 900, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2anim_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/index.html?build={build}&selftest=anim&shadows=0")
        c.wait("document.getElementById('selftest') && document.getElementById('selftest').textContent.length > 2", 900)
        res = json.loads(c.js("document.getElementById('selftest').textContent"))
    finally:
        hb.close()
    a = res["anim"]
    assert len(a["rigid_parts"]) >= 10, a["rigid_parts"]
    assert len(a["limb"]) == 4
    for sid, lb in a["limb"].items():
        assert lb["full_draw_midsurface_max_mm"] <= 0.5 and lb["root_ok"], (sid, lb)
    for sid, t in a["tubes"].items():
        assert t["points_vs_shape_mm"] < 1e-9, (sid, t)
        assert (t["eye_start_mm"] is not None) is sid.startswith("cable_"), (sid, t)  # the knob eyes were drawn when checked
        assert (t["eye_start_mm"] or 0) < 1e-9, (sid, t)
    assert a["console_errors"] == [] and a["unexplained_jumps"] == []
    assert a["pass"] is True and res["pass"] is True, {k: v for k, v in a.items() if v is False}
