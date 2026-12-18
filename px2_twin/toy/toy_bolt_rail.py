"""TOY-SHOT: the toy pack's ``bolt_rail`` part, the rule for putting a bolt on the rail in Play.

The timeline puts the bolt on the rail only where the carriage is out of the bolt's way: in its stow segment,
``carriage_to_string_clearance_mm`` (stow_kinematics' ``plate_to_string_clr_mm``, raw per sample) at least
``BOLT_SHAFT_R_MM`` (px2_twin/core/cycle_smooth.py; see cycle_adapters' ``_smooth_parts``). Play's "Load bolt" control
follows the same rule at the lever's current position, so the page reads both from this part, never typed in:

- ``tables.clearance``: stow_kinematics' own samples, ``rear_pin_x_B`` (mm) and ``plate_to_string_clr_mm`` (mm), as
  the sim gives them (ascending in x). The timeline interpolates its stow track linearly in ``progress``; the sim's
  rear-pin x is a column of the same track, so between two samples both are linear in progress and the clearance is
  linear in x: the page's look-up (linear in x between the same samples) equals the timeline's at every x. The error is
  measured at every interval's midpoint in progress against the timeline's own Track (0 by construction).
- ``manifest.bolt_shaft_r_mm``: ``cycle_smooth.BOLT_SHAFT_R_MM`` with its provenance (assumed design value).

Nothing is re-derived and no sim output changes.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from px2_twin.twin import toy_pack as TP

BOLT_RAIL_VERSION = "1.0.0"


def bolt_rail_from(sk: dict[str, Any], sim_versions: dict[str, str] | None = None) -> dict[str, Any]:
    """The pack from a stow_kinematics output (its ``samples``)."""
    from px2_twin.core import cycle_smooth as cs_mod
    from px2_twin.core.cycle_adapters import adapt_stow_kinematics

    t0 = time.perf_counter()
    smp = sorted(sk["samples"], key=lambda s: float(s["rear_pin_x_B"]))
    xs = np.array([float(s["rear_pin_x_B"]) for s in smp])
    clr = np.array([float(s["plate_to_string_clr_mm"]) for s in smp])
    if np.any(np.diff(xs) <= 0):
        raise TP.ToyPackRefused("stow_kinematics rear_pin_x_B is not strictly monotone: no look-up on x")
    # the timeline's own track (linear in progress) at every interval's midpoint in progress, against linear in x
    track = adapt_stow_kinematics(sk).by_progress
    keys = list(track.keys)
    worst, at = 0.0, None
    for a, b in zip(keys, keys[1:]):
        row = track.at(0.5 * (a + b))
        x, ref = float(row["rear_pin_x_B"]), float(row["plate_to_string_clr_mm"])
        d = abs(float(np.interp(x, xs, clr)) - ref)
        if d >= worst:
            worst, at = d, x
    src = "stow_kinematics samples (plate_to_string_clr_mm: plate vs string at brace, raw per sample)"
    tab = {"x": {"name": "rear_pin_x_B", "unit": "mm", "values": xs.tolist()},
           "columns": {"clearance_mm": {"unit": "mm", "kind": "pose", "provenance": "simulated", "basis": "sim",
                                        "source": src, "values": clr.tolist()}},
           "interp": "linear between the sim's samples (not uniform: binary search)",
           "valid": [float(xs[0]), float(xs[-1])],
           "error": {"clearance_mm": {"bound": TP.T_GRID_FLOORS["mm"], "measured": worst, "unit": "mm", "at_x": at,
                                      "against": "the timeline's stow track (adapt_stow_kinematics, linear in "
                                                 "progress) at every interval's midpoint", "n_check": len(keys) - 1}}}
    m = {"part": "bolt_rail", "toy_pack_version": TP.TOY_PACK_VERSION, "bolt_rail_version": BOLT_RAIL_VERSION,
         "sim_versions": sim_versions or {},
         "bolt_shaft_r_mm": {"value": float(cs_mod.BOLT_SHAFT_R_MM), "unit": "mm", "provenance": "assumed",
                             "source": "px2_twin.core.cycle_smooth.BOLT_SHAFT_R_MM (BAL-08 shaft od / 2, design value)"},
         "rule": "a bolt goes on the rail where the string is latched and clearance_mm >= bolt_shaft_r_mm at the "
                 "rear-pin x of the lever's position (the timeline's rule: cycle_adapters _smooth_parts); outside the "
                 "table (straight slots) the carriage is in the string's path: no bolt",
         "bake_s": round(time.perf_counter() - t0, 3)}
    return {"manifest": m, "tables": {"clearance": tab}}


def bake_bolt_rail(name: str) -> dict[str, Any]:
    from px2_twin.twin.build import run_build

    res = run_build(name)
    p = bolt_rail_from(res.sims["stow_kinematics"], res.summary["build"]["sim_versions"])
    p["manifest"]["build"] = name
    return p


TP.BAKERS["bolt_rail"] = bake_bolt_rail   # get_pack(name, "bolt_rail"); registered on import
