"""FE-CAM tests: verify committed CalculiX results, convergence, equilibrium, and twin fields without solving."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from tools.fe import twin

REPO = Path(__file__).resolve().parents[1]
RESULTS_PATH = REPO / "docs" / "fe" / "cam" / "results.json"
MANIFEST_PATH = REPO / "data" / "fe_fields" / "manifest.json"
FE_FIELDS_DIR = REPO / "data" / "fe_fields"

REQUIRED_CASES = (
    "latched_E35_p2_sized",
    "latched_E40_p2_sized",
    "shot_154gr_E35_p2_sized",
    "shot_154gr_E35_post_root_conv",
    "shot_154gr_E40_c",
    "dry_fire_EA300_b_elastic",
    "dry_fire_EA300_b_plastic",
    "dry_fire_EA1200_b_elastic",
    "dry_fire_EA1200_b_plastic",
)

LINEAR_CASES = (
    "latched_E35_p2_sized",
    "latched_E40_p2_sized",
    "shot_154gr_E35_p2_sized",
    "shot_154gr_E35_post_root_conv",
    "shot_154gr_E40_c",
    "dry_fire_EA300_b_elastic",
    "dry_fire_EA1200_b_elastic",
)

PLASTIC_CASES = (
    "dry_fire_EA300_b_plastic",
    "dry_fire_EA1200_b_plastic",
)

CAM_FIELD_CASES = (
    ("latched_E35_p2_sized", "latched", "linear"),
    ("shot_154gr_E35_p2_sized", "shot_peak", "linear"),
    ("dry_fire_EA300_b_plastic", "dry_fire", "none"),
)


@pytest.fixture(scope="module")
def cam_results() -> dict:
    assert RESULTS_PATH.exists(), f"missing {RESULTS_PATH}"
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def test_geometry_and_mirror_verified(cam_results: dict):
    gm = cam_results["geometry_and_mirror"]
    assert cam_results["task"] == "FE-CAM"
    assert gm["mirror_relation_verified"] is True
    assert abs(gm["volume_diff_pct"]) < 0.05
    assert gm["com_B_diff_vs_cad_mm"] < 0.01
    assert gm["mirror_cad_volume_diff_mm3"] < 0.05
    assert abs(gm["mirror_cad_com_y_sum_mm"]) < 0.01
    assert gm["mirror_glb_bbox_err_mm"] < 0.01
    assert gm["mirror_glb_median_vertex_dist_mm"] < 1e-3
    ms = twin.mesh_set_info()
    assert gm["glb_sha256"] == ms["glb_sha256"]


def test_required_cases_converged_equilibrium_and_labels(cam_results: dict):
    cases = cam_results["cases"]
    for name in REQUIRED_CASES:
        assert name in cases, f"missing case {name}"
        c = cases[name]
        assert c["label"] == "simulated", name
        assert c["equilibrium"]["equilibrium_err_pct"] < 1.0, name

    for name in LINEAR_CASES:
        c = cases[name]
        assert c["linear"] is True, name
        assert c["converged"] is True, name
        assert abs(c["change_pct"]) <= 5.0, (name, c["change_pct"])
        assert c["h_at_peak"] <= 0.05, (name, c["h_at_peak"])

    for name in PLASTIC_CASES:
        c = cases[name]
        assert c["linear"] is False, name
        assert c["max_peeq"] > 0.0, name
        assert c["n_yielded_nodes"] > 0, name

    lat35 = cases["latched_E35_p2_sized"]
    lat40 = cases["latched_E40_p2_sized"]
    assert lat40["derived_linear_from"] == lat35["name"]
    assert math.isclose(lat40["peak_vm_MPa"], lat35["peak_vm_MPa"] * 40.0 / 35.0, abs_tol=0.05)


def test_sharp_corner_flagged_not_converged(cam_results: dict):
    sc = cam_results["probe"]["sharp_corner_divergence"]
    assert [row["pass"] for row in sc] == ["coarse", "mid", "fine"]
    vals = [row["vm_MPa"] for row in sc]
    assert vals[0] < vals[1] < vals[2], vals
    for row in sc:
        assert row["equilibrium"]["equilibrium_err_pct"] < 1.0


def test_comparisons_against_sizing_rows(cam_results: dict):
    rows_raw = json.loads((REPO / "px2_twin" / "effort" / "rows.json").read_text(encoding="utf-8"))
    active_rows = {r["id"]: r for r in rows_raw["rows"] if r.get("active")}
    expected_row_ids = {
        "cam_post_root",
        "cam_post_groove",
        "cam_post_lug",
        "cam_h1_boss_root",
        "cam_h1_groove",
        "cam_h1_hole_wall",
        "cam_h1_lobe",
        "cam_bore_sleeve_bearing",
        "cam_bore_shear_out",
        "cam_bore_hub_groove_wall",
    }
    comps = cam_results["comparisons_vs_rows"]
    for cname in ("latched_E35_p2_sized", "latched_E40_p2_sized", "shot_154gr_E35_p2_sized", "shot_154gr_E40_c", "dry_fire_EA300_b_elastic", "dry_fire_EA1200_b_elastic"):
        assert cname in comps
        got_ids = {r["row_id"] for r in comps[cname]}
        assert got_ids == expected_row_ids
        for row in comps[cname]:
            er = active_rows[row["row_id"]]
            assert math.isclose(row["allowable_MPa"], float(er["allowable"]), abs_tol=0.02)
            assert math.isclose(row["margin_fe"], row["allowable_MPa"] / row["fe_MPa"], abs_tol=0.01)


def test_smallest_fixes_verified(cam_results: dict):
    fixes = cam_results["smallest_fixes"]["candidates"]
    fix_a = fixes["fixA_154_E40_h1r055"]
    assert fix_a["label"] == "simulated"
    assert fix_a["equilibrium"]["equilibrium_err_pct"] < 1.0
    assert fix_a["equilibrium"]["applied_vs_target_err_pct"] < 2.0
    assert fix_a["converged"] is True
    assert abs(fix_a["change_pct"]) <= 5.0
    assert fix_a["spots"]["cam_post_root"]["stress_MPa"] <= 503.0
    assert fix_a["spots"]["cam_h1_boss_root"]["stress_MPa"] <= 503.0

    fix_b = fixes["fixB_dry_EA300_r52_h102"]
    assert fix_b["label"] == "simulated"
    assert fix_b["equilibrium"]["equilibrium_err_pct"] < 1.0
    assert fix_b["equilibrium"]["applied_vs_target_err_pct"] < 2.0
    assert fix_b["spots"]["cam_post_lug"]["stress_MPa"] <= 503.0
    assert fix_b["spots"]["cam_post_groove"]["stress_MPa"] <= 503.0
    assert fix_b["spots"]["cam_post_root"]["stress_MPa"] < 520.0
    assert fix_b["spots"]["cam_h1_boss_root"]["stress_MPa"] > 503.0
    assert fix_b["spots"]["cam_h1_lobe"]["stress_MPa"] > 503.0


def test_fe_fields_manifest_and_mirror_files():
    ms = twin.mesh_set_info()
    man = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    cam_entries = {e["load_case"]: e for e in man["entries"] if e["part"] == "LeftCam#1"}
    assert set(cam_entries) == {c for c, _, _ in CAM_FIELD_CASES}

    for load_case, case_group, scaling_mode in CAM_FIELD_CASES:
        ent = cam_entries[load_case]
        assert ent["mirror_parts"] == ["MirrorLeftCam#1"]
        assert ent["case_group"] == case_group
        assert ent["allowable_MPa"] == 503.0
        assert "rows.json" in ent["allowable_name"]
        assert ent["scaling"]["mode"] == scaling_mode

        left_meta = json.loads((FE_FIELDS_DIR / "LeftCam" / f"{load_case}.json").read_text(encoding="utf-8"))
        right_meta = json.loads((FE_FIELDS_DIR / "MirrorLeftCam" / f"{load_case}.json").read_text(encoding="utf-8"))
        for part_dir, meta, expected_part in [
            ("LeftCam", left_meta, "LeftCam#1"),
            ("MirrorLeftCam", right_meta, "MirrorLeftCam#1"),
        ]:
            assert meta["format"] == "px2.fe_field"
            assert meta["version"] == "1.1"
            assert meta["part"] == expected_part
            assert meta["mesh_set"] == ms["id"]
            assert meta["glb_sha256"] == ms["glb_sha256"]
            assert meta["allowable_MPa"] == 503.0
            assert "rows.json" in meta["allowable_name"]
            assert meta["case_group"] == case_group
            assert meta["label"] == "simulated"
            assert meta["scaling"]["mode"] == scaling_mode
            assert len(meta["not_converged"]) >= 1
            nc = meta["not_converged"][0]
            assert "z=0 R11 hub step" in nc["where"]
            assert len(nc["vertices"]) > 0
            assert nc["values_MPa"][0] < nc["values_MPa"][1] < nc["values_MPa"][2]

            vm_bytes = (FE_FIELDS_DIR / part_dir / meta["files"]["vm"]).read_bytes()
            u_bytes = (FE_FIELDS_DIR / part_dir / meta["files"]["u"]).read_bytes()
            assert len(vm_bytes) == len(u_bytes) == 2 * meta["n_vertices"]
            vm_arr = np.frombuffer(vm_bytes, dtype="<f2").astype(float)
            u_arr = np.frombuffer(u_bytes, dtype="<f2").astype(float)
            assert np.all(np.isfinite(vm_arr)) and np.all(np.isfinite(u_arr))

        assert math.isclose(
            left_meta["governing_peak"]["twin_vm_MPa"],
            right_meta["governing_peak"]["twin_vm_MPa"],
            abs_tol=0.5,
        )
        assert math.isclose(
            left_meta["not_converged"][0]["at_B"][1],
            -right_meta["not_converged"][0]["at_B"][1],
            abs_tol=0.01,
        )
