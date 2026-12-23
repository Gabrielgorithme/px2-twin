"""TWIN-RANGES: what the page shows on click beside a main output: its likely range, and the readings taken on the real bow.

Two files, read as they are (neither is read by a simulation, so no nominal value can move):

- ``data/twin/output_ranges.json``: written by ``docs/twin/RANGES/study.py``;
- ``data/twin/measured_points.json``: Gabriel's own readings, empty until there are some. Format::

    {"points": [
      {"kind": "draw_force", "draw_mm": 100, "force_N": 170, "way": "pull", "date": "2027-01-10", "tool": "luggage scale"},
      {"kind": "bolt_speed", "bolt_gr": 190, "speed_mps": 43.2, "date": "2027-01-10", "tool": "chronograph"},
      {"kind": "hand_force", "force_N": 92, "date": "2027-01-10", "tool": "luggage scale"}]}

  draw_mm: how far the string is pulled back from its rest position. force_N of a draw_force: the pull on the string;
  ``way`` is "pull" (drawing, the default) or "let_down". hand_force: the highest force on the lever at the ArmSpacer grip.
  ``note`` (text) and ``build`` (default p2_sized) are optional. A point that breaks the format is left out and named in
  ``problems``; it never stops the page.

This module is in px2_twin/api on purpose: an edit here or in the data files does not drop the build cache.
"""

from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path
from typing import Any

from px2_twin.twin.defaults import DEFAULT_BUILD

REPO = Path(__file__).resolve().parents[2]
RANGES = REPO / "data" / "twin" / "output_ranges.json"
POINTS = REPO / "data" / "twin" / "measured_points.json"

# kind -> the numbers a point must carry, each with the range a reading can be in (a typing slip, not a judgement)
KINDS = {"draw_force": {"draw_mm": (0.0, 150.0), "force_N": (0.0, 1000.0)},
         "bolt_speed": {"bolt_gr": (100.0, 600.0), "speed_mps": (1.0, 100.0)},
         "hand_force": {"force_N": (0.0, 500.0)}}
WAYS = ("pull", "let_down")
OPTIONAL = {"note", "build"}


def check_point(p: Any) -> str | None:
    """What is wrong with one measured point, in words, or None."""
    if not isinstance(p, dict):
        return "a point is a {...} block"
    kind = p.get("kind")
    if kind not in KINDS:
        return f"kind {kind!r}: one of {', '.join(KINDS)}"
    for k, (lo, hi) in KINDS[kind].items():
        v = p.get(k)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not lo <= v <= hi:
            return f"{k} {v!r}: a number from {lo:g} to {hi:g}"
    try:
        dt.date.fromisoformat(p.get("date"))
    except (TypeError, ValueError):
        return f"date {p.get('date')!r}: written 2027-01-10"
    if not isinstance(p.get("tool"), str) or not p["tool"].strip():
        return "tool: what it was read with"
    if kind == "draw_force" and p.get("way", "pull") not in WAYS:
        return f"way {p['way']!r}: pull or let_down"
    if extra := set(p) - set(KINDS[kind]) - OPTIONAL - {"kind", "date", "tool"} - ({"way"} if kind == "draw_force" else set()):
        return f"unknown entry {', '.join(sorted(extra))}"
    return None


def measured_points(build: str = DEFAULT_BUILD, path: Path | None = None) -> dict[str, Any]:
    """{"points": the build's valid points, each labelled measured, "problems": [text]}. No file, or an empty one: none."""
    path = path or POINTS
    if not path.exists():
        return {"points": [], "problems": []}
    try:
        rows = json.loads(path.read_text(encoding="utf-8-sig"))["points"]
        if not isinstance(rows, list):
            raise TypeError("points is not a list")
    except (ValueError, KeyError, TypeError) as exc:
        return {"points": [], "problems": [f"{path.name} cannot be read: {exc}"]}
    points, problems = [], []
    for i, p in enumerate(rows, 1):
        if bad := check_point(p):
            problems.append(f"point {i} left out: {bad}")
        elif p.get("build", DEFAULT_BUILD) == build:
            points.append({**p, **({"way": p.get("way", "pull")} if p["kind"] == "draw_force" else {}), "label": "measured"})
    return {"points": points, "problems": problems}


def ranges(build: str = DEFAULT_BUILD) -> dict[str, Any]:
    """The answer of /api/twin/ranges: {"ranges": the study's file or None for a build it did not solve, "measured": ...}."""
    d = json.loads(RANGES.read_text(encoding="utf-8")) if RANGES.exists() else None
    return {"ranges": d if d and d["build"] == build else None, "measured": measured_points(build)}
