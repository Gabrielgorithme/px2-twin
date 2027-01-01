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
MANIFEST_D2 = FIELDS / "manifest.d" / "FE-RISER2.json"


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
            "FrontLimbHolder#1", "FrontLimbHolder#2", "TopCylLimbRetainer#1", "BottomCylLimbRetainer#1",
            "TopCylLimbRetainer#2", "TopCylLimbRetainer#3", "BottomCylLimbRetainer#2"}
    assert need <= set(g)
    for part, c in g.items():
        p = REPO / c["file"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == c["sha256"], part
        assert c["n_volumes"] == 1, part
        assert abs(c["volume_diff_pct"]) < 0.5, part
        assert c["box_err_mm"] < 0.1, part  # node box of the meshed STEP vs the twin GLB box
        if c["twin_closed"]:
            assert max(abs(a - b) for a, b in zip(c["centroid_step"], c["centroid_twin"])) < 0.05, part
    a = _j(REPO / "docs" / "fe" / "inputs" / "riser" / "geometry_check.json")["assembly_left"]
    p = REPO / "docs" / "fe" / "inputs" / "riser" / a["file"]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == a["sha256"]
    assert a["n_volumes"] == 1 and abs(a["volume_diff_pct"]) < 0.05  # fused, no overlap lost or added
    a = _j(REPO / "docs" / "fe" / "inputs" / "riser" / "geometry_check.json")["assembly_right"]  # session 3
    p = REPO / "docs" / "fe" / "inputs" / "riser" / a["file"]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == a["sha256"]
    assert a["n_volumes"] == 1 and abs(a["volume_diff_pct"]) < 0.05
    assert a["parts"][0] == "RiserRight#1" and len(a["parts"]) == 5


def _bow() -> tuple[set, list[dict]]:
    """CAD-RESYNC-BOW 12-29: posts, front holders and riser halves were redrawn (pins, 6 mm of 7075, flat) and solved again. Returns the fields it retired and the
    ones that replace them (docs/cad/CAD-RESYNC-BOW/limb_root_solve.py)."""
    d = _j(FIELDS / "manifest.d" / "CAD-RESYNC-BOW.json")
    solves = {k: s for k, s in _j(REPO / "docs/cad/CAD-RESYNC-BOW/limb_root.json")["solves"].items() if not k.startswith("riser_")}
    solves |= _j(REPO / "docs/cad/CAD-RESYNC-RISER/riser_solve.json")["cases"]      # CAD-RESYNC-RISER 12-30: the riser halves with the R6 window corner
    # CAD-RESYNC-REAR 2027-01-01, pins old -> new: the riser (front holes for M3) and the front holder (1 mm thicker, sunk screws) solved again on the saved shapes:
    # 3d79c53193b349fb, f6c9030001393b6a, e118547e384293da -> 50d505d80d1bc886, f4ecccb2b8f6e02e, a5ff8aa36bc31961; fsb38a46f0a373fe -> fs58282070542c3a
    rear = REPO / "docs/cad/CAD-RESYNC-REAR"
    solves = {k: s for k, s in solves.items() if k not in ("latched", "shot", "dry_a", "dry_b", "dry_d")} | _j(rear / "riser_solve.json")["cases"]
    keys = {s["key"] for s in solves.values()} | {_j(rear / "holder_import.json")["states"]["front"]["fe_key"]}
    return {(q["part"], q["load_case"]) for q in d["supersedes"]}, [e for e in d["entries"] if e["fe_key"] in keys]


def test_limb_root_fields_of_the_12_29_shapes():
    """Every limb post, front holder and riser half shows a latched, a shot and a dry-fire field of today's shape; each passes the checks the retired ones passed."""
    from tools.fe.field_shape import rows
    from tools.fe.twin import _safe, manifest_entries, mesh_set_info
    ms, (_, new), got = mesh_set_info(), _bow(), rows()
    seen = {}
    for e in new:
        assert e in manifest_entries()
        al = e["allowable_MPa"]
        assert al == (276.0 if e["case_group"] == "dry_fire" else 264.0) if "Retainer" in e["part"] else al in (460.0, 338.0), e["part"]
        for part in [e["part"], *(m["part"] for m in e["mirror_parts"])]:
            seen.setdefault(part, set()).add(e["case_group"])
            meta = _j(FIELDS / _safe(part) / f"{e['load_case']}.json")
            assert meta["fe_key"] == e["fe_key"] and meta["glb_sha256"] == ms["glb_sha256"] and meta["allowable_MPa"] == al
            assert meta["format"] == "px2.fe_field" and meta["version"] == "1.1" and meta["case_group"] == e["case_group"]
            assert meta["scaling"]["mode"] == e["scaling"]["mode"]
            vm = np.frombuffer((FIELDS / _safe(part) / meta["files"]["vm"]).read_bytes(), dtype="<f2")
            assert len(vm) == meta["n_vertices"] > 100 and np.isfinite(vm).all()
            ck = meta["check"]
            assert ck["peak_within_one_element"] and ck["peak_value_within_5pct"], (part, e["load_case"])
            assert 0.0 < meta["governing_peak"]["twin_u"] < 0.85, (part, e["load_case"])
            assert not got[(part, e["load_case"])].get("older")
    want = {f"{p}#{i}" for p in ("TopCylLimbRetainer", "BottomCylLimbRetainer", "FrontLimbHolder") for i in (1, 2)} | {"RiserLeft#1", "RiserRight#1"}
    assert set(seen) == want and all(g == {"latched", "shot_peak", "dry_fire"} for g in seen.values())


def _cases() -> dict:
    return _j(RISER / "results.json")["cases"]


def test_every_solve_in_equilibrium_and_quoted_peaks_converged():
    import sys
    sys.path.insert(0, str(REPO))
    from docs.fe.riser.run_fe_riser import ALLOW_7075, HELD_BACK_KEYS, is_riser_body
    cases = _cases()
    assert cases
    for name, c in cases.items():
        assert c["eq_err_pct"] is not None and abs(c["eq_err_pct"]) < 1.0, name
        assert c["reaction_audit"]["equilibrium_ok"], name
        if name.startswith("riser_RiserLeftAsmRear_"):  # the singular-corner check: u is not a stress, see below
            continue
        # FE-RISER-MAT (Gabriel 12-09: "In this case I'll make it 7075"): the riser bodies are quoted at 7075-T6
        # Sy 460 MPa (ALLOWABLE-7075; 503 before); the dry-fire slot end (344.7 MPa) is u 0.749, so FE-RISER's failing-spot exemption is gone
        if is_riser_body(c["part"]):
            assert c["allowable_MPa"] == ALLOW_7075 == 460.0 and abs(c["u"] - c["peak_vm"] / 460.0) < 1e-9, name
        assert 0.0 < c["u"] < 1.0, name
    # every solve's peak passes the two-density check (the session-1 front-holder solve, whose peak sat on the sharp
    # seat-step corner, was re-run with those corners in not_converged)
    # the one exception is the riser rear-corner check, which was run to find out whether that corner is singular:
    # it diverged (> 5 %), its peak lies in a not_converged ball of every RiserLeft field, and it is never registered
    import sys
    sys.path.insert(0, str(REPO))
    from docs.fe.riser.run_fe_riser import riser_rear_not_converged
    reg = {e["fe_key"] for e in _j(MANIFEST_D)["entries"]} if MANIFEST_D.is_file() else set()
    for name, c in cases.items():
        if c["fe_key"] in HELD_BACK_KEYS:
            # Gabriel 12-09: the unconverged global dry-fire record is held back (not registered, not quoted); its
            # proper solve waits for Winder. It still has to be in equilibrium (above)
            assert c["converged"] is False and c["fe_key"] not in reg, name
            continue
        if name.startswith("riser_RiserLeftAsmRear_"):
            assert c["converged"] is False and c["change_pct"] > 5.0 and c["fe_key"] not in reg, name
            at = np.array(c["peak_at"])
            assert any(np.linalg.norm(at - np.array(r["at_B"])) <= r["radius_mm"] for r in riser_rear_not_converged())
            for e in _j(MANIFEST_D)["entries"]:
                if e["part"] == "RiserLeft#1":
                    assert any(np.linalg.norm(at - np.array(r["at_B"])) <= r["radius_mm"] for r in e["not_converged"])
            continue
        assert c["converged"] is True and abs(c["change_pct"]) <= 5.0, name
    assert reg <= {c["fe_key"] for c in cases.values()}


def test_retainer_sharp_corners_listed_not_quoted():
    import sys
    sys.path.insert(0, str(REPO))
    from docs.fe.riser.run_fe_riser import RET, front_not_converged, ret_not_converged
    from docs.fe.riser.register_fields import _nc_side
    for part in RET:
        nc = ret_not_converged(part)
        assert len(nc) == 3 and all(r["radius_mm"] > 0 for r in nc)
    for name, c in _cases().items():
        at = np.array(c["peak_at"])
        left = c.get("mirror_of") or c["part"]
        if "Ret" in name:  # the quoted peak sits on the root blend, away from the relief-cut corners
            nc = _nc_side(ret_not_converged(left, c["load"]), c["part"])
        elif "FrontHolder" in name:  # away from the sharp seat-step corners
            nc = _nc_side(front_not_converged(), c["part"])
        else:
            continue
        for r in nc:
            assert np.linalg.norm(at - np.array(r["at_B"])) > r["radius_mm"], (name, r["where"])


def test_right_side_parts_are_the_shifted_mirror():
    """Right-side solves: each sits on its own STEP solid, mirrored about y with the 0.10 mm offset, and its peak and
    displacement match the left part's (the same geometry and load, mirrored) within the two-density tolerance."""
    cases = _cases()
    by = {(c["part"], c["state"]): c for c in cases.values()}
    n = 0
    for c in cases.values():
        if not c.get("mirror_of"):
            continue
        lf = by.get((c["mirror_of"], c["state"]))
        if lf is None:
            continue
        n += 1
        assert abs(c["peak_vm"] - lf["peak_vm"]) / lf["peak_vm"] < 0.05, c["part"]
        assert abs(c["u"] - lf["u"]) / lf["u"] < 0.05, c["part"]
        pa, pl = np.array(c["peak_at"]), np.array(lf["peak_at"])
        d = np.linalg.norm(pa - [pl[0], -pl[1] - 0.10, pl[2]])
        if c["part"].startswith("FrontLimbHolder"):  # 154 MPa plateau on both arms, symmetric about z 23.4
            d = min(d, np.linalg.norm(pa - [pl[0], -pl[1] - 0.10, 46.8 - pl[2]]))
        assert d < 3.0, c["part"]
    assert n >= 1
    # every right-side part with a twin field went through this check
    right = {"TopCylLimbRetainer#3", "BottomCylLimbRetainer#2", "RearLimbHolder#2", "FrontLimbHolder#2", "RiserRight#1"}
    # RiserRight#1 is not solved: Gabriel 12-09 ("Riser mirrored I don't see any issue with that") lets its fields be
    # the RiserLeft ones mirrored, tagged approximate; test_riser_right_is_the_tagged_mirror checks those entries
    reg = {e["part"] for e in _j(MANIFEST_D)["entries"] if not e.get("mirror_y0")} & right
    solved = {c["part"] for c in cases.values() if c.get("mirror_of") and (c["mirror_of"], c["state"]) in by}
    assert reg <= solved


def test_clamp_loaded_by_the_riser_seat_reactions():
    """RiserClamp: each underside carries minus the clamp-seat reaction (FIX1) of the RiserLeft solve of the same
    state (y-mirrored on the right), and its own supports (the eight M4 head seats) take all of it."""
    cases = _cases()
    by = {(c["part"], c["state"]): c for c in cases.values()}
    n = 0
    for c in cases.values():
        if c["part"] != "RiserClamp#1":
            continue
        n += 1
        rl = cases[c["clamp_source"]["riser_case"]]
        assert rl["fe_key"] == c["clamp_source"]["riser_fe_key"] and rl["state"] == c["state"]
        f1 = np.array(rl["reaction_audit"]["per_fix"]["FIX1"]["force_N"])
        assert np.allclose(f1, c["clamp_source"]["fix1_N"])
        want = -f1 + (-f1 * [1, -1, 1])  # left seat + its y-mirror on the right
        assert np.allclose(c["reaction_audit"]["applied_N"], want, atol=0.05)
        assert c["reaction_audit"]["per_fix"]["FIX0"]["pct_of_applied"] > 99.0
        assert ("RiserLeft#1", c["state"]) in by
    assert n >= 1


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
    from tools.fe.twin import _safe, manifest_entries, mesh_set_info
    ms = mesh_set_info()
    # FIELDS-TODAY 12-25: the rear holders were re-solved on the holder of 12-23; their entries here are retired, and the ones
    # that replace them pass the same checks against their own results
    today = _j(FIELDS / "manifest.d" / "FIELDS-TODAY.json")
    gone = {(q["part"], q["load_case"]) for q in today["supersedes"]} & mine
    assert gone == {(f"RearLimbHolder#{i}", s) for i in (1, 2) for s in ("latched_E40", "shot_154gr_E40", "dry_fire_EA300_E40")}
    new = [e for e in today["entries"] if e["part"].startswith("RearLimbHolder")]
    ents = [e for e in ents if (e["part"], e["load_case"]) not in gone]
    # CAD-RESYNC-MOUNT 12-27: replaced again by the slipping-joint solves of the 7075 holder with its pin; the 12-25 results are still checked below
    # CAD-RESYNC-REAR 2027-01-01, pin old -> new: same entries on the holder with its face 1 mm further out: hp60eb495a81a7e9, hpe7767e48ded225 -> hp5822fa758c19b4, hpe78466c654a72a
    mount, slip = _j(FIELDS / "manifest.d" / "CAD-RESYNC-MOUNT.json"), _j(REPO / "docs/cad/CAD-RESYNC-REAR/holder_import.json")["states"]
    slip = {k: slip[k] for k in ("dry", "shot")}     # "front" is the front holder: test_limb_root_fields_of_the_12_29_shapes
    assert {(e["part"], e["load_case"]) for e in new} <= {(q["part"], q["load_case"]) for q in mount["supersedes"]}
    now = [e for e in mount["entries"] if e["part"].startswith("RearLimbHolder")]
    assert len(now) == 6 and {e["fe_key"] for e in now} == {s["fe_key"] for s in slip.values()}
    for e in now:
        meta = _j(FIELDS / _safe(e["part"]) / f"{e['load_case']}.json")
        assert meta["fe_key"] == e["fe_key"] and meta["glb_sha256"] == ms["glb_sha256"] and meta["check"]["peak_value_within_5pct"]
        assert 0.0 < meta["governing_peak"]["twin_u"] < 0.85
    # CAD-RESYNC-BOW 12-29: the rest are retired too, all of them (test_limb_root_fields_of_the_12_29_shapes checks what replaces them); their results are still checked below
    assert {(e["part"], e["load_case"]) for e in ents} <= _bow()[0]
    assert len(new) == 6 and all(e in manifest_entries() for e in now) and not any(e in manifest_entries() for e in ents)
    held = {c["key"]: c for c in _j(REPO / "docs" / "fe" / "fields_today" / "results.json")["holder"].values() if "key" in c}
    for e in new:
        c = held[e["fe_key"]]
        assert c["converged"] is True and abs(c["change_pct"]) <= 5.0 and c["eq_ok"] and 0.0 < c["u"] < 1.0, e["part"]
    cases.update(held)
    for e in ents:
        assert e["fe_key"] in cases, e["part"]
        assert e["case_group"] in ("latched", "shot_peak", "dry_fire")
        sc = e["scaling"]
        assert sc["mode"] in ("linear", "none", "superposition")
        if sc["mode"] == "superposition":
            # TWIN-FE-TIME: the shot fields of the riser and rear holders, superposed exactly from this part's own
            # latched and shot solves (bending pair on limb_strain_pct, butt push on clamp_N); the baked picture
            # (reference weights) is the entry's own solve, so the format stays what FE-RISER registered.
            basis = sc["basis"]
            assert len(basis) == 2 and sc["valid_u_max"] > 0
            assert {b["channel"] for b in basis} == {"limb_strain_pct", "clamp_N"}
            for b in basis:
                assert b["fe_key"] in cases and b["ref_load_N"] > 0
            own = [b for b in basis if b["fe_key"] == e["fe_key"]]
            assert len(own) == 1 and own[0]["ref_weight"] == 1.0
            assert all(b["ref_weight"] == 0.0 for b in basis if b is not own[0])
        else:
            assert sc["channel"]
        if sc["mode"] == "linear":
            assert sc["channel"] == "limb_strain_pct" and sc["ref_load_N"] > 0


def test_handoff_present():
    raw = (REPO / "docs" / "handoffs" / "FE-RISER.md").read_bytes()
    assert b"\r\n" not in raw
    txt = raw.decode("utf-8")
    assert "## Decisions" in txt and "not_converged" in txt


def test_riser_slot_end_submodel_driven_by_the_global_dry_fire():
    """Session 4: the dry-fire slot ends on a submodel cut from the fused assembly, its cut faces driven node by node
    by the cached global dry-fire solve (fe.fix_field); converged at the slot end, no load inside, in equilibrium."""
    cases = _cases()
    c = cases["riser_RiserLeftSub_dry_fire_EA300_E40"]
    import sys
    sys.path.insert(0, str(REPO))
    from docs.fe.riser.run_fe_riser import RISER_SLOT_SPOTS, SUB_BOX, riser_sub_case
    case = riser_sub_case(c["global_fe_key"])
    assert case["loads"] == [] and case["fix"][0]["field_key"] == c["global_fe_key"] and c["sub_box"] == SUB_BOX
    g = cases["riser_RiserLeftAsm_dry_fire_EA300_E40"]
    assert c["global_fe_key"] in (g["fe_key"], (g.get("replaces") or {}).get("fe_key"))
    assert c["converged"] is True and abs(c["change_pct"]) <= 5.0
    at = np.array(c["peak_at"])
    assert min(np.linalg.norm(at - np.array(p)) for p in RISER_SLOT_SPOTS) <= 3.0
    lo, hi = np.array(SUB_BOX)
    assert np.all(at - lo >= 5.0) and np.all(hi - at >= 5.0)   # read away from the driven cut faces
    assert abs(c["eq_err_pct"]) < 1.0 and c["reaction_audit"]["equilibrium_ok"]
    assert 330.0 < c["peak_vm"] < 360.0
    assert "344.7" in (REPO / "docs" / "handoffs" / "FE-RISER.md").read_text(encoding="utf-8")


def _riser_entries() -> list[dict]:
    """FE-RISER.json plus FE-RISER2.json (FE-RISER2's dry-fire riser fields and any solved RiserRight field)."""
    ents = list(_j(MANIFEST_D)["entries"])
    if MANIFEST_D2.is_file():
        ents += _j(MANIFEST_D2)["entries"]
    return ents


def test_riser_right_is_the_tagged_mirror():
    """Gabriel 12-09: RiserRight's fields are the RiserLeft solves mirrored across y = -0.05 (y_right = -y_left - 0.10);
    only the converged, registered RiserLeft states, never the held-back global dry fire. Tagged approximate until
    FE-RISER2 solved RiserRight (acceptance: "'approximate' tag dropped or replaced by the solved fields"): when every
    solved state agrees with the mirror within 5 % (right_vs_mirror.json) the tag is gone and the check is recorded;
    otherwise a solved state uses its own solve."""
    import sys
    sys.path.insert(0, str(REPO))
    from docs.fe.riser.run_fe_riser import HELD_BACK_KEYS, RIGHT_DY
    ents = _riser_entries()
    left = {e["load_case"]: e for e in ents if e["part"] == "RiserLeft#1"}
    right = {e["load_case"]: e for e in ents if e["part"] == "RiserRight#1"}
    assert right and set(right) == set(left)
    chk_p = RISER / "right_vs_mirror.json"
    chk = _j(chk_p)["states"] if chk_p.is_file() else {}
    mirror_ok = {"latched_E40", "shot_154gr_E40"} <= set(chk) and all(v["agrees"] for v in chk.values())
    for v in chk.values():
        if v["agrees"]:
            assert abs(v["fe_peak_diff_pct"]) <= 5.0 and abs(v["twin_peak_diff_pct"]) <= 5.0
            assert v["max_diff_pct_of_peak"] <= 5.0 and v["n_vertices_compared"] >= 20
            assert v["right_converged"] is True and abs(v["right_change_pct"]) <= 5.0
    for lc, e in right.items():
        assert e["fe_key"] not in HELD_BACK_KEYS
        if e["fe_key"] != left[lc]["fe_key"]:   # its own solve (the mirror did not hold)
            assert not mirror_ok and "accuracy" not in e and not e.get("mirror_y")
            assert e["fe_key"] == chk[lc]["right_fe_key"]
            continue
        assert e["mirror_y"] is True and abs(e["mirror_y0"] + RIGHT_DY / 2) < 1e-9
        if mirror_ok:
            assert "accuracy" not in e and "right_vs_mirror.json" in e["mirror_check"]["note"]
        else:
            assert e["accuracy"]["level"] == "approximate" and "Gabriel 12-09" in e["accuracy"]["note"]
    # retired 12-29 (CAD-RESYNC-BOW); the right half's fields of today are the left's mirror about the same plane
    from tools.fe.twin import _safe
    retired, new = _bow()
    assert {("RiserRight#1", lc) for lc in right} <= retired
    new = [e for e in new if e["part"] == "RiserLeft#1"]
    assert len(new) == 3
    for e in new:
        assert e["mirror_parts"] == [{"part": "RiserRight#1", "mirror_y": True, "mirror_y0": -RIGHT_DY / 2}]
        meta = _j(FIELDS / _safe("RiserRight#1") / f"{e['load_case']}.json")
        ck = meta["check"]
        assert ck["n_matching_points"] >= 20 and ck["max_rel_diff_pct"] <= 5.0
        assert meta["mirror_y0"] == -RIGHT_DY / 2 and ck["peak_within_one_element"] and ck["peak_value_within_5pct"]


def test_riser_bodies_7075_other_parts_6061():
    """FE-RISER-MAT (Gabriel 12-09: "In this case I'll make it 7075"): every RiserLeft/RiserRight field is quoted at
    7075-T6 Sy 460 MPa; the retainers, limb holders and RiserClamp stay 6061-T6 Sy 276 MPa."""
    ents = _riser_entries()
    riser = [e for e in ents if e["part"] in ("RiserLeft#1", "RiserRight#1")]
    assert len(riser) >= 4 and {e["part"] for e in riser} == {"RiserLeft#1", "RiserRight#1"}
    for e in ents:
        want = (460.0, "7075-T6") if e in riser else (276.0, "6061-T6")
        assert e["allowable_MPa"] == want[0] and e["allowable_name"].startswith(want[1]), (e["part"], e["load_case"])


def test_fe_riser2_dry_fire_riser_and_fields():
    """FE-RISER2: the whole-riser dry-fire solve on Winder replaces the held-back 606b230d42945f75 record; if it passed
    the two-density check its RiserLeft (and mirrored RiserRight) dry-fire fields are registered in FE-RISER2.json at
    7075-T6 Sy 460 MPa, each passing the twin check; FE-RISER2.json never repeats an FE-RISER.json entry."""
    import sys
    sys.path.insert(0, str(REPO))
    from docs.fe.riser.run_fe_riser import GLOBAL_DRY_KEY
    cases = _cases()
    g = cases["riser_RiserLeftAsm_dry_fire_EA300_E40"]
    assert g["fe_key"] != GLOBAL_DRY_KEY and g["replaces"]["fe_key"] == GLOBAL_DRY_KEY
    assert g["eq_ok"] and abs(g["eq_err_pct"]) < 1.0 and g["allowable_MPa"] == 460.0
    if not MANIFEST_D2.is_file():
        assert not g["converged"]
        return
    old = {(e["part"], e["load_case"]) for e in _j(MANIFEST_D)["entries"]}
    new = _j(MANIFEST_D2)["entries"]
    assert new and not old & {(e["part"], e["load_case"]) for e in new}
    keys = {c["fe_key"]: c for c in cases.values()}
    for e in new:
        c = keys[e["fe_key"]]
        assert c["converged"] is True and abs(c["change_pct"]) <= 5.0 and 0.0 < c["u"] < 1.0
        assert e["allowable_MPa"] == 460.0 and e["part"] in ("RiserLeft#1", "RiserRight#1")
        assert (e["part"], e["load_case"]) in _bow()[0]      # retired 12-29 (CAD-RESYNC-BOW): its picture is archived, the new one is checked above


def test_fe_riser2_handoff():
    raw = (REPO / "docs" / "handoffs" / "FE-RISER2.md").read_bytes()
    assert b"\r\n" not in raw and "## Decisions" in raw.decode("utf-8")
