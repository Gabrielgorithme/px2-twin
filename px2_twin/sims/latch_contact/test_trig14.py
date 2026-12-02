"""TRIG-14: the nut pivot at the CAD bore. The v3 generator's new `nut_base` option, the as-built CAD-outline spec and
the load override used by docs/trigger_v3/nut_pivot_cases.py."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import Point, Polygon

from px2_twin.core.paths import SNAPSHOTS_DIR
from px2_twin.sims.latch_contact import trigger_v3 as G

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
SPEC = json.loads((SNAPSHOTS_DIR / "trigger_v3_candidate.json").read_text())
BORE16 = (-185.9867, 16.0)


def _cases():
    sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))
    import nut_pivot_cases as C
    return C


def test_default_nut_base_keeps_the_committed_candidate_bit_identical():
    out = G.generate(SPEC["parameters"])
    assert out["profiles_rel_B"] == SPEC["profiles_rel_B"]
    assert out["pivots_B"] == SPEC["pivots_B"]
    assert G.DEFAULTS["nut_base"] == "sim"


def test_cad_nutv2_base_stays_where_the_cad_has_it_whatever_the_pivot():
    """The groove and claws of NutV2 are far from every v3 feature: with nut_base cad_nutv2 they must sit at the same
    B places for a pivot at z 16 and at z 17, and on the CAD outline; with the simulator base they move with the pivot."""
    C = _cases()
    nut2 = C.nutv2_outline_B()
    cad = Polygon(nut2)
    probe = [(-182.0, 27.5), (-180.0, 20.0), (-190.0, 20.0)]      # claw tip region, closer face, rear flank (B)

    def b_outline(params):
        g = G.generate(params)
        return Polygon(np.asarray(g["profiles_rel_B"]["nut"]) + np.asarray(g["pivots_B"]["nut"]))

    p16 = {**SPEC["parameters"], "nut_base": "cad_nutv2", "nut_base_outline_B": nut2, "nut_pivot_B": list(BORE16)}
    p17 = {**SPEC["parameters"], "nut_base": "cad_nutv2", "nut_base_outline_B": nut2, "nut_pivot_B": [BORE16[0], 17.0]}
    a, b = b_outline(p16), b_outline(p17)
    for q in probe:
        da, db, dc = (a.exterior.distance(Point(q)), b.exterior.distance(Point(q)), cad.exterior.distance(Point(q)))
        assert abs(da - dc) < 0.12 and abs(db - dc) < 0.12, (q, da, db, dc)   # tool radius / edge break only
    s16 = b_outline({**SPEC["parameters"], "nut_pivot_B": list(BORE16)})
    s17 = b_outline({**SPEC["parameters"], "nut_pivot_B": [BORE16[0], 17.0]})
    assert abs(s17.bounds[3] - s16.bounds[3] - 1.0) < 1e-3                    # simulator base moves with the pivot
    assert abs(a.bounds[3] - cad.bounds[3]) < 0.15 and abs(b.bounds[3] - cad.bounds[3]) < 0.15


def test_unknown_nut_base_is_refused():
    with pytest.raises(ValueError):
        G.generate({**SPEC["parameters"], "nut_base": "nutv1"})
    with pytest.raises(ValueError):                                   # cad_nutv2 without the CAD outline
        G.generate({**SPEC["parameters"], "nut_base": "cad_nutv2"})


def test_asbuilt_spec_is_the_cad_parts_about_the_cad_pivots():
    C = _cases()
    s = C.asbuilt_spec(BORE16)
    assert s["pivots_B"]["nut"] == list(BORE16)
    assert s["pivots_B"]["sear"] == [-195.0898, 14.3135] and s["pivots_B"]["trigger"] == [-215.8867, 6.0]
    nut = np.asarray(s["profiles_rel_B"]["nut"])
    r = np.hypot(nut[:, 0], nut[:, 1])
    assert np.sum(np.abs(r - 5.4652) < 2e-3) > 20                 # the NutV2 lower flank, about the bore
    s17 = C.asbuilt_spec((BORE16[0], 17.0))                       # bore moved: same outline in B
    assert np.allclose(np.asarray(s17["profiles_rel_B"]["nut"]) + [BORE16[0], 17.0], nut + BORE16, atol=1e-5)


@pytest.mark.parametrize("F", [600.0])
def test_load_override_reaches_the_latch_and_scales_the_string_torque(F):
    """One as-built run at 600 N: the latch sim reports the replaced force, and the latched N_ns is the string torque
    (F x the solved arm) over the sear's lever, so it scales with F at the same pose."""
    C = _cases()
    rows = {}
    for f in (None, F):
        d = C.build("asbuilt16", None, 0.15, 1.0)
        r, seen = C.run_design(d, f)
        rows[f] = C.row_of(r, d, "nominal")
        assert seen["F_draw"] == pytest.approx(517.0, abs=0.5)
    assert rows[F]["F_N"] == pytest.approx(F)
    assert rows[None]["F_N"] == pytest.approx(517.0, abs=0.5)
    assert rows[F]["string_arm_mm"] == pytest.approx(rows[None]["string_arm_mm"], abs=1e-6)
    assert rows[F]["N_ns"] / rows[None]["N_ns"] == pytest.approx(F / rows[None]["F_N"], rel=2e-3)


def test_route_b_spec_file_regenerates_from_its_parameters():
    """Audit TRIG-14.1 finding 2: the route (b) spec CORE is asked to copy is committed data and regenerates
    bit-identically from its own parameters (which carry the CAD NutV2 outline), with the nut about the CAD bore."""
    d = ROOT / "docs" / "trigger_v3"
    spec = json.loads((d / "nut_pivot_v3b16_spec.json").read_text())
    outline = json.loads((d / "nut_pivot_nutv2_outline_B.json").read_text())
    p = spec["parameters"]
    assert p["nut_base"] == "cad_nutv2" and p["nut_pivot_B"] == list(BORE16)
    assert p["nut_base_outline_B"] == outline["points_B"]
    assert {k: v for k, v in p.items() if not k.startswith("nut_")} == \
        {k: v for k, v in SPEC["parameters"].items() if not k.startswith("nut_")}
    out = G.generate(p)
    assert out["profiles_rel_B"] == spec["profiles_rel_B"] and out["pivots_B"] == spec["pivots_B"]


def test_committed_tables_match_the_simulator_on_this_branch():
    """Audit TRIG-14.3 (out of scope, adopted): a merge of main that changes latch_contact under the committed study
    must fail here until the tables are regenerated. One nominal row of nut_pivot_tables.json (route b, 517 N, mu 0.15)
    is recomputed: pull (R8), the latched forces, break and R4."""
    C = _cases()
    tab = json.loads((ROOT / "docs" / "trigger_v3" / "nut_pivot_tables.json").read_text())
    ref = next(r for r in tab["rows"] if r["design"] == "v3b16" and r["case"] == "nominal" and r["mu"] == 0.15 and r["F"] == 517.0)
    row = C.run_job(("v3b16", "nominal", None, 0.15, 517.0, 1.0, None))
    assert row["pull_N"] == pytest.approx(ref["pull_N"], abs=0.02)
    assert row["N_ns"] == pytest.approx(ref["N_ns"], abs=0.2) and row["N_st"] == pytest.approx(ref["N_st"], abs=0.2)
    assert row["break_deg"] == pytest.approx(ref["break_deg"], abs=1e-3)
    assert row["R4_mm"] == pytest.approx(ref["R4_mm"], abs=1e-3)
