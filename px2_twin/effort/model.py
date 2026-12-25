"""Effort model: utilisation (stress / allowable) per part, from the handoffs' own numbers (TWIN-4).

One table (``rows.json``) and two functions. A row turns one named sim load into a stress with the
handoff's own factor and exponent, ``stress = k * |load| ** n`` (plus a steady ``offset`` on some rows), and compares it with the handoff's own
allowable. Nothing here computes physics (TWIN-PLAN section 3.2 rule 1): ``k`` and ``n`` come from the
source file each row names, and ``test_effort.py`` re-derives every ``k`` from that file.

Two row modes:

- ``scaled``: ``stress = offset + k * |load| ** n``. ``offset`` (absent = 0; TWIN-HONEST) is a steady part that does not
  come from the load, such as a screw's clamp. ``n`` is the source's own exponent (1 for linear-elastic hand
  formulas and linear FE, 0.5 for a Hertz line contact). Pass-through rows (a sim stress shown against its
  own limit) and the string and limb rows are ``k = 1, n = 1``.
- ``cases``: the source solved one shape at a few named states and its result does not scale (a contact
  pressure on one geometry, a tilted contact). The row answers only when the caller names one of those
  states in the load ``design_case``; at any other sample it gives no value.

Two tables (TWIN-12): ``rows.json`` (TWIN-4, the handoffs' rows) and ``rows_hand.json`` (TWIN-12, hand rows for the
midarm, lever, slotted body plates and trigger pivot pins, written by ``docs/twin/hand_rows.py``). ``load_rows()`` and
``load_table()`` still read ``rows.json`` alone; ``all_rows()`` is both, and ``utilisation`` uses ``all_rows()`` by
default. ``parts_without_model`` keeps TWIN-4's grey list unless ``include_hand_rows=True``, which takes the hand rows'
coverage off it (the list that matches ``utilisation``'s default).

Rules kept from TWIN-PLAN section 3.2: a row whose load is missing (absent, None, NaN) gives no value, never
zero (rule 3); every value carries its source, tag and basis (rule 4); a part with no row is listed by
``parts_without_model`` with the reason. Rows marked ``"active": false`` are superseded handoff rows kept for
the consistency test; they are returned under ``reference_rows`` and never set a part's utilisation. Rows marked
``"bolt_only": true`` (TWIN-HONEST: fatigue over the 25 000 shots) do not answer in a dry fire, one event judged on yield.
"""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

ROWS_PATH = Path(__file__).with_name("rows.json")
HAND_ROWS_PATH = Path(__file__).with_name("rows_hand.json")


@lru_cache(maxsize=4)
def _load(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_table(path: str | Path | None = None) -> dict:
    """The whole effort table (rows, load names, the no-model list)."""
    return _load(str(path or ROWS_PATH))


def load_rows(path: str | Path | None = None) -> list[dict]:
    """The effort rows, in table order."""
    return load_table(path)["rows"]


def load_hand_table(path: str | Path | None = None) -> dict:
    """TWIN-12's hand-row table (rows, its new load names, the parts it still leaves without a model)."""
    return _load(str(path or HAND_ROWS_PATH))


def load_hand_rows(path: str | Path | None = None) -> list[dict]:
    """TWIN-12's hand rows, in table order."""
    return load_hand_table(path)["rows"]


def all_rows() -> list[dict]:
    """Both tables: TWIN-4's rows then TWIN-12's hand rows."""
    return list(load_rows()) + list(load_hand_rows())


LOAD_NAMES: tuple[str, ...] = tuple(load_table()["loads"].keys()) + tuple(
    k for k in load_hand_table()["loads"] if k not in load_table()["loads"])


def _number(x: Any) -> float | None:
    """A usable load value, or None (missing, None, bool, NaN, inf)."""
    if x is None or isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if math.isnan(v) or math.isinf(v):
        return None
    return v


def row_value(row: dict, loads: dict) -> dict:
    """Evaluate one row on a sample's loads.

    Returns the row's identity and labels plus ``load_value``, ``stress``, ``u`` (stress / allowable),
    ``margin`` (allowable / stress) and ``reason`` when there is no value. A missing load gives
    ``stress = None`` and ``u = None``: never zero.
    """
    out = {
        "id": row["id"],
        "part": row["part"],
        "check": row["check"],
        "load": row["load"],
        "load_value": None,
        "stress": None,
        "stress_unit": row["stress_unit"],
        "allowable": row["allowable"],
        "allowable_basis": row["allowable_basis"],
        "u": None,
        "margin": None,
        "tag": row["tag"],
        "source_file": row["source_file"],
        "source_key": row["source_key"],
        "valid_for": row["valid_for"],
        "active": row.get("active", True),
        "reason": None,
    }
    if row["mode"] == "cases":
        case = loads.get(row["load"]) if isinstance(loads, dict) else None
        out["load_value"] = case
        if case is None:
            out["reason"] = f"load '{row['load']}' absent: this row holds only the source's cases"
            return out
        if case not in row["cases"]:
            out["reason"] = f"not scalable: valid only at {sorted(row['cases'])}"
            return out
        stress = float(row["cases"][case])
    else:
        val = _number(loads.get(row["load"])) if isinstance(loads, dict) else None
        out["load_value"] = val
        if val is None:
            out["reason"] = f"load '{row['load']}' absent at this sample"
            return out
        stress = float(row.get("offset", 0.0)) + float(row["k"]) * abs(val) ** float(row["n"])
    out["stress"] = stress
    allow = row["allowable"]
    if allow is None:
        out["reason"] = "no allowable in the source: stress shown, no utilisation"
        return out
    out["u"] = stress / float(allow)
    out["margin"] = float(allow) / stress if stress > 0.0 else None
    # TWIN-GAB4: a row may carry a display-only allowable (the limbs' 0.78 %, Gabriel 12-10): the twin's colour uses
    # u_display; u and margin keep judging the allowable
    da = row.get("display_allowable")
    out["u_display"] = stress / float(da) if da else out["u"]
    if da:
        out["display_allowable"] = float(da)
        out["display_basis"] = row.get("display_basis")
    return out


def utilisation(loads: dict, rows: Iterable[dict] | None = None) -> dict[str, dict]:
    """Utilisation per part for one sample.

    ``loads`` maps load names (``LOAD_NAMES``) to values; anything absent gives no value on the rows it
    drives. Returns ``{part: {"u", "governing_row", "rows", "reference_rows"}}`` for every part that has a
    row: ``u`` is the largest utilisation of the part's active rows that have a value (None if none has),
    ``governing_row`` its id.
    """
    rows = list(all_rows() if rows is None else rows)
    out: dict[str, dict] = {}
    for row in rows:
        res = row_value(row, loads)
        part = out.setdefault(row["part"], {"u": None, "governing_row": None, "rows": [], "reference_rows": []})
        if not res["active"]:
            part["reference_rows"].append(res)
            continue
        part["rows"].append(res)
        if res["u"] is not None and (part["u"] is None or res["u"] > part["u"]):
            part["u"] = res["u"]
            part["governing_row"] = res["id"]
    return out


def _matches(patterns: Iterable[str], name: str) -> bool:
    return any(re.search(p, name) for p in patterns)


def parts_without_model(cad_products: Iterable[str] | None = None, path: str | Path | None = None,
                        include_hand_rows: bool = False) -> list[dict]:
    """The grey list: parts with no effort model, each with the reason.

    Always returns every group of the table's ``no_model`` list (midarm, lever, slotted body plates, riser and
    limb pocket, BoltGuide, bolt, ...). With ``cad_products`` (CAD product names, e.g. a part map's node names
    without the ``#n`` suffix), each group also lists the products it covers, and every product that neither an
    active row nor a group covers is added as its own entry, so nothing is coloured by accident.

    ``include_hand_rows`` (TWIN-12, default off = TWIN-4's list): a group's products that TWIN-12's hand rows model
    are taken off it (a group left with none is dropped, a partly modelled one says so), TWIN-12's own no-model
    entries are added, and the hand rows count as active rows for ``cad_products``.
    """
    table = load_table(path)
    hand = load_hand_table() if include_hand_rows else None
    groups = []
    for g in table["no_model"]:
        prods = list(g["cad_products"])
        reason = g["reason"]
        if hand is not None:
            cov = hand.get("covers", {}).get(g["part"], [])
            if cov:
                prods = [p for p in prods if p not in cov]
                if not prods:
                    continue
                reason = f"partly modelled by TWIN-12 hand rows ({', '.join(cov)}); no model for the rest. {reason}"
        groups.append({"part": g["part"], "cad_products": prods, "reason": reason,
                       "follow_up": g.get("follow_up"), "matched_products": []})
    if hand is not None:
        for g in hand.get("no_model", []):
            same = next((x for x in groups if x["part"] == g["part"]), None)
            if same is not None:  # TWIN-12 looked at this group and left it without a model: its reason replaces
                same["reason"], same["follow_up"] = g["reason"], g.get("follow_up")
                continue
            groups.append({"part": g["part"], "cad_products": list(g["cad_products"]), "reason": g["reason"],
                           "follow_up": g.get("follow_up"), "matched_products": []})
    if cad_products is None:
        return groups
    rows = list(table["rows"]) + (list(hand["rows"]) if hand is not None else [])
    active_patterns = [p for r in rows if r.get("active", True) for p in r["cad_products"]]
    seen: set[str] = set()
    for raw in cad_products:
        name = re.sub(r"#\d+$", "", str(raw))
        if name in seen:
            continue
        seen.add(name)
        hit = [g for g in groups if _matches(g["cad_products"], name)]
        for g in hit:
            g["matched_products"].append(name)
        if hit or _matches(active_patterns, name):
            continue
        groups.append({"part": name, "cad_products": ["^" + re.escape(name) + "$"],
                       "reason": "no effort row and no listed group: no load path modelled for this product",
                       "follow_up": None, "matched_products": [name]})
    return groups
