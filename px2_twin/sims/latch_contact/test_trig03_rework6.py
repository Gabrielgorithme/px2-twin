"""TRIG-03 rework 6 (audit TRIG-03.4, SUP 2026-12-02 02:14): the root clearance under R9b, held to the brief's bands
(filed +-0.05, Gate 3; milled +-0.02, D12), and R9c on the segment rule.

Loads `simulated`; stresses `assumed` (hand calcs, docs/trigger_v3/trig03_rework6.py); nothing validated. The limits
are the rule values (R9b 250, R9c 10); nothing here sets or edits them.
"""
import importlib.util
import json
from pathlib import Path

import pytest

DOCS = Path(__file__).resolve().parents[3] / "docs" / "trigger_v3"


def _mod():
    spec = importlib.util.spec_from_file_location("trig03_rework6", DOCS / "trig03_rework6.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_filed_or_face_referenced_chamfers_fail_r9b_at_their_bands():
    o = _mod().flat_options()
    for k in ("a_filed_chamfer_0.12_pm0.05", "a1_filed_to_dry_fit", "b_milled_chamfer_on_filed_face"):
        assert o[k]["worst"]["MPa_295.6"] > 250.0, k
    assert o["a_filed_chamfer_0.12_pm0.05"]["worst"]["MPa_295.6"] == pytest.approx(307.9, abs=0.1)


def test_dti_read_land_passes_r9b_and_never_fouls():
    o = _mod().flat_options()["c_d_milled_land_DTI"]
    assert not o["fouls_possible"]
    assert o["worst"]["flat"] == pytest.approx(0.21, abs=1e-9)
    assert o["worst"]["MPa_295.6"] == pytest.approx(219.9, abs=0.1)
    assert o["worst"]["MPa_295.6"] <= 250.0 and o["worst"]["MPa_286.8"] <= 250.0


def test_r9c_tables_state_the_fail_on_both_readings():
    t = json.loads((DOCS / "trig03_A7_tables.json").read_text(encoding="utf-8"))["fast"]["R9c"]
    assert t["segment_rule"]["600_runmax"]["w6.4"] == pytest.approx(10.65, abs=0.005)
    assert t["segment_rule"]["600_runmax"]["w6.4"] > 10.0
    r6 = json.loads((DOCS / "trig03_rework6_tables.json").read_text(encoding="utf-8"))["r9c_station"]
    for k in ("d_L0.06", "d_L0.14", "c_L0.12"):
        assert r6[k]["R9c_station_MPa_w6.4"]["983.8"] > 10.0, k


def _a7n():
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    from px2_twin.sims.latch_contact.sim import SNAPSHOTS_DIR
    cand = json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text(encoding="utf-8"))["parameters"]
    over = json.loads((DOCS / "trig03_optA7n_params.json").read_text(encoding="utf-8"))
    p = {**G.DEFAULTS, **cand, **over}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    return G, p, L, nut, feats


def test_a7n_notch_is_milled_and_nothing_in_the_pocket_is_filed():
    G, p, L, nut, feats = _a7n()
    f = [x for x in feats if x.get("root_clearance") == "milled_notch"]
    assert len(f) == 1
    assert "Nothing in the pocket is filed" in f[0]["pocket"] and "R - 0.13 .. R - 0.11" in f[0]["pocket"]
    assert "gauge key" in f[0]["blade"] and "three" in f[0]["blade"]
    assert "_nut_floor_relief" not in L and "_nut_step_chamfer" not in L
    assert L["_nut_step_notch"]["depth"] == 0.12 and L["_nut_step_notch"]["len"] == 0.10


def test_a7n_root_clears_the_land_at_the_thinnest_bond_line():
    from shapely import affinity
    G, p, L, nut, feats = _a7n()
    body = nut.difference(L["_nut_blade"])
    lifted = affinity.translate(L["_nut_blade"], *(L["d_ns"] * 0.02))
    assert body.intersection(lifted).area < 1e-6


def test_fe_on_the_notch_foundation_keeps_a7s_numbers():
    fe = json.loads((DOCS / "trig03_rework6_tables.json").read_text(encoding="utf-8"))["fe"]["d_L0.14"]
    assert fe["MPa"]["517_runmax"]["root_lost"] <= 763.5 and fe["MPa"]["600_runmax"]["root_lost"] <= 1000.0
    assert fe["MPa"]["517_runmax"]["tip_away_intact"] <= 763.5
    assert fe["verdict"]["pass"]
