"""FE-TEX tests: read-only FE field endpoint + path guard, manifest export-all idempotency,
live linear parameter scaling + nonlinear/past-yield/ratio-drift guards, and one browser self-test.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parents[3]
V3D = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless  # noqa: E402
from headless_dump import alive, kill_profile  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)


def test_fe_tex_files_lf_and_no_external_urls():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    files = [
        V3D / "fe_stress.js", V3D / "looks.js", V3D / "overlays.js", V3D / "viewer.js",
        V3D / "ws" / "workstation.js", V3D / "ws_v" / "a" / "va_look.js",
        V3D / "ws_v" / "a" / "a.js", V3D / "ws_v" / "a" / "a.css", V3D / "ws_v" / "a" / "fe_check.js",
        REPO / "px2_twin" / "twin" / "fe_fields.py",
    ]
    for p in files:
        b = p.read_bytes()
        assert b"\r\n" not in b, f"CRLF in {p}"
        if p.suffix in (".js", ".css"):
            assert not pat.search(b.decode("utf-8")), f"external URL in {p}"

    # GPU-1: shaders/helpers exported, no stress/allowable formula outside shader text, synthetic label never "simulated"
    fe_src = (V3D / "fe_stress.js").read_text(encoding="utf-8")
    for sym in ("FE_VERT_PARS", "FE_VERT_MAIN", "FE_FRAG_PARS", "FE_FRAG_MAIN", "FE_KMAX", "makeLut", "feUniforms", "patchFe", "basisTexture", "buildHist", "lumFromHist", "pickOnTwinGeometry", "restorePick"):
        assert f"export const {sym}" in fe_src or f"export function {sym}" in fe_src, f"missing export {sym}"
    # Strip the four FE_* shader string blocks before checking that page code computes no stress/allowable
    non_shader = re.sub(r"export const FE_(?:VERT|FRAG)_(?:PARS|MAIN)\s*=\s*`[\s\S]*?`;", "", fe_src)
    assert not re.search(r"Math\.sqrt\s*\(|uFeInvAllow\s*\.\s*value\s*=|/\s*(?:[a-zA-Z_$][\w$]*\.)*allowable_MPa", non_shader)
    chk_src = (V3D / "ws_v" / "a" / "fe_check.js").read_text(encoding="utf-8")
    assert "synthetic test data" in chk_src
    assert not re.search(r'label:\s*["\']simulated["\']', chk_src)


# The 7075 fields judged on fatigue, 338 MPa at 25 000 cycles (ledger #24: yield for one-off loads, fatigue for loads
# repeated every shot), as task TENSIONER-FIELD was specified (12-23). Every other 7075 field is judged on yield, 460 MPa.
# CAD-RESYNC-BOW: the 12-29 shapes' fields; the solid clamps, both carriage plates and the riser halves are on 338 too now.
FATIGUE_7075_FIELDS = {
    "Tensioner/shot_190gr_1416N_chamfer", "Tensioner/latched_580N_chamfer",
    "PlateSliderV3/latched_rear_stop_E37_tooth", "PlateSliderV3_M/latched_rear_stop_E37_tooth",
    *(f"{c}/shot_190gr_E37_axle2020_solid" for c in ("LimbClamp", "LimbClamp_Lower", "MirrorLimbClamp", "MirrorLimbClamp1_Lower")),
    *(f"{r}/{c}_E37_pins" for r in ("RiserLeft", "RiserRight") for c in ("latched", "shot"))}
NOT_MERGED_YET: set[str] = set()  # ids a waiting task brings (TRIGGER-FIELD merged 12-23)


def test_fe_fields_endpoint_auto_discovers_and_serves(tmp_path):
    from px2_twin.core.allowables import FATIGUE_7075_25K_MPA, SY_7075_MPA
    from px2_twin.api.server import app
    from px2_twin.twin.fe_fields import discover_fe_fields

    client = TestClient(app)
    r = client.get("/api/fe_fields")
    assert r.status_code == 200
    cat = r.json()
    ids = {f["id"] for f in cat["fields"]}
    assert "SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075" in ids
    assert "MirrorSliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075" in ids
    assert (SY_7075_MPA, FATIGUE_7075_25K_MPA) == (460.0, 338.0) and FATIGUE_7075_FIELDS - NOT_MERGED_YET <= ids
    for f in cat["fields"]:
        assert f["stale"] is False
        rm = client.get(f["urls"]["meta"])
        ru = client.get(f["urls"]["u"])
        rvm = client.get(f["urls"]["vm"])
        assert rm.status_code == 200 and ru.status_code == 200 and rvm.status_code == 200
        meta = rm.json()
        assert meta["version"] == "1.1" and meta["allowable_MPa"] > 0
        if (is_7075 := "7075" in (meta["allowable_name"] or "")) or any(p in f["part"] for p in ("MidPlateV2", "Tensioner", "LimbClamp")):
            # the build's one 7075-T6 yield (ALLOWABLE-7075; was 455 and 503), or its fatigue value on the named fields,
            # and the name the page shows says which
            fatigue = f["id"] in FATIGUE_7075_FIELDS
            assert is_7075 and meta["allowable_MPa"] == (338.0 if fatigue else 460.0), f["id"]
            assert ("fatigue 338 MPa" in meta["allowable_name"]) is fatigue, (f["id"], meta["allowable_name"])
        assert len(ru.content) == len(rvm.content) == meta["n_vertices"] * 2

    # Auto-discovery of a future study (e.g. FE-CAM) + _archive skip + stale glb_sha256 detection
    cam_dir = tmp_path / "LeftCam"
    cam_dir.mkdir()
    (tmp_path / "LeftCam" / "_archive").mkdir()
    (tmp_path / "LeftCam" / "_archive" / "old.json").write_text(
        json.dumps({"format": "px2.fe_field", "part": "LeftCam#1"}), encoding="utf-8", newline="\n"
    )
    (cam_dir / "shot_peak_cam.json").write_text(
        json.dumps({
            "format": "px2.fe_field", "version": "1.1", "part": "LeftCam#1",
            "mesh_set": cat["mesh_set"], "glb_sha256": "0000deadbeef",
            "n_vertices": 10, "load_case": "shot_peak_cam", "case_group": "shot_peak",
            "allowable_MPa": 503.0, "allowable_name": "7075-T6 Sy 503 MPa",
            "scales_linearly": True, "files": {"vm": "shot_peak_cam.vm.f16", "u": "shot_peak_cam.u.f16"},
        }),
        encoding="utf-8", newline="\n",
    )
    d = discover_fe_fields(base_dir=tmp_path)
    assert [f["id"] for f in d["fields"]] == ["LeftCam/shot_peak_cam"]
    assert d["fields"][0]["stale"] is True


@pytest.mark.parametrize("bad_rel", [
    "../presets/cad_baseline.json",
    "%2e%2e/presets/cad_baseline.json",
    "SliderBody_MidPlateV2/../../presets/cad_baseline.json",
    "..\\..\\CLAUDE.md",
    "/etc/passwd",
    "C:/PX2work/wt2/w3/CLAUDE.md",
    "SliderBody_MidPlateV2/_archive/L1_cocking_string_x_-138_64_as_drawn.json",
    "manifest.exe",
    "a\x00b.json",
    "a%00b.json",
])
def test_fe_fields_refuses_paths_outside_data_fe_fields(bad_rel):
    from px2_twin.api.server import app
    from px2_twin.twin.fe_fields import resolve_fe_field_path

    if "%" not in bad_rel:
        with pytest.raises(PermissionError):
            resolve_fe_field_path(bad_rel)
    if "\x00" not in bad_rel:
        client = TestClient(app)
        r = client.get(f"/api/fe_fields/{bad_rel}")
        assert r.status_code in (403, 404)


def test_export_all_idempotent_and_never_solves(tmp_path, monkeypatch):
    from tools import fe
    from tools.fe import api as fe_api

    def fail_solve(*_a, **_kw):
        raise AssertionError("export-all must never invoke fe.solve")

    monkeypatch.setattr(fe_api, "solve", fail_solve)
    from tools.fe import twin

    # manifest.json plus manifest.d/*.json (Run 3: each FE task registers its studies in its own file)
    expected_n = sum(1 + len(e.get("mirror_parts", [])) for e in twin.manifest_entries())
    r1 = fe.export_all(out_root=tmp_path, quiet=True)
    assert len(r1["exported"]) == expected_n >= 2 and r1["skipped"] == []
    m1 = (tmp_path / "SliderBody_MidPlateV2" / "L1_cocking_MID_BR_pick_7075.json")
    u1 = (tmp_path / "SliderBody_MidPlateV2" / "L1_cocking_MID_BR_pick_7075.u.f16")
    m2 = (tmp_path / "MirrorSliderBody_MidPlateV2" / "L1_cocking_MID_BR_pick_7075.json")
    assert m1.exists() and u1.exists() and m2.exists()
    meta1 = json.loads(m1.read_text(encoding="utf-8"))
    meta2 = json.loads(m2.read_text(encoding="utf-8"))
    assert meta1["version"] == "1.1" and meta1["allowable_MPa"] == 460.0
    assert meta1["case_group"] == "latched"
    assert meta1["scaling"]["mode"] == "moving" and len(meta1["scaling"]["loads"]) == 3
    assert meta2["part"] == "MirrorSliderBody_MidPlateV2#1"
    assert abs(meta2["governing_peak"]["twin_vm_MPa"] - meta1["governing_peak"]["twin_vm_MPa"]) < 0.2

    mtime_before = u1.stat().st_mtime_ns
    t0 = time.perf_counter()
    r2 = fe.export_all(out_root=tmp_path, quiet=True)
    dt = time.perf_counter() - t0
    assert r2["exported"] == [] and len(r2["skipped"]) == expected_n
    assert u1.stat().st_mtime_ns == mtime_before
    assert dt < 2.0


def test_live_scaling_and_honesty_guards(tmp_path):
    from px2_twin.api.server import app
    from px2_twin.twin.fe_fields import compute_fe_scales, evaluate_field_scale
    from px2_twin.twin.service import SERVICE

    SERVICE.warm("p2_pick")
    client = TestClient(app)

    # 1. Real endpoint on MidPlateV2 across p2_pick timeline
    rs = client.post("/api/fe_fields/scale", json={"build": "p2_pick", "bolt_gr": 250, "ea_kN": 300, "n": 241})
    assert rs.status_code == 200
    sc = rs.json()
    mid = sc["fields"]["SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075"]
    assert mid["peak"]["status"] in ("scaled", "past_yield")
    assert mid["peak"]["pins"] and mid["peak"]["scale"] == 1.0
    assert mid["peak"]["u_peak_live"] > 0.0
    assert any(s["status"] == "no_load" for s in mid["samples"])  # shot/stow phases have no pin load

    # 2. Synthetic linear (Tp_N), nonlinear (mode: none), past-yield, superposition, and v1.0 fields on 154 vs 250 vs dry fire
    for case_name, meta in [
        ("cam_lin", {
            "format": "px2.fe_field", "version": "1.1", "part": "LeftCam#1", "mesh_set": sc["mesh_set"],
            "glb_sha256": sc["glb_sha256"], "n_vertices": 4, "load_case": "cam_lin", "case_group": "shot_peak",
            "allowable_MPa": 503.0, "scales_linearly": True,
            "governing_peak": {"twin_u": 0.45},
            "scaling": {"mode": "linear", "channel": "Tp_N", "ref_load_N": 400.0, "valid_u_max": 1.0},
        }),
        ("clamp_nl", {
            "format": "px2.fe_field", "version": "1.1", "part": "LimbClamp#1", "mesh_set": sc["mesh_set"],
            "glb_sha256": sc["glb_sha256"], "n_vertices": 4, "load_case": "clamp_nl", "case_group": "shot_peak",
            "allowable_MPa": 503.0, "scales_linearly": False,
            "governing_peak": {"twin_u": 0.69},
            "scaling": {"mode": "none", "channel": "clamp_N", "ref_load_N": 1000.0, "note": "contact nonlinear"},
        }),
        ("cam_sup", {
            "format": "px2.fe_field", "version": "1.1", "part": "MirrorLeftCam#1", "mesh_set": sc["mesh_set"],
            "glb_sha256": sc["glb_sha256"], "n_vertices": 4, "load_case": "cam_sup", "case_group": "shot_peak",
            "allowable_MPa": 503.0, "scales_linearly": True,
            "governing_peak": {"twin_u": 0.30},
            "scaling": {"mode": "superposition", "basis": [
                {"channel": "Tp_N", "ref_load_N": 400.0},
                {"channel": "Ts_N", "ref_load_N": 800.0},
            ], "valid_u_max": 1.0},
        }),
        ("riser_dry", {  # TWIN-DRYFIRE: an elastic dry-fire field baked at one load (mode none)
            "format": "px2.fe_field", "version": "1.1", "part": "RiserLeft#1", "mesh_set": sc["mesh_set"],
            "glb_sha256": sc["glb_sha256"], "n_vertices": 4, "load_case": "riser_dry", "case_group": "dry_fire",
            "allowable_MPa": 503.0, "scales_linearly": False,
            "governing_peak": {"twin_u": 0.6},
            "scaling": {"mode": "none", "channel": "Ts_N", "ref_load_N": 3000.0, "note": "load pair baked"},
        }),
        ("legacy_v10", {
            "format": "px2.fe_field", "version": "1.0", "part": "Sear#1", "mesh_set": sc["mesh_set"],
            "glb_sha256": sc["glb_sha256"], "n_vertices": 4, "load_case": "legacy_v10",
            "allowable_MPa": 655.0, "scales_linearly": True, "governing_peak": {"twin_u": 0.25},
        }),
    ]:
        pdir = tmp_path / meta["part"].split("#")[0]
        pdir.mkdir(exist_ok=True)
        (pdir / f"{case_name}.json").write_text(json.dumps(meta), encoding="utf-8", newline="\n")
        (pdir / f"{case_name}.u.f16").write_bytes(np.zeros(4, dtype="<f2").tobytes())
        (pdir / f"{case_name}.vm.f16").write_bytes(np.zeros(4, dtype="<f2").tobytes())

    tl_154 = json.loads(SERVICE.timeline("p2_pick", bolt_gr=154, ea_kN=300, n=241))
    tl_250 = json.loads(SERVICE.timeline("p2_pick", bolt_gr=250, ea_kN=300, n=241))
    tl_dry = json.loads(SERVICE.timeline("p2_pick", dry_fire=True, ea_kN=1200, n=241))

    s154 = compute_fe_scales(tl_154, include_samples=False, base_dir=tmp_path)["fields"]
    s250 = compute_fe_scales(tl_250, include_samples=False, base_dir=tmp_path)["fields"]
    sdry = compute_fe_scales(tl_dry, include_samples=False, base_dir=tmp_path)["fields"]

    # Exact linear proportion to F_live / ref_load_N, and 154 gr != 250 gr
    p154 = s154["LeftCam/cam_lin"]["peak"]
    p250 = s250["LeftCam/cam_lin"]["peak"]
    pdry = sdry["LeftCam/cam_lin"]["peak"]
    assert p154["live_load_N"] > p250["live_load_N"]
    assert abs(p154["scale"] - p154["live_load_N"] / 400.0) < 1e-5
    assert abs(p250["scale"] - p250["live_load_N"] / 400.0) < 1e-5
    assert pdry["status"] == "past_yield" and "linear extrapolation past yield" in pdry["reason"]

    # Nonlinear field never scaled across 154 / 250 / dry_fire
    for res in (s154, s250, sdry):
        nl = res["LimbClamp/clamp_nl"]["peak"]
        assert nl["scale"] == 1.0 and nl["status"] == "not_scalable"
        assert "nonlinear — not scaled" in nl["reason"]

    # TWIN-DRYFIRE: in a dry fire the dry-fire field follows its channel per sample (was 1.0 = its peak all cycle)
    rd = compute_fe_scales(tl_dry, base_dir=tmp_path)["fields"]["RiserLeft/riser_dry"]["samples"]
    assert all(abs(e["scale"] - e["live_load_N"] / 3000.0) < 1e-5 for e in rd if e["status"] != "unloaded")
    assert max(e["scale"] for e in rd) > 2 * min(e["scale"] for e in rd)  # rises and falls, not held

    # Superposition + v1.0 readability
    assert len(s154["MirrorLeftCam/cam_sup"]["peak"]["weights"]) == 2
    assert s154["Sear/legacy_v10"]["peak"]["scale"] == 1.0

    # Ratio drift guard unit check
    drift = evaluate_field_scale(
        {"scales_linearly": True, "governing_peak": {"twin_u": 0.2},
         "scaling": {"mode": "linear", "channel": "slot_front_N", "ref_load_N": 150.0,
                     "ratio_check": {"other_channel": "slot_rear_N", "ref_ratio": 0.08, "tol": 0.15}}},
        {"slot_front_N": {"value": 180.0}, "slot_rear_N": {"value": 45.0}},
    )
    assert drift["status"] == "ratio_drift" and "approximate (load ratio shifted)" in drift["reason"]


NL = chr(10)


def test_held_node_sets_read_from_the_solve_deck(tmp_path):
    # GPU-3: bc_regions come from the solve's own *NSET=FIX<i> blocks, with the dofs its *BOUNDARY lines hold
    from tools.fe.twin import held_node_sets
    deck = "".join(line + NL for line in [
        "*NODE, NSET=NALL", "1,0,0,0", "2,1,0,0", "3,0,1,0", "4,0,0,1", "*ELEMENT, TYPE=C3D10, ELSET=B0",
        "*NSET, NSET=FIX0", "1,2", "*NSET, NSET=FIX1", "3", "*NSET, NSET=FIXALL", "1,2,3", "*TRANSFORM, NSET=FIX1, TYPE=C",
        "0,0,0,0,0,1", "*BOUNDARY", "FIX0,1,1", "*BOUNDARY", "FIX0,2,2", "*BOUNDARY", "FIX0,3,3", "*BOUNDARY", "FIX1,1,1",
        "*NODE PRINT, NSET=FIX0, TOTALS=ONLY", "RF"])
    (tmp_path / "job.inp").write_text(deck, encoding="utf-8", newline=NL)
    sets = held_node_sets({"dir": str(tmp_path), "name": "job"}, 4)
    assert [(s["id"], s["dofs"], s["cyl"], s["nodes"].tolist()) for s in sets] == [("FIX0", "xyz", False, [0, 1]), ("FIX1", "x", True, [2])]
    assert held_node_sets({"dir": str(tmp_path), "name": "job"}, 5) == []  # node count must match the fields
    assert held_node_sets({"dir": str(tmp_path / "none"), "name": "job"}) == []


def test_demo_field_bc_regions_are_its_held_node_set():
    # GPU-3: MID-BR pick (fe_key c0202d8cbd85769c on the 12-27 plates since CAD-RESYNC-MOUNT; f0ecc4a2: 1131, 37470a4b: 840 nodes) holds FIX0 (xyz, 1584 FE nodes on the plate); the display mesh's held
    # vertices are exactly those nodes, the twin's lie on those faces (numbers in docs/handoffs/GPU-3.md)
    for part in ("SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2"):
        meta = json.loads((REPO / "data" / "fe_fields" / part / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))
        bt, bd = meta["bc_regions"], meta["dmesh_bc_regions"]
        assert [(b["kind"], b["fix"], b["dofs"], b["n_fe_nodes"]) for b in bt] == [("held", "FIX0", "xyz", 1584)]
        assert len(bd) == 1 and len(bd[0]["vertices"]) == 1584 == bd[0]["n_fe_nodes"]
        assert 0 < len(bt[0]["vertices"]) < meta["n_vertices"] and max(bt[0]["vertices"]) < meta["n_vertices"]
        gp = meta["governing_peak"]
        assert gp["twin_u"] > 0  # the legend peak stays governing_peak (unchanged by bc_regions)


# ------------------------------------------------------------------ FE display files: data checks, no browser
# P-E (audit 2026-12-21): the byte budgets the browser self-test measures on the mid plate (fe_check.js 8d and 9f:
# lite downloads at most 0.30 of full) depend only on the files, so they are checked here on every field, at every
# merge, without a browser. Same limit (0.30); the browser test keeps its own check of the Range requests.
FE_FIELDS = REPO / "data" / "fe_fields"
LITE_BYTES_MAX = 0.30  # fe_check.js: dmesh.lite_bytes_ok and moving lite_ok


def _field_metas():
    out = []
    for jp in sorted(list(FE_FIELDS.glob("*/*.json")) + list(FE_FIELDS.glob("*/*/*.json"))):
        if any(part.startswith(("_", ".")) or part == "manifest.d" for part in jp.relative_to(FE_FIELDS).parts[:-1]):
            continue
        try:
            meta = json.loads(jp.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if isinstance(meta, dict) and meta.get("format") == "px2.fe_field":
            out.append((jp, meta))
    return out


def _size(fdir: Path, name: str | None) -> int:
    """A field file's size, read where px2_twin.twin.fe_fields finds it (the field's folder, else data/fe_fields)."""
    if not name:
        return 0
    p = fdir / name if (fdir / name).is_file() else FE_FIELDS / name
    return p.stat().st_size


def test_display_mesh_lite_prefix_is_a_small_part_of_full():
    """The lite level reads prefixes of the full files (fe_stress.js: positions 12 B and u 2 B per lite vertex, by Range)
    plus its own index file; it must stay at most 0.30 of the full level's bytes, and the files must hold what the
    display mesh says (a short file makes the page drop the field)."""
    seen = 0
    for jp, meta in _field_metas():
        dm_rel, u_rel = meta.get("display_mesh"), (meta.get("files") or {}).get("dmesh_u")
        if not dm_rel or not u_rel or not (jp.parent / dm_rel).is_file():
            continue
        dm = json.loads((jp.parent / dm_rel).read_text(encoding="utf-8"))
        f, n_lite, n_full = dm["files"], dm["n_lite"], dm["n_full"]
        pos, u = _size(jp.parent, f["pos"]), _size(jp.parent, u_rel)
        idx_lite, idx_full = _size(jp.parent, f["lite"]), _size(jp.parent, f["full"])
        el_lite = 4 if dm.get("index_dtype_lite", "u16") == "u32" else 2
        el_full = 4 if dm.get("index_dtype_full", "u16") == "u32" else 2
        assert pos >= 12 * n_full and u >= 2 * n_full, (jp.name, pos, u, n_full)
        assert idx_lite >= 3 * el_lite * dm["n_tri_lite"] and idx_full >= 3 * el_full * dm["n_tri_full"], jp.name
        assert 0 < n_lite < n_full, (jp.name, n_lite, n_full)
        ratio = (12 * n_lite + idx_lite + 2 * n_lite) / (pos + idx_full + u)
        assert ratio <= LITE_BYTES_MAX, f"{jp.relative_to(FE_FIELDS)}: lite/full bytes {ratio:.4f} > {LITE_BYTES_MAX}"
        seen += 1
    assert seen >= 1, "no field with a display mesh found"


def test_moving_load_files_hold_their_axis_and_a_small_lite_prefix():
    """GPU-MOVE / FE-MOVE2 / LIMB-TWIN: a moving field's coarse, fine and row files hold exactly what its axis says
    (16 B per texel, 4 B per row entry; a texture over 45 MB split in two files), the lite prefixes lie in the first
    file of each pair, and the lite level reads at most 0.30 of the full bytes (fe_stress.js _movingRec)."""
    seen = 0
    for jp, meta in _field_metas():
        sc = meta.get("scaling") if isinstance(meta.get("scaling"), dict) else {}
        if sc.get("mode") != "moving":
            continue
        ax, files = sc["axis"], sc.get("files") or {}
        size = {k: _size(jp.parent, files.get(k)) for k in ("coarse", "coarse2", "fine", "fine2", "row")}
        c_full, f_full, r_full = 16 * ax["n_coarse"] * ax["n_vertices"], 16 * ax["window"] * ax["n_rows"], 4 * ax["n_vertices"]
        c_lite, f_lite, r_lite = 16 * ax["n_coarse"] * ax["n_lite"], 16 * ax["window"] * ax["n_rows_lite"], 4 * ax["n_lite"]
        name = jp.relative_to(FE_FIELDS)
        assert size["coarse"] + size["coarse2"] == c_full, (name, "coarse", size, c_full)
        assert size["fine"] + size["fine2"] == f_full, (name, "fine", size, f_full)
        assert size["row"] == r_full, (name, "row", size, r_full)
        assert c_lite <= size["coarse"] and f_lite <= size["fine"], (name, "lite prefix past the first file")
        ratio = (c_lite + f_lite + r_lite) / (c_full + f_full + r_full)
        assert ratio <= LITE_BYTES_MAX, f"{name}: moving lite/full bytes {ratio:.4f} > {LITE_BYTES_MAX}"
        seen += 1
    assert seen >= 1, "no moving-load field found"


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
def test_fe_tex_browser_selftest(twin_server):
    # Pre-warm the default 250 gr timeline before launching the browser so a cold PX2_TWIN_CACHE_DIR merge run
    # does not push viewer boot() past a.js's 60 s wait loop.
    warm_req = urllib.request.Request(
        f"{twin_server}/api/twin/timeline",
        data=json.dumps({
            "build": "p2_pick", "bolt_gr": 250, "dry_fire": False, "ea_kN": 300,
            "n": 241, "include_shapes": True, "effort": True, "ringdown": True, "smooth": True, "fe": True,
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(warm_req, timeout=180) as r:
        assert r.status == 200
    gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    if os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1":
        gpu.append("--no-sandbox")
    hb = Headless(BROWSER, 1600, 1000, gpu, QUIET_FLAGS, tag="px2fe_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&fecheck=1")
        # Harness wait only, not a gate: every assertion below is unchanged. Was 600 s (Gabriel 12-09: ~250 s idle,
        # 303-321 s with three workers, FE-COCK decision 12). PERF-FLAKE (12-15) set it from the load measured since:
        # page load to result 834 s on main and 827 s on PERF-5 at 100 % CPU (PERF-5 handoff, 12-10), 715-732 s on
        # TWIN-FE-TIME and > 712 s on clean main with four workers (TWIN-FE-TIME handoff item 15, 12-15). 1200 s is
        # the slowest measured (834 s) x 1.44.
        c.wait("document.getElementById('va-fe-check') && document.getElementById('va-fe-check').textContent.length > 0", 1200)
        res = json.loads(c.js("document.getElementById('va-fe-check').textContent"))
    finally:
        try:
            hb.close()
        finally:
            kill_profile(hb.prof)
    assert alive(hb.prof) == []
    print("va-fe-check:", json.dumps(res, indent=1))
    # TWIN-GAB4: the false flags last, so a log cut to its tail still names what failed (diagnostic only)
    def _false(d, pre=""):
        out = []
        for k, v in (d.items() if isinstance(d, dict) else []):
            if isinstance(v, dict):
                out += _false(v, pre + k + ".")
            elif v is False:
                out.append(pre + k)
        return out
    print("va-fe-check false flags:", _false(res), "error:", res.get("error"))
    assert res["pass"] is True, res
    assert res["vertex_probe_ok"] is True
    landed = res["fe_landed"]
    assert landed["all"] is True and landed["parts"] >= 43 and landed["not_landed"] == [], landed
    assert landed["no_data"] == ["EccentricBush#1", "EccentricBush#2"], landed  # their overtravel load is not in the sims from the release on
    assert res["ramp_probe_ok"] is True
    assert res["no_upload_ok"] is True
    assert res["programs_ok"] is True and res["new_fe_programs"] <= res.get("max_fe_programs", 2) and res["new_fe_programs"] <= 4
    assert res["legend_ok"] is True
    assert res["mirror_painted"] is True
    assert res["cam_painted"] is True
    assert res["outlines_ok"] is True
    assert res["outline_hist_ok"] is True
    assert res["screen_pixel_ok"] is True
    assert res["live_ok"] is True
    assert res["guards_ok"] is True
    assert res["fe_live_ok"] is True
    assert res["dmesh_ok"] is True
    dm = res["dmesh"]
    assert dm["vertex_probe_lite_ok"] is True
    assert dm["vertex_probe_full_ok"] is True
    assert dm["fe_off_restored"] is True
    assert dm["sample_ratio_ok"] is True and dm["sample_step_ratio"] <= 1.15
    assert dm["lite_bytes_ok"] is True and dm["lite_bytes_ratio"] <= 0.30
    assert dm["shared_geom_ok"] is True and dm["shared_geom_count"] == 1
    assert dm["pick_ok"] is True and dm["pick_override_calls"] > 0
    assert dm["bending_refused_ok"] is True
    assert dm["legacy_fallback_ok"] is True
    assert dm["scale15_ok"] is True
    # GPU-MOVE: moving loads on the mid plates (mode 3), numbers in docs/handoffs/GPU-MOVE.md
    mv = res["moving"]
    assert mv["synthetic"]["ok"] is True and mv["synthetic"]["label"] == "synthetic test data", mv["synthetic"]
    assert mv["pins_match"] is True and mv["refused_publicly"] == 403
    assert mv["probe_ok"] is True and all(r["max_abs_err"] < 2e-4 for r in mv["probe_full"] + mv["probe_lite"])
    assert mv["hot_spot_ok"] is True, mv["hot_spot"]
    assert mv["uploads_ok"] is True, (mv["uploads_on"], mv["uploads_off"])
    assert mv["no_load_ok"] is True, mv["no_load"]
    assert mv["programs_ok"] is True and mv["fe_programs"] <= 5
    assert mv["frame_ratio_ok"] is True and mv["frame_ratio"] <= 1.15
    assert mv["lite_ok"] is True and mv["moving_lite_ratio"] <= 0.30
    assert res["moving_ok"] is True
    # GPU-3: held faces faded (exporter bc_regions), band-edge smoothing, legend-true colours (docs/handoffs/GPU-3.md)
    g = res["gpu3"]
    assert g["held_probe_ok"] is True, g["held_probe"]
    assert g["mid_held_ok"] is True and g["legacy_no_flag2"] is True, g["mid_held"]
    assert g["legend_line"] and g["panel_names"] and g["legend_line_gone_when_off"] and g["peak_ok"], g["peak"]
    assert g["edge_aa_ok"] is True and g["edge_aa"]["changed_further_than_1px"] == 0, g["edge_aa"]
    for look in ("realistic",):  # TWIN-CLEAN-UI (Gabriel 12-13: "remove the engineering display mode")
        lt = g["legend_true"][look]
        assert lt["on_diff_255"] <= 2 and lt["hash_off_before"] == lt["hash_off_after"], (look, lt)
    assert g["sweep_on_ok"] is True, g["sweep_on"]
    assert res["gpu3_ok"] is True
    assert res["synthetic_paint_ms"]["n_parts"] >= 20
    assert res["synthetic_paint_ms"]["total_verts"] >= 100000
    assert res["synthetic_paint_ms"]["label"] == "synthetic test data"
    assert res["frame_time_off"]["median_ms"] >= 0 and res["frame_time_off"]["draw_calls"] > 0
    assert res["frame_time_on"]["median_ms"] >= 0 and res["frame_time_on"]["draw_calls"] > 0
    assert res["console_errors"] == []
