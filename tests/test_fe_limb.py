"""FE-LIMB: committed limb strain results, the CalculiX check and the twin beam fields (no solving)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from tools.fe import twin  # noqa: E402
from tools.fe.beam import beam_key, place_on_centreline, recentre_on_part  # noqa: E402

RES = json.loads((REPO / "docs" / "fe" / "limb" / "fe_limb_results.json").read_text(encoding="utf-8"))
MANIFEST_D = REPO / "data" / "fe_fields" / "manifest.d" / "FE-LIMB.json"
FIELDS = REPO / "data" / "fe_fields"
HANDOFF = (REPO / "docs" / "handoffs" / "FE-LIMB.md").read_text(encoding="utf-8")
LIFE = 0.77  # % (DESIGN_LOCK 2)
PARTS = ("25mm Limb#1", "25mm Limb#2", "25mm Limb#3", "25mm Limb#4")
STATES = ("brace", "latched", "latched_E40", "shot_peak_154gr", "dry_fire")


def _entries():
    return json.loads(MANIFEST_D.read_text(encoding="utf-8"))["entries"]


def test_states_reproduce_the_sims():
    st = RES["states"]
    assert set(STATES) <= set(st)
    for name in STATES:
        s = st[name]
        assert s["converged"] and s["axle_err_mm"] < 1e-6, name
    for name in ("brace", "latched", "latched_E40"):  # the sim's own end force and strain, re-shot
        s = st[name]
        assert s["f_vs_sim_pct"] < 0.01, name
        assert abs(s["peak_strain_pct"] / s["strain_total_sim"] - 1.0) < 1e-3, name


def test_two_density_and_equilibrium():
    for name in ("brace", "latched", "shot_peak_154gr", "dry_fire"):
        assert abs(RES["states"][name]["two_density"]["change_pct"]) < 1.0, name
    for chk in RES["ccx_check"]:
        ra = chk["reaction_audit"]
        assert ra["equilibrium_ok"] and ra["equilibrium_error_pct"] < 1.0
        assert abs(ra["per_fix"]["FIX0"]["pct_of_applied"] - 100.0) < 1.0


def test_dynamic_membrane_bound_stays_below_life():
    for b in RES["dynamic_membrane_bound"]:
        assert b["bound_pct"] < LIFE and abs(b["u_life"] - b["bound_pct"] / LIFE) < 1e-9


def test_e40_strain_is_geometry_only():
    """LIMB-TWIN: E37 design case and the crown + TPU root. The TPU pad's force does not scale with E, so the strain
    is no longer geometry-only to 1e-6: E40 changes it by < 0.1 % (STR-REPOSE: E35 vs E37 <= 0.0024 points)."""
    a, b = RES["states"]["latched"], RES["states"]["latched_E40"]
    assert abs(b["peak_strain_pct"] / a["peak_strain_pct"] - 1.0) < 1e-3
    ratio = 40.0 / (a["field"]["E_MPa"] / 1e3) * b["peak_strain_pct"] / a["peak_strain_pct"]
    assert abs(b["fibre_stress_MPa"] / a["fibre_stress_MPa"] - ratio) < 1e-6


def test_peak_strain_per_phase_against_life_limit():
    st = RES["states"]
    for name in STATES:
        s = st[name]
        assert abs(s["u_life"] - s["peak_strain_pct"] / LIFE) < 1e-9
        assert s["peak_strain_pct"] < LIFE, name
    # the latched state governs; shot peak and dry fire sit past brace, below brace
    assert st["latched"]["peak_strain_pct"] > st["brace"]["peak_strain_pct"] > st["shot_peak_154gr"]["peak_strain_pct"]
    assert st["shot_peak_154gr"]["peak_strain_pct"] > st["dry_fire"]["peak_strain_pct"]



def test_shot_peak_pose_is_the_bows_beta_from_the_shot():
    """Audit FE-LIMB #1: the shot peak sits at the bow's beta at the 154 gr clamp peak (shot_dynamics re-run), not
    at the nock draw; the re-run is the twin row's shot (same clamp peak)."""
    s = RES["states"]["shot_peak_154gr"]
    r = s["shot_rerun"]
    assert abs(r["clamp_peak_N"] - r["row_clamp_peak_N"]) < 1e-6 * r["row_clamp_peak_N"]
    assert abs(r["nock_draw_mm"] - r["row_nock_draw_mm"]) < 1e-6
    # LIMB-TWIN: the crown + TPU pose is solved to that beta (secant, draw_force), not copied: 3.5e-9 mm
    assert abs(s["beta_mm"] - r["beta_mm"]) < 1e-6 and abs(s["beta_mm"] - r["nock_draw_mm"]) > 1.0
    assert -2.8 < s["beta_mm"] < -2.5
    assert 0.145 < s["peak_strain_pct"] < 0.153  # LIMB-TWIN crown + TPU root, E37 (rigid p2_pick 12-09: 0.178)

def test_calculix_matches_the_beam_within_3pct():
    chk = RES["ccx_check"]
    assert len(chk) == 2 and chk[0]["h"] > chk[1]["h"]
    for c in chk:
        assert c["deflection_err_pct"] < 3.0
        assert abs(c["tip_angle_fe_deg"] - c["tip_angle_beam_deg"]) < 0.03 * abs(c["tip_angle_beam_deg"] - 15.0)
        for row in c["stations"]:
            if row["s"] >= 40.0:  # surface fibre strain from the FE displacements against the beam
                assert abs(row["diff_pct"]) < 3.0, (c["h"], row)
            else:  # near the held root face the clamp restrains anticlastic bending: FE below the beam (conservative)
                assert abs(row["eps_fe_pct"]) <= abs(row["eps_beam_pct"]) * 1.01, (c["h"], row)
    # two densities agree at every station
    coarse = {(r["s"], r["side"]): r["eps_fe_pct"] for r in chk[0]["stations"]}
    for r in chk[1]["stations"]:
        assert abs(r["eps_fe_pct"] / coarse[(r["s"], r["side"])] - 1.0) < 0.05


def test_manifest_entries():
    ents = _entries()
    assert {e["load_case"] for e in ents} == {"latched_E35", "latched_E40", "shot_peak_154gr_E35",
                                               "dry_fire_EA300_E35", "brace_E35"}
    cl = RES["twin_pose_centreline"]["xy"]
    for e in ents:
        st = RES["states"][e["beam_field"]["state"]]
        assert e["fe_key"] == beam_key(st, cl)
        assert e["part"] == "25mm Limb#1"
        assert sorted(m["part"] for m in e["mirror_parts"]) == list(PARTS[1:])
        assert e["scaling"]["mode"] == "none"
        assert e["display_mesh"] is False
        assert abs(e["allowable_MPa"] - LIFE / 100.0 * st["field"]["E_MPa"]) < 1e-2
        assert "0.77 %" in e["allowable_name"] and "GPa" in e["allowable_name"]
        assert {n["beam_region"] for n in e["not_converged"]} == {"root", "tip"}


@pytest.mark.parametrize("part", PARTS)
def test_fields_on_all_four_limbs(part):
    ms = twin.mesh_set_info()
    X = np.asarray(twin.part_mesh(part, ms["id"], merged=False).vertices, float)
    for e in _entries():
        st = RES["states"][e["beam_field"]["state"]]
        meta = json.loads((FIELDS / twin._safe(part) / f"{e['load_case']}.json").read_text(encoding="utf-8"))
        assert meta["version"] == "1.1" and meta["glb_sha256"] == ms["glb_sha256"] and meta["fe_key"] == e["fe_key"]
        assert meta["n_vertices"] == len(X) and meta["field_kind"] == "beam"
        assert abs(meta["strain_pct_per_MPa"] - 100.0 / st["field"]["E_MPa"]) < 1e-12
        vm = np.frombuffer((FIELDS / twin._safe(part) / meta["files"]["vm"]).read_bytes(), "<f2").astype(float)
        u = np.frombuffer((FIELDS / twin._safe(part) / meta["files"]["u"]).read_bytes(), "<f2").astype(float)
        assert len(vm) == len(u) == len(X) and np.isfinite(vm).all()
        gp = meta["governing_peak"]
        assert abs(gp["strain_pct"] - st["peak_strain_pct"]) < 1e-4
        c = meta["check"]
        # LIMB-TWIN: the crown + TPU peak sits at the crown contact (s 15.4 brace / past brace, s 22.0 latched), not at
        # the old clamp section where a vertex ring sat: the twin's highest vertex is the nearest ring (within one
        # element, the mapping's own 5 % check); where a ring is on the peak section it still agrees within 1 %
        ratio = gp["twin_vm_MPa"] / gp["fe_vm_MPa"]
        assert ratio <= 1.01
        assert abs(ratio - 1.0) < 0.01 or (c["peak_within_one_element"] and c["peak_value_within_5pct"])
        assert c["n_matching_points"] >= 20 and c["max_rel_diff_pct"] <= 5.0
        assert c["eta_abs_max_unmasked_mm"] < 2.6 and c["n_unmasked_outside_section"] == 0
        # mirror check: the part's own vertices sit on the beam (y mirrored for #3, #4)
        xy = X[:, :2].copy()
        if c["mirror_y"]:
            xy[:, 1] *= -1.0
        cl = np.asarray(RES["twin_pose_centreline"]["xy"], float)
        _, eta_raw = place_on_centreline(xy, cl)
        # TEMPORARY (Gabriel 12-16, option (a); TWIN-MESH): the 12-14 CAD limb (CAD-TOUCH session 2) sits up to 5.95 mm
        # off FE-LIMB's simulated full-draw line, so the check measures from that line shifted onto the part's own
        # mid-surface (the re-centring tools/fe/beam.py applies, 3.5 mm bound kept) and prints the raw distance beside
        # it. Temporary, removed by LIMB-TWIN (coordinator 12-17 06:55): it refreshes the limb mesh to LIMB-PATH's
        # CAD limb, re-solves FE-LIMB on the crown + TPU root and goes back to the raw line.
        _, s_v, eta_v, shift = recentre_on_part(xy, cl, float(st["field"]["c_mm"]),
                                                s0=RES["twin_pose_centreline"].get("s0_mm", 0.0))
        print(f"{part} {e['load_case']}: |eta| max {np.abs(eta_v).max():.2f} mm from the re-centred line "
              f"(shift max {np.abs(shift).max():.2f} mm), raw {np.abs(eta_raw).max():.2f} mm from the beam line")
        assert np.abs(eta_v).max() < 3.5 and s_v.min() > -70 and s_v.max() < 240
        masked = sorted(v for n in meta["not_converged"] for v in n["vertices"])
        assert len(masked) == c["n_masked_vertices"] > 0
        assert float(np.delete(vm, masked).max()) <= gp["fe_vm_MPa"] * 1.01


def test_export_all_idempotent_from_cache():
    assert twin.export_all(quiet=True)["exported"] == []


def test_handoff():
    for k in ("## Plain summary", "## Decisions", "0.77", "limb_strain", "not_converged"):
        assert k in HANDOFF, k
