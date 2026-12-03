"""TRIG-03 final acceptance tests on v3b16 (CAD NutV2-1 outline, bore B(-185.9867, 16.0)):
1.25 mm pre-hardened ground insert / 0.45 mm rebate / 0.80 mm tip, root r 0.12-0.13 (F2 3-station key gauge),
DTI-measured milled root notch (F1; nothing in pocket filed), inboard blade extension s_in = 3.90 mm,
epoxy-only retention at end of release (s > 0.90 mm, Gabriel 2026-12-02; TRIG-CHK2 owns peel).
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pytest
from shapely import affinity
from shapely.geometry import Point

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.latch_contact import trigger_v3 as G
from px2_twin.sims.latch_contact.sim import SNAPSHOTS_DIR

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs" / "trigger_v3"
V3B16_PATH = DOCS / "nut_pivot_v3b16_spec.json"
FINAL_OVER_PATH = DOCS / "trig03_v3b16_final_params.json"
FINAL_SPEC_PATH = DOCS / "trigger_v3_trig03_final_spec.json"
TABLES_PATH = DOCS / "trig03_final_tables.json"


def _full_params() -> dict:
    v3b = json.loads(V3B16_PATH.read_text(encoding="utf-8"))["parameters"]
    over = json.loads(FINAL_OVER_PATH.read_text(encoding="utf-8"))
    p = copy.deepcopy(v3b)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(p.get(k), dict):
            p[k] = {**p[k], **v}
        else:
            p[k] = copy.deepcopy(v)
    return p


def _tables() -> dict:
    return json.loads(TABLES_PATH.read_text(encoding="utf-8"))


def test_final_spec_regenerates_bit_identically_and_candidate_untouched():
    cand = json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))
    assert "ns_blade_end_step" not in cand["parameters"]
    assert not cand["parameters"].get("ns_land_relief")

    spec = json.loads(FINAL_SPEC_PATH.read_text(encoding="utf-8"))
    assert spec["pivots_B"]["nut"] == [-185.9867, 16.0]
    p = _full_params()
    assert spec["parameters"] == p
    regen = G.generate(p)
    assert spec["pivots_B"] == regen["pivots_B"]
    assert spec["profiles_rel_B"] == regen["profiles_rel_B"]


def test_milled_notch_F1_and_key_gauge_F2_and_clearance():
    p = {**G.DEFAULTS, **_full_params()}
    L = G.derive(p)
    nut, feats = G._nut(p, L, G._nut_base_rel(p, L["N"], load_snapshot().latch.nut_poly_rel))
    f = [x for x in feats if x.get("root_clearance") == "milled_notch"]
    assert len(f) == 1
    b_txt = f[0]["blade"].lower()
    assert "ground" in b_txt and "heat" not in b_txt and "milled" not in b_txt and "lapped" not in b_txt
    assert "gauge key" in b_txt and "three" in b_txt and "0.8-0.81" in b_txt
    assert "nothing in the pocket is filed" in f[0]["pocket"].lower()
    assert "R - 0.13 .. R - 0.11" in f[0]["pocket"]
    assert "insert first" in f[0]["seat"].lower()
    assert "_nut_floor_relief" not in L and "_nut_step_chamfer" not in L
    assert L["_nut_step_notch"]["depth"] == 0.12 and L["_nut_step_notch"]["len"] == 0.10

    body = nut.difference(L["_nut_blade"])
    lifted = affinity.translate(L["_nut_blade"], *(L["d_ns"] * 0.02))
    assert body.intersection(lifted).area < 1e-6


def test_geometry_R11_R5_lip_and_contacts_preserved():
    t = _tables()
    fin = t["geometry"]["final_v3b16_s3.9_t1.25_ch0.25"]
    assert fin["insert_t_mm"] == 1.25
    assert fin["s_in_mm"] == 3.9
    assert fin["max_outside_v3b16_mm"] < 0.002
    assert fin["lip_on_face_mm2"] < 1e-5
    assert fin["R5_backing_heel_min_mm"] >= 1.0
    assert fin["R11_blade_to_bore_mm"] >= 1.5
    assert fin["R11_nut_body_mm"] == pytest.approx(1.1268, abs=0.002)

    lig = t["geometry"]["ligament_7075_T6_hand_check"]
    assert lig["SF_shear_vs_331MPa"] >= 5.0 and lig["SF_bearing_vs_503MPa"] >= 5.0

    v3b_params = json.loads(V3B16_PATH.read_text(encoding="utf-8"))["parameters"]
    cf_base = copy.deepcopy(G.contact_features(v3b_params))
    cf_fin = copy.deepcopy(G.contact_features(_full_params()))
    want_p0 = None
    p = {**G.DEFAULTS, **_full_params()}
    L = G.derive(p)
    tn = np.array([-L["d_ns"][1], L["d_ns"][0]])
    if np.dot(tn, L["C_ns"] - L["N"]) < 0:
        tn = -tn
    want_p0 = L["C_ns"] - tn * (p["ns_blade_len_in_mm"] - p["edge_break_mm"]) - L["N"]
    got_p0 = np.asarray(cf_fin["nut_sear"]["blade"]["chain_rel_nut_B"][0]["p0"])
    assert np.allclose(got_p0, want_p0, atol=1e-9)
    cf_base["nut_sear"]["blade"]["chain_rel_nut_B"][0]["p0"] = None
    cf_fin["nut_sear"]["blade"]["chain_rel_nut_B"][0]["p0"] = None
    assert cf_base == cf_fin


def test_R9c_bond_passes_all_rules_at_v3b16_600N_mu030():
    r9c = _tables()["R9c"]
    for key in ("segment_ch0.25", "segment_ch0.30_worst", "station_dL0.14"):
        block = r9c[key]
        assert block["bonded_len_mm"] >= 4.75
        assert block["pass_10MPa"] is True
        assert block["worst_w6.4_MPa"] <= 10.0
        assert block["mu0.30_summary"]["600_v3b16_nom"]["w6.4"] <= 10.0
        assert block["mu0.30_summary"]["600_v3b16_env"]["w6.4"] <= 10.0
        assert block["mu0.30_summary"]["517_v3b16_env"]["w6.4"] <= 10.0


def test_R9b_milled_notch_stack_passes_zero_fouling():
    r9b = _tables()["R9b"]
    assert r9b["n_cases"] == 243 and r9b["n_foul"] == 0 and not r9b["fouls_possible"]
    assert r9b["worst"]["flat_mm"] == pytest.approx(0.21, abs=1e-9)
    assert r9b["worst"]["600_v3b16_env"] <= 250.0
    assert r9b["pass_250MPa"] is True


def test_latch_table_and_live_run_consistent():
    runs = _tables()["latch"]["runs"]
    assert len(runs) == 6
    for row in runs:
        assert row["captured"] is True
        assert row["min_push_deg"] >= 12.0
        assert row["hold_deg"] == pytest.approx(-4.50, abs=0.05)
        lim_n = 871.6 if row["F_N"] < 550.0 else 1011.5
        assert row["N_ns"] <= lim_n
        if row["mu"] <= 0.15 + 1e-9:
            assert row["released"] is True
            assert row["max_interf_mm"] == 0.0

    # Live TwinEngine verification against recorded 517 N, mu 0.15 nominal row
    spec = json.loads(FINAL_SPEC_PATH.read_text(encoding="utf-8"))
    d = load_preset("trigger_v3_candidate").model_copy(deep=True)
    d.latch.profile_spec_file = str(FINAL_SPEC_PATH)
    d.latch.nut_pivot_B = tuple(spec["pivots_B"]["nut"])
    d.latch.mu = 0.15
    d.solver.latch_convergence_check = False
    eng = TwinEngine()
    eng.clear_cache()
    lc = eng.run(d, targets=["latch_contact"]).sims["latch_contact"]
    rec = [r for r in runs if abs(r["F_N"] - 517.0) < 1.0 and abs(r["mu"] - 0.15) < 1e-6][0]
    assert lc["captured"] is True and lc["released"] is True
    assert lc["max_interf_mm"] == 0.0
    assert lc["latched_N_ns_N"] == pytest.approx(rec["N_ns"], abs=0.2)
    assert lc["sear_break_deg"] == pytest.approx(rec["break_deg"], abs=1e-4)
    assert lc["peak_trigger_pull_N"] == pytest.approx(rec["pull_N"], abs=0.02)


def test_converged_fe_passes_517_and_600_nominal_and_envelope():
    fe = _tables()["fe_h0.001"]
    for key in ("h0.46_tip0.79_r0.12", "h0.45_tip0.8_r0.12"):
        v = fe[key]
        assert v["h_root"] == 0.001
        assert v["verdict"]["pass_W6.6"] is True
        assert v["verdict"]["pass_W6.4"] is True
        for wkey in ("MPa_W6.6", "MPa_W6.4_scaled"):
            assert max(v[wkey]["517_v3b16_nom"].values()) <= 763.5
            assert max(v[wkey]["517_v3b16_env"].values()) <= 763.5
            assert max(v[wkey]["600_v3b16_nom"].values()) <= 1000.0
            assert max(v[wkey]["600_v3b16_env"].values()) <= 1000.0
