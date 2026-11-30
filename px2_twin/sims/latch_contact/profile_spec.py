"""Parametric latch profile specs: regenerate contours from parameters and compare to the committed JSON.

A latch profile spec (``data/cad_snapshots/*.json`` with ``profiles_rel_B``) must be generator-backed:

    {
      "generator": "px2_twin.sims.latch_contact.<module>:<function>",
      "parameters": {...},                 # named feature parameters
      "pivots_B": {"nut": [x, z], "sear": [x, z], "trigger": [x, z]},
      "profiles_rel_B": {"nut": [[x, z], ...], "sear": [...], "trigger": [...]}
    }

``<function>(parameters) -> {"pivots_B": ..., "profiles_rel_B": ...}``. Hand-placed vertex lists are not
accepted (brief v2 section 4 Gate 2 / section 5.4).
"""

from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any, Callable

import numpy as np

ALLOWED_PREFIX = "px2_twin."
GEOM_TOL_MM = 1e-6


def is_latch_profile_spec(raw: dict[str, Any]) -> bool:
    return isinstance(raw, dict) and "profiles_rel_B" in raw


def load_generator(ref: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    mod_name, _, fn_name = ref.partition(":")
    if not mod_name.startswith(ALLOWED_PREFIX) or not fn_name:
        raise ValueError(f"generator must be 'px2_twin.<module>:<function>', got {ref!r}")
    return getattr(importlib.import_module(mod_name), fn_name)


def regenerate(raw: dict[str, Any]) -> dict[str, Any]:
    if "generator" not in raw or "parameters" not in raw:
        raise ValueError("latch profile spec has no 'generator' + 'parameters' (hand-placed vertex lists are not accepted)")
    return load_generator(raw["generator"])(raw["parameters"])


def compare(raw: dict[str, Any], regen: dict[str, Any], tol: float = GEOM_TOL_MM) -> list[str]:
    """Differences between committed geometry and regenerated geometry (empty list = identical within tol)."""
    diffs: list[str] = []
    for part in ("nut", "sear", "trigger"):
        a = np.asarray(raw["pivots_B"][part], dtype=float)
        b = np.asarray(regen["pivots_B"][part], dtype=float)
        if a.shape != b.shape or np.max(np.abs(a - b)) > tol:
            diffs.append(f"pivot {part}: {a.tolist()} vs {b.tolist()}")
        pa = np.asarray(raw["profiles_rel_B"][part], dtype=float)
        pb = np.asarray(regen["profiles_rel_B"][part], dtype=float)
        if pa.shape != pb.shape:
            diffs.append(f"profile {part}: {pa.shape[0]} vs {pb.shape[0]} vertices")
        elif np.max(np.abs(pa - pb)) > tol:
            diffs.append(f"profile {part}: max vertex deviation {float(np.max(np.abs(pa - pb))):.3g} mm")
    return diffs


def verify_file(path: Path) -> list[str]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return compare(raw, regenerate(raw))
