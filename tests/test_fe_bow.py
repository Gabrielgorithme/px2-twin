"""Tests for FE-BOW results and exported twin fields (no CalculiX invocations)."""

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

from px2_twin.twin import fe_fields
from tools.fe import twin

TENS_JSON = REPO / "docs" / "fe" / "crosscheck" / "fe_bow_tensioner.json"
CLAMP_JSON = REPO / "docs" / "fe" / "crosscheck" / "fe_bow_limb_clamp.json"
MANIFEST = REPO / "data" / "fe_fields" / "manifest.json"
FIELDS_DIR = REPO / "data" / "fe_fields"

CLAMP_PARTS = (
    "LimbClamp#1",
    "MirrorLimbClamp#1",
    "LimbClamp_Lower#1",
    "MirrorLimbClamp1_Lower#1",
)


def test_tensioner_results_equilibrium_and_convergence():
    data = json.loads(TENS_JSON.read_text(encoding="utf-8"))
    cases = data["cases"]
    for cname in ("c_leg2_shot_E40", "b_shot_E40", "c_latched_E40", "c_leg2_dryfire_EA300_p2pick"):
        c = cases[cname]
        assert c["converged"] is True
        assert abs(c["change_pct"]) < 5.0
        assert c["eq_err_x_pct"] < 1.0
        assert c["eq_err_z_pct"] < 1.0
        assert c["margin_7075"] > 1.0

    ep = cases["c_leg2_dryfire_2300N_ep"]
    assert ep["linear"] is False
    assert ep["eq_err_x_pct"] < 1.0
    assert ep["peak_vm_MPa"] > 503.0
    assert data["derived_loads"]["E35_p2pick_dryfire_EA1200"]["ep_collapse_load_N"] < 3787.1


def test_limb_clamp_results_anti_tipping_and_singular_corner():
    data = json.loads(CLAMP_JSON.read_text(encoding="utf-8"))
    models = data["models"]
    rigid = models["rigid_pin_baseline"]
    assy = models["assembly_contact"]

    for m in (rigid, assy):
        assert m["converged"] is True
        assert abs(m["change_pct"]) < 5.0
        assert m["eq_err_pct"] < 1.0
        assert m["regions"]["max_disp_clamp_mm"] < 0.35

    # Realistic 3-body assembly support stops tipping cleanly (<< 44.8 mm untipped), transfers ~100 % load through pin,
    # and reduces slot-wall stress relative to rigid-pin baseline
    assert assy["linear"] is False
    assert assy["pin_load_fraction_pct"] >= 99.0
    assert abs(assy["z_stop_reaction_N"][2]) < 10.0
    assert assy["peak_vm_MPa"] < rigid["peak_vm_MPa"]
    assert assy["regions"]["slot_end_wall_pure"]["vm_MPa"] < 100.0

    # Blind-end corner 3-mesh refinement study shows monotonic singular growth, excluded from finite margins
    study = data["blind_end_corner_study"]
    assert len(study) == 3
    hs = [row["h_blind_mm"] for row in study]
    vms = [row["blind_end_vm_MPa"] for row in study]
    assert hs == sorted(hs, reverse=True)
    assert vms[0] < vms[1] < vms[2]
    assert vms[-1] > 700.0
    for row in study:
        assert row["eq_err_pct"] < 1.0
        assert row["pin_load_fraction_pct"] >= 99.0


def test_fe_bow_manifest_and_exported_fields_valid_and_idempotent(tmp_path):
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert man["format"] == "px2.fe_manifest"
    assert man["version"] == "1.0"

    ms = twin.mesh_set_info()
    glb_sha = hashlib.sha256(Path(ms["glb"]).read_bytes()).hexdigest()
    assert ms["glb_sha256"] == glb_sha

    disc = fe_fields.discover_fe_fields(base_dir=FIELDS_DIR)
    for part in ("Tensioner#1", *CLAMP_PARTS):
        assert part in disc["parts"], f"{part} missing from discovered fields"

    # Tensioner checks: 3 load cases, valid Ts_N scaling / cad_glb_mismatch note
    tens_metas = {s["load_case"]: s for s in disc["parts"]["Tensioner#1"]}
    # TENSIONER-FIELD 12-23: solves of his 12-22 part (nose R10), knob (b); the old shape's three fields are in _archive.
    # Allowable per ledger #24: fatigue 338 MPa for the loads of every shot, yield 460 MPa for the one-off dry fire.
    allow = {"shot_190gr_1349N_b": (338.0, "7075-T6 fatigue 338 MPa, 25 000 cycles (px2_twin/core/allowables.py)"),
             "latched_578N_b": (338.0, "7075-T6 fatigue 338 MPa, 25 000 cycles (px2_twin/core/allowables.py)"),
             "dry_fire_3245N_b": (460.0, "7075-T6 Sy 460 MPa (rows.json)")}
    assert set(tens_metas) == set(allow)
    solved = json.loads((REPO / "docs/tens_resolve/slot_nose/field.json").read_text(encoding="utf-8"))
    of = {"shot_190gr_1349N_b": "shot", "latched_578N_b": "latched", "dry_fire_3245N_b": "dry_3245"}
    for lc, s in tens_metas.items():
        meta = json.loads((FIELDS_DIR / "Tensioner" / f"{lc}.json").read_bytes())
        assert meta["format"] == "px2.fe_field" and meta["version"] == "1.1"
        assert meta["glb_sha256"] == glb_sha
        assert (meta["allowable_MPa"], meta["allowable_name"]) == allow[lc]
        assert meta["scaling"]["channel"] == "Ts_N"
        assert meta["check"]["median_vertex_to_fe_mm"] <= 0.05
        assert meta["check"]["max_rel_diff_pct"] <= 5.0
        # FE-EXPORT: px2_2026-12-07_final carries the post-CAD-A3 Tensioner: the twin sits on the FE solid (no mismatch)
        assert not meta["check"].get("cad_glb_mismatch")
        assert meta["check"]["max_vertex_to_fe_mm"] <= 0.5
        vm = np.frombuffer((FIELDS_DIR / "Tensioner" / f"{lc}.vm.f16").read_bytes(), "<f2")
        u = np.frombuffer((FIELDS_DIR / "Tensioner" / f"{lc}.u.f16").read_bytes(), "<f2")
        assert len(vm) == len(u) == meta["n_vertices"] == len(twin.part_mesh("Tensioner#1", merged=False).vertices)
        assert np.isfinite(vm).all() and np.isfinite(u).all()
        # shown peak = solved peak within 0.1 %: the written colours, outside the regions marked not judged
        row, skip = solved[of[lc]], [v for n in meta["not_converged"] for v in n["vertices"]]
        assert meta["fe_key"] == row["key"] and meta["scaling"]["ref_load_N"] == row["Ts_N"]
        # shot and dry fire peak at the slot's edge; latched, the joint is steady screw clamp and the cable's peak is the corner
        peak = row["rear_corner_MPa"][0] if lc.startswith("latched") else row["slot_edge_MPa"]
        assert meta["governing_peak"]["fe_vm_MPa"] == pytest.approx(peak, abs=0.06)
        assert np.delete(vm.astype(float), skip).max() == pytest.approx(meta["governing_peak"]["fe_vm_MPa"], rel=1e-3)

    # LimbClamp checks: all 4 mirrored/lower nodes, median dist ~0, strict 5% match & peak checks, blind-end corner in not_converged
    for part in CLAMP_PARTS:
        pdir = twin._safe(part)
        jp = FIELDS_DIR / pdir / "shot_190gr_E37_axle2020.json"  # CAD-RESYNC-LAST: today's clamp at the design shot
        meta = json.loads(jp.read_text(encoding="utf-8"))
        assert meta["format"] == "px2.fe_field" and meta["version"] == "1.1"
        assert meta["fe_key"] == "fd45c2e34c25c8b8"
        assert meta["glb_sha256"] == glb_sha
        assert meta["allowable_MPa"] == 460.0
        assert meta["allowable_name"] == "7075-T6 Sy 460 MPa (rows.json)"
        assert meta["scales_linearly"] is False
        assert meta["scaling"]["mode"] == "none"
        assert meta["scaling"]["channel"] == "clamp_N"
        assert meta["check"]["median_vertex_to_fe_mm"] <= 0.05
        assert meta["check"]["max_rel_diff_pct"] <= 5.0
        assert meta["check"]["peak_within_one_element"] is True
        assert meta["check"]["peak_value_within_5pct"] is True
        assert meta["check"]["n_surface_points"] >= 1000
        # two spots not judged by colour: the bore's blind end (contact; it was a sharp corner growing over three meshes, 628 to
        # 818 MPa, until DRYFIRE-GAINS re-cut it) and the solve's own hold on the cap, which only grazes the clamp
        nc, hold = meta["not_converged"]
        assert nc["where"].startswith("blind end") and nc["note"] and hold["note"]
        assert len(nc["vertices"]) >= 5
        vm = np.frombuffer((FIELDS_DIR / pdir / meta["files"]["vm"]).read_bytes(), "<f2")
        u = np.frombuffer((FIELDS_DIR / pdir / meta["files"]["u"]).read_bytes(), "<f2")
        assert len(vm) == len(u) == meta["n_vertices"]
        assert np.isfinite(vm).all() and np.isfinite(u).all()

    # Idempotency: export_all skips all committed entries without solving
    res = twin.export_all(manifest_path=MANIFEST, out_root=FIELDS_DIR, quiet=True)
    assert res["exported"] == []
    assert res["total"] == len(res["skipped"]) >= 9
