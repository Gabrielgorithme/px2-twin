"""TRIG-FIX: the generator and sim options it adds change nothing when unset, and the committed TRIG-FIX spec carries
the geometry the handoff (docs/handoffs/TRIG-FIX.md) gives. No true runs here (the run tables are in
docs/trigger_fix/trigfix_tables.json, produced by docs/trigger_fix/trigfix.py)."""
from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from px2_twin.sims.latch_contact import trigger_v3 as G

ROOT = Path(__file__).resolve().parents[3]
TRIG03 = ROOT / "docs" / "trigger_v3" / "trigger_v3_trig03_final_spec.json"
FIX = ROOT / "docs" / "trigger_fix" / "trigfix_spec.json"
TABLES = ROOT / "docs" / "trigger_fix" / "trigfix_tables.json"


def test_new_generator_options_are_a_no_op_when_unset():
    spec = json.loads(TRIG03.read_text())
    g = G.generate(spec["parameters"])
    for k in ("nut", "sear", "trigger"):
        assert g["profiles_rel_B"][k] == spec["profiles_rel_B"][k]


def test_mu_st_stays_out_of_the_cfg_when_unset():
    from px2_twin.core.engine import load_preset
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import sim as L
    d = load_preset("trigger_v3_candidate")
    assert d.latch.mu_st is None
    cfg = L._build_latch_cfg(d, load_snapshot())
    assert "mu_st" not in cfg


def test_trigfix_spec_sear_trigger_chain():
    spec = json.loads(FIX.read_text())
    p = spec["parameters"]
    assert p["tail_dowel_d_mm"] == 6.0 and p["st_face_r_mm"] == 6.0 and p["st_release_r_mm"] == 1.5
    assert p["nut_pivot_B"] == [-185.9867, 16.0]                     # the pivot bore does not move
    chain = G.contact_features(p)["sear_trigger"]["blade"]["chain_rel_trigger_B"]
    face, rel, spine = chain
    assert (face["type"], face["r"]) == ("arc", 6.0) and (rel["type"], rel["r"]) == ("arc", 1.5)
    assert spine["type"] == "line"
    # the release arc is tangent to the face at the end of the 0.88 land
    assert face["p1"] == rel["p0"]
    L = G.derive({**G.DEFAULTS, **p})
    T = {**G.DEFAULTS, **p}["trigger_pivot_B"]
    C = (L["C_st"][0] - T[0], L["C_st"][1] - T[1])
    assert math.dist(C, face["p1"]) == pytest.approx(0.88, abs=2e-3)
    # hold unchanged at latch: the face arc is tangent to the hold line at the contact
    assert math.dist(face["c"], C) == pytest.approx(6.0, abs=1e-9)


def test_trigfix_tables_nominal_rules_pass():
    t = json.loads(TABLES.read_text())
    rows = [r for r in t["nominal"] if "rules" in r]
    assert len(rows) == 12
    for r in rows:
        for k in ("capture", "release", "R1", "R3", "R4", "R6", "R7", "R8", "R8_cap45", "R12_push", "R12_interf",
                  "R9a_1.3mrad"):
            assert r["rules"][k][1], (r["case"], r["F"], r["mu"], k, r["rules"][k])
