"""TWIN-8: the effort of every part at every sample of a twin answer (docs/handoffs/TWIN-8.md, TWIN-PLAN section 7).

No physics here (TWIN-PLAN 3.2 rule 1). This module only *names*: it reads each sample's scalars, forces and contacts
into the load names of ``px2_twin.effort`` (one table, ``NAME_MAP``), and calls ``px2_twin.effort.utilisation``. No
stress, allowable or factor is introduced: they are the effort table's (``rows.json``, ``rows_hand.json``).

Three tables, all here and all returned in the answer so the viewer and the tests read the same thing:

- ``NAME_MAP``: sample field -> load name. ``axle_N`` and ``clamp_N`` are the left side's ``pin_load`` and
  ``tip_on_limb`` forces (the sim's side; the right is its mirror, same value).
- ``POINT_MAP``: a point result's value -> load name. The shot's run maxima (shot_dynamics ShotRow: Tp, Ts, axle and
  clamp peaks over every integration step, which a 50 us timeline sample can miss) and slider_beam's evaluated pose.
- ``PHASE_MAP``: a row's ``valid_for`` -> the phases where it is evaluated (TWIN-PLAN 7 TWIN-8: "a row is evaluated
  only where its valid_for matches the phase"). A row valid nowhere on the timeline (``cases`` rows that need a named
  source state, the slider_beam pass-through rows) answers only at its point result, or nowhere.

Rule 3 (no model, no colour): every modelled part appears in every sample; when none of its rows has a value there it
has ``u = None`` with ``why`` ("phase": no row valid in this phase; "load": the driving loads are absent). Parts with
no row are only in ``no_model`` and never in a sample.

TWIN-10: ``sample_rows[i]`` gives every row evaluated at sample i (active and reference rows, the same ``row_value``
as ``utilisation``), so the viewer's part panel lists each row's stress without computing one.
"""

from __future__ import annotations

import math
from typing import Any, Iterable

from px2_twin.effort import all_rows, load_table, parts_without_model, row_value, utilisation

EFFORT_TIMELINE_VERSION = "1.3.0"  # TWIN-8; 1.3.0 TWIN-HONEST: fatigue rows (bolt shots only), design_case; 1.2.0 TWIN-GAB4: display-only allowable (limbs 0.78 %): u_display beside the judged u, the page colours on it; 1.1.0 TWIN-10: sample_rows (every row's value per sample)

# (load name, kind, id, field, note). kind: scalar (sample.scalars[id].value), force (sample.forces[id=..].value_N),
# contact (sample.contacts[id=..].normal_force_N, only where the sim evaluated it).
NAME_MAP: tuple[tuple[str, str, str, str, str], ...] = (
    ("Tp_N", "scalar", "Tp_N", "value", "primary string tension per half: draw_force in loading, shot_dynamics in the shot"),
    ("Ts_N", "scalar", "Ts_N", "value", "cable tension per cable: draw_force in loading, shot_dynamics in the shot"),
    ("axle_N", "force", "pin_load_left", "value_N", "the cam on its axle pin (AS-SIZE 'axle'; shot_dynamics pin_load_xy_N, "
     "draw_force Fx, Fy quasi-static)"),
    ("clamp_N", "force", "tip_on_limb_left", "value_N", "the tip assembly on the limb at the clamp (AS-SIZE 'clamp'; "
     "shot_dynamics clamp_load_xy_N; in loading equal to the axle load, no inertia)"),
    ("limb_strain_pct", "scalar", "limb_strain_pct", "value", "peak limb surface strain (draw_force; in the shot the "
     "static family's strain at the sim's beta)"),
    ("hook_N", "force", "string_on_hooks", "value_N", "string on the carriage hooks"),
    ("nut_string_N", "force", "string_on_nut", "value_N", "string on the nut"),
    ("N_ns_N", "contact", "nut_sear", "normal_force_N", "latch_contact nut-sear normal, where the sim evaluated it"),
    ("N_st_N", "contact", "sear_trigger", "normal_force_N", "latch_contact sear-trigger normal, where the sim evaluated it"),
    ("midarm_N", "force", "midarm_on_carriage", "value_N", "carriage_statics C_N (midarm axial force)"),
    ("hand_N", "force", "hand_on_lever", "value_N", "carriage_statics hand_N"),
    ("slot_front_N", "contact", "front_pin_slot", "normal_force_N", "carriage_statics N1_N (the rows take |N|)"),
    ("slot_rear_N", "contact", "rear_pin_slot", "normal_force_N", "carriage_statics N2_N (the rows take |N|)"),
)

# (sim of the point result, value key, load name, note)
POINT_MAP: tuple[tuple[str, str, str, str], ...] = (
    ("shot_dynamics", "Tp_peak_N", "Tp_N", "run maximum of Tp (ShotRow), the load AS-SIZE and BAL-04 tabulate"),
    ("shot_dynamics", "Ts_peak_N", "Ts_N", "run maximum of Ts (ShotRow)"),
    ("shot_dynamics", "axle_peak_N", "axle_N", "run maximum of the cam on its axle pin (ShotRow)"),
    ("shot_dynamics", "clamp_peak_N", "clamp_N", "run maximum of the tip on the limb (ShotRow)"),
    ("slider_beam", "worst_flank_peak_MPa", "carriage_flank_MPa", "slider_beam at its evaluated pose"),
    ("slider_beam", "worst_bend_MPa", "carriage_pin_bending_MPa", "slider_beam at its evaluated pose"),
)

ALL_PHASES = ("return", "catch", "draw", "latch", "stow", "trigger_pull", "release", "launch", "after_shot")
LATCHED = ("latch", "stow", "trigger_pull", "release")  # the nut holds (or is about to hold) the string
SHOT = ("launch", "after_shot")  # the shot clock runs: a fatigue row (bolt_only) answers here for a bolt, not for a dry fire
COCKING = ("draw", "latch")  # carriage_statics: the hooks hold the string, up to the rear stop

# (start of the row's valid_for, phases, point-result sim or None, why). First match wins; a row whose valid_for
# matches nothing raises (a new row must be placed here on purpose).
PHASE_MAP: tuple[tuple[str, tuple[str, ...], str | None, str], ...] = (
    ("shots 154 / 250 / 400 gr and dry fire", ALL_PHASES, "shot_dynamics",
     "the shot's loads and, by the same linear scaling, every static string state (brace to full draw, latched)"),
    ("bolt shots, 25 000 cycles", SHOT, "shot_dynamics",
     "fatigue over the shots (TWIN-HONEST): a shot with a bolt; a dry fire is one event, judged on yield"),
    ("the shot and the dry fire only", SHOT, "shot_dynamics",
     "a line solved at the shot's and the dry fire's loads, not at the small static ones (TWIN-HONEST)"),
    ("static draw with the string on the hooks", COCKING, None, "string on the carriage hooks (draw, latch close)"),
    ("the named STR-08 states only", (), None, "cases row: only at a named STR-08 state; no sample is one"),
    ("every sample with a limb strain", ALL_PHASES, None, "every sample that carries a limb strain"),
    ("whatever the slider_beam sim solved", (), "slider_beam", "the slider_beam point result only"),
    ("whatever the rear_pin sim solved", (), None, "the rear_pin result is not in the cycle answer: no value"),
    ("latched and pull-away frames, aligned contact", LATCHED, None, "while latch_contact evaluates N_ns"),
    ("latched and pull-away (latch_contact N_ns)", LATCHED, None, "while latch_contact evaluates N_ns"),
    ("the latch design cases 517 N and 600 N only", (), None, "cases row: only at a named latch case; no sample is one"),
    ("the sear stop's named shot cases only", (), None,
     "cases row (TWIN-SEAR-1219): only at a named sear-stop shot case; no sample is one"),
    ("trigger pull (latch_contact N_st)", ("trigger_pull", "release"), None, "the trigger pull and the release"),
    ("cocking stroke on the hooks and the rear stop", COCKING, None, "carriage_statics: cocking up to the rear stop"),
    ("cocking stroke and the rear stop", COCKING, None, "carriage_statics: cocking up to the rear stop"),
    ("latched (string held by the nut) and the trigger pull", LATCHED, None, "the string on the nut"),
)


def placement(row: dict) -> tuple[tuple[str, ...], str | None, str]:
    """(phases, point-result sim or None, why) of one effort row, from PHASE_MAP."""
    for start, phases, point, why in PHASE_MAP:
        if row["valid_for"].startswith(start):
            return phases, point, why
    raise KeyError(f"effort row {row['id']!r}: valid_for not placed in PHASE_MAP: {row['valid_for']!r}")


def answers(row: dict, dry: bool) -> bool:
    """False for a fatigue row (``bolt_only``) in a dry fire: one event, judged on yield (TWIN-HONEST)."""
    return not (dry and row.get("bolt_only"))


def design_case(rows: list[dict] | None = None) -> dict:
    """TWIN-HONEST: each shot-loaded part at the loads the design tables judge at (rows.json ``design_case``): the 190 gr
    bolt at limb E 37 and the dry fire at limb E 37 with the stiff cord. {case: {label, loads, parts: {part: {u, row}}}}."""
    rows = list(all_rows() if rows is None else rows)
    out = {}
    for case in ("shot", "dry_fire"):
        dc = load_table()["design_case"][case]
        use = [r for r in rows if placement(r)[1] == "shot_dynamics" and answers(r, case == "dry_fire")]
        out[case] = {**dc, "parts": {p: {"u": v["u"], "row": v["governing_row"]}
                                     for p, v in utilisation(dc["loads"], rows=use).items() if v["u"] is not None}}
    return out


def _num(x: Any) -> float | None:
    if x is None or isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if (math.isnan(v) or math.isinf(v)) else v


def sample_loads(sample: dict) -> dict[str, dict]:
    """{load name: {value, source, basis, provenance}} of one payload sample, through NAME_MAP. Absent loads are left
    out (a contact the sim did not evaluate is absent, not zero)."""
    out: dict[str, dict] = {}
    forces = {f["id"]: f for f in sample.get("forces", [])}
    contacts = {c["id"]: c for c in sample.get("contacts", [])}
    for load, kind, fid, field, _note in NAME_MAP:
        if kind == "scalar":
            item = sample.get("scalars", {}).get(fid)
        elif kind == "force":
            item = forces.get(fid)
        else:
            item = contacts.get(fid)
            if item is not None and not item.get("evaluated", True):
                item = None
        if item is None:
            continue
        v = _num(item.get(field))
        if v is None:
            continue
        out[load] = {"value": v, "source": item.get("source"), "basis": item.get("basis"),
                     "provenance": item.get("provenance")}
    return out


def point_loads(point: dict) -> dict[str, dict]:
    """{load name: {...}} of one point result, through POINT_MAP."""
    out: dict[str, dict] = {}
    for sim, key, load, _note in POINT_MAP:
        if point.get("sim") != sim:
            continue
        item = point.get("values", {}).get(key)
        v = _num(item.get("value")) if item else None
        if v is not None:
            out[load] = {"value": v, "source": f"{item.get('source')} ({key})", "basis": item.get("basis"),
                         "provenance": item.get("provenance")}
    return out


def _entry(res: dict | None, loads: dict[str, dict]) -> dict:
    if res is None:
        return {"u": None, "row": None, "stress": None, "allowable": None, "tag": None}
    ld = loads.get(res["load"], {})
    out = {"u": res["u"], "row": res["id"], "stress": res["stress"], "allowable": res["allowable"], "tag": res["tag"],
           "unit": res["stress_unit"], "load": res["load"], "load_value": res["load_value"],
           "load_basis": ld.get("basis"), "load_provenance": ld.get("provenance")}
    if res.get("display_allowable"):  # TWIN-GAB4: u stays the judged one; the page colours on u_display
        out.update(u_display=res["u_display"], display_allowable=res["display_allowable"],
                   display_basis=res.get("display_basis"))
    return out


def _evaluate(rows: list[dict], loads: dict[str, dict]) -> dict[str, dict]:
    """utilisation of these rows on these loads, as {part: entry}."""
    vals = {k: v["value"] for k, v in loads.items()}
    per = utilisation(vals, rows=rows)
    out = {}
    for part, p in per.items():
        gov = next((r for r in p["rows"] if r["id"] == p["governing_row"]), None)
        out[part] = _entry(gov, loads)
    return out


def _row_values(rows: list[dict], loads: dict[str, dict]) -> dict[str, dict]:
    """TWIN-10: {row id: {u, stress, load_value}} of every row (active and reference) evaluated at one sample, for the
    viewer's part panel. The same ``row_value`` as ``utilisation``; a row with no value there is left out."""
    vals = {k: v["value"] for k, v in loads.items()}
    out = {}
    for r in rows:
        v = row_value(r, vals)
        if v["stress"] is not None:
            out[r["id"]] = {"u": v["u"], "stress": v["stress"], "load_value": v["load_value"]}
            if v.get("display_allowable"):  # TWIN-GAB4: display-only colour u beside the judged u
                out[r["id"]]["u_display"] = v["u_display"]
    return out


def rows_table(rows: Iterable[dict]) -> list[dict]:
    """The effort rows as sent: every field but the test-only ``derive`` spec, plus where each row is evaluated."""
    out = []
    for r in rows:
        phases, point, why = placement(r)
        d = {k: v for k, v in r.items() if k != "derive"}
        d.update(phases=list(phases), point_result=point, placement=why)
        out.append(d)
    return out


def effort_block(payload: dict, rows: list[dict] | None = None) -> dict:
    """The ``effort`` block of one twin answer (a /api/twin/timeline payload as a dict)."""
    rows = list(all_rows() if rows is None else rows)
    dry = (payload.get("shot") or {}).get("mode") == "dry_fire"
    placed = [(r, *placement(r)) for r in rows if answers(r, dry)]
    parts = sorted({r["part"] for r in rows if r.get("active", True)})
    by_phase = {ph: [r for r, phases, _p, _w in placed if ph in phases] for ph in ALL_PHASES}

    samples: list[dict] = []
    sample_rows: list[dict] = []
    peaks: dict[str, dict] = {}

    def keep(part: str, e: dict, at: dict) -> None:
        if e["u"] is None:
            return
        cur = peaks.get(part)
        if cur is None or e["u"] > cur["u"]:
            peaks[part] = dict(e, at=at)

    for i, s in enumerate(payload["samples"]):
        loads = sample_loads(s)
        ph_rows = by_phase.get(s["phase"], [])
        got = _evaluate(ph_rows, loads)
        valid_parts = {r["part"] for r in ph_rows if r.get("active", True)}
        eff = {}
        for part in parts:
            e = got.get(part)
            if e is None or e["u"] is None:
                e = dict(_entry(None, loads), why="load" if part in valid_parts else "phase")
            eff[part] = e
            keep(part, e, {"kind": "sample", "index": i, "u": s["u"], "phase": s["phase"], "segment": s["segment"]})
        samples.append(eff)
        sample_rows.append(_row_values(ph_rows, loads))

    points = []
    for pr in payload.get("point_results", []):
        p_rows = [r for r, _ph, point, _w in placed if point == pr["sim"]]
        if not p_rows:
            continue
        loads = point_loads(pr)
        vals = {k: v["value"] for k, v in loads.items()}
        eff = {part: e for part, e in _evaluate(p_rows, loads).items() if e["u"] is not None}
        at = {"kind": "point_result", "sim": pr["sim"], "u": pr["u"], "phase": pr["phase"], "where": pr["where"]}
        for part, e in eff.items():
            keep(part, e, at)
        points.append({"sim": pr["sim"], "u": pr["u"], "phase": pr["phase"], "where": pr["where"], "loads": loads,
                       "effort": eff, "rows": [row_value(r, vals) for r in p_rows]})

    fed = {ld for s in payload["samples"] for ld in sample_loads(s)} | {ld for p in points for ld in p["loads"]}
    gov = max(peaks.items(), key=lambda kv: kv[1]["u"]) if peaks else None
    return {
        "version": EFFORT_TIMELINE_VERSION,
        "basis": ("px2_twin.effort rows (TWIN-4 rows.json, TWIN-12 rows_hand.json) on the loads of each sample, named "
                  "by name_map; no stress, allowable or factor is set here. Utilisation = stress / allowable. The "
                  "shot's run maxima (point_results) are evaluated as a point: a 50 us timeline sample can sit below "
                  "them. FE rows use the load's magnitude in the direction their source solved (assumed)."),
        "name_map": [{"load": a, "kind": b, "id": c, "field": d, "note": e} for a, b, c, d, e in NAME_MAP],
        "point_map": [{"sim": a, "key": b, "load": c, "note": d} for a, b, c, d in POINT_MAP],
        "phase_map": [{"valid_for_starts": a, "phases": list(b), "point_result": c, "note": d} for a, b, c, d in PHASE_MAP],
        "parts": parts,
        "design_case": design_case(),
        "rows": rows_table(rows),
        "rows_without_load": sorted(r["id"] for r in rows if r.get("active", True) and r["load"] not in fed),
        "no_model": parts_without_model(include_hand_rows=True),
        "samples": samples,
        "sample_rows": sample_rows,
        "points": points,
        "peaks": peaks,
        "governing": None if gov is None else {"part": gov[0], **gov[1]},
    }
