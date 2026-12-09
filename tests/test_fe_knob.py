"""FE-KNOB: committed results and fields, checked without CalculiX (no solving)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "docs" / "fe" / "knob" / "fe_knob_results.json"
MAN = REPO / "data" / "fe_fields" / "manifest.d" / "FE-KNOB.json"
HANDOFF = REPO / "docs" / "handoffs" / "FE-KNOB.md"
ROWS = ("cableknob_groove", "cableknob_countersink", "m6_screw_shear", "m6_screw_no_preload")


@pytest.fixture(scope="module")
def res():
    return json.loads(RES.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def man():
    return json.loads(MAN.read_text(encoding="utf-8"))["entries"]


def test_equilibrium_within_1pct(res):
    for name, s in res["solves"].items():
        assert s["eq_err_pct"] is not None and abs(s["eq_err_pct"]) < 1.0, name


def test_quoted_knob_spots_pass_two_density(res):
    td = res["knob"]["two_density"]
    for k in ("groove_vm", "countersink_pressure"):
        assert abs(td[k]["change_pct"]) <= 5.0, (k, td[k])


def test_quoted_solve_peaks_converged_or_masked(res, man):
    masked = {e["fe_key"] for e in man if e.get("not_converged")}
    for name, s in res["solves"].items():
        if s.get("converged") is False:
            # a non-converged peak is never quoted: it is masked in the field, or (no field) said in the handoff
            assert s["key"] in masked or name in res.get("not_converged_no_field", {}), name


def test_spot_table_covers_the_four_rows(res):
    rows = {t["row"] for t in res["table"]}
    assert rows == set(ROWS)
    for t in res["table"]:
        assert t["fe_MPa"] > 0 and t["hand_MPa"] > 0
        assert abs(t["ratio"] - t["fe_MPa"] / t["hand_MPa"]) < 0.01
        if t["gap_over_15pct"]:
            assert len(t["note"]) > 30  # every gap over 15 % carries its reason


def test_manifest_entries_and_fields(man):
    parts = {e["part"] for e in man}
    assert {"CableKnob#1", "EccentricBush#1", "ExtLimbClamp#1"} <= parts
    seen = set()
    for e in man:
        assert (e["part"], e["load_case"]) not in seen
        seen.add((e["part"], e["load_case"]))
        assert e["case_group"] in ("latched", "shot_peak", "dry_fire")
        names = [e["part"]] + [m if isinstance(m, str) else m["part"] for m in e.get("mirror_parts", [])]
        for p in names:
            d = REPO / "data" / "fe_fields" / p.replace(" ", "_").replace("#", "__")
            cands = list((REPO / "data" / "fe_fields").glob(f"*/{e['load_case']}.json"))
            meta = [json.loads(c.read_text(encoding="utf-8")) for c in cands]
            hit = [m for m in meta if m.get("part") == p]
            assert hit, (p, e["load_case"], d)
            m = hit[0]
            assert m["version"] == "1.1" and m["label"] == "simulated"
            assert m["fe_key"] == e["fe_key"]


def test_all_cable_anchor_nodes_have_fields(man):
    want = {"CableKnob#1", "CableKnob#2", "EccentricBush#1", "EccentricBush#2", "ExtLimbClamp#1", "ExtLimbClamp#2",
            "MirrorExtLimbClamp#1", "MirrorExtLimbClamp#2"}
    got = set()
    for e in man:
        got.add(e["part"])
        got |= {m if isinstance(m, str) else m["part"] for m in e.get("mirror_parts", [])}
    assert want <= got


def test_handoff_sections():
    t = HANDOFF.read_text(encoding="utf-8")
    assert "## Decisions" in t and "plain" in t.lower()
    for r in ROWS:
        assert r in t
