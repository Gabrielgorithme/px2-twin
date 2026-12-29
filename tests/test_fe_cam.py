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
# CAD-RESYNC-LAST: the twin's cam fields are the solves of the cam saved 12-24 (were FE-1212's on the cam of 12-13, FE-CAM.json)
CAM_FE_PATH = REPO / "docs" / "fe" / "bow_fields" / "fe.json"      # BOW-FIELDS 12-29: solved again on the cam with Gabriel's dot (were CAM-FLOW-CAD's cf1 solves)
MANIFEST_D_PATH = REPO / "data" / "fe_fields" / "manifest.d" / "CAD-RESYNC-LAST.json"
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
    ("latched_E35_cf1", "latched", "linear"),
    ("shot_190gr_E37_cf1", "shot_peak", "linear"),
    ("dry_fire_5050N_cf1", "dry_fire", "none"),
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

    # moment equilibrium about the axle (Run 3 audit): strings' torque matches the sims' Mp + Ms, the frictionless
    # radial pin carries no torque, and the small anti-rotation lock away from the bore reacts what is left
    for name in REQUIRED_CASES:
        eq = cases[name]["equilibrium"]
        assert eq["fix_mode"] == "frictionless_pin", name
        assert eq["moment_equilibrium_err_pct"] is not None and eq["moment_equilibrium_err_pct"] < 1.0, name
        assert eq["strings_Mz_vs_physical_err_pct"] < 5.0, (name, eq["strings_Mz_vs_physical_err_pct"])
        ref = max(abs(eq["physical_Mp_Nmm"]), abs(eq["physical_Ms_Nmm"]))
        assert abs(eq["antirot_Mz_Nmm"]) < 0.05 * ref, (name, eq["antirot_Mz_Nmm"])
    for name in ("latched_E35_p2_sized", "latched_E40_p2_sized"):
        eq = cases[name]["equilibrium"]
        assert eq["applied_inertia_Mz_Nmm"] == 0.0
        assert abs(eq["applied_strings_Mz_Nmm"]) < 0.03 * abs(eq["physical_Mp_Nmm"]), eq   # static latched: M_z ~ 0
    for name in REQUIRED_CASES:
        if cases[name]["load_case"]["case_group"] != "latched":
            eq = cases[name]["equilibrium"]
            assert math.isclose(eq["applied_inertia_Mz_Nmm"], -eq["physical_target_Mz_Nmm"], rel_tol=1e-3), name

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
    active_rows = {r["id"]: r for r in rows_raw["rows"]}  # CAD-RESYNC-LAST: the older cam's rows are references now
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
    sf = cam_results["smallest_fixes"]
    fixes = sf["candidates"]
    for name, c in fixes.items():
        assert c["label"] == "simulated", name
        assert c["equilibrium"]["equilibrium_err_pct"] < 1.0, name
        assert c["equilibrium"]["applied_vs_target_err_pct"] < 2.5, name
        assert c["equilibrium"]["moment_equilibrium_err_pct"] < 1.0, name
        if name in sf.get("not_converged", {}):
            continue                       # quoted only as "not converged" in the handoff
        assert c["converged"] is True, name
        assert abs(c["change_pct"]) <= 5.0, (name, c["change_pct"])
        assert c["h_at_peak"] <= 0.05, (name, c["h_at_peak"])

    # every candidate that is not converged is listed, with its indicative value (never quoted as a stress)
    for name, c in fixes.items():
        if c["converged"] is not True:
            assert name in sf["not_converged"], name

    out = sf["outcome_E40_c"]
    assert out["passing"] == sf["fixA_passing"]
    if sf["fixA_passing"] is not None:
        # the 154 gr E40 (c) fix: converged at its true peak, same baseline post mesh and loads, both roots <= 503 MPa
        fa = fixes[sf["fixA_passing"]]
        assert fa["converged"] is True and fa["h_at_peak"] <= 0.05
        assert fa["spots"]["cam_post_root"]["stress_MPa"] <= 503.0
        assert fa["spots"]["cam_h1_boss_root"]["stress_MPa"] <= 503.0
        assert fa["peak_vm_MPa"] <= 503.0
    else:
        # no function-keeping fix passes at E40 (c): the smallest change is converged and its number recorded
        a1 = fixes[out["smallest_change"]]
        assert a1["converged"] is True and abs(a1["change_pct"]) <= 5.0 and a1["h_at_peak"] <= 0.05
        assert out["smallest_change_h1_root_MPa"] == a1["spots"]["cam_h1_boss_root"]["stress_MPa"]
        assert max(a1["peak_vm_MPa"], a1["spots"]["cam_h1_boss_root"]["stress_MPa"]) > 503.0
        assert out["smallest_change_h1_root_MPa"] < out["baseline_h1_root_MPa"]
        # no converged candidate passes either
        for name, c in fixes.items():
            if name.startswith("fixA") and c["converged"] is True:
                assert c["peak_vm_MPa"] > 503.0 or c["spots"]["cam_h1_boss_root"]["stress_MPa"] > 503.0, name

    # the dry-fire fix B: converged or explicitly listed as not converged; H1 root still fails (> 503 MPa)
    fb_name = "fixB_dry_EA300_r52_h102"
    fb = fixes[fb_name]
    assert fb["converged"] is True or fb_name in sf.get("not_converged", {})
    assert fb["spots"]["cam_h1_boss_root"]["stress_MPa"] > 503.0


def test_fe_fields_manifest_and_mirror_files():
    ms = twin.mesh_set_info()
    man = json.loads(MANIFEST_D_PATH.read_text(encoding="utf-8"))
    cam_entries = {e["load_case"]: e for e in man["entries"] if e["part"] == "LeftCam#1"}
    # registered once, in manifest.d (Run 3), and seen by the exporter
    assert {e["load_case"] for e in twin.manifest_entries() if e["part"] == "LeftCam#1"} == set(cam_entries)
    # CAD-RESYNC-LAST: the twin's cam fields are CAM-FLOW-CAD's solves of the saved cam (cf1) and one latched solve of it;
    # FE-CAM's own results.json keeps the first cam's solves as history, FE-CAM.json the fields of the 12-13 cam
    # BOW-FIELDS: the same model on the cam with the dot; the shot in one density (u under 0.6)
    flow = json.loads(CAM_FE_PATH.read_text(encoding="utf-8"))
    want = {"latched_E35_cf1": flow["dot_latched_mid"]["key"], "shot_190gr_E37_cf1": flow["dot_shot_mid"]["key"], "dry_fire_5050N_cf1": flow["dot_cable_fine"]["key"]}
    for e in cam_entries.values():
        assert e["fe_key"] == want[e["load_case"]]
        assert "accuracy" not in e and "CAD-RESYNC-BOW/steps/LeftCam.step" in e["source"]
    assert set(cam_entries) == {c for c, _, _ in CAM_FIELD_CASES}

    for load_case, case_group, scaling_mode in CAM_FIELD_CASES:
        ent = cam_entries[load_case]
        # FE-EXPORT Decision 4: on px2_2026-12-07_final the mirror entry carries the cam group's rigid shift
        assert [m if isinstance(m, str) else m["part"] for m in ent["mirror_parts"]] == ["MirrorLeftCam#1"]
        assert ent["case_group"] == case_group
        assert ent["allowable_MPa"] == 460.0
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
            assert meta["allowable_MPa"] == 460.0
            assert "rows.json" in meta["allowable_name"]
            assert meta["case_group"] == case_group
            assert meta["label"] == "simulated"
            assert meta["scaling"]["mode"] == scaling_mode
            # the 12-13 cam's sharp inside edge 211 was masked here; the saved cam has none (CAM-FLOW-CAD: every inside
            # edge is round), so nothing may be masked
            assert not meta.get("not_converged")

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
        # each side's placement (rotate_B, translate_B) puts the solve on the twin's own part: the two sides' peaks mirror each other about the cams' common mid-plane (y = -0.05, the CAD's own offset)
        l, r = (m["governing_peak"]["twin_at_B"] for m in (left_meta, right_meta))
        # (0.2 mm: the two sides' meshes put their vertices at slightly different places along the same round)
        assert math.dist(l, (r[0], -0.1 - r[1], r[2])) < 0.2, (l, r)
