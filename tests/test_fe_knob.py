"""FE-KNOB: committed results and fields, checked without CalculiX (no solving)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "docs" / "fe" / "knob" / "fe_knob_results.json"
MAN = REPO / "data" / "fe_fields" / "manifest.d" / "FE-KNOB.json"
HANDOFF = REPO / "docs" / "handoffs" / "FE-KNOB.md"
HELD = REPO / "docs" / "fe" / "knob" / "manifest_pending.json"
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


def _held():
    """Fields held back under DESIGN_LOCK 3 (fail the shared field check; enter the twin only by Gabriel's call)."""
    return json.loads(HELD.read_text(encoding="utf-8")) if HELD.exists() else {"entries": []}


def test_manifest_entries_and_fields(man):
    parts = {e["part"] for e in man}
    held = _held()
    assert {"CableKnob#1", "EccentricBush#1"} <= parts
    assert "ExtLimbClamp#1" in parts or ("ExtLimbClamp#1" in {e["part"] for e in held["entries"]}
                                         and "DESIGN_LOCK 3" in held["reason"])
    # CAD-RESYNC-MOUNT: the new mount's knob replaced the three knob fields; their files are in _archive
    new = json.loads((MAN.parent / "CAD-RESYNC-MOUNT.json").read_text(encoding="utf-8"))
    gone = {(q["part"], q["load_case"]) for q in new["supersedes"]} & {(e["part"], e["load_case"]) for e in man}
    assert {p for p, _ in gone} == {"CableKnob#1", "CableKnob#2"} <= {e["part"] for e in new["entries"]}
    # CAD-RESYNC-BOW: the slotted bush, solved again, replaced the bush's field
    bow = json.loads((MAN.parent / "CAD-RESYNC-BOW.json").read_text(encoding="utf-8"))
    bush = {(q["part"], q["load_case"]) for q in bow["supersedes"]} & {(e["part"], e["load_case"]) for e in man}
    assert {p for p, _ in bush} == {"EccentricBush#1"} <= {e["part"] for e in bow["entries"]}
    gone |= bush
    seen = set()
    for e in man:
        assert (e["part"], e["load_case"]) not in seen
        seen.add((e["part"], e["load_case"]))
        assert e["case_group"] in ("latched", "shot_peak", "dry_fire")
        if (e["part"], e["load_case"]) in gone:
            continue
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


def test_m6_resultants_match_statics(res):
    m6 = res["m6"]
    assert abs(m6["V_ear_N"] - 1000.0) < 1.0 and abs(m6["N_ear_N"] / 1000.0 - m6["wedge"]) < 1e-3
    for sct in m6["sections"]:   # FE section integration against statics (the sampling disc misses the skin)
        assert abs(sct["M_check_pct"]) < 8 and abs(sct["N_check_pct"]) < 8 and abs(sct["V_check_pct"]) < 8


def test_knob_field_solves_match_the_spot_model(res):
    fine = res["knob"]["brace_fine"]["groove_vm"]
    for k, t in res["knob_twin"].items():
        assert abs(t["groove_vs_revolved_pct"]) < 3.0, (k, t["groove_vs_revolved_pct"])
        assert abs(t["groove_vm"] / fine - 1) < 0.03


def test_ext_bore_edge_two_density(res):
    assert abs(res["ext_bore_edge"]["change_pct"]) <= 5.0


def test_all_cable_anchor_nodes_have_fields(man):
    want = {"CableKnob#1", "CableKnob#2", "EccentricBush#1", "EccentricBush#2", "ExtLimbClamp#1", "ExtLimbClamp#2",
            "MirrorExtLimbClamp#1", "MirrorExtLimbClamp#2"}
    got = set()
    for e in list(man) + _held()["entries"]:   # registered, or held back for Gabriel (DESIGN_LOCK 3)
        got.add(e["part"])
        got |= {m if isinstance(m, str) else m["part"] for m in e.get("mirror_parts", [])}
    assert want <= got


def test_handoff_sections():
    t = HANDOFF.read_text(encoding="utf-8")
    assert "## Decisions" in t and "plain" in t.lower()
    for r in ROWS:
        assert r in t
