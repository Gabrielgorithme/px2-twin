"""FE-TRIG verification tests over committed JSON results, data/fe_fields/, and frozen nut STEP (no CalculiX)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from tools.fe import twin

REPO = Path(__file__).resolve().parents[1]
TRIG_DIR = REPO / "docs" / "fe" / "trig"
FE_FIELDS_DIR = REPO / "data" / "fe_fields"

NUT_STEP_SHA256 = "26183262b974b765f7555e08bdeffcbc21c23fff48278a43d63b650b4b55c45b"
EXPECTED_TRIG_PARTS = (
    ("NutV2#1", "L2_latched_600N_mu030_D2", 1000.0, False, "none"),
    # BOW-FIELDS 12-29: sear and trigger halves on the shapes of 12-28/12-29 (were ..._saved_1224 x2 and, right half, ..._saved_1222)
    ("Sear#1", "latched_600N_mu030_saved_1229", 460.0, True, "linear"),   # 7075-T6 at 600 N
    # TRIGGER-FIELD 12-23: solves of the shapes saved 12-21/12-22 (were L2_latched_600N_mu030_7075 x2 and ..._O1_D2)
    ("TriggerLeft#1", "latched_600N_mu030_saved_1229", 460.0, True, "linear"),
    ("TriggerRight#1", "latched_600N_mu030_saved_1229", 460.0, True, "linear"),
    ("TriggerReleaseBlock#1", "latched_600N_mu030_saved_1222", 460.0, True, "linear"),  # 7075-T6 (Gabriel 12-11, TWIN-FIX4)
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
        assert c["spots"]["neck_bend_7075"]["vm_MPa"] < 460.0
        assert c["spots"]["release_block_vm"]["vm_MPa"] < 460.0  # 7075-T6 (Gabriel 12-11, TWIN-FIX4)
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
    entries = {e["part"]: e for e in twin.manifest_entries() if e["part"] in {p for p, *_ in EXPECTED_TRIG_PARTS}}  # superseded ones out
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
        if part in ("NutV2#1", "TriggerLeft#1", "TriggerRight#1"):
            assert meta["not_converged"], f"{part} should register sharp corner regions under not_converged"
        if part == "Sear#1":
            # SEAR-EDGE rounded all 28 layer steps R0.75: every one of FE-SEAR-1219's 22 spots converges, so the field registers
            # none and its peak is a converged one. FIELDS-TODAY, BOW-FIELDS: the same check on today's sear, read from its results
            st = _load_json(REPO / "docs" / "fe" / "bow_fields" / "results.json")["sear"]
            assert not meta["not_converged"] and ent["fe_key"] == st["B"]["key"], part
            ck = meta["check"]      # the peak sits mid-wall in the dowel hole: carried to a rim vertex, and the picture says from what
            assert ck["peak_projection_mode"] == "bore_wall" and ck["nearest_vertex_to_fe_peak_mm"] <= 1.0
            assert 0.9 < ck["peak_vertex_lifted_from_MPa"] / meta["governing_peak"]["fe_vm_MPa"] < 1.0
            assert len(st["B"]["spots"]) == 22
            for b, q in zip(st["A"]["spots"], st["B"]["spots"]):      # h 0.2 -> 0.1 over 200 MPa; one density below
                assert abs(q["vm_MPa"] / b["vm_MPa"] - 1) < 0.05, q
        for nc in meta["not_converged"]:
            assert nc["radius_mm"] > 0.0 and nc["vertices"], f"{part}: not_converged region resolves to no twin vertex"
        c = meta["check"]
        assert c["peak_within_one_element"] and c["peak_value_within_5pct"]
        assert c["max_rel_diff_pct"] <= 5.0
        assert meta["governing_peak"]["twin_u"] < 1.0
        if part == "TriggerReleaseBlock#1":
            # Gabriel 12-08, option (a): registered as approximate; the 20-point coincidence check keeps its limit and
            # its shortfall stays recorded. FE-1212 one-ball block (Gabriel 12-13: "Is it still a somewhat accurate and
            # honest representation? If so it's fine"): 6 of 20, exact; peak 179.05 vs 179.4 MPa FE.
            # TRIGGER-FIELD 12-23, R4 block at N_st 420.4 N: 179.4 -> 183.6 MPa FE, still 6 of 20.
            assert ent["accuracy"]["level"] == "approximate" and "6 of 20" in ent["accuracy"]["note"]
            assert c["n_matching_points"] == 6
            assert abs(meta["governing_peak"]["twin_vm_MPa"] / 183.6 - 1) < 0.05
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
