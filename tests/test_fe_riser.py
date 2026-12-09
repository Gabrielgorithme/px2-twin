"""FE-RISER: checks the committed results, geometry checks and twin fields without CalculiX (no solve)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
RISER = REPO / "docs" / "fe" / "riser"
FIELDS = REPO / "data" / "fe_fields"
MANIFEST_D = FIELDS / "manifest.d" / "FE-RISER.json"


def _j(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def test_loads_are_the_sims_values():
    import sys
    sys.path.insert(0, str(REPO))
    from docs.fe.riser.loads import load_cases
    lc = load_cases()
    src = _j(REPO / "docs" / "strings" / "clamp_edge_pick_results.json")["results"]
    for e in (35, 40):
        for st, sim in (("latched", "full"), ("brace", "brace"), ("rear_stop", "rear_stop")):
            c = lc[f"{st}_E{e}"]
            s = src[f"asis_E{e}"]["states"][sim]
            assert c["crown_N"] == s["crown_R_N_per_limb"] and c["rear_N"] == s["rear_R_N_per_limb"]
    assert abs(lc["latched_E40"]["crown_N"] - 637.3) < 0.1 and abs(lc["latched_E40"]["axial_N"] - 379.3) < 0.1
    assert abs(lc["shot_154gr_E40"]["axial_N"] - 0.5 * 1407.0 * 40 / 35) < 0.01
    assert lc["dry_fire_EA300_E40"]["axial_N"] == 0.5 * 3789.0  # DRY-PAST (b), not E-scaled
    assert lc["shot_154gr_E40"]["crown_N"] == lc["latched_E40"]["crown_N"]  # release snap at the full-draw pose
    assert lc["dry_fire_EA300_E40"]["crown_N"] == lc["brace_E40"]["crown_N"]


def test_step_parts_match_the_twin_nodes():
    g = _j(REPO / "docs" / "fe" / "inputs" / "riser" / "geometry_check.json")["parts"]
    need = {"RiserLeft#1", "RiserRight#1", "RiserClamp#1", "RearLimbHolder#1", "RearLimbHolder#2",
            "FrontLimbHolder#1", "TopCylLimbRetainer#1", "BottomCylLimbRetainer#1", "TopCylLimbRetainer#2"}
    assert need <= set(g)
    for part, c in g.items():
        p = REPO / c["file"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == c["sha256"], part
        assert c["n_volumes"] == 1, part
        assert abs(c["volume_diff_pct"]) < 0.5, part
        assert c["box_err_mm"] < 0.1, part  # node box of the meshed STEP vs the twin GLB box
        if c["twin_closed"]:
            assert max(abs(a - b) for a, b in zip(c["centroid_step"], c["centroid_twin"])) < 0.05, part


def _cases() -> dict:
    return _j(RISER / "results.json")["cases"]


def test_every_solve_in_equilibrium_and_quoted_peaks_converged():
    cases = _cases()
    assert cases
    for name, c in cases.items():
        assert c["eq_err_pct"] is not None and abs(c["eq_err_pct"]) < 1.0, name
        assert c["reaction_audit"]["equilibrium_ok"], name
        assert 0.0 < c["u"] < 1.0, name
    # a quoted (registered) peak passes the two-density check; the one unconverged solve is not registered
    reg = {e["fe_key"] for e in _j(MANIFEST_D)["entries"]} if MANIFEST_D.is_file() else set()
    for name, c in cases.items():
        if c["fe_key"] in reg or "Ret" in name or "RearHolder" in name:
            assert c["converged"] is True and abs(c["change_pct"]) <= 5.0, name
        else:
            assert name == "riser_FrontHolder1_latched_E40" and c["fe_key"] not in reg, name


def test_retainer_sharp_corners_listed_not_quoted():
    import sys
    sys.path.insert(0, str(REPO))
    from docs.fe.riser.run_fe_riser import RET, ret_not_converged
    for part in RET:
        nc = ret_not_converged(part)
        assert len(nc) == 3 and all(r["radius_mm"] > 0 for r in nc)
    for name, c in _cases().items():
        if "Ret" in name:  # the quoted peak sits on the root blend, away from the relief-cut corners
            at = np.array(c["peak_at"])
            for r in ret_not_converged(c["part"], c["load"]):
                assert np.linalg.norm(at - np.array(r["at_B"])) > r["radius_mm"], (name, r["where"])


def test_manifest_and_exported_fields_v11():
    if not MANIFEST_D.is_file():
        pytest.skip("fields not registered yet")
    main = _j(FIELDS / "manifest.json")
    ents = _j(MANIFEST_D)["entries"]
    mine = {(e["part"], e["load_case"]) for e in ents}
    assert not {(e["part"], e["load_case"]) for e in main["entries"]} & mine
    assert len(mine) == len(ents)
    cases = {c["fe_key"]: c for c in _cases().values()}
    import sys
    sys.path.insert(0, str(REPO))
    from tools.fe.twin import _safe, mesh_set_info
    ms = mesh_set_info()
    for e in ents:
        assert e["fe_key"] in cases, e["part"]
        assert e["case_group"] in ("latched", "shot_peak", "dry_fire")
        sc = e["scaling"]
        assert sc["mode"] in ("linear", "none") and sc["channel"]
        if sc["mode"] == "linear":
            assert sc["channel"] == "limb_strain_pct" and sc["ref_load_N"] > 0
        for part in [e["part"], *e["mirror_parts"]]:
            d = FIELDS / _safe(part)
            meta = _j(d / f"{e['load_case']}.json")
            assert meta["format"] == "px2.fe_field" and meta["version"] == "1.1"
            assert meta["glb_sha256"] == ms["glb_sha256"]
            assert meta["fe_key"] == e["fe_key"] and meta["case_group"] == e["case_group"]
            assert meta["scaling"]["mode"] == sc["mode"]
            ck = meta["check"]
            assert ck["peak_within_one_element"] and ck["peak_value_within_5pct"], (part, e["load_case"])
            vm = np.frombuffer((d / meta["files"]["vm"]).read_bytes(), dtype="<f2")
            assert len(vm) == meta["n_vertices"] > 100 and np.isfinite(vm).all()


def test_handoff_present():
    raw = (REPO / "docs" / "handoffs" / "FE-RISER.md").read_bytes()
    assert b"\r\n" not in raw
    txt = raw.decode("utf-8")
    assert "## Decisions" in txt and "not_converged" in txt
