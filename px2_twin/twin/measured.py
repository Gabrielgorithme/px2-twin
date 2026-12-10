"""TWIN-MEAS: the measured inputs in force for a build, for the twin's answer (``measured_inputs``).

The record of each measured input is ``data/twin/measured_inputs.json`` (value, what was measured, source). An item is
listed as in force for a build only when the place that stores the input's provenance says ``measured`` and the build
uses the input:

- ``limb_E``: the build's design ``limbs_strings.E_provenance`` is ``measured`` and its ``E_GPa`` is the record's value
  (the preset carries the label; DESIGN_LOCK 2 keeps E at 35.0);
- ``first_damage``: the limb E item is in force (same bench tests, same limb material) and the build's strain limit
  (``limits.limb_strain_target``) is the 0.77 % it is the evidence for;
- ``string_datasheet``: ``data/string_spec.json`` labels its maker-datasheet values ``measured`` and the build puts the
  sized strings in the physics (a ``string_seat`` or ``string_model`` entry, both read string_spec.json).

Nothing here is read by a simulation: the values the simulations use are unchanged, so results are identical.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
RECORD = REPO / "data" / "twin" / "measured_inputs.json"
STRING_SPEC = REPO / "data" / "string_spec.json"
STRAIN_LIMIT_PCT = 0.77  # DESIGN_LOCK 2 hard limit the first-damage test was judged against (Gabriel 12-09: kept)


def _record() -> dict[str, Any]:
    return json.loads(RECORD.read_text(encoding="utf-8"))


def _string_datasheet_measured() -> bool:
    if not STRING_SPEC.exists():
        return False
    mat = json.loads(STRING_SPEC.read_text(encoding="utf-8")).get("materials", {})
    prov = (mat.get("string") or {}).get("provenance") or {}
    serv = mat.get("servings") or {}
    return bool(prov.get("measured")) and bool(serv) and all(
        str(v.get("provenance", "")).startswith("measured") for v in serv.values())


def measured_inputs(design: Any, defn: dict[str, Any]) -> dict[str, Any]:
    """{"count", "names", "items": [record + in-force reason], "not_in_force": [ids], "source", "rule"}."""
    rec = _record()
    items = {it["id"]: it for it in rec["items"]}
    ls = design.limbs_strings
    why: dict[str, str] = {}
    e = items["limb_E"]
    if ls.E_provenance == "measured" and abs(float(ls.E_GPa) - float(e["value"])) < 1e-9:
        why["limb_E"] = f"preset {design.name}: limbs_strings.E_GPa {ls.E_GPa:g} GPa, E_provenance measured"
    tgt = design.limits.limb_strain_target
    tgt_v = tgt.get("value") if isinstance(tgt, dict) else getattr(tgt, "value", None)
    if "limb_E" in why and tgt_v is not None and abs(float(tgt_v) - STRAIN_LIMIT_PCT) < 1e-9:
        why["first_damage"] = f"strain limit limits.limb_strain_target {float(tgt_v):g} % (the limit it was judged against)"
    uses = [k for k in ("string_seat", "string_model") if k in defn]
    if uses and _string_datasheet_measured():
        why["string_datasheet"] = f"build entry {' and '.join(uses)} reads data/string_spec.json"
    out = [{**items[k], "in_force": why[k]} for k in items if k in why]
    return {"count": len(out), "names": [it["name"] for it in out], "items": out,
            "not_in_force": [k for k in items if k not in why],
            "source": "data/twin/measured_inputs.json; px2_twin/twin/measured.py", "rule": rec["rule"]}
