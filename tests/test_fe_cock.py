"""FE-COCK: committed CalculiX results and exported twin fields (no CalculiX invocations)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from tools.fe import twin  # noqa: E402

RES = json.loads((REPO / "docs" / "fe" / "cocking" / "fe_cock_results.json").read_text(encoding="utf-8"))
MANIFEST_D = REPO / "data" / "fe_fields" / "manifest.d" / "FE-COCK.json"
FIELDS = REPO / "data" / "fe_fields"

# Every study the acceptance names: OutPlateV2, PlateSliderV3 L/R (CAR-W), SliderSpacer (CAR-W), PlateArm, PlateMidarmV2.
STUDIES = (
    "outplate_v2_rear_stop_e40",
    "sliderspacer_carw_preload_e40",
    "plateslider_carw_L_rear_stop_e40",
    "plateslider_carw_R_rear_stop_e40",
    "platearm_rear_stop_e40",
    "platearm_hand_peak_e40",
    "platearm_m_hand_peak_e40",
    "midarm_v2_rear_stop_e40",
    "midarm_v2_m_rear_stop_e40",
)

# Field-only twins of reference solves, on the twin part itself (nodes on the GLB vertices for the field self-check)
# CAD-RESYNC-REAR 2027-01-01: the right outer plate is no longer the left one's mirror image, it has a solve and a field of its own
FIELD_ONLY = ("outplate_v2_glb_rear_stop_e40", "outplate_v2_glb_rear_stop_e40_right")


def _entries():
    return json.loads(MANIFEST_D.read_text(encoding="utf-8"))["entries"]


def test_loads_match_carriage_statics_and_str03():
    rs = RES["loads"]["rear_stop_E40"]
    # STR-03 established: worst hook force 443.5 N at the E40 rear stop
    assert abs(rs["F_N"] - 443.5) / 443.5 < 0.01
    assert abs(rs["Fx_plate_N"] - rs["F_N"] / 2) < 1e-6
    assert rs["C_N"] > RES["loads"]["hand_peak_E40"]["C_N"]


@pytest.mark.parametrize("study", STUDIES + FIELD_ONLY)
def test_study_solved_on_winder_equilibrium_and_convergence(study):
    s = RES["solves"][study]
    assert s["where"] == "winder"
    assert s["eq_err_pct"] < 1.0
    assert s["linear"] is True
    if s["converged"] is not True:
        # a sharp corner must be listed in not_converged of the registered field
        regs = [e for e in _entries() if e["fe_key"] == s["key"]]
        if regs:
            assert all(e["not_converged"] for e in regs), f"{study} not converged and not flagged"
        else:  # unregistered (CAR-W carriage): the singular corner and its 1 mm reads are recorded with the results
            cr = RES["corner_reads"][study]
            assert cr["at_B"] and cr["ring_1mm_max_MPa"] > 0
    else:
        assert abs(s["change_pct"]) < 5.0


def test_mirror_and_left_right_checks():
    mc = RES["mirror_checks"]
    assert mc["outplate_v2"]["verified"] is True
    assert mc["outplate_v2"]["mirror_hausdorff_mm"] < 0.01
    for k in ("plateslider_carw", "platearm", "plate_midarm_v2"):
        assert k in mc and "diff_pct" in mc[k]


def test_spot_table_gaps_explained():
    comp = RES["comparison"]
    assert {c["row"] for c in comp} >= {"body_plate_pivot_bore_bearing", "slider_notch_r15", "lever_arm_bending",
                                        "midarm_shank"}
    expl = RES.get("gap_explanations", {})
    for c in comp:
        assert c["allowable_name"]
        if c["over_15pct"]:
            assert expl.get(f"{c['study']}|{c['spot']}"), f"unexplained gap {c['study']} {c['spot']} {c['gap_pct']} %"


def test_manifest_entries_and_fields():
    ms = twin.mesh_set_info()
    sha = hashlib.sha256(Path(ms["glb"]).read_bytes()).hexdigest()
    live = {(e["part"], e["load_case"]) for e in twin.manifest_entries()}
    ents = [e for e in _entries() if (e["part"], e["load_case"]) in live]   # without the studies a later task superseded
    keys = {RES["solves"][s]["key"] for s in (*STUDIES, *FIELD_ONLY)}
    assert {e["fe_key"] for e in ents} <= keys
    # CAR-W carriage registered at FE-EXPORT on px2_2026-12-07_final: PlateSliderV3 L/R; the SliderSpacer field fails
    # the twin peak check there (-12.8 %) and waits for Gabriel's approximate tag (export_cock.py SPACER_FIELD_OK)
    # TRIGGER-FIELD 12-23, old -> new: 7 -> 6, PlateSliderV3_M#1 out (its solve is of the plate before the 12-22 rounds)
    # CAD-RESYNC-BOW 12-29, old -> new: 6 -> 5, PlateSliderV3#1 out too (tooth moved; its new field is CARRIAGE-TOOTH-CAD's solve)
    # CAD-RESYNC-REAR 2027-01-01, old -> new: 5 -> 6, the right outer plate's own entry (it was drawn as the left one's mirror)
    assert {e["part"] for e in ents} == {"SliderBody_OutPlateV2#1", "MirrorSliderBody_OutPlateV2#1", "PlateArm#1",
                                         "PlateArm_ M#1", "PlateMidarmV2#1", "PlateMidarmV2_M#1"}
    assert len(ents) == 6
    top = json.loads((FIELDS / "manifest.json").read_text(encoding="utf-8"))["entries"]
    assert not {e["fe_key"] for e in top} & {e["fe_key"] for e in ents}, "FE-COCK entries belong in manifest.d only"
    for e in ents:
        assert e["case_group"] == "latched"
        sc = e["scaling"]
        if sc["mode"] == "linear":
            assert sc["channel"] in ("midarm_N", "hand_N", "hook_N", "slot_front_N", "slot_rear_N")
            assert sc["ref_load_N"] > 0 and sc["valid_u_max"] == 1.0
        for part in [e["part"], *e.get("mirror_parts", [])]:
            meta = json.loads((FIELDS / twin._safe(part) / f"{e['load_case']}.json").read_text(encoding="utf-8"))
            assert meta["version"] == "1.1" and meta["glb_sha256"] == sha and meta["fe_key"] == e["fe_key"]
            assert meta["allowable_MPa"] == e["allowable_MPa"]
            vm = np.frombuffer((FIELDS / twin._safe(part) / meta["files"]["vm"]).read_bytes(), "<f2")
            assert len(vm) == meta["n_vertices"] and np.isfinite(vm).all()
            c = meta["check"]   # same field self-check as tools/fe test_fe_field_demo_export
            assert c["n_matching_points"] >= 20 and c["max_rel_diff_pct"] <= 5.0, part
            assert c["peak_within_one_element"] and c["peak_value_within_5pct"], part


def test_export_all_idempotent_from_cache():
    res = twin.export_all(quiet=True)
    assert res["exported"] == []


def test_outplate_governing_peak_is_the_converged_rear_flank():
    """The OutPlateV2 governing finite peak is the converged STEP rear slot flank (137.86 MPa, 12-04 plate), not the 119.1
    pivot-bore value of the twin-part field; since 12-29 the field settles there too, so nothing is masked."""
    s = RES["solves"]["outplate_v2_rear_stop_e40"]
    assert s["converged"] is True and abs(s["change_pct"]) < 1.0
    assert s["peak_vm_MPa"] == pytest.approx(137.86, abs=0.05)
    assert s["u"] == pytest.approx(0.50, abs=0.005)
    e = next(e for e in _entries() if e["part"] == "SliderBody_OutPlateV2#1")
    # BOW-FIELDS 12-29 pin old -> new: the field is solved on the CAD's own round slot (41fc07aec8bffb47), so its rear
    # flank settles and is the governing peak itself, 135.9 MPa (was: masked, 137.86 MPa quoted from the STEP solve above)
    # CAD-RESYNC-REAR 2027-01-01 pin old -> new: 135.9 -> 136.2 MPa, solved on the plate with its front screw countersunk
    assert "136.2" in e["governing_peak_note"] and "rear slot flank" in e["governing_peak_note"]
    # LIMB-TWIN 12-18 pin old -> new: the field is re-solved on the 12-17 plate (aa3c84f446506585); its highest value
    # outside the masked flank is now the boss corner beside the held moved stop hole (inside clamp_skip), and its
    # governing peak the front flank 125.4 MPa (was: "pivot-bore peak 119.1" on e6f80d901bc044cb)
    # FE-PLATES-1219 12-20 pin old -> new: re-solved on the 12-20 plate (24b75513765727be, pin D moved, its hold with it);
    # the governing peak outside the masked flank and the held zones is now the lever bore 117.5 MPa (was the front
    # flank 125.4 MPa on aa3c84f446506585, a load-patch edge that reads 108.7 MPa on the new mesh)
    # BOW-FIELDS 12-29 pin old -> new: 24b75513765727be with a masked flank -> 41fc07aec8bffb47 with nothing masked
    # CAD-RESYNC-REAR 2027-01-01 pin old -> new: 41fc07aec8bffb47 -> 08158abd64daf56e
    assert e["fe_key"] == "08158abd64daf56e" and e["peak_note"].startswith("2027-01-01 plate (08158abd64daf56e)")
    assert e["not_converged"] == []
