"""Effort model: utilisation (stress / allowable) per part, from the handoffs' own numbers (TWIN-4).

One table (``rows.json``) and two functions. A row turns one named sim load into a stress with the
handoff's own factor and exponent, ``stress = k * |load| ** n``, and compares it with the handoff's own
allowable. Nothing here computes physics (TWIN-PLAN section 3.2 rule 1): ``k`` and ``n`` come from the
source file each row names, and ``test_effort.py`` re-derives every ``k`` from that file.

Two row modes:

- ``scaled``: ``stress = k * |load| ** n``. ``n`` is the source's own exponent (1 for linear-elastic hand
  formulas and linear FE, 0.5 for a Hertz line contact). Pass-through rows (a sim stress shown against its
  own limit) and the string and limb rows are ``k = 1, n = 1``.
- ``cases``: the source solved one shape at a few named states and its result does not scale (a contact
  pressure on one geometry, a tilted contact). The row answers only when the caller names one of those
  states in the load ``design_case``; at any other sample it gives no value.

Rules kept from TWIN-PLAN section 3.2: a row whose load is missing (absent, None, NaN) gives no value, never
zero (rule 3); every value carries its source, tag and basis (rule 4); a part with no row is listed by
``parts_without_model`` with the reason. Rows marked ``"active": false`` are superseded handoff rows kept for
the consistency test; they are returned under ``reference_rows`` and never set a part's utilisation.
"""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

ROWS_PATH = Path(__file__).with_name("rows.json")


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


LOAD_NAMES: tuple[str, ...] = tuple(load_table()["loads"].keys())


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
        stress = float(row["k"]) * abs(val) ** float(row["n"])
    out["stress"] = stress
    allow = row["allowable"]
    if allow is None:
        out["reason"] = "no allowable in the source: stress shown, no utilisation"
        return out
    out["u"] = stress / float(allow)
    out["margin"] = float(allow) / stress if stress > 0.0 else None
    return out


def utilisation(loads: dict, rows: Iterable[dict] | None = None) -> dict[str, dict]:
    """Utilisation per part for one sample.

    ``loads`` maps load names (``LOAD_NAMES``) to values; anything absent gives no value on the rows it
    drives. Returns ``{part: {"u", "governing_row", "rows", "reference_rows"}}`` for every part that has a
    row: ``u`` is the largest utilisation of the part's active rows that have a value (None if none has),
    ``governing_row`` its id.
    """
    rows = list(load_rows() if rows is None else rows)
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


def parts_without_model(cad_products: Iterable[str] | None = None, path: str | Path | None = None) -> list[dict]:
    """The grey list: parts with no effort model, each with the reason.

    Always returns every group of the table's ``no_model`` list (midarm, lever, slotted body plates, riser and
    limb pocket, BoltGuide, bolt, ...). With ``cad_products`` (CAD product names, e.g. a part map's node names
    without the ``#n`` suffix), each group also lists the products it covers, and every product that neither an
    active row nor a group covers is added as its own entry, so nothing is coloured by accident.
    """
    table = load_table(path)
    groups = []
    for g in table["no_model"]:
        groups.append({"part": g["part"], "cad_products": list(g["cad_products"]), "reason": g["reason"],
                       "follow_up": g.get("follow_up"), "matched_products": []})
    if cad_products is None:
        return groups
    active_patterns = [p for r in table["rows"] if r.get("active", True) for p in r["cad_products"]]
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
