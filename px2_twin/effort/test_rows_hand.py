"""TWIN-12 consistency tests: the hand rows (rows_hand.json) = docs/twin/hand_rows.json = the CAD snapshots.

- k of every row is derived from docs/twin/hand_rows.json (its load / stress pairs, to their printed rounding) and
  re-derived from the CAD snapshots by re-running docs/twin/hand_rows.py's row builder (no build run: the two sim-side
  inputs, K_uneven and the lever pivot reaction ratio, are read from hand_rows.json).
- Every input that cites a file and key resolves there to the value used (or to the stated derivation of several keys).
- No threshold of its own: every allowable is AS-SIZE's material table or a named handoff's.
- TWIN-4's table and its results are unchanged; the hand rows add parts.
"""

from __future__ import annotations

import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

import pytest

from px2_twin.effort import (LOAD_NAMES, all_rows, load_hand_rows, load_hand_table, load_rows, parts_without_model,
                             row_value, utilisation)

REPO = Path(__file__).resolve().parents[2]
HAND = json.loads((REPO / "docs" / "twin" / "hand_rows.json").read_text(encoding="utf-8"))
HAND_BY_ID = {r["id"]: r for r in HAND["rows"]}
ROWS = load_hand_rows()
REQUIRED = ["id", "part", "contract_parts", "cad_products", "check", "load", "mode", "stress_unit", "allowable",
            "allowable_basis", "material", "source_file", "source_key", "tag", "valid_for", "active", "derive", "note"]


@lru_cache(maxsize=1)
def _rederived() -> dict:
    sys.path.insert(0, str(REPO / "docs" / "twin"))
    try:
        import hand_rows  # noqa: PLC0415  (TWIN-12's source of the rows)
        rows, geo = hand_rows.rows(HAND["K_uneven"], HAND["lever_pivot_ratio"])
        return {r["id"]: r for r in rows}
    finally:
        sys.path.remove(str(REPO / "docs" / "twin"))


@lru_cache(maxsize=None)
def _json(rel: str) -> dict:
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


def _at(src: dict):
    v = _json(src["file"])
    for k in src["key"]:
        v = v[k]
    return v


def _pairs(rid: str) -> list[tuple[float, float, float]]:
    """(load, stress, relative rounding of the stress) of every case hand_rows.json prints for the row."""
    return [(c["load"], c["stress"], 0.0005 / c["stress"] + 0.0005 / abs(c["load"]))
            for c in HAND_BY_ID[rid]["cases"].values() if c["stress"] > 0]


@pytest.mark.parametrize("row", ROWS, ids=[r["id"] for r in ROWS])
def test_row_fields(row):
    for f in REQUIRED:
        assert f in row, f"{row['id']}: missing {f}"
    assert row["load"] in LOAD_NAMES, row["load"]
    assert (REPO / row["source_file"]).is_file()
    assert row["tag"].startswith(("hand", "simulated", "assumed"))
    assert "validated" not in json.dumps(row).lower()
    assert row["mode"] == "scaled" and row["k"] > 0 and row["n"] == 1.0
    assert row["derive"] == {"kind": "twin12_hand", "id": row["id"]}
    h = HAND_BY_ID[row["id"]]
    for f in ("formula", "inputs", "allowable", "allowable_basis", "tag", "cases", "worst_case"):
        assert f in h, f"hand_rows.json {row['id']}: missing {f}"
    for c in h["cases"].values():
        assert set(c) >= {"load", "stress", "u", "margin"}


def test_ids_unique_and_apart_from_twin4():
    ids = [r["id"] for r in ROWS]
    assert len(ids) == len(set(ids))
    assert not set(ids) & {r["id"] for r in load_rows()}
    assert [r["id"] for r in HAND["rows"]] == ids


@pytest.mark.parametrize("row", ROWS, ids=[r["id"] for r in ROWS])
def test_k_derived_from_hand_rows_json(row):
    """k from the file's own (load, stress) pairs, finest rounding first; every printed pair reproduced."""
    pairs = _pairs(row["id"])
    L, s, rel = min(pairs, key=lambda p: p[2])
    assert abs(row["k"] / (s / L) - 1.0) <= rel + 1e-9, (row["id"], row["k"], s / L)
    for L, s, r in pairs:
        res = row_value(row, {row["load"]: L})
        assert abs(res["stress"] / s - 1.0) <= r + 1e-9, (row["id"], L, s, res["stress"])
        c = next(c for c in HAND_BY_ID[row["id"]]["cases"].values() if c["load"] == L)
        # u printed to 4 decimals, margin to 3, both from the unrounded load: allow that plus the load's rounding
        assert res["u"] == pytest.approx(c["u"], abs=5e-5 + c["u"] * r)
        assert res["margin"] == pytest.approx(c["margin"], abs=5e-4 + c["margin"] * r)


@pytest.mark.parametrize("row", ROWS, ids=[r["id"] for r in ROWS])
def test_k_rederived_from_cad_snapshots(row):
    """docs/twin/hand_rows.py's builder, re-run on the snapshots (outline scans included), gives the same k."""
    r = _rederived()[row["id"]]
    assert r["k"] == pytest.approx(row["k"], rel=1e-9)
    assert r["allowable"] == row["allowable"] and r["load"] == row["load"]
    assert HAND_BY_ID[row["id"]]["k"] == pytest.approx(row["k"], rel=1e-12)


INPUTS = [(r["id"], i) for r in HAND["rows"] for i in r["inputs"]]


@pytest.mark.parametrize("rid,inp", INPUTS, ids=[f"{rid}:{i['name']}" for rid, i in INPUTS])
def test_every_input_resolves_at_its_source(rid, inp):
    """No dimension typed: a cited input equals its file and key, or the stated derivation of several keys."""
    assert inp.get("label") and inp.get("file") and "key" in inp, (rid, inp["name"])
    if not (REPO / inp["file"]).is_file():
        assert inp["label"] in ("simulated", "assumed") or inp["label"].startswith("simulated"), (rid, inp)
        return
    if inp["label"] == "from CAD (scan)":
        assert _rederived()[rid]["inputs"] == HAND_BY_ID[rid]["inputs"]  # recomputed by the builder test above
        return
    if inp["label"] == "assumed":
        return
    if "derived" in inp:
        names = "abcdefgh"
        env = {names[i]: _at(s) for i, s in enumerate(inp["derived"]["from"])}
        val = eval(inp["derived"]["expr"], {"re": re, "__builtins__": {"float": float}}, env)  # noqa: S307
    else:
        val = _at(inp)
    if isinstance(val, (int, float)):
        assert val == pytest.approx(inp["value"], rel=1e-9), (rid, inp["name"], val)
    else:
        assert val == inp["value"], (rid, inp["name"], val)


def test_cad_dimensions_cite_snapshots():
    for rid, i in INPUTS:
        if i["label"].startswith("from CAD"):
            srcs = [i] + list(i.get("derived", {}).get("from", []))
            assert all(s["file"].startswith("data/cad_snapshots/") for s in srcs), (rid, i["name"])


def test_no_threshold_of_its_own():
    """Allowables: AS-SIZE's material table (6061 276, CAD alloy steel 620.4, ISO 8734
    dowel 1300), TRIG-HW's hardened pin 0.6 Rm = 1200, CAD-D's 4140 Q&T 655, TRIG-FIX's 7075 bearing 250; 7075-T6 yield is the
    build's one value, 460 and 0.577 x 460 (px2_twin/core/allowables.py; was AS-SIZE's 503 and 0.577 x 503)."""
    allowed = {276.0, 460.0, 265.42, 620.4, 1300.0, 1200.0, 655.0, 250.0}
    for r in ROWS:
        assert round(r["allowable"], 3) in allowed, (r["id"], r["allowable"])


def test_worst_case_and_utilisation_printed():
    for r in HAND["rows"]:
        u = {c: v["u"] for c, v in r["cases"].items()}
        assert r["worst_case"] == max(u, key=u.get)
        for v in r["cases"].values():
            assert v["u"] == pytest.approx(v["stress"] / r["allowable"], abs=6e-5)


def test_missing_load_gives_no_value():
    out = utilisation({})
    for part in ("midarm", "lever", "slotted_body_plates", "trigger_pins"):
        assert out[part]["u"] is None and all(r["stress"] is None for r in out[part]["rows"])
    assert row_value(ROWS[0], {ROWS[0]["load"]: 0.0})["stress"] == 0.0


def test_twin4_untouched_and_hand_parts_added():
    loads = {"Tp_N": 858.4, "Ts_N": 1657.2, "axle_N": 2146.0, "clamp_N": 1774.8, "N_ns_N": 895.8, "N_st_N": 385.4,
             "hook_N": 628.6, "midarm_N": 645.2, "hand_N": 105.6, "slot_front_N": 479.0, "slot_rear_N": 191.4,
             "nut_string_N": 600.0}
    both = utilisation(loads)
    old = utilisation(loads, load_rows())
    for part, v in old.items():
        assert both[part]["u"] == v["u"] and both[part]["governing_row"] == v["governing_row"]
    assert set(both) - set(old) == {"midarm", "lever", "slotted_body_plates", "trigger_pins"}
    assert len(all_rows()) == len(load_rows()) + len(ROWS)
    # TWIN-CHK item 3: run2/DESIGN_LOCK.md section 4 (12-04 06:45) makes the Ø3 dowels hardened ISO 8734 (1300 MPa);
    # the library-steel rows (620.4 MPa) are kept as inactive reference rows, so the dowel row governs the lever.
    assert both["lever"]["governing_row"] == "crank_pin_bending_dowel"


def test_grey_list_with_hand_rows():
    grey = parts_without_model(include_hand_rows=True)
    names = " | ".join(g["part"] for g in grey)
    assert "Riser and limb pocket" in names and "BoltGuide" in names and "Trigger pivot holes" in names
    riser = next(g for g in grey if g["part"].startswith("Riser"))
    assert "snapshot" in riser["reason"]
    pm = _json("px2_twin/web/3d/twin/partmap_px2_2026-11-15.json")
    products = set()
    for grp in ("parts", "limbs", "string", "static", "unassigned"):
        products |= set(re.sub(r"#\d+$", "", n) for n in re.findall(r'"([^"#]+#\d+)"', json.dumps(pm[grp])))
    grey = parts_without_model(sorted(products), include_hand_rows=True)
    covered = {p for g in grey for p in g["matched_products"]}
    assert "PlateMidarmV2" not in covered and "PlateArm" not in covered
    assert {"Tilt1", "ArmSpacer"} & products <= covered
    active = [p for r in all_rows() if r["active"] for p in r["cad_products"]]
    for p in products:
        assert p in covered or any(re.search(a, p) for a in active), p
    # the default stays TWIN-4's list
    assert any(g["part"].startswith("Midarm") and "PlateMidarmV2(_M)?" in "".join(g["cad_products"])
               for g in parts_without_model())


def test_hand_table_loads_named():
    t = load_hand_table()
    assert set(t["loads"]) == {"slot_front_N", "slot_rear_N"}
    assert {r["load"] for r in ROWS} <= set(LOAD_NAMES)
    assert math.isclose(HAND["lever_pivot_ratio"]["rho"], json.loads(json.dumps(HAND["lever_pivot_ratio"]))["rho"])
