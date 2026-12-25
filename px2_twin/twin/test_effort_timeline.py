"""TWIN-8: effort_timeline on hand-made samples (fast; the end-to-end test is tests/test_twin_consistency.py)."""

from __future__ import annotations

from px2_twin.effort import all_rows, row_value
from px2_twin.twin.effort_timeline import NAME_MAP, PHASE_MAP, effort_block, placement, sample_loads


def _sample(phase: str, scalars=None, forces=None, contacts=None) -> dict:
    return {"u": 0.5, "phase": phase, "segment": phase,
            "scalars": {k: {"value": v, "source": "sim x", "basis": "sim", "provenance": "simulated"}
                        for k, v in (scalars or {}).items()},
            "forces": [{"id": k, "value_N": v, "source": "sim x", "basis": "sim", "provenance": "simulated"}
                       for k, v in (forces or {}).items()],
            "contacts": [{"id": k, "normal_force_N": v, "evaluated": ev, "source": "sim x", "basis": "sim",
                          "provenance": "simulated"} for k, (v, ev) in (contacts or {}).items()]}


def test_every_row_is_placed_and_the_map_names_only_effort_loads():
    from px2_twin.effort import LOAD_NAMES

    for r in all_rows():
        phases, point, _why = placement(r)
        assert set(phases) <= {"return", "catch", "draw", "latch", "stow", "trigger_pull", "release", "launch",
                               "after_shot"}
        assert point in (None, "shot_dynamics", "slider_beam")
    assert {m[0] for m in NAME_MAP} <= set(LOAD_NAMES)
    assert len({m[0] for m in NAME_MAP}) == len(NAME_MAP)
    assert all(p[0] for p in PHASE_MAP)


def test_values_only_from_rows_valid_in_the_phase_and_never_zero_for_absent_loads():
    s_shot = _sample("launch", {"Tp_N": 600.0, "Ts_N": 1200.0, "limb_strain_pct": 0.5},
                     {"pin_load_left": 1500.0, "tip_on_limb_left": 1300.0, "string_on_nut": 400.0},
                     {"nut_sear": (900.0, True)})
    s_latch = _sample("latch", {"Tp_N": 300.0}, {"string_on_nut": 400.0},
                      {"nut_sear": (900.0, False), "sear_trigger": (300.0, True)})
    e = effort_block({"samples": [s_shot, s_latch], "point_results": []})
    shot, latch = e["samples"]
    # the shot: cams from Tp/Ts, but the nut rows (latched phases only) give nothing even with N_ns in the sample
    rows = {r["id"]: r for r in all_rows()}
    assert shot["cams"]["u"] is not None and rows[shot["cams"]["row"]]["part"] == "cams"
    assert shot["nut"]["u"] is None and shot["nut"]["why"] == "phase"
    assert shot["trigger_pins"]["u"] is None and shot["trigger_pins"]["why"] == "phase"
    # latch: the nut contact not evaluated is absent, not zero; trigger (N_st) rows are trigger-pull only
    assert latch["nut"]["u"] is None and latch["nut"]["why"] == "load"
    assert latch["trigger"]["u"] is None and latch["trigger"]["why"] == "phase"
    assert latch["trigger_pins"]["u"] is not None
    assert "N_ns_N" not in sample_loads(s_latch) and sample_loads(s_shot)["axle_N"]["value"] == 1500.0
    # a value is its row's own stress at the sample's load
    gov = rows[shot["cams"]["row"]]
    assert shot["cams"]["stress"] == row_value(gov, {gov["load"]: {"Tp_N": 600.0, "Ts_N": 1200.0}[gov["load"]]})["stress"]
    assert e["peaks"]["cams"]["at"] == {"kind": "sample", "index": 0, "u": 0.5, "phase": "launch", "segment": "launch"}


def test_point_results_carry_the_shot_maxima():
    pr = {"sim": "shot_dynamics", "u": 0.9, "phase": "after_shot", "where": "w",
          "values": {k: {"value": v, "source": "shot_dynamics", "basis": "sim", "provenance": "simulated"}
                     for k, v in {"Tp_peak_N": 679.0, "Ts_peak_N": 1310.9, "axle_peak_N": 1702.0,
                                  "clamp_peak_N": 1407.1}.items()}}
    e = effort_block({"samples": [], "point_results": [pr]})
    (pt,) = e["points"]
    assert {k: v["value"] for k, v in pt["loads"].items()} == {"Tp_N": 679.0, "Ts_N": 1310.9, "axle_N": 1702.0,
                                                              "clamp_N": 1407.1}
    # the needle bearing leads since CAD-RESYNC-LAST (u 0.87); the cams did, u 1.0 on the old window corner
    assert e["governing"]["part"] == "cam_bearing" and e["peaks"]["cams"]["at"]["kind"] == "point_result"
    ref = next(r for r in pt["rows"] if r["id"] == "cam_post_root_r025")
    assert round(ref["stress"]) == 378  # AS-SIZE table 2, 154 gr, R0.25 (a reference row: shown, never colours)


def test_fatigue_rows_answer_for_a_bolt_and_not_for_a_dry_fire():
    """TWIN-HONEST: the same loads as a bolt shot and as a dry fire: the 338 MPa rows answer only in the first, the
    yield rows (the lip's and the cam's among them) in both."""
    # each load under the design shot's (Tp 880, Ts 1520, axle 2020, tip 1720 N since CAD-RESYNC-LAST; 626.7 / 1376.1 / 1763.5 /
    # 1488.3 before, 1 to 2 % over this sample), as the last line needs a
    # shot inside the design case. Until DRYFIRE-SIGN (12-24) that was Ts 1415.7 N and the sample 640 / 1400 / 1800 / 1500 N:
    # the shot's cable peak falls 5 mm in front of the string's straight line, where the arc's sign was wrong for a bolt too
    s = _sample("after_shot", {"Tp_N": 620.0, "Ts_N": 1360.0}, {"pin_load_left": 1740.0, "tip_on_limb_left": 1470.0})
    fat = {r["id"] for r in all_rows() if r.get("bolt_only")}
    bolt, dry = (effort_block({"samples": [s], "point_results": [], "shot": {"mode": m}}) for m in ("bolt", "dry_fire"))
    assert fat <= set(bolt["sample_rows"][0]) and not fat & set(dry["sample_rows"][0])
    assert {"cam_cable_foot", "cam_post_neck", "cableknob_lip_dg", "knob_screw_bending_t6"} <= set(dry["sample_rows"][0])
    assert bolt["samples"][0]["cams"]["row"] == "cam_cable_foot_fatigue"
    assert dry["samples"][0]["cams"]["row"] == "cam_cable_foot"
    assert bolt["design_case"]["shot"]["parts"]["cams"]["u"] > bolt["samples"][0]["cams"]["u"]
