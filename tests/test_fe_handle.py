"""FE-HANDLE: committed CalculiX results, the sort and the exported twin fields (no CalculiX invocations)."""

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

RES = json.loads((REPO / "docs" / "fe" / "handle" / "fe_handle_results.json").read_text(encoding="utf-8"))
MANIFEST_D = REPO / "data" / "fe_fields" / "manifest.d" / "FE-HANDLE.json"
FIELDS = REPO / "data" / "fe_fields"
HANDOFF = (REPO / "docs" / "handoffs" / "FE-HANDLE.md").read_text(encoding="utf-8")

SORTED_PARTS = ("HandleLeft", "HandleMiddle", "HandleRight", "HandleSwivel", "TopHandle", "ArmSpacer", "FrontLock",
                "FrontSpacer", "BoltGuide", "SliderBody_MidPlate2")
SOLVES = ("armspacer_hand_peak_e40", "armspacer_hand_peak_e40_mid", "armspacer_hand_peak_e40_body",
          "midplate2_latched_517_mu030_step", "midplate2_rear_stop_e40_step", "midplate2_latched_517_mu030",
          "midplate2_rear_stop_e40")
REGISTERED = ("armspacer_hand_peak_e40_body", "midplate2_latched_517_mu030")
FIELD_SOLVES = ("armspacer_hand_peak_e40_body", "midplate2_latched_517_mu030", "midplate2_rear_stop_e40")


def _entries():
    return json.loads(MANIFEST_D.read_text(encoding="utf-8"))["entries"]


def test_handoff_sorts_every_part_and_has_decisions():
    sort = HANDOFF.split("## Sort", 1)[1].split("\n## ", 1)[0]
    for p in SORTED_PARTS:
        assert p in sort, p
    assert "## Decisions" in HANDOFF and "## Spot table" in HANDOFF
    assert "Sy 276" in HANDOFF


def test_latch_pin_forces_balance_the_string_force():
    for k, F in (("latch_517_mu030", 517.0), ("latch_600_mu030", 600.0)):
        lp = RES["loads"][k]
        s = np.asarray(lp["sum_N"])
        assert abs(s[0] - F) < 1e-6 and abs(s[1]) < 1e-6
        # nut pin magnitude within 5 % of FE-TRIG's solved R_pin (953.4 N at 517 N, 1106.5 N at 600 N)
        ref = 953.4 if F == 517.0 else 1106.5
        assert abs(lp["nut_pin_N"] - ref) / ref < 0.05
    hp = RES["loads"]["cocking"]["hand_peak_E40"]
    assert hp["hand_N"] == pytest.approx(105.419, abs=0.01)
    assert np.linalg.norm(hp["H_xz"]) == pytest.approx(hp["hand_N"], rel=1e-9)


@pytest.mark.parametrize("study", SOLVES)
def test_solved_on_winder_equilibrium_and_convergence(study):
    s = RES["solves"][study]
    assert s["where"] == "winder" and s["linear"] is True
    assert s["eq_err_pct"] < 1.0
    nc = [r for regs in RES.get("not_converged", {}).values() for r in regs if r["source_study"] == study]
    if s["converged"]:
        assert abs(s["change_pct"]) < 5.0
    else:
        assert nc, f"{study} not converged and its peak region is not listed in not_converged"
    if study in FIELD_SOLVES:
        q = RES["quoted"][study]
        assert q["converged"] is True and abs(q["change_pct"]) < 5.0, "every quoted peak passes the two-density check"


def test_spot_table_values_under_allowable():
    for study in FIELD_SOLVES:
        q = RES["quoted"][study]
        # MidPlate2 is 7075-T6 in the CAD (Gabriel 12-14), ArmSpacer 6061-T6; ALLOWABLE-7075
        allow, name = (460.0, "7075-T6 Sy 460") if study.startswith("midplate2") else (276.0, "6061-T6 Sy 276")
        assert 0 < q["vm_MPa"] < allow and q["allowable_name"].startswith(name)


def test_mirror_check():
    m = RES["mirror_checks"]["midplate2"]
    assert m["hausdorff_mm"] < 0.01 and abs(m["vol_1"] - m["vol_2"]) < 0.01


def test_manifest_entries_and_fields():
    ms = twin.mesh_set_info()
    sha = hashlib.sha256(Path(ms["glb"]).read_bytes()).hexdigest()
    ents = _entries()
    # the governing case of each solved part has a field (MidPlate2: latched, u 0.28 on 460; its cocking case is quoted only)
    assert {e["fe_key"] for e in ents} == {RES["solves"][s]["key"] for s in REGISTERED}
    assert {e["part"] for e in ents} == {"ArmSpacer#1", "SliderBody_MidPlate2#1"}
    top = json.loads((FIELDS / "manifest.json").read_text(encoding="utf-8"))["entries"]
    assert not {e["fe_key"] for e in top} & {e["fe_key"] for e in ents}
    for e in ents:
        sc = e["scaling"]
        assert sc["mode"] == "linear" and sc["channel"] in ("hand_N", "nut_string_N", "midarm_N")
        assert sc["ref_load_N"] > 0
        for part in [e["part"], *e.get("mirror_parts", [])]:
            meta = json.loads((FIELDS / twin._safe(part) / f"{e['load_case']}.json").read_text(encoding="utf-8"))
            assert meta["version"] == "1.1" and meta["glb_sha256"] == sha and meta["fe_key"] == e["fe_key"]
            assert meta["allowable_MPa"] == (460.0 if part.startswith("SliderBody_MidPlate2") else 276.0)
            vm = np.frombuffer((FIELDS / twin._safe(part) / meta["files"]["vm"]).read_bytes(), "<f2")
            assert len(vm) == meta["n_vertices"] and np.isfinite(vm).all()
            c = meta["check"]
            assert c["n_matching_points"] >= 20 and c["max_rel_diff_pct"] <= 5.0, part


def test_export_all_idempotent_from_cache():
    assert twin.export_all(quiet=True)["exported"] == []
