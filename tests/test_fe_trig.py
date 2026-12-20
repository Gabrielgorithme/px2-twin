"""FE-TRIG verification tests over committed JSON results, data/fe_fields/, and frozen nut STEP (no CalculiX)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
TRIG_DIR = REPO / "docs" / "fe" / "trig"
FE_FIELDS_DIR = REPO / "data" / "fe_fields"

NUT_STEP_SHA256 = "26183262b974b765f7555e08bdeffcbc21c23fff48278a43d63b650b4b55c45b"
EXPECTED_TRIG_PARTS = (
    ("NutV2#1", "L2_latched_600N_mu030_D2", 1000.0, False, "none"),
    ("Sear#1", "L2_latched_600N_mu030_4140", 655.0, True, "linear"),
    ("TriggerLeft#1", "L2_latched_600N_mu030_7075", 503.0, True, "linear"),
    ("TriggerRight#1", "L2_latched_600N_mu030_7075", 503.0, True, "linear"),
    ("TriggerReleaseBlock#1", "L2_latched_600N_mu030_O1_D2", 503.0, True, "linear"),  # 7075-T6 (Gabriel 12-11, TWIN-FIX4)
)


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_frozen_d2_nut_step_unchanged():
    nut_step = REPO / "docs" / "fe" / "inputs" / "PX2_TriggerNut_D2-steel.step"
    assert nut_step.is_file()
    sha = hashlib.sha256(nut_step.read_bytes()).hexdigest()
    assert sha == NUT_STEP_SHA256


def test_nut_results_complete_and_converged():
    d = _load_json(TRIG_DIR / "nut_results.json")
    assert d["nut_step_sha256"] == NUT_STEP_SHA256
    for cname in ("600_mu030_coarse", "600_mu030", "600_mu015", "517_mu030", "517_mu015", "600_mu030_pullaway"):
        c = d["cases"][cname]
        assert c["equilibrium"]["rel_error_pct"] < 0.05
        assert 0.0 < c["max_disp_mm"] < 0.2
        assert c["spots"]["riser_R1_0"]["s1_MPa"] < (1000.0 if "600" in cname else 763.5)

    for conv_key in ("600_mu030", "600_mu030_pullaway"):
        c = d["cases"][conv_key]
        assert c["converged"] is True
        assert abs(c["change_pct"]) <= 5.0

    # Pull-away raises tip overhang tension sharply compared to latched
    assert d["cases"]["600_mu030_pullaway"]["spots"]["tip_R0_15_s1"]["s1_MPa"] > 200.0
    assert d["cases"]["600_mu030"]["spots"]["tip_R0_15_s1"]["s1_MPa"] < 100.0

    for sk in ("pin_contact_600_mu030", "pin_y40_600_mu030", "zeroslip_600_mu030"):
        assert d["sensitivity"][sk]["equilibrium"]["rel_error_pct"] < 0.05


def test_contact_results_hertz_and_tilt():
    d = _load_json(TRIG_DIR / "contact_results.json")
    assert d["allowable_MPa"] == 3000.0
    expected = (
        "600_mu030_0mrad_coarse",
        "600_mu030_0mrad_fine",
        "600_mu015_0mrad",
        "517_mu030_0mrad",
        "517_mu015_0mrad",
        "600_mu030_0p69mrad",
        "600_mu030_1p3mrad_coarse",
        "600_mu030_1p3mrad",
        "517_mu030_1p3mrad",
    )
    for cname in expected:
        c = d["cases"][cname]
        assert c["equilibrium"]["rel_error_pct"] < 0.05
        assert 0.0 < c["max_disp_mm"] < 0.05
        assert abs(c["N_ns_fe_N"] - c["target_N_ns_N"]) / c["target_N_ns_N"] <= 0.06
        if c["tilt_mrad"] == 0.0:
            diff_pct = abs(c["peak_cpress_mid_at_target_N_MPa"] - c["analytic_hertz_at_target_MPa"]) / c["analytic_hertz_at_target_MPa"]
            assert diff_pct <= 0.05
            assert c["peak_cpress_mid_at_target_N_MPa"] < 3000.0
        # interior |y| <= 3.0 / 3.10 metrics quoted in the handoff (Table 3) are stored, ordered and finite
        y30, y31 = c["peak_cpress_y30_at_target_N_MPa"], c["peak_cpress_y31_at_target_N_MPa"]
        assert c["peak_cpress_mid_at_target_N_MPa"] <= y30 <= y31 < c["peak_cpress_at_target_N_MPa"]
        # |y| <= 3.0 interior stays under the 3000 MPa contact allowable at every load and tilt
        assert y30 < 3000.0
        # tilted interior vs tilted Hertz within 5 %
        if c["tilt_mrad"] > 0.0:
            assert abs(y30 / c["analytic_hertz_at_target_MPa"] - 1.0) <= 0.05
    # Table 3 numbers
    c13 = d["cases"]["600_mu030_1p3mrad"]
    assert abs(c13["peak_cpress_y30_at_target_N_MPa"] - 2897.8) < 0.2
    assert abs(c13["peak_cpress_y31_at_target_N_MPa"] - 3045.1) < 0.2
    assert abs(d["cases"]["600_mu030_0p69mrad"]["peak_cpress_y30_at_target_N_MPa"] - 2502.5) < 0.2
    # two-density convergence of the interior metrics, aligned and tilted (coarse -> fine)
    for k in ("convergence_0mrad_y30_pct", "convergence_0mrad_y31_pct", "convergence_1p3mrad_y30_pct", "convergence_1p3mrad_y31_pct"):
        assert abs(d[k]) <= 5.0, k


def test_sear_results_complete_and_not_converged_tracked():
    d = _load_json(TRIG_DIR / "sear_results.json")
    for cname in ("600_mu030_coarse", "600_mu030", "600_mu015", "517_mu030", "517_mu015"):
        c = d["cases"][cname]
        assert c["equilibrium"]["rel_error_pct"] < 0.05
        assert 0.0 < c["max_disp_mm"] < 0.2
        assert c["spots"]["sear_upper_converged"]["vm_MPa"] < 655.0
        assert c["spots"]["sear_pin_vm"]["vm_MPa"] < 1200.0
        assert c["spots"]["nose_dowel_vm"]["vm_MPa"] < 1200.0
        assert c["spots"]["roller_axle_vm"]["vm_MPa"] < 1000.0

    assert d["cases"]["600_mu030"]["converged"] is True
    assert abs(d["cases"]["600_mu030"]["change_pct"]) <= 5.0
    for sk in ("pin_y60_600_mu030", "pin_contact_600_mu030_coarse", "pin_contact_600_mu030"):
        assert d["sensitivity"][sk]["equilibrium"]["rel_error_pct"] < 0.05
        assert d["sensitivity"][sk]["mem_GB"] <= 3.0

    # upper cheek peak: three densities (h_cheek 0.50 -> 0.28 -> 0.14 mm), last halving within 5 %
    up = [d["cases"][k]["spots"]["sear_upper_converged"]["vm_MPa"] for k in ("600_mu030_coarse", "600_mu030", "600_mu030_fine")]
    assert abs(up[2] / up[1] - 1.0) <= 0.05
    assert d["cases"]["600_mu030"]["spot_convergence_pct"]["sear_upper_converged"] == round(100.0 * (up[2] - up[1]) / up[2], 2)
    assert up[2] < 655.0

    # pin-contact bore bearing: true two-density study (h_bore 0.48 -> 0.24 mm), interior converged and below 655 MPa
    bs = d["pin_contact_bore_study"]
    assert [r["h_bore_mm"] for r in bs] == [0.48, 0.24]
    for k in ("center_interior", "cheek_interior"):
        a, b = bs[0][k]["vm_MPa"], bs[1][k]["vm_MPa"]
        assert abs(b - a) / b <= 0.05, k
        assert b < 655.0
    for r in bs:
        assert r["mem_GB"] <= 3.0
    pcf = d["sensitivity"]["pin_contact_600_mu030"]
    assert pcf["converged"] is True
    assert pcf["equilibrium"]["rel_error_pct"] < 0.05

    study = d["fork_corner_singularity_study"]
    assert len(study) == 3
    vals = [row["corner"]["vm_MPa"] for row in study]
    assert vals[0] < vals[1] < vals[2]


def test_trigger_results_service_and_dowel_bound():
    d = _load_json(TRIG_DIR / "trigger_results.json")
    for k in ("service_600_mu030_coarse", "service_600_mu030"):
        c = d[k]
        assert c["equilibrium"]["rel_error_pct"] <= 2.0
        assert 0.0 < c["max_disp_mm"] < 0.2
        assert c["mem_GB"] <= 3.0
        assert abs(c["fix1_Rx_N"]) < 1.0  # rear-spine hold carries ~0 N (FE-TRIG D5)
        assert c["spots"]["neck_bend_7075"]["vm_MPa"] < 503.0
        assert c["spots"]["release_block_vm"]["vm_MPa"] < 503.0  # 7075-T6 (Gabriel 12-11, TWIN-FIX4)
    fine = d["service_600_mu030"]
    assert fine["equilibrium"]["rel_error_pct"] < 0.05
    # governing neck peak: h_pocket halves 0.56 -> 0.28 mm and the peak moves less than 5 %
    assert "0.56 -> 0.28" in fine["convergence"]
    assert abs(fine["spot_convergence_pct"]["neck_bend_7075"]) <= 5.0
    assert abs(fine["change_pct"]) <= 5.0

    for cname in ("service_600_mu015", "service_517_mu030", "service_517_mu015"):
        c = d["cases"][cname]
        assert c["equilibrium"]["rel_error_pct"] <= 2.0
        assert c["mem_GB"] <= 3.0
        assert abs(c["fix1_Rx_N"]) < 1.0
    assert d["sensitivity"]["service_pin_y60_600_mu030"]["equilibrium"]["rel_error_pct"] <= 2.0

    db = d["dowel_bound_600_mu030"]
    assert db["converged"] is True
    assert abs(db["change_pct"]) <= 5.0
    assert db["equilibrium"]["rel_error_pct"] <= 2.0
    assert db["mem_GB"] <= 3.0
    assert db["spots"]["dowel_vm"]["vm_MPa"] > 1500.0  # proves retention-only dowel cannot act as backstop
    assert [r["h_dowel_mm"] for r in d["dowel_flat_corner_study"]] == [0.30, 0.18]


def test_fe_fields_manifest_and_exported_v11():
    manifest = _load_json(FE_FIELDS_DIR / "manifest.json")
    assert manifest["format"] == "px2.fe_manifest"
    main_parts = {e["part"] for e in manifest["entries"]}
    assert not main_parts & {p for p, *_ in EXPECTED_TRIG_PARTS}, "FE-TRIG studies belong in manifest.d/FE-TRIG.json"
    entries = {e["part"]: e for e in _load_json(FE_FIELDS_DIR / "manifest.d" / "FE-TRIG.json")["entries"]}
    for part, lcase, allow, lin, mode in EXPECTED_TRIG_PARTS:
        assert part in entries, f"missing manifest entry for {part}"
        ent = entries[part]
        assert ent["load_case"] == lcase
        assert ent["case_group"] == "latched"
        assert ent["allowable_MPa"] == allow
        assert ent["scaling"]["mode"] == mode

        part_dir = FE_FIELDS_DIR / part.split("#")[0]
        meta = _load_json(part_dir / f"{lcase}.json")
        assert meta["format"] == "px2.fe_field"
        assert meta["version"] == "1.1"
        assert meta["part"] == part
        assert meta["case_group"] == "latched"
        assert meta["allowable_MPa"] == allow
        assert meta["scales_linearly"] is lin
        assert meta["scaling"]["mode"] == mode

        vm_bytes = (part_dir / meta["files"]["vm"]).read_bytes()
        u_bytes = (part_dir / meta["files"]["u"]).read_bytes()
        vm = np.frombuffer(vm_bytes, dtype="<f2")
        u = np.frombuffer(u_bytes, dtype="<f2")
        assert len(vm) == len(u) == meta["n_vertices"] > 100
        assert np.isfinite(vm).all() and np.isfinite(u).all()
        assert (vm >= 0.0).all()

        assert meta["fe_key"] == ent["fe_key"]
        if part == "Sear#1":   # TEMPORARY (TWIN-MESH-1220, coordinator 12-20 06:55 option (b); owner FE-SEAR-1219 removes it)
            # the sear keeps its 12-17 export: stale on p2_sized (px2_2026-12-20), so the viewer shows it uncoloured, listed stale
            from px2_twin.twin.fe_fields import discover_fe_fields
            assert meta["mesh_set"] == "px2_2026-12-17"
            sized = discover_fe_fields(build="p2_sized")
            assert sized["mesh_set"] == "px2_2026-12-20"
            assert [f["stale"] for f in sized["fields"] if f["part"] == "Sear#1"] == [True]
        if part in ("NutV2#1", "Sear#1", "TriggerLeft#1", "TriggerRight#1"):
            assert meta["not_converged"], f"{part} should register sharp corner regions under not_converged"
        # TEMPORARY (LIMB-TWIN 12-18, coordinator: (b) for the sear only, under Gabriel's 12-16 standing OK; kept by
        # TWIN-MESH-1220, FE-SEAR-1219 removes it): the Sear field is FE-TRIG's solve on the earlier CAD-D2 sear, shown on
        # SEAR-CAD's reshaped sear in px2_2026-12-20 with allow_cad_mismatch and a visible "made on the earlier sear"
        # accuracy tag. On that sear the fork-slot corner it masks is gone (absent_on_cad) and no twin vertex coincides with an FE node.
        sear_on_earlier_cad = part == "Sear#1" and bool(ent.get("allow_cad_mismatch"))
        if sear_on_earlier_cad:
            assert "FE-SEAR-1219" in ent["cad_mismatch_note"] and "earlier sear" in ent["accuracy"]["note"]
            assert meta["check"]["cad_glb_mismatch"]
        for nc in meta["not_converged"]:
            assert nc["radius_mm"] > 0.0 and (nc["vertices"] or (sear_on_earlier_cad and nc.get("absent_on_cad"))),                 f"{part}: not_converged region resolves to no twin vertex"
        c = meta["check"]
        assert c["peak_within_one_element"] and c["peak_value_within_5pct"]
        if not sear_on_earlier_cad:   # TEMPORARY (FE-SEAR-1219 removes it): no coinciding FE nodes on the reshaped sear
            assert c["max_rel_diff_pct"] <= 5.0
        assert meta["governing_peak"]["twin_u"] < 1.0
        if sear_on_earlier_cad:   # TEMPORARY (FE-SEAR-1219 removes it)
            continue
        if part == "TriggerReleaseBlock#1":
            # Gabriel 12-08, option (a): registered as approximate; the 20-point coincidence check keeps its limit and
            # its shortfall stays recorded. FE-1212 one-ball block (Gabriel 12-13: "Is it still a somewhat accurate and
            # honest representation? If so it's fine"): 6 of 20, exact; peak 179.05 vs 179.4 MPa FE.
            assert ent["accuracy"]["level"] == "approximate" and "6 of 20" in ent["accuracy"]["note"]
            assert c["n_matching_points"] == 6
            assert abs(meta["governing_peak"]["twin_vm_MPa"] / 179.4 - 1) < 0.05
        else:
            assert "accuracy" not in ent
            assert c["n_matching_points"] >= 20


def test_handoff_doc_present_and_structured():
    doc = REPO / "docs" / "handoffs" / "FE-TRIG.md"
    assert doc.is_file()
    raw = doc.read_bytes()
    assert b"\r\n" not in raw
    txt = raw.decode("utf-8")
    assert "## Decisions" in txt
    assert "not_converged" in txt
    assert NUT_STEP_SHA256[:8] in txt
