"""CORE-02: design targets beside the fail limits, and the lever angle at the rear stop."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, apply_overrides, load_preset
from px2_twin.core.schema import LeverSpec, LimitsSpec
from px2_twin.core.targets import lever_angle_deg

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def runs():
    eng = TwinEngine()
    cad = load_snapshot()
    out = {n: eng.run(load_preset(n), cad=cad, targets=["carriage_statics"])
           for n in ("frozen_2026_11_29", "asbuilt_2026_11_30", "cad_baseline")}
    return eng, cad, out


def _row(res, cid):
    rows = [c for c in res.checks if c.id == cid]
    assert len(rows) == 1, (cid, [c.id for c in res.checks])
    return rows[0]


def test_targets_exist_beside_unchanged_fail_limits():
    lim = LimitsSpec()
    assert lim.hand_force_target.value == 100.0 and lim.hand_force_target.unit == "N"
    assert lim.limb_strain_target.value == 1.0 and lim.limb_strain_target.unit == "%"
    for t in (lim.hand_force_target, lim.limb_strain_target):
        assert t.provenance == "assumed"
        assert "NORTH_STAR" in t.source
    # The fail limits are the ones that existed before CORE-02.
    assert lim.hand_force_limit_N == 150.0
    assert lim.limb_strain_warn_pct == 1.2
    assert lim.limb_strain_fail_pct == 1.5


def test_frozen_presets_carry_no_target_and_get_the_defaults():
    for name in ("frozen_2026_11_29", "frozen_cad_nut_z16", "cad_baseline"):
        raw = json.loads((ROOT / "data" / "presets" / f"{name}.json").read_text(encoding="utf-8"))
        assert "hand_force_target" not in raw.get("limits", {})
        d = load_preset(name)
        assert d.limits.hand_force_target.value == 100.0
        assert d.limits.limb_strain_target.value == 1.0


def test_target_rows_next_to_existing_rows(runs):
    _, _, out = runs
    r = out["asbuilt_2026_11_30"]
    hf, hf_old = _row(r, "hand_force_target"), _row(r, "carriage_hand_force")
    assert hf.limit == 100.0 and hf_old.limit == 150.0
    # TWIN-HONEST: the string on the hooks (121.10 N), the lock's "hook-held value"; the nut-seat value was 108.68
    assert math.isclose(hf.value, 121.10, abs_tol=0.01) and "on the nut seat 108.7 N" in hf.note
    assert hf.status == "WARN" and hf_old.status == "PASS"
    st, st_old = _row(r, "limb_strain_target"), _row(r, "draw_strain")
    assert st.limit == 1.0 and st_old.limit == 1.5
    assert st.value > 1.0 and st.status == "WARN"  # 1.0004 %: just above the target
    assert st_old.status == "PASS"


def test_target_never_fails_and_fail_limit_still_fails(runs):
    _, _, out = runs
    r = out["cad_baseline"]
    assert _row(r, "hand_force_target").status == "WARN"
    assert _row(r, "carriage_hand_force").status == "FAIL"  # 653 N against 150 N


def test_target_replaced_in_one_place_changes_the_row(runs):
    eng, cad, _ = runs
    d = apply_overrides(load_preset("asbuilt_2026_11_30"),
                        {"limits.limb_strain_target.value": 0.77, "limits.hand_force_target.value": 125.0})  # TWIN-HONEST: above this old preset's 121.10 N on the hooks (was 120)
    r = eng.run(d, cad=cad, targets=["carriage_statics"])
    assert _row(r, "limb_strain_target").limit == 0.77
    assert _row(r, "hand_force_target").limit == 125.0 and _row(r, "hand_force_target").status == "PASS"
    assert _row(r, "draw_strain").limit == 1.5  # the fail limit does not move with the target


def test_rear_stop_angle_matches_cad_and_status_bands(runs):
    _, _, out = runs
    row = _row(out["asbuilt_2026_11_30"], "lever_rear_stop_angle")
    # CAD alpha at the rear stop: 139.69 deg (CAD_CHANGES_2026-11-29 sec. 6, drift row derived:alpha_rear_stop)
    assert math.isclose(row.value, 139.69, abs_tol=0.01)
    # The limit stays lever.max_cad_angle_deg 135; above it and up to the 140 cap the row is WARN.
    assert row.limit == 135.0 and math.isclose(row.margin, 135.0 - row.value, abs_tol=1e-9)
    assert row.status == "WARN"
    # The handle interference (closed by CAD-GAB3 12-11, TWIN-REVIEW-FIX; the 11-29 measurement kept) and both extra
    # margins are in the note.
    assert "OPEN INTERFERENCE" not in row.note
    for text in ("39 mm3", "HandleLeft", "CAD-GAB3", "sec. 6", "Sec. 10", "sec. 1", "line 281",
                 "Margin to the cap 0.31", "141.5 deg (assumed, sec. 1) 1.81"):
        assert text in row.note, text
    fr = _row(out["frozen_2026_11_29"], "lever_rear_stop_angle")
    assert math.isclose(fr.value, 148.07, abs_tol=0.01) and fr.status == "FAIL"     # above the 140 cap
    assert _row(out["cad_baseline"], "lever_rear_stop_angle").status == "PASS"        # 119.64


def test_rear_stop_cap_is_a_named_value_beside_135():
    lim = LimitsSpec()
    cap, bolt = lim.lever_rear_stop_cap, lim.lever_pivot_bolt_onset
    assert cap.value == 140.0 and cap.unit == "deg" and cap.provenance == "assumed"
    assert "CAD_CHANGES_2026-11-29" in cap.source and "sec. 1" in cap.source
    assert bolt.value == 141.5 and bolt.provenance == "assumed" and "sec. 1" in bolt.source
    assert LeverSpec().max_cad_angle_deg == 135.0  # not edited


@pytest.mark.parametrize("x_offset, expected", [(0.0, "WARN"), (-0.2, "FAIL"), (+3.0, "PASS")])
def test_rear_stop_status_bands_by_moving_the_stop(runs, x_offset, expected):
    """As-built linkage: 139.69 deg at the stop (WARN); 0.2 mm further back passes 140 (FAIL);
    3 mm forward is under 135 (PASS). Angles from lever_angle_deg, bounds from the schema."""
    eng, cad, _ = runs
    d0 = load_preset("asbuilt_2026_11_30")
    x = d0.carriage.rear_stop_x_B + x_offset
    d = apply_overrides(d0, {"carriage.rear_stop_x_B": x})
    a = lever_angle_deg(d, x)
    want = "FAIL" if a > 140.0 else "WARN" if a > 135.0 else "PASS"
    assert want == expected, (a, want)
    row = _row(eng.run(d, cad=cad, targets=["carriage_statics"]), "lever_rear_stop_angle")
    assert row.status == expected and math.isclose(row.value, a, abs_tol=0.005)


def test_rear_stop_boundaries_are_inclusive_on_the_safe_side(runs):
    """Exactly 135 is PASS, exactly at the cap is WARN (up to and including), just above is FAIL."""
    eng, cad, _ = runs
    d0 = load_preset("asbuilt_2026_11_30")
    a = lever_angle_deg(d0, d0.carriage.rear_stop_x_B)
    for over, expected in (({"limits.lever_rear_stop_cap.value": a}, "WARN"),
                           ({"limits.lever_rear_stop_cap.value": a - 1e-6}, "FAIL"),
                           ({"lever.max_cad_angle_deg": a}, "PASS")):
        row = _row(eng.run(apply_overrides(d0, over), cad=cad, targets=["carriage_statics"]),
                   "lever_rear_stop_angle")
        assert row.status == expected, (over, row.status)


def test_rear_stop_kinematics_same_as_carriage_statics(runs):
    """The core lever angle equals carriage_statics' own at every sampled pose, so the two rows agree."""
    _, _, out = runs
    for name, r in out.items():
        d = load_preset(name)
        pts = r.sims["carriage_statics"]["points"]
        for p in pts[:: max(1, len(pts) // 25)] + [pts[-1]]:
            assert math.isclose(lever_angle_deg(d, p["xR_B"]), p["lever_angle_deg"], abs_tol=1e-9), (name, p["xR_B"])


def test_rear_stop_is_the_largest_opening(runs):
    _, _, out = runs
    for name, r in out.items():
        d = load_preset(name)
        a_stop = lever_angle_deg(d, d.carriage.rear_stop_x_B)
        assert a_stop >= max(p["lever_angle_deg"] for p in r.sims["carriage_statics"]["points"]) - 1e-9


def test_partial_run_gets_only_supported_rows():
    r = TwinEngine().run(load_preset("frozen_2026_11_29"), targets=["draw_force"])
    ids = {c.id for c in r.checks}
    assert "limb_strain_target" in ids
    assert "hand_force_target" not in ids and "lever_rear_stop_angle" not in ids
