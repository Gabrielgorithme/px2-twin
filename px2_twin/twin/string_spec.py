"""TWIN-UI2: the strings' diameters and centreline offsets, read in one place.

`string_spec()` is the only reader of `data/string_spec.json` (STR-SIZE's output: `runs[].{id, strands, d_bare_mm,
d_served_mm by zone, mass_g_per_m, EA_kN, EA_range_kN, centreline_offset_mm by seat}`). The viewer gets the same answer
through `GET /api/twin/string_spec`; the clearance check (`px2_twin/web/3d/checks/string_clearance.py`) imports it.

Until STR-SIZE writes the file the answer is a clearly marked placeholder: Ø2.0 mm for every run, centreline offset
1.0 mm (half the diameter) at every seat, `placeholder: true`. When the file lands, STR-MODEL's numbers drop in with no
code change. Display only: no simulation reads this module.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
SPEC_PATH = REPO / "data" / "string_spec.json"
LOOK_PATH = REPO / "data" / "string_look.json"  # TWIN-STRINGS: colours and serving places (display only)
PLACEHOLDER_D_MM = 2.0
ROLES = ("string_primary", "cable_secondary")


def _num(v: Any) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _role(run_id: str) -> str:
    s = run_id.lower()
    return "cable_secondary" if ("cable" in s or "secondary" in s) else "string_primary"


def _placeholder_run(role: str) -> dict[str, Any]:
    return {"role": role, "id": None, "d_mm": PLACEHOLDER_D_MM, "d_bare_mm": PLACEHOLDER_D_MM, "d_served_mm": {},
            "offset_mm": PLACEHOLDER_D_MM / 2, "centreline_offset_mm": {}, "placeholder": True}


def string_spec(path: Path | None = None) -> dict[str, Any]:
    """{placeholder, source, provenance, runs: {role: {d_mm, d_bare_mm, d_served_mm, offset_mm, centreline_offset_mm}}}.

    d_mm is the diameter the viewer draws a run with (the bare bundle: most of each leg; the served zones are listed in
    d_served_mm); offset_mm is the run's centreline offset at a seat (centreline_offset_mm by seat, the largest when a
    seat is not named; half of d_mm when the file gives none). A run missing from the file keeps the placeholder."""
    p = path or SPEC_PATH
    runs = {r: _placeholder_run(r) for r in ROLES}
    if not p.exists():
        return {"placeholder": True, "source": f"placeholder Ø{PLACEHOLDER_D_MM:.1f} mm: data/string_spec.json is absent (STR-SIZE not merged)",
                "provenance": "assumed (placeholder)", "runs": runs}
    d = json.loads(p.read_text(encoding="utf-8"))
    for r in d.get("runs", []):
        role = _role(str(r.get("id", "")))
        if not runs[role]["placeholder"]:
            continue  # the first run of a role draws it (a second cable, if any, is listed, not drawn)
        bare = _num(r.get("d_bare_mm"))
        served = {k: v for k, v in (r.get("d_served_mm") or {}).items() if _num(v) is not None} if isinstance(r.get("d_served_mm"), dict) else {}
        offs = {k: v for k, v in (r.get("centreline_offset_mm") or {}).items() if _num(v) is not None} if isinstance(r.get("centreline_offset_mm"), dict) else {}
        d_mm = bare if bare else (max(served.values()) if served else None)
        if not d_mm:
            continue
        runs[role] = {"role": role, "id": r.get("id"), "d_mm": d_mm, "d_bare_mm": bare, "d_served_mm": served,
                      "offset_mm": max(offs.values()) if offs else d_mm / 2, "centreline_offset_mm": offs, "placeholder": False}
    any_ph = any(v["placeholder"] for v in runs.values())
    look = None  # TWIN-STRINGS: colours and servings for the realistic look (display only), or None when absent
    if LOOK_PATH.exists() and (path is None or p == SPEC_PATH):
        look = json.loads(LOOK_PATH.read_text(encoding="utf-8"))
    src = p.resolve()
    src = src.relative_to(REPO) if src.is_relative_to(REPO) else src  # a file outside the repo (tests) keeps its path
    return {"placeholder": any_ph, "source": str(src).replace("\\", "/"),
            "provenance": d.get("provenance", "see the file") if isinstance(d.get("provenance"), str) else "see the file",
            "runs": runs, "look": look}
