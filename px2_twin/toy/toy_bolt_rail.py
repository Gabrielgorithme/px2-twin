"""TOY-SHOT, BOLT-CARRIAGE: the toy pack's ``bolt_rail`` part, where a bolt can be on the rail in Play.

The rule is px2_twin/core/bolt_carriage.py's, the same the timeline asks (cycle_adapters ``_smooth_parts``): the height
left between the drawn carriage and a bolt on the rail is at least 0. Play's "Load bolt" follows it, and with a bolt on
the lever stops where it reaches 0. The page reads it from this part, never typed in:

- ``tables.clearance``: that height (mm) at stow_kinematics' own samples, on ``rear_pin_x_B`` (mm, ascending). The page
  looks it up linearly in x. The error is measured at every interval's midpoint in progress against the rule itself on
  the timeline's own Track (rear pin and tilt linear in progress).

No sim output changes.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from px2_twin.twin import toy_pack as TP

BOLT_RAIL_VERSION = "2.0.0"  # 2.0.0 BOLT-CARRIAGE: carriage against the bolt (was carriage against the string at brace)


def bolt_rail_from(sk: dict[str, Any], sim_versions: dict[str, str] | None = None) -> dict[str, Any]:
    """The pack from a stow_kinematics output (its ``samples``)."""
    from px2_twin.core.bolt_carriage import DATA_SHA256, clearance_mm
    from px2_twin.core.cycle_adapters import adapt_stow_kinematics

    def rule(row) -> float:
        return clearance_mm(float(row["rear_pin_x_B"]), float(row["rear_pin_z_B"]), float(row["tilt_deg"]))

    t0 = time.perf_counter()
    smp = sorted(sk["samples"], key=lambda s: float(s["rear_pin_x_B"]))
    xs = np.array([float(s["rear_pin_x_B"]) for s in smp])
    clr = np.array([rule(s) for s in smp])
    if np.any(np.diff(xs) <= 0):
        raise TP.ToyPackRefused("stow_kinematics rear_pin_x_B is not strictly monotone: no look-up on x")
    if np.count_nonzero(np.diff(clr >= 0.0)) != 1 or clr[-1] < 0.0:
        raise TP.ToyPackRefused("the carriage does not clear the bolt once and for all on its way to the stow stop")
    track = adapt_stow_kinematics(sk).by_progress
    keys = list(track.keys)
    worst, at = 0.0, None
    for a, b in zip(keys, keys[1:]):
        row = track.at(0.5 * (a + b))
        x = float(row["rear_pin_x_B"])
        d = abs(float(np.interp(x, xs, clr)) - rule(row))
        if d >= worst:
            worst, at = d, x
    src = "px2_twin.core.bolt_carriage.clearance_mm (drawn carriage under a bolt on the rail) at stow_kinematics' samples"
    tab = {"x": {"name": "rear_pin_x_B", "unit": "mm", "values": xs.tolist()},
           "columns": {"clearance_mm": {"unit": "mm", "kind": "pose", "provenance": "simulated", "basis": "derived",
                                        "source": src, "values": clr.tolist()}},
           "interp": "linear between the sim's samples (not uniform: binary search)",
           "valid": [float(xs[0]), float(xs[-1])],
           "error": {"clearance_mm": {"bound": TP.T_GRID_FLOORS["mm"], "measured": worst, "unit": "mm", "at_x": at,
                                      "against": "the rule on the timeline's stow track (adapt_stow_kinematics, linear "
                                                 "in progress) at every interval's midpoint", "n_check": len(keys) - 1}}}
    m = {"part": "bolt_rail", "toy_pack_version": TP.TOY_PACK_VERSION, "bolt_rail_version": BOLT_RAIL_VERSION,
         "sim_versions": sim_versions or {}, "carriage_outline_sha256": DATA_SHA256,
         "rule": "a bolt goes on the rail where the string is latched and clearance_mm >= 0 at the rear-pin x of the "
                 "lever's position, and with a bolt on the lever goes back no further (the timeline's rule: "
                 "px2_twin/core/bolt_carriage.py); outside the table (straight slots) the carriage is in the bolt's place",
         "bake_s": round(time.perf_counter() - t0, 3)}
    return {"manifest": m, "tables": {"clearance": tab}}


def bake_bolt_rail(name: str) -> dict[str, Any]:
    from px2_twin.twin.build import run_build

    res = run_build(name)
    p = bolt_rail_from(res.sims["stow_kinematics"], res.summary["build"]["sim_versions"])
    p["manifest"]["build"] = name
    return p


TP.BAKERS["bolt_rail"] = bake_bolt_rail   # get_pack(name, "bolt_rail"); registered on import
