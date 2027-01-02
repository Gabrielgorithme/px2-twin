"""TWIN-4 consistency tests: effort = handoffs (TWIN-PLAN section 3.3).

Every row's ``k`` is re-derived here from the source file the row names (``derive`` spec in rows.json),
never typed twice; then each row, fed the handoff's own load, must return the handoff's stress and margin to
the printed precision. AS-SIZE: all five load cases of its table 2, parsed from docs/handoffs/AS-SIZE.md.
"""

from __future__ import annotations

import importlib
import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

import pytest

from px2_twin.effort import LOAD_NAMES, load_rows, load_table, parts_without_model, row_value, utilisation

REPO = Path(__file__).resolve().parents[2]
ROWS = load_rows()
BY_ID = {r["id"]: r for r in ROWS}


def as_source(row: dict) -> dict:
    """The row at the allowable its handoff judged it at. ALLOWABLE-7075 (Gabriel 12-21) re-judges every 7075 row at the
    build's one value; the handoffs are history and keep theirs, so a handoff's margin is reproduced with this one."""
    return {**row, "allowable": row.get("source_allowable", row["allowable"])}


AS_SIZE_CASES = ["154 gr", "250 gr", "400 gr", "dry fire EA 300", "dry fire EA 1200"]


@lru_cache(maxsize=None)
def _json(rel: str) -> dict:
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _dowel_check() -> dict:
    sys.path.insert(0, str(REPO / "docs" / "trigger_mfg"))
    try:
        import block_geom  # noqa: PLC0415  (docs script, TRIG-MFG's own source of the dowel rows)
        return block_geom.dowel_check()
    finally:
        sys.path.remove(str(REPO / "docs" / "trigger_mfg"))


def _crown_pmax(res: dict, state: str) -> float:
    return float(res["states"][state]["contacts"]["metal"]["crown"]["conv"][-1]["p_max"])


# ---------------------------------------------------------------------------------------------------------
# Source pairs: (load, stress, relative rounding error of that stress) read from each row's source file.
# ---------------------------------------------------------------------------------------------------------
def source_pairs(row: dict) -> list[tuple[float, float, float]]:
    d = row["derive"]
    kind = d["kind"]
    src = row["source_file"]
    if kind == "fe_cases":
        j = _json(src)
        return [(c[d["load_field"]], c["vm_MPa"][d["region"]], 0.05 / c["vm_MPa"][d["region"]])
                for c in j["cases"].values()]
    if kind == "hand_rows":
        j = _json(src)
        out = []
        for r in j["rows"]:
            if r["part"] == d["part"] and r["check"] == d["check"]:
                L = j["loads"][r["case"]][d["load_key"]]
                out.append((L, r["value"], 0.05 / r["value"]))
                # the margin is printed to 0.01 from the unrounded value: often the finer handle on k
                out.append((L, r["allowable"] / r["margin"], 0.005 / r["margin"]))
        return out
    if kind == "notch_scaled":
        j = _json(src)
        out = []
        for key, v in j["summary"]["cases_scaled_from_E40"].items():
            case, rad, seat = key.split("|")
            # rear-stop direction only: the FE scales by the in-plane resultant, and at full draw the hook force
            # scaling reads 1.0 % high (checked as a bound in test_str16_notch_and_spacer)
            if rad == d["radius"] and seat == d["seat"] and "full_draw" not in case:
                out.append((j["loads"][case]["hook_N"], v["vm_notch_peak_MPa"], 0.05 / v["vm_notch_peak_MPa"]))
        return out
    if kind == "spacer":
        j = _json(src)
        s = j["summary"]["slider_spacer_r1_5"][d["seat"]]
        e40 = s["mean_pressure_E40_MPa"][-1]
        worst = s["mean_pressure_worst_MPa"]
        return [(j["loads"]["E40_rear_stop"]["hook_N"], e40, 0.05 / e40),
                (j["loads"][s["worst_case"]]["hook_N"], worst, 0.05 / worst)]
    if kind == "tn_final":
        j = _json(src)
        out = []
        for lvl in ("600", "517"):
            s1 = j["runs"][d["run"]]["stress"][lvl][d["region"]]["s1"]
            out.append((j["tolerance_N_ns"][lvl]["N_ns_model"], s1, 0.05 / s1 + 0.05 / j["tolerance_N_ns"][lvl]["N_ns_model"]))
        return out
    if kind == "hertz_chk1":
        j = _json(src)
        out = []
        for r in j["nominal"] + j["nominal_split"]:
            c = r["R9a"]["ns"]["flat_0.0mrad"]
            out.append((c["N"], c["p0_MPa"], 0.05 / c["p0_MPa"] + 0.5 * 0.05 / c["N"]))
        return out
    if kind == "dowel_check":
        dc = _dowel_check()
        return [(float(n), v[d["field"]], 0.05 / v[d["field"]]) for n, v in dc["loads"].items()]
    if kind == "dowel_check_seated":    # TWIN-LABELS: the same hand formulas on the dowel load of the seated contact FE
        c = _json(src)[d["case"]]
        half = c["fixed_end_N"][1]      # half model: the push up the pocket back, which only the dowel takes
        share, rel = 2 * half / c["N_st_N"], 0.005 / half
        return [(float(n) / share, v[d["field"]], 0.05 / v[d["field"]] + rel) for n, v in _dowel_check()["loads"].items()]
    if kind == "json_point":            # TWIN-HONEST: one solve, its stress and its load each at a key path of a file
        s, load = (_at(*d[k]) for k in ("stress", "load"))
        return [(load, s, 0.05 / s)]
    if kind == "rejudge_row":           # TWIN-HONEST: a row of the dry-fire design table (stress at its own solved load)
        (r,) = [x for x in _rejudge().ROWS if (x[0], x[1]) == (d["part"], d["spot"])]
        return [(r[5], r[3], 0.05 / r[3])]
    if kind == "rejudge_line":          # TWIN-HONEST: the design table's own function at the worst clamp of its band
        R = _rejudge()
        return [(t, max(getattr(R, d["fn"])(t, c) for c in R.CLAMP), 1e-6) for t in d["at"]]
    if kind == "py_line":               # CAD-RESYNC-LAST: a line through the source's own function at the ends of its range
        f = getattr(importlib.import_module(d["module"]), d["fn"])
        return [(t, f(*d["pre"], t, *d["post"]), 1e-6) for t in d["at"]]
    if kind == "free_tip_part":         # TWIN-HONEST: a row of the free-tip parts table (its u at the load, times its limit)
        from docs.ballistics.free_tip import parts  # noqa: PLC0415
        (u,) = [x[3] for x in parts.rows(1.0) if (x[0], x[1]) == (d["part"], d["spot"])]
        return [(d["at"], u(d["at"]) * parts.FAT_THREAD, 1e-6)]
    raise KeyError(kind)


def _rejudge():
    from docs.dryfire.rejudge import rejudge  # noqa: PLC0415  (stdlib only until its picture is drawn)
    return rejudge


def _at(rel: str, path: list):
    v = _json(rel)
    for k in path:
        v = v[k]
    return float(v)


def derive_k(row: dict) -> tuple[float, float]:
    """k and its relative uncertainty from the source, using the pair with the finest rounding."""
    kind = row["derive"]["kind"]
    if kind == "identity":
        return 1.0, 0.0
    if kind in ("cases_tn_latch", "cases_crown", "cases_json"):
        raise ValueError("cases rows have no k")
    if "offset" in row:                 # TWIN-HONEST: the line through the source's first and last pair
        (a, fa, _), *_mid, (b, fb, _) = source_pairs(row)
        assert row["n"] == 1.0 and row["offset"] == pytest.approx(fa - (fb - fa) / (b - a) * a, abs=1e-3)
        return (fb - fa) / (b - a), 1e-6
    n = float(row["n"])
    L, s, rel = min(source_pairs(row), key=lambda p: p[2])
    return s / L ** n, rel


def derive_cases(row: dict) -> dict[str, float]:
    d = row["derive"]
    if d["kind"] == "cases_tn_latch":
        j = _json(row["source_file"])
        out = {}
        for case, F in d["cases"].items():
            out[case] = max(r["rules"][d["rule"]][0] for r in j["latch_rows"] if r["F"] == F)
        return out
    if d["kind"] == "cases_crown":
        res = _json(row["source_file"])["results"]
        return {case: round(_crown_pmax(res[run], state), 1) for case, (run, state) in d["cases"].items()}
    if d["kind"] == "cases_json":     # TWIN-SEAR-1219: each case is the value at a key path of the source file
        out = {}
        for case, path in d["cases"].items():
            v = _json(row["source_file"])
            for k in path:
                v = v[k]
            out[case] = v
        return out
    raise KeyError(d["kind"])


# ---------------------------------------------------------------------------------------------------------
# Table structure
# ---------------------------------------------------------------------------------------------------------
REQUIRED = ["id", "part", "contract_parts", "cad_products", "check", "load", "mode", "stress_unit", "allowable",
            "allowable_basis", "material", "source_file", "source_key", "tag", "valid_for", "active", "derive", "note"]


@pytest.mark.parametrize("row", ROWS, ids=[r["id"] for r in ROWS])
def test_row_fields(row):
    for f in REQUIRED:
        assert f in row, f"{row['id']}: missing {f}"
    assert row["load"] in LOAD_NAMES, row["load"]
    assert (REPO / row["source_file"]).is_file(), row["source_file"]
    assert row["tag"] in ("hand", "simulated", "assumed") or row["tag"].startswith(("hand", "simulated", "assumed"))
    assert "validated" not in json.dumps(row).lower()
    if row["mode"] == "scaled":
        assert row["k"] > 0 and row["n"] in (0.5, 1.0)
    else:
        assert row["mode"] == "cases" and row["load"] == "design_case" and row["cases"]


def test_ids_unique_and_parts_known():
    ids = [r["id"] for r in ROWS]
    assert len(ids) == len(set(ids))
    contract = {"lever", "midarm", "carriage", "nut", "sear", "trigger", "cam_left", "cam_right", "limb_tip_left",
                "limb_tip_right", "limbs", "string", "bolt"}
    for r in ROWS:
        assert set(r["contract_parts"]) <= contract, r["id"]


# ---------------------------------------------------------------------------------------------------------
# k derived from the source (never typed twice)
# ---------------------------------------------------------------------------------------------------------
SCALED = [r for r in ROWS if r["mode"] == "scaled"]


@pytest.mark.parametrize("row", SCALED, ids=[r["id"] for r in SCALED])
def test_k_derived_from_source(row):
    k, rel = derive_k(row)
    assert abs(row["k"] / k - 1.0) <= rel + 1e-6, (row["id"], row["k"], k, rel)


CASES = [r for r in ROWS if r["mode"] == "cases"]


@pytest.mark.parametrize("row", CASES, ids=[r["id"] for r in CASES])
def test_cases_from_source(row):
    assert row["cases"] == derive_cases(row)


@pytest.mark.parametrize("row", SCALED, ids=[r["id"] for r in SCALED])
def test_every_source_pair_reproduced(row):
    """The row reproduces every (load, stress) pair its source holds, to the source's rounding."""
    if row["derive"]["kind"] == "identity":
        return
    k, rel = derive_k(row)
    for L, s, r in source_pairs(row):
        pred = row_value(row, {row["load"]: L})["stress"]
        assert abs(pred / s - 1.0) <= r + rel + 1e-6, (row["id"], L, s, pred)


# ---------------------------------------------------------------------------------------------------------
# AS-SIZE table 2: all five load cases, stress and margin to the printed precision
# ---------------------------------------------------------------------------------------------------------
def _as_size_table2() -> list[list[str]]:
    text = (REPO / "docs/handoffs/AS-SIZE.md").read_text(encoding="utf-8")
    sec = text.split("## 2. Table")[1].split("### 2.1")[0]
    rows = []
    for line in sec.splitlines():
        if line.startswith("|") and not line.startswith("|---") and "part, check" not in line:
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def _decimals(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


def _parse_cell(cell: str) -> tuple[str, str]:
    m = re.match(r"\**\s*([\d.]+)\s*/\s*([\d.]+)", cell)
    assert m, cell
    return m.group(1), m.group(2)


def _prints_as(value: float, printed: str, k_rel: float) -> bool:
    d = _decimals(printed)
    half = 0.5 * 10 ** (-d)
    return abs(value - float(printed)) <= half * (1 + 1e-9) + abs(value) * k_rel + 1e-9


def _printed_via_json(value: float, printed: str) -> bool:
    """AS-SIZE printed table 2 from hand_checks.json's 0.1-rounded values with Python's round (half to even):
    32.5 -> 32, 53.5 -> 54. Reproduce that chain."""
    return round(round(value, 1), _decimals(printed)) == float(printed)


AS_ROWS = [r for r in ROWS if "as_size_table2_row" in r]


def test_as_size_rows_cover_the_decided_table():
    """Every decided-configuration line of AS-SIZE table 2 has a row (rejected alternatives excluded)."""
    t2 = _as_size_table2()
    used = sorted(r["as_size_table2_row"] for r in AS_ROWS)
    skipped = {3, 12, 24, 25, 26}  # proposal lug, sintered sleeve, LimbClamp alternatives (not chosen)
    assert sorted(set(range(len(t2))) - skipped) == used
    assert len(t2) == 32


@pytest.mark.parametrize("row", AS_ROWS, ids=[r["id"] for r in AS_ROWS])
def test_as_size_table2_five_cases(row):
    t2 = _as_size_table2()
    line = t2[row["as_size_table2_row"]]
    assert row["as_size_table2_match"] in line[0], (row["id"], line[0])
    hc = _json("docs/as_size/hand_checks.json")["loads"]
    load_key = {"Tp_N": "Tp", "Ts_N": "Ts", "axle_N": "axle", "clamp_N": "clamp"}[row["load"]]
    row = as_source(row)
    k, rel = derive_k(row)
    # the allowable is the handoff's (table column 8)
    allow_cell = line[7].split("(")[0].replace("N", "").strip()
    assert float(allow_cell) == pytest.approx(row["allowable"], abs=0.5), (row["id"], allow_cell)
    for i, case in enumerate(AS_SIZE_CASES):
        s_txt, m_txt = _parse_cell(line[2 + i])
        res = row_value(row, {row["load"]: hc[case][load_key]})
        assert _prints_as(res["stress"], s_txt, rel) or _printed_via_json(res["stress"], s_txt), (row["id"], case, res["stress"], s_txt)
        assert _prints_as(res["margin"], m_txt, rel), (row["id"], case, res["margin"], m_txt)


def test_as_size_hand_rows_json_precision():
    """Hand rows also reproduce hand_checks.json's value (0.1) and margin (0.01) in every case."""
    for row in ROWS:
        if row["derive"]["kind"] != "hand_rows":
            continue
        row = as_source(row)
        d = row["derive"]
        j = _json(row["source_file"])
        k, rel = derive_k(row)
        n = 0
        for r in j["rows"]:
            if r["part"] == d["part"] and r["check"] == d["check"]:
                n += 1
                assert r["allowable"] == row["allowable"], row["id"]
                res = row_value(row, {row["load"]: j["loads"][r["case"]][d["load_key"]]})
                assert abs(res["stress"] - r["value"]) <= 0.05 + res["stress"] * rel + 1e-9, (row["id"], r["case"])
                assert abs(res["margin"] - r["margin"]) <= 0.005 + res["margin"] * rel + 1e-9, (row["id"], r["case"])
        assert n == 5, row["id"]


def test_cam_rows_are_the_saved_cams_own_solves():
    """CAD-RESYNC-LAST (replaces TWIN-REVIEW-FIX's cam of 12-13 as what the page shows; its rows stay as references, next test):
    the active cam FE rows are read from the solves of the cam saved 12-24, whose fields the twin shows; no row of an older cam
    is active, and each row is at or above both solves it could be read from (the shot's and the dry fire's)."""
    src = _json("docs/cad/CAD-RESYNC-LAST/effort_src.json")["cam"]
    fields = _json("data/fe_fields/manifest.d/CAD-RESYNC-LAST.json")["entries"]
    # the file also holds the limb clamps' field (tests/test_fe_bow.py checks it): the cam's own entries only, and both are there
    cam = [e for e in fields if e["part"] == "LeftCam#1" and e["case_group"] != "latched"]
    assert sorted(e["case_group"] for e in cam) == ["dry_fire", "shot_peak"]
    assert {e["fe_key"] for e in cam} <= {k for c in src.values() for k in c["fe_keys"]}
    act = [r for r in ROWS if r["part"] == "cams" and r["active"] and not r["id"].startswith("cam_bore_")]
    assert len(act) == 9 and all(r["source_file"] == "docs/cad/CAD-RESYNC-LAST/effort_src.json" for r in act)
    for r in act:
        region = r["derive"]["stress"][1][-1]
        top = max(row_value(x, {"Tp_N": c["Tp_N"], "Ts_N": c["Ts_N"]})["stress"] / c["MPa"][region]
                  for c in (src["shot"], src["neck" if r["load"] == "Tp_N" else "cable"])
                  for x in act if x["derive"]["stress"][1][-1] == region)
        assert top >= 1 - 1e-6, r["id"]
    neck, foot = BY_ID["cam_post_neck"], BY_ID["cam_cable_foot"]
    assert round(row_value(neck, {"Tp_N": 2630.0})["u"], 2) == 1.40 and round(row_value(foot, {"Ts_N": 5050.0})["u"], 2) == 1.31
    # SHOT-SWING, old -> new: 1.57 at 880 N -> 1.47 at 940 N (nine 190 gr shots in ten, the string's second swing counted)
    m = row_value(BY_ID["cam_post_neck_fatigue"], {"Tp_N": load_table()["design_case"]["shot"]["loads"]["Tp_N"]})["margin"]
    assert m == pytest.approx(1.47, abs=0.01) and m >= 1.3  # the cams' margin, ledger #26


def test_cam_roots_on_the_edited_cam():
    """TWIN-REVIEW-FIX (replaces CAD-A's R0.2 figures 410 / 1.23 and 388 / 1.30, which were the cam before Gabriel's
    12-13 edit): the two governing cam rows come from the solve the twin's cam FE field shows (FE-1212 trial 13, 154 gr
    shot, pass 1): H1 root 334.34 MPa at Ts 1404.0 N, post root 326.5 MPa at Tp 652.0 N. On AS-SIZE's hand-check loads:
    post root 340 / 1.35 and H1 boss root 312 / 1.47 at 154 gr, margins 2.05 / 3.40 and 2.22 / 3.53 at 250 / 400 gr,
    post root 430 MPa (margin 1.07) at the nominal dry fire EA 300 (yield 460 MPa, ALLOWABLE-7075; on 503 they were
    1.48, 1.61, 2.25 / 3.72, 2.43 / 3.86 and 1.17)."""
    src = _json("docs/twin_review/cam_effort_trial13.json")
    assert src["cases"]["shot_154gr_E35_p2_sized"]["fe_key"] == _json("docs/fe/fe1212/cam_twin_fields.json")["cases"][
        "shot_154gr_E35_p2_sized"]["fe_key"]
    hc = _json("docs/as_size/hand_checks.json")["loads"]
    post, boss = BY_ID["cam_post_root"], BY_ID["cam_h1_boss_root"]
    assert _prints_as(row_value(boss, {"Ts_N": 1403.9984819227923})["stress"], "334.34", 1.5e-4)
    assert _prints_as(row_value(post, {"Tp_N": 652.0011340348245})["stress"], "326.5", 1.5e-4)
    r = row_value(post, {"Tp_N": hc["154 gr"]["Tp"]})
    assert _prints_as(r["stress"], "340", 0) and _prints_as(r["margin"], "1.35", 0)
    assert _prints_as(row_value(post, {"Tp_N": hc["250 gr"]["Tp"]})["margin"], "2.05", 0)
    assert _prints_as(row_value(post, {"Tp_N": hc["400 gr"]["Tp"]})["margin"], "3.40", 0)
    r = row_value(post, {"Tp_N": hc["dry fire EA 300"]["Tp"]})
    assert _prints_as(r["stress"], "430", 0) and _prints_as(r["margin"], "1.07", 0)
    r = row_value(boss, {"Ts_N": hc["154 gr"]["Ts"]})
    assert _prints_as(r["stress"], "312", 0) and _prints_as(r["margin"], "1.47", 0)
    assert _prints_as(row_value(boss, {"Ts_N": hc["250 gr"]["Ts"]})["margin"], "2.22", 0)
    assert _prints_as(row_value(boss, {"Ts_N": hc["400 gr"]["Ts"]})["margin"], "3.53", 0)


# ---------------------------------------------------------------------------------------------------------
# The other handoffs' printed numbers
# ---------------------------------------------------------------------------------------------------------
def test_str16_notch_and_spacer():
    """STR-16: R1.5 notch 238.3 MPa worst case, SF 1.93 on 460 (2.11 on 503); E 40 peak 234.7. SliderSpacer 338.4 MPa,
    SF 1.359 (1.486)."""
    j = _json("docs/strings/plate_slider_notch_round_metrics.json")
    notch, spacer = BY_ID["slider_notch_r15"], BY_ID["slider_spacer_bearing"]
    worst = j["loads"]["overload_600_517_E35_rear_stop"]["hook_N"]
    r = row_value(notch, {"hook_N": worst})
    assert _prints_as(r["stress"], "238.3", 0) and _prints_as(r["margin"], "1.93", 0)
    assert _prints_as(row_value(notch, {"hook_N": j["loads"]["E40_rear_stop"]["hook_N"]})["stress"], "234.7", 0)
    for key, v in j["summary"]["safety_factors"]["7075-T6"].items():
        case, rad, seat = key.split("|")
        if rad == "r1.5" and seat == "no_sliding" and "full_draw" not in case:
            m = row_value(notch, {"hook_N": j["loads"][case]["hook_N"]})["margin"]
            assert abs(m - v["SF"]) <= 0.0005 + m * 3e-4, (key, m, v["SF"])
    # full draw: hook-force scaling is a 1.0 % conservative bound on STR-16's resultant scaling
    for key, v in j["summary"]["cases_scaled_from_E40"].items():
        case, rad, seat = key.split("|")
        if rad == "r1.5" and seat == "no_sliding" and "full_draw" in case:
            pred = row_value(notch, {"hook_N": j["loads"][case]["hook_N"]})["stress"]
            assert 0.0 <= pred / v["vm_notch_peak_MPa"] - 1.0 <= 0.011, (key, pred)
    r = row_value(spacer, {"hook_N": worst})
    sf = j["summary"]["slider_spacer_r1_5"]["channel_bottom"]["SF_bearing"]["7075-T6"]
    assert _prints_as(r["stress"], "338.4", 0) and abs(r["margin"] - sf) <= 0.0005 + 3e-4 * sf


def test_trig_nut_rows():
    """TRIG-NUT section 4: riser 776.5 / 669.1 at N_ns 1039.6 / 895.8; with tolerance (x1.022 / x1.018, as the
    handoff applied them) 793.6 / 681.1, margins 21 % / 10.8 %; blend 349.3 / 299.8, catch face 676.3 / 580.5,
    tip 346.8 / 297.6."""
    tn = _json("docs/trigger_nut/tn_final.json")
    lim = tn["limits"]["hardened tool steel 58-61 HRC"]
    assert "1000 MPa static at 600 N" in lim and "763.5 MPa at 517 N" in lim
    assert BY_ID["nut_riser_static"]["allowable"] == 1000.0
    assert all(BY_ID[i]["allowable"] == 763.5 for i in ("nut_riser_fatigue", "nut_blend", "nut_catch_face", "nut_tip"))
    N600, N517 = tn["tolerance_N_ns"]["600"]["N_ns_model"], tn["tolerance_N_ns"]["517"]["N_ns_model"]
    st, fa = BY_ID["nut_riser_static"], BY_ID["nut_riser_fatigue"]
    assert _prints_as(row_value(st, {"N_ns_N": N600})["stress"], "776.5", 0)
    assert _prints_as(row_value(fa, {"N_ns_N": N517})["stress"], "669.1", 0)
    r = row_value(st, {"N_ns_N": N600 * 1.022})
    assert _prints_as(r["stress"], "793.6", 0) and round(100 * (1 - r["u"])) == 21
    r = row_value(fa, {"N_ns_N": N517 * 1.018})
    assert _prints_as(r["stress"], "681.1", 0) and round(100 * (1 - r["u"]), 1) == 10.8
    # the tolerance N_ns of tn_final itself (x1.0182 unrounded) gives 681.3: 0.03 % above the handoff's print
    assert row_value(fa, {"N_ns_N": tn["tolerance_N_ns"]["517"]["N_ns_tolerance_max"]})["stress"] == pytest.approx(681.3, abs=0.06)
    for rid, s600, s517 in (("nut_blend", "349.3", "299.8"), ("nut_catch_face", "676.3", "580.5"), ("nut_tip", "346.8", "297.6")):
        rel = derive_k(BY_ID[rid])[1]  # the two FE loads are proportional to the source's rounding (0.1 MPa, 0.1 N)
        assert _prints_as(row_value(BY_ID[rid], {"N_ns_N": N600 * 1.022})["stress"], s600, rel), rid
        assert _prints_as(row_value(BY_ID[rid], {"N_ns_N": N517 * 1.018})["stress"], s517, rel), rid


def test_r9a_rows():
    """TRIG-CHK1 / TRIG-NUT: R9a Hertz at 0 mrad reproduces every chk1 frame; 1.3 mrad worst 2883 MPa at 600 N,
    margin 3.9 % on 3000; 2766 at 517 N."""
    h = BY_ID["r9a_nut_sear_0mrad"]
    chk1 = (REPO / "docs/handoffs/TRIG-CHK1.md").read_text(encoding="utf-8")
    assert "| R9a nose, **1.3 mrad** (TRIG-FIX §4 chain, worst case) | ≤ 3000 |" in chk1
    assert h["allowable"] == BY_ID["r9a_nut_sear_1p3mrad"]["allowable"] == 3000.0
    r = row_value(h, {"N_ns_N": 1039.6})
    assert abs(r["stress"] - 1994.2) <= 0.15
    t = BY_ID["r9a_nut_sear_1p3mrad"]
    r = row_value(t, {"design_case": "latch_600N"})
    assert _prints_as(r["stress"], "2883.0", 0) and round(100 * (1 - r["u"]), 1) == 3.9
    assert _prints_as(row_value(t, {"design_case": "latch_517N"})["stress"], "2765.6", 0)
    assert row_value(t, {"design_case": "full_draw_E35"})["stress"] is None
    assert row_value(t, {"N_ns_N": 900.0})["stress"] is None


def test_trig_mfg_dowel_rows():
    """TRIG-MFG: at full N_st 385.4 N, cheek shear-out 256.6 vs 290.4 (12 %; 3 % on the build's 265.4,
    ALLOWABLE-7075), cheek bearing 192.7 vs 250,
    dowel shear 245.4 vs 600, dowel bending 1226.8 vs 1500."""
    lim = _dowel_check()["limits"]
    expect = {"trigger_cheek_shear_out": ("256.6", lim["shear_7075"]), "trigger_cheek_bearing": ("192.7", lim["bearing"]),
              "release_dowel_shear": ("245.4", lim["pin_shear"]), "release_dowel_bending": ("1226.8", lim["pin_bending"])}
    for rid, (s, a) in expect.items():
        r = row_value(BY_ID[rid], {"N_st_N": 385.4})
        assert as_source(BY_ID[rid])["allowable"] == a
        assert _prints_as(r["stress"], s, 0), rid
    assert round(100 * (1 - row_value(BY_ID["trigger_cheek_shear_out"], {"N_st_N": 385.4})["u"])) == 3


def test_seated_dowel_rows():
    """TWIN-LABELS: the active dowel rows put TRIG-CHEEK-REJUDGE's 34 N (8 % of N_st 420.4 N, 600 N string) on the dowel;
    the whole-N_st rows stay as inactive references with the same allowables."""
    c = _json("docs/fe/trig_cheek/cheek_fe.json")["s_420.4_100_5"]
    on_dowel = 2 * c["fixed_end_N"][1]
    assert round(on_dowel) == 34 and c["N_st_N"] == 420.4
    for rid in ("trigger_cheek_bearing", "release_dowel_shear", "release_dowel_bending"):
        old, new = BY_ID[rid], BY_ID[rid + "_seated"]
        assert (old["active"], new["active"]) == (False, True) and new["allowable"] == old["allowable"]
        a, b = row_value(new, {"N_st_N": 420.4})["stress"], row_value(old, {"N_st_N": on_dowel})["stress"]
        assert a == pytest.approx(b, rel=1e-3), rid
    assert utilisation({"N_st_N": 420.4})["trigger"]["governing_row"] == "trigger_cheek_seated_fe"


def test_str08_crown_and_limb():
    """STR-08: crown 42.7 / 43.5 MPa (E 35), 65.8 worst; no allowable in the source, so no utilisation.
    Limb: 1.00 at 0.770 %; STR-08's 0.7340 % gives 0.953."""
    c = BY_ID["limb_root_crown_pressure"]
    assert c["allowable"] is None
    r = row_value(c, {"design_case": "rear_stop_E35"})
    assert r["stress"] == 43.5 and r["u"] is None
    assert row_value(c, {"design_case": "full_draw_E35"})["stress"] == 42.7
    assert row_value(c, {"design_case": "rear_stop_E40_cushion100"})["stress"] == 65.8
    limb = BY_ID["limb_strain"]
    preset = _json("data/presets/str03_pick_camD_30x5.json")["limits"]
    assert limb["allowable"] == preset["limb_strain_target"]["value"] == 0.77
    assert row_value(limb, {"limb_strain_pct": 0.770})["u"] == pytest.approx(1.00, abs=1e-12)
    assert round(row_value(limb, {"limb_strain_pct": 0.7340})["u"], 3) == 0.953


def test_strings_and_pass_through():
    """String rows use STR-SIZE's eye strengths, as DRYFIRE-SETTLE does (EFFORT-EYE-AXLE; AS-SIZE's 6000 and 7200 N before); pass-through rows keep the sims' own limits (pick preset)."""
    settle = {(r["part"], r["spot"]): r for r in _json("docs/dryfire/settle/parts.json")["rows"]}
    dry = load_table()["design_case"]["dry_fire"]["loads"]
    for rid, key, old in (("primary_string_eye", ("String", "at the cam post, on 3091 N"), 6000.0), ("cable_eye", ("Cable", "at the knob eye, on 4777 N"), 7200.0)):
        r = BY_ID[rid]
        assert (r["allowable"], r["source_allowable"], r["tag"]) == (settle[key]["limit"], old, "assumed"), rid
        assert f"{old:.0f} N" in r["allowable_basis"], rid  # the other estimate is named
        # STRING-SWING: the string is judged on its peak over 60 ms (3100 N, u 0.85 -> 1.00), settle's table stops after the first swing
        want = settle[key]["u"]["**settled 5050**"] if rid == "cable_eye" else round(_json("docs/dryfire/swing/load.json")["design_N"] / settle[key]["limit"], 2)
        assert round(row_value(r, dry)["u"], 2) == want >= settle[key]["u"]["**settled 5050**"], rid
    preset = _json("data/presets/str03_pick_camD_30x5.json")["limits"]
    assert BY_ID["carriage_flank"]["allowable"] == preset["w300_static_limit_MPa"]
    assert BY_ID["carriage_pin_bending"]["allowable"] == preset["pin_bending_limit_MPa"]
    assert BY_ID["rear_pin"]["allowable"] == preset["pin_bending_limit_MPa"]
    # TRIG-22 / CAD-C: rear pin 397 MPa at 600 N (margin 1.26), 243 MPa on the pick (2.06)
    assert round(row_value(BY_ID["rear_pin"], {"rear_pin_MPa": 397.0})["margin"], 2) == 1.26
    assert round(row_value(BY_ID["rear_pin"], {"rear_pin_MPa": 243.0})["margin"], 2) == 2.06


# ---------------------------------------------------------------------------------------------------------
# Function behaviour: missing load, governing row, no-model list
# ---------------------------------------------------------------------------------------------------------
def test_missing_load_gives_no_value_never_zero():
    for bad in ({}, {"Tp_N": None}, {"Tp_N": float("nan")}, {"Tp_N": "x"}):
        r = row_value(BY_ID["cam_post_root"], bad)
        assert r["stress"] is None and r["u"] is None and r["margin"] is None and r["reason"]
    out = utilisation({})
    assert out and all(p["u"] is None for p in out.values())
    assert all(r["stress"] is None for p in out.values() for r in p["rows"] if r["load"] != "design_case")
    # a zero load is a real value (zero stress), not a missing one
    assert row_value(BY_ID["cam_post_root"], {"Tp_N": 0.0})["stress"] == 0.0


def test_utilisation_governing_and_reference_rows():
    hc = _json("docs/as_size/hand_checks.json")["loads"]["dry fire EA 300"]
    # a dry fire: without the bolt shots' fatigue rows (TWIN-HONEST), as the twin's own answer
    out = utilisation({"Tp_N": hc["Tp"], "Ts_N": hc["Ts"], "axle_N": hc["axle"], "clamp_N": hc["clamp"]},
                      rows=[r for r in ROWS if not r.get("bolt_only")])
    cams = out["cams"]
    # CAD-RESYNC-LAST: the cam saved 12-24, at the string post neck; the cam of 12-13 read 429.9 / 460 at its post root
    want = 642.1 / 2630 * hc["Tp"] / 460
    assert cams["governing_row"] == "cam_post_neck" and cams["u"] == pytest.approx(want, abs=2e-3)
    # superseded rows (AS-SIZE's R0.25 cam, the cam of 12-13) are reported but never govern
    assert {r["id"] for r in cams["reference_rows"]} >= {"cam_post_root_r025", "cam_h1_boss_root_r025", "cam_post_root", "cam_window_corner"}
    # CAD-RESYNC-BOW: the chamfered Tensioner's rear corner (CAD-RESYNC-MOUNT: the pocket's corner, filled since); AS-SIZE's three hand
    # rows, the two slot-edge lines and the pocket's corner never govern
    # CAD-RESYNC-KNOB: with the flush-screw knob the edge of its hole governs, squeezed by the screw (the rear corner before)
    assert out["tensioner"]["governing_row"] == "tensioner_hole_edge" and len(out["tensioner"]["reference_rows"]) == 6
    # only some loads given: the other parts get no value
    out = utilisation({"N_ns_N": 895.8})
    assert out["nut"]["governing_row"] == "nut_riser_fatigue" and out["cams"]["u"] is None


def test_parts_without_model():
    grey = parts_without_model()
    names = " | ".join(g["part"].lower() for g in grey)
    for must in ("midarm", "lever", "slotted body plates", "riser", "limb pocket", "boltguide", "bolt"):
        assert must in names, must
    assert "tensioner" not in names  # TWIN-HONEST: it has rows, as the riser halves do
    grey_products = [p for g in grey for p in g["cad_products"]]
    assert not any(re.search(p, n) for p in grey_products for n in ("Tensioner", "RiserLeft", "RiserRight"))
    assert all(g["reason"] for g in grey)
    # with the CAD's product list, every product is either coloured by an active row or listed grey
    pm = _json("px2_twin/web/3d/twin/partmap_px2_2026-11-15.json")
    products = set()
    for grp in ("parts", "limbs", "string", "static", "unassigned"):
        blob = json.dumps(pm[grp])
        products |= set(re.sub(r"#\d+$", "", n) for n in re.findall(r'"([^"#]+#\d+)"', blob))
    grey = parts_without_model(sorted(products))
    covered_grey = {p for g in grey for p in g["matched_products"]}
    active = [p for r in ROWS if r["active"] for p in r["cad_products"]]
    for p in products:
        assert p in covered_grey or any(re.search(a, p) for a in active), p
    midarm = next(g for g in grey if g["part"].startswith("Midarm"))
    assert "PlateMidarmV2" in midarm["matched_products"]
    assert next(g for g in grey if g["part"].startswith("BoltGuide"))["matched_products"] == ["BoltGuide"]


def test_table_has_no_threshold_of_its_own():
    """Every allowable is one of the handoffs' (listed), nothing invented; 7075-T6 has the build's one value (460 yield,
    265.42 shear, 338 fatigue at 25 000 cycles, 768 line contact; px2_twin/core/allowables.py)."""
    allowed = {460.0, 265.42, 338.0, 768.0, 276.0, 159.252, 200.0, 620.4, 1300.0, 542.38, 940.0, 840.0, 0.77,
               4777.0, 3091.0,  # EFFORT-EYE-AXLE: N, STR-SIZE's knob eye and cam post eye, assumed (docs/dryfire/settle/parts.json; were 7200 and 6000)
               60.0, 500.0, 1000.0, 763.5, 3000.0, 250.0, 600.0, 1500.0,
               0.4, 0.6,   # TWIN-SEAR-1219: SEAR-CAD's 98A strain caps
               1100.0,  # TWIN-HONEST: 12.9 screw yield, the dry-fire design table's own limit (docs/dryfire/rejudge/rejudge.py GRADES)
               1080.0,  # CAD-RESYNC-MOUNT: 12.9 yield of the M8 shoulder screw as MOUNT-TAKEUP and KNOB-EDGE judge it (docs/dryfire/parts/tens.py), 20 under the 12.9 value above
               256.0,   # TWIN-HONEST: rolled 12.9 thread, amplitude at 25 000 cycles (docs/ballistics/free_tip/parts.py FAT_THREAD)
               951.6,   # HSS-FATIGUE: sourced HSS backer fatigue allowable, R 0 25k (docs/hss_fatigue/allowable.json)
               1950.0,  # TWIN-TRUTH-FIX: N, static rating C0 of the Koyo HK0608 (docs/reviews/CAM_BEARING_2026-12-14.md, his choice, ledger #27)
               3150.0,  # AXLE-BEND: ASP23 bend yield at 62 HRC, cam axle steel approved by Gabriel 12-23 (docs/axle_bend/SOURCES.md)
               None}
    for r in ROWS:
        a = r["allowable"] if r["allowable"] is None else round(r["allowable"], 3)
        assert a in allowed, (r["id"], a)
    assert set(load_table()["loads"]) >= {"Tp_N", "Ts_N", "axle_N", "clamp_N", "limb_strain_pct", "hook_N",
                                          "nut_string_N", "N_ns_N", "N_st_N", "midarm_N", "hand_N"}


# ---------------------------------------------------------------------------------------------------------
# TWIN-HONEST: the page's rows against the design tables
# ---------------------------------------------------------------------------------------------------------
# CAD-RESYNC-LAST: the design table is docs/cad/CAD-RESYNC-LAST/effort_src.json "table", compiled from SHOT-CORD's (shot) and
# DRYFIRE-SETTLE's (dry fire) part tables on the shapes saved 12-23 and 12-24. Before: docs/dryfire/rejudge/results.json, the
# shapes of 12-22 at 2519 and 3585 N of cable. The two bounds (0.5 % under, 3 % over) are unchanged.
# CAD-RESYNC-MOUNT: the new cable mount and the 7075 rear holders have their own table, docs/cad/CAD-RESYNC-MOUNT/effort_src.json, at the same loads.
DESIGN_PARTS = ("cams", "tensioner", "cable_anchor", "knob_screw", "limb_tips", "riser", "axle_pin", "string", "rear_holder")


def _design_table():
    # CAD-RESYNC-BOW: the one-piece clamp, the axle in it and the chamfered tensioner, docs/cad/CAD-RESYNC-BOW/effort_src.json, same loads
    last, mount, bow = (_json(f"docs/cad/CAD-RESYNC-{n}/effort_src.json") for n in ("LAST", "MOUNT", "BOW"))
    t = {**last["table"], **mount["table"], **bow["table"]}
    # POST-SWING: riser and rear holder in a dry fire, at the push the limbs' root gives instead of the limb end's load; never under the tables before it
    for p, new in _json("docs/dryfire/swing/posts/effort_src.json")["table"].items():
        assert set(new) == {"dry_fire"} and new["dry_fire"] >= t[p]["dry_fire"], p
        t[p] = {**t[p], **new}
    # SHOT-RING: the same two parts in a shot, at the push of the limbs' root; never under the tables before it
    for p, new in _json("docs/ballistics/shot_ring/effort_src.json")["table"].items():
        assert set(new) == {"shot"} and new["shot"] >= t[p]["shot"], p
        t[p] = {**t[p], **new}
    # CAD-RESYNC-RISER: the shapes saved 12-30 (riser's window corner R3 -> R6, the Tensioner's low edge) replace the ones the tables above judged, so these go down
    for p, new in _json("docs/cad/CAD-RESYNC-RISER/effort_src.json")["table"].items():
        t[p] = {**t[p], **new}
    # CAD-RESYNC-KNOB: the flush-screw knob of 2026-12-31, its M6 x 10 screw and the bar with its hole replace the three parts of the shoulder-screw mount
    for p, new in _json("docs/cad/CAD-RESYNC-KNOB/effort_src.json")["table"].items():
        t[p] = {**t[p], **new}
    # CAD-RESYNC-REAR: the riser and the rear limb holder saved 2027-01-01 (sunk low heads, face 1.0 further out) replace the two shapes judged above
    for p, new in _json("docs/cad/CAD-RESYNC-REAR/effort_src.json")["table"].items():
        t[p] = {**t[p], **new}
    # CAD-RESYNC-BAR: the lighter cable bar saved 2027-01-02, and the knob's screw as that bar loads it
    for p, new in _json("docs/cad/CAD-RESYNC-BAR/effort_src.json")["table"].items():
        t[p] = {**t[p], **new}
    return t


@pytest.mark.parametrize("case", ["shot", "dry_fire"])
@pytest.mark.parametrize("part", DESIGN_PARTS)
def test_rows_are_not_below_the_design_table(part, case):
    """At the design table's own loads, each part's u on the page's rows is the table's worst spot: never lower
    (0.5 % for the table's rounding), and at most 3 % higher (a line taken on the safe side)."""
    j = _json("docs/cad/CAD-RESYNC-LAST/effort_src.json")
    L = j["loads_N"][case]
    loads = {"Tp_N": L["Tp"], "Ts_N": L["Ts"], "axle_N": L["pin"], "clamp_N": L["clamp"]}
    rows = [r for r in ROWS if case == "shot" or not r.get("bolt_only")]
    table = _design_table()[part][case]
    got = utilisation(loads, rows=rows)[part]["u"]
    assert got >= table * 0.995, (part, case, got, table)
    assert got <= table * 1.03, (part, case, got, table)


def test_the_design_table_is_the_two_studies_own():
    """effort_src.json's table against the files it quotes: nobody can lower a number there without the study moving."""
    t = _design_table()
    settle = _json("docs/dryfire/settle/parts.json")["rows"]
    cord = _json("docs/ballistics/cord/parts.json")["rows"]
    dry = {"string": "Cable"}
    for p, n in dry.items():
        assert t[p]["dry_fire"] >= max(r["u"]["**settled 5050**"] for r in settle if r["part"] == n) - 0.0051, p
    for p, n in (("string", "Cable"),):
        assert t[p]["shot"] >= max(r["u_set"] for r in cord if re.fullmatch(n + "( cap)?", r["part"])) - 0.0051, p  # their two decimals
    assert t["cams"]["dry_fire"] >= max(r["u"]["**settled 5050**"] for r in settle if r["part"].startswith("Cam, "))
    # CAD-RESYNC-MOUNT: the new mount and the slipping holder joint against their own studies (the two studies above judged the old parts)
    # CAD-RESYNC-BOW, the same way: the chamfered tensioner, the one-piece clamp (its dent's edge in a dry fire) and the axle with its play in it
    # CAD-RESYNC-RISER, the same way: the Tensioner of 12-30, and the riser with its R6 corner against RISER-CORNER-CAD's own reading of 30 dry fires and SHOT-RING's of 30 shots
    # (the two studies above judged the R3 corner)
    # CAD-RESYNC-KNOB, the same way: bar, knob and screw against KNOB-B-CHECK's contact solves at 5050 N, both knob sizes on both meshes (the Tensioner's own study before was TENSIONER-EDGE-CAD's)
    knob_b = [_json("docs/dryfire/knob_b/results.json")[k]["spots_MPa"] for k in ("P", "P_fine", "P_big", "P_big_fine")]
    u6, corners = _json("docs/cad/RISER-CORNER-CAD/fe.json")["u"], ("window corner by the body", "neighbour window's corner")
    assert t["riser"]["dry_fire"] >= max(u6["R6 a"][c]["nine_in_ten"][1] for c in corners) - 0.0016  # one solve at the nine-in-ten pushes (308.9 MPa) beside nine in ten of 30 runs' stresses (309.4)
    still, clamp_N = _json("docs/ballistics/shot_ring/root.json")["riser"]["190stiff, still"], _json("docs/ballistics/shot_ring/effort_src.json")["riser"]["shot_clamp_N"]
    assert t["riser"]["shot"] >= max(still[f"{c}, R6, mesh a"]["peak_MPa"]["p90"] for c in corners) / 338 * 1720.0 / clamp_N - 0.0006
    clamp, play = _json("docs/cad/BOW-EDITS-CAD/clamp_fe.json"), _json("docs/axle_play/results.json")["cases"]
    dent = clamp["dry:2.0"]["corner_read_apart_from_the_pressed_patch"]["inside the metal beside the pressed patch, compression leading"]
    assert t["limb_tips"]["dry_fire"] >= dent["vm_MPa"] / 460 - 0.0006
    assert t["limb_tips"]["shot"] >= clamp["shot:2.0"]["spots"]["floor of the bore"]["tension_MPa"] / 338 - 0.0006
    for c, case, limit, pin in (("shot", "190 gr shot", 951.6, 2020.0), ("dry_fire", "dry fire", 3150.0, 4750.0)):
        a = play["axle 26.3|one-piece clamp, loads axle_bend|opened 0.10|mu 0.0|" + case]
        assert t["axle_pin"][c] >= a["sigma_peak_MPa"] / a["F_peak_N"] * pin / limit - 0.0006
    solved = _json("docs/cad/CAD-RESYNC-KNOB/knob_solve.json")["shot"]["spots_MPa"]                  # the design shot's own solve, read on yield: a floor under the fatigue values
    for p, spots, limit in (("tensioner", ("arm round the knob",), 460), ("cable_anchor", ("knob",), 460), ("knob_screw", ("screw",), 940)):
        assert t[p]["dry_fire"] >= max(q[k][0][0] for q in knob_b for k in spots) / limit - 0.0006, p
        assert t[p]["shot"] >= max(solved[k][0][0] for k in spots) / limit - 0.0006, p
    assert t["tensioner"]["dry_fire"] >= max(q["rear corner, top"][0] for q in knob_b) / 460 - 0.0006
    # CAD-RESYNC-BAR, the same way: the bar saved 2027-01-02 against TENS-TOPO's own solves of it (the hole's edge as the saved part has it, ringing and 30 shots on two meshes) and the contact solves of the saved part
    topo, mine = _json("docs/tens_topo/judge.json"), {n: _json(f"docs/cad/CAD-RESYNC-BAR/bar_contact_{n}.json") for n in ("dry", "shot")}
    edge = [v["whole_mouth"][0] for k, v in topo["tip"].items() if k.startswith("bridge~r6h2.5@")]
    ring = [v[c]["u"] for m in ("final", "final_fine") for c in ("corner, low", "corner, top") for k, v in topo["ring"][m].items() if k.startswith("2 %") and "x0.97" not in k and "x1.03" not in k]
    shots = [v["u_at_1520_N"] for m in ("final", "final_fine") for v in topo["shot"][m]["the bar"].values() if isinstance(v, dict)]
    assert len(edge) == 3 and len(ring) >= 12 and shots
    assert t["tensioner"]["dry_fire"] >= max(*(e / 460 for e in edge), *ring, mine["dry"]["places"]["round the knob"][0][0] / 460) - 0.0006
    assert t["tensioner"]["shot"] >= max(*shots, mine["shot"]["places"]["round the knob"][0][0] / 460) - 0.0006
    assert t["knob_screw"]["dry_fire"] >= mine["dry"]["screw_all"][0][0] / 940 - 0.0006 and t["knob_screw"]["shot"] >= mine["shot"]["screw_all"][0][0] / 940 - 0.0006
    # CAD-RESYNC-REAR, the same way: the holder saved 2027-01-01 against its own solves (CAD-RESYNC-MOUNT's holder_import.json judged the one before), the shot on both of SCREW-HEADS' meshes
    pin = _json("docs/cad/CAD-RESYNC-REAR/holder_import.json")["states"]["dry"]["peak_MPa"]        # read from the solve's own result file
    assert t["rear_holder"]["dry_fire"] >= pin / 460 - 0.0006
    assert t["rear_holder"]["shot"] >= max(_json("docs/screws/rear_flush.json")[f"shotnow:2600:{m}:low1"]["shots_25000"]["u"] for m in ("60LR20", "100LR30")) - 0.0006


def test_fatigue_row_per_shot_loaded_7075_part_at_the_design_case():
    """At least one active 338 MPa row per shot-loaded 7075 part, driven by a shot load; at the design case the part's u is its
    worse of yield and fatigue: cam 0.68, knob 0.71, Tensioner 0.67, limb clamp 0.66, riser 0.38, rear holder 0.67 (simulated).
    CAD-RESYNC-BAR, old -> new, the lighter cable bar (TENS-BAR-CAD, 2027-01-02): Tensioner 0.63 -> 0.67 in the shot, 0.78 -> 0.91 in a dry fire (accepted by Gabriel 2 January 2027), knob's screw 0.57 -> 0.84 in a dry fire.
    CAD-RESYNC-REAR, old -> new, the rear holder with sunk low heads (2027-01-01): 0.73 -> 0.67 in the shot, 0.66 -> 0.57 in a dry fire.
    CAD-RESYNC-KNOB, old -> new, the flush-screw knob for the shoulder screw: knob 0.56 -> 0.71, Tensioner 0.44 -> 0.63 in the shot; dry fire: knob 0.63 -> 0.80,
    Tensioner 0.78 -> 0.78 (its hole's edge, the rear corner before), screw 0.60 -> 0.57.
    CAD-RESYNC-RISER, old -> new, the window corner R3 -> R6 in his CAD: riser 0.48 -> 0.38 in the shot, 0.91 -> 0.67 in a dry fire.
    SHOT-RING, old -> new, shot judged at the push of the limbs' root, 1.10 times the limb end's: riser 0.47 -> 0.48, rear holder 0.66 -> 0.73.
    SHOT-SWING, old -> new: cam 0.64 -> 0.68, string 880 -> 940 N; dry fire, limb end 3920 -> 4080 N: rear holder 0.58 -> 0.60, riser 0.78 -> 0.81.
    POST-SWING, old -> new, dry fire judged at the push of the limbs' root, 4380 N, not the limb end's 4080: rear holder 0.60 -> 0.66, riser 0.81 -> 0.91 (0.68 and 0.92 at 4442 N before the audit's repair).
    CAD-RESYNC-BOW, old -> new: rear holder 0.65 -> 0.66 (BOW-FINER-CHECKS, finer mesh), limb clamp 0.70 -> 0.66 (in one piece, its caps gone). CAD-RESYNC-MOUNT, old -> new: knob 0.78 -> 0.56 and Tensioner 0.56 -> 0.44 (the new mount), rear holder new. CAD-RESYNC-LAST,
    old -> new: cam 0.99 -> 0.64 (the stronger cam, at 10 % more cable load), 0.78 -> 0.78, 0.51 -> 0.56, 0.50 -> 0.70 (the cap's
    bore mouth, not judged before), 0.40 -> 0.47; cable 1376 -> 1520 N in the shot, 3585 -> 5050 N in the dry fire."""
    from px2_twin.twin.effort_timeline import design_case
    fat = {}
    for r in ROWS:
        if r["active"] and r.get("bolt_only") and r["material"].startswith("7075"):
            fat.setdefault(r["part"], []).append(r)
    assert set(fat) == {"cams", "tensioner", "limb_tips", "riser", "cable_anchor", "rear_holder"}
    shot_7075 = {r["part"] for r in ROWS if r["active"] and r["material"].startswith("7075")
                 and r["load"] in ("Tp_N", "Ts_N", "axle_N", "clamp_N")}
    assert shot_7075 == set(fat)
    assert all(r["allowable"] == 338.0 for v in fat.values() for r in v)
    dc = design_case()
    s = dc["shot"]["parts"]
    assert {p: round(s[p]["u"], 2) for p in fat} == {"cams": 0.68, "cable_anchor": 0.71, "tensioner": 0.67, "limb_tips": 0.66,
                                                      "riser": 0.38, "rear_holder": 0.67}
    assert s["cams"]["u"] == pytest.approx(_json("docs/cad/CAM-FLOW-CAD/fe.json")["cf1_neck_mid"]["peaks"][0]["vm_MPa"] / 2630
                                           * dc["shot"]["loads"]["Tp_N"] / 338, abs=0.001)  # the solve itself; linear
    for p in fat:
        if p != "tensioner":
            assert s[p]["row"] in {r["id"] for r in fat[p]}, p  # fatigue is the worse one for each of them
    # CAD-RESYNC-KNOB: but the Tensioner, whose knob hole is squeezed all the time by the countersunk screw: yield (0.67; 0.63 on the bar before CAD-RESYNC-BAR) is worse than fatigue (0.58)
    # KNOB-B-MESH, old -> new, the arm's ringing counted: 0.52 -> 0.58
    assert s["tensioner"]["row"] == "tensioner_hole_edge"
    fatigue = {r["id"]: row_value(r, dc["shot"]["loads"])["u"] for r in fat["tensioner"]}
    assert round(max(fatigue.values()), 2) == 0.58 and max(fatigue, key=fatigue.get) == "tensioner_hole_edge_fatigue"
    d = dc["dry_fire"]["parts"]
    # cams 1.40 -> 1.65: the string's peak over 60 ms, 2630 -> 3100 N (STRING-SWING); the others, old -> new: 1.03 -> 1.33 (the upper band; 1.07 with the rope's wrap pressure), 1.44 -> 1.93
    # CAD-RESYNC-MOUNT, the new mount: knob 1.33 -> 0.65, screw 1.93 -> 0.71, Tensioner 1.28 -> 0.85
    assert round(d["cams"]["u"], 2) == 1.65 and round(d["cable_anchor"]["u"], 2) == 0.8 and round(d["knob_screw"]["u"], 2) == 0.84
    # CAD-RESYNC-BOW, BOW-FINER-CHECKS' finer meshes: knob 0.65 -> 0.63 (rope groove), its screw 0.71 -> 0.60
    # CAD-RESYNC-BOW: Tensioner 0.85 -> 0.78 (its rear corner, the pocket is filled)
    # CAD-RESYNC-KNOB, KNOB-B-CHECK's contact solves: knob 0.63 -> 0.80 (the largest knob's thread), screw 0.60 -> 0.57, Tensioner 0.78 -> 0.78 (its knob hole's edge)
    # CAD-RESYNC-BAR, old -> new, the lighter bar: Tensioner 0.78 -> 0.91 (its knob hole's edge, accepted by Gabriel), the knob's screw 0.57 -> 0.84 (worst node at the corner under its head; the new bar bends it more)
    assert round(d["tensioner"]["u"], 2) == 0.91 and round(d["rear_holder"]["u"], 2) == 0.57 and round(d["riser"]["u"], 2) == 0.67
    assert not any(BY_ID[v["row"]].get("bolt_only") for v in d.values() if v["row"] in BY_ID)


def test_knob_screw_fatigue_is_the_parts_table():
    """The knob screw's fatigue rows, under the page's worse-of-both rule for a bolt, silent in a dry fire, no 7075 limit
    borrowed. CAD-RESYNC-LAST: the page shows SHOT-CORD's reading of the contact solves with the screw loose (u 0.65 at 1520 N);
    the hand upper bound it replaces (0.91 at 1416 N, 0.97 at 1520 N) stays as a reference row. CAD-RESYNC-MOUNT: both were the M6 screw's
    and are reference rows now. CAD-RESYNC-KNOB: the M8 shoulder screw has left the bow with its rows (swing u 0.08, steady core 0.47); the page's are the M6 x 10 countersunk
    screw's, swing u 0.17, and its steady core stress (0.60) is the worse one. CAD-RESYNC-BAR, old -> new, the lighter bar: swing 0.12 -> 0.17, steady core 0.53 -> 0.60. KNOB-B-MESH, old -> new: swing 0.36 (highest node of the glued core) -> 0.12 (nominal stress,
    as the limit is meant, ringing counted)."""
    from px2_twin.twin.effort_timeline import answers, design_case
    r = BY_ID["knob_screw_fatigue"]
    assert r["tag"].startswith("assumed (hand, upper bound") and answers(r, dry=False) and not answers(r, dry=True)
    assert [round(row_value(r, {"Ts_N": t})["u"], 2) for t in (1415.7, 1290.0)] == [0.91, 0.83]
    c = BY_ID["knob_screw_fatigue_contact"]
    assert {x["id"] for x in ROWS if x.get("bolt_only") and not x["material"].startswith("7075")} == {r["id"], c["id"], "knob_screw_b_fatigue", "axle_pin_limbs_fatigue"}
    m6 = BY_ID["knob_screw_b_fatigue"]
    assert (r["active"], c["active"], m6["active"]) == (False, False, True) and m6["allowable"] == c["allowable"] == r["allowable"]
    assert not any("m8" in x["id"] or "^M8x12 Shoulder$" in x["cad_products"] for x in ROWS if x["active"])
    assert answers(c, dry=False) and not answers(c, dry=True)
    assert round(row_value(c, {"Ts_N": 1520.0})["u"], 2) == 0.65 and round(row_value(r, {"Ts_N": 1520.0})["u"], 2) == 0.97
    dc = design_case()
    assert answers(m6, dry=False) and not answers(m6, dry=True) and round(row_value(m6, {"Ts_N": 1520.0})["u"], 2) == 0.17
    # the squeezed core on yield is the worse of the two in a shot too
    assert {dc[k]["parts"]["knob_screw"]["row"] for k in ("shot", "dry_fire")} == {"knob_screw_b_core"}


def test_axle_fatigue_row_is_the_shot_table():
    """EFFORT-EYE-AXLE: the cam axle in the design shot is judged on bending over 25 000 shots, on the sourced high-speed steel limit;
    a dry fire stays on yield. CAD-RESYNC-BOW, old -> new: AXLE-PLAY's solves with the axle's play in the one-piece clamp, shot 0.62 -> 0.71
    (the older model held the axle without play), dry fire 0.56 -> 0.55."""
    from px2_twin.twin.effort_timeline import answers, design_case
    r = BY_ID["axle_pin_limbs_fatigue"]
    assert r["allowable"] == _json("docs/hss_fatigue/allowable.json")["allowable_R0_MPa"] and not answers(r, dry=True)
    (cord,) = [x for x in _json("docs/ballistics/cord/parts.json")["rows"] if x["part"] == "Cam axle, ASP23"]
    u = _design_table()["axle_pin"]["shot"]
    dc = design_case()
    s, d = (dc[c]["parts"]["axle_pin"] for c in ("shot", "dry_fire"))
    assert (s["row"], round(s["u"], 2), cord["limit"]) == (r["id"], round(u, 2), r["allowable"]) and u >= cord["u_set"]
    assert (d["row"], round(d["u"], 2)) == ("axle_pin_limbs", 0.55)
    # the model's own run at 10 % more load: the line is not under it
    more = _json("docs/axle_bend/results.json")["variations"]["load +10 %"]["190 gr shot"]
    assert row_value(r, {"axle_N": 1.1 * 1814.5})["stress"] >= more["sigma_peak_MPa"]


def test_the_cam_turns_on_its_needle_bearing_and_the_knob_on_its_m6x20():
    """TWIN-TRUTH-FIX: the page judges the bearing the CAD holds, in a shot and a dry fire, on the maker's rating; the bronze
    sleeve and the M6x16 10.9 screw the bow doesn't have only stay as reference rows."""
    from px2_twin.twin.effort_timeline import design_case
    r = BY_ID["cam_needle_bearing"]
    line = next(x for x in (REPO / r["source_file"]).read_text(encoding="utf-8").splitlines() if x.startswith("| **Koyo (JTEKT) HK0608**"))
    assert float(re.search(r"\*\*([\d.]+) / ", line).group(1)) * 1000 == r["allowable"]
    nodes = _json("px2_twin/web/3d/twin/partmap_px2_2027-01-02.json")
    assert '"HK0608#1"' in json.dumps(nodes) and any(re.search(p, "HK0608") for p in r["cad_products"])
    dc = design_case()
    got = {c: dc[c]["parts"]["cam_bearing"] for c in ("shot", "dry_fire")}
    assert {v["row"] for v in got.values()} == {r["id"]}
    assert got["shot"]["u"] == pytest.approx(2020 / 1950, abs=1e-3) and got["dry_fire"]["u"] == pytest.approx(4750 / 1950, abs=1e-3)
    # over 1 in the shot since SHOT-CORD's 313 kN cord (0.90 before): ledger #27 is a guideline he closed 12-20, not a limit
    assert not any(BY_ID[i]["active"] for i in ("cam_sleeve_bearing", "m6_screw_shear", "m6_screw_no_preload"))
    assert not any(x["active"] and re.search(r"bronze|M6 ?x ?16\b", x["material"] + x["check"]) for x in ROWS)


def test_design_case_loads_are_the_design_tables():
    """CAD-RESYNC-LAST: SHOT-CORD's set (was shot_load.json: 626.7 / 1376.1 / 1763.5 / 1488.3 N) and DRYFIRE-SETTLE's design run,
    rounded as its handoff does (was rejudge's 313 kN: 1767.7 / 3584.8 / 4675.9 / 3870.8 N); the string from STRING-SWING's 60 ms runs,
    2630 -> 3100 N, never under the first swing's peak. SHOT-SWING's crowds, every swing: the shot's string 880 -> 940 N, the dry fire's
    limb end 3920 -> 4080 N, neither under the older studies' value."""
    dc = load_table()["design_case"]
    peak = _json("docs/dryfire/settle/runs.json")["real, cam t5, flat loss 0.05"]["peak"]
    string = _json("docs/dryfire/swing/load.json")["design_N"]
    assert string >= max(peak["Tp_cam"])
    crowd = _json("docs/dryfire/swing/shot/load.json")["design"]
    settled = {"Tp": string, "Ts": max(peak["Ts_knob"]), "pin": max(peak["axle"]), "clamp": crowd["dry_limb_end_N"]}
    cord = _json("docs/ballistics/cord/loads.json")["set"]
    assert crowd["shot_string_N"] >= cord["Tp"] and crowd["dry_limb_end_N"] >= max(peak["limb_end"])
    shot = cord | {"Tp": crowd["shot_string_N"]}
    for case, src, tol in (("shot", shot, 0.051), ("dry_fire", settled, 5.0)):
        for load, k in (("Tp_N", "Tp"), ("Ts_N", "Ts"), ("axle_N", "pin"), ("clamp_N", "clamp")):
            assert dc[case]["loads"][load] == pytest.approx(src[k], abs=tol), (case, load)


def test_lip_and_screw_lines_cover_the_settled_dry_fire():
    """CAD-RESYNC-LAST: today's lip and screw lines reach the stiff end of the dry-fire band (5350 N; the old ones stopped at
    3550 N) and are never more than 0.1 % under their source on the way."""
    for rid, lo in (("cableknob_lip_dg", 1300), ("knob_screw_bending_t6", 1300), ("cableknob_lip_dg_fatigue", 1000)):
        d = BY_ID[rid]["derive"]
        f = getattr(importlib.import_module(d["module"]), d["fn"])
        for t in range(lo, 5351, 50):
            true, got = f(*d["pre"], t, *d["post"]), row_value(BY_ID[rid], {"Ts_N": t})["stress"]
            assert true * 0.999 <= got <= true * 1.01, (rid, t, got, true)


def test_every_typed_row_names_its_cad_file():
    """CAD-RESYNC-LAST: a row cannot go stale silently. Every active typed row of both tables has its part file and hash in
    geometry.json (cad_stale compares them with his CAD), or says why it has none; and no entry outlives its row."""
    from px2_twin.effort import load_hand_rows
    g = _json("px2_twin/effort/geometry.json")["rows"]
    typed = {r["id"] for r in ROWS + load_hand_rows() if r["active"] and r["derive"]["kind"] != "identity"}
    assert set(g) == typed
    for rid, e in g.items():
        assert e["basis"] and (e["parts"] or "no CAD file" in e["basis"]), rid
        assert all(p["cad"].endswith(".SLDPRT") and len(p["sha256"]) == 64 for p in e["parts"]), rid


def test_lip_rows_cover_the_load_range_on_the_safe_side():
    """The two lip lines of the knob before DRYFIRE-GAINS (reference rows since CAD-RESYNC-LAST) are the source's own function on their segments, and the page's worse one is never more than
    0.1 % under it between a normal shot and the stiffest real cord."""
    R = _rejudge()
    a, b = BY_ID["cableknob_lip_fatigue"], BY_ID["cableknob_lip"]
    for t in range(1340, 3600, 10):
        true = max(R.lip(t, c) for c in R.CLAMP)
        best = max(row_value(r, {"Ts_N": t})["stress"] for r in (a, b))
        assert best >= true * 0.999, (t, best, true)
        if t >= 2140:
            assert row_value(b, {"Ts_N": t})["stress"] == pytest.approx(true, rel=1e-3)
