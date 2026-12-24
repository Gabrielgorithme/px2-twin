"""BOLT-CARRIAGE: how far the carriage is under a bolt on the rail. The ONE rule for the timeline and Play.

A bolt is on the rail only where ``clearance_mm`` >= 0, and with a bolt on, the lever stops where it reaches 0. The
timeline (cycle_adapters ``_smooth_parts``) asks it at its own carriage pose; Play reads it as a table (toy pack
``bolt_rail``). Until 12-24 both compared the carriage with the string at brace, which is not where the bolt is.

The bolt counts as reaching forward without end: it slides in from the front, and the longest one ends past the carriage.
So one rule holds for every bolt. A shorter bolt is met a little later or at the same place, never earlier.

Carriage: ``bolt_carriage.json``, cut from the CAD export by px2_twin/web/3d/checks/bolt_carriage.py. Bolt: its drawn
rest line and the shaft, saddle and vane sizes of px2_twin/sims/bolt/bolts_v1.json (design values, assumed).
"""
from __future__ import annotations

import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

DATA = Path(__file__).with_name("bolt_carriage.json")
# the build caches are keyed by the code, not by this data file: new data needs its hash here, and so a new key
DATA_SHA256 = "e4ae84e26fff4cba2a730a10991f29f664b01690ab8c66c7ac3e9b9fed8290ef"
BOLTS = Path(__file__).resolve().parents[1] / "sims" / "bolt" / "bolts_v1.json"
HALF_WIDTH_MM = 9.25             # half the bolt's width over its two lower vanes (tip r 10.5 at 60 deg from up)
AXIS_Z0, AXIS_SLOPE = 26.1073, 0.003043  # the drawn bolt's axis height z = z0 + slope x (bolt sim display_pose, BOLT-NOCK)


@lru_cache(maxsize=1)
def _bolt() -> dict:
    d = json.loads(BOLTS.read_text(encoding="utf-8"))
    return {"r": d["shaft"]["od_mm"] / 2, **{k: d["vanes"][k] for k in ("saddle_flat_z_mm", "saddle_bore_mm", "saddle_wall_mm",
                                                                        "thickness_mm", "angles_deg")}}


def bolt_underside(y: float) -> float:
    """Lowest point of the bolt at |y|, from its axis (mm, + up): the shaft, then the saddle, then a lower vane."""
    b, y = _bolt(), abs(y)
    if y <= b["r"]:
        return -math.sqrt(b["r"] ** 2 - y * y)
    a = math.radians(max(b["angles_deg"]))
    vane = y / math.tan(a) - b["thickness_mm"] / 2 / math.sin(a)
    return min(vane, b["saddle_flat_z_mm"]) if y <= b["saddle_bore_mm"] / 2 + b["saddle_wall_mm"] else vane


@lru_cache(maxsize=1)
def _layers():
    raw = DATA.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DATA_SHA256:
        raise RuntimeError(f"{DATA.name} is not the file DATA_SHA256 names: write its new hash there")
    d = json.loads(raw)
    return [(np.array(q["xz"], float), bolt_underside(q["y"])) for q in d["layers"]]


def clearance_mm(rear_x: float, rear_z: float, tilt_deg: float) -> float:
    """Height left between the carriage (rear pin at rear_x, rear_z; tilt as the contract's angle_deg) and a bolt on the
    rail, the smallest over the bolt's width (mm). Negative: the carriage stands in the bolt's place."""
    t = math.radians(tilt_deg)
    c, s = math.cos(t), math.sin(t)
    best = math.inf
    for p, under in _layers():
        x, z = rear_x + c * p[:, 0] - s * p[:, 1], rear_z + s * p[:, 0] + c * p[:, 1]
        best = min(best, float((AXIS_Z0 + AXIS_SLOPE * x + under - z).min()))
    return best
