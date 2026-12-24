"""TWIN-TRUTH-FIX: how far short of the rear stop the carriage can turn back with the sear still getting in front of the nut.

latch_contact always cocks to the stop as drawn, so it always latches. This runs its own closing stroke, keeps the sim's
state at every travel step near the stop, and pulls away from there: the last step that still latches is the margin of the
latch, in mm of carriage travel (simulated, rigid outlines). Play's latch pack finds the same point with whole strokes
(toy_latch.solve_latch, reversal.no_return). A part that puts the closing pin that much too far forward costs the same.
"""

from __future__ import annotations

import copy
from typing import Any, Callable

NEAR_MM = 1.0      # states kept from this travel to the stop
AWAY_MM = 3.0      # the sear holds the nut, or not, well before this travel on the way out
START_MM = 8.0     # the closer meets the open nut at 4.8 mm: nothing touches the nut before


def catches(sim, step: float) -> bool:
    """Pull away from this state (a copy: the state is kept) and say whether the nut is held."""
    s = copy.deepcopy(sim)
    s.move_to(AWAY_MM, "pull_away", None, travel_step=step)
    return bool(s.latched)


def turn_back_margin(design, cad, edit: Callable[[dict[str, Any]], None] | None = None) -> dict[str, Any]:
    """{"last_catch_mm", "first_miss_mm"} on the sim's travel steps, last_catch_mm None when it misses at the stop itself.
    ``edit`` changes the sim's cfg in place first (a tolerance)."""
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg, _LatchSim

    cfg = _build_latch_cfg(design, cad)
    cfg["travelMax"] = START_MM
    if edit is not None:
        edit(cfg)
    sim = _LatchSim(cfg)
    sim.reset()
    step = float(design.solver.latch_travel_step_mm)
    n = int(round(NEAR_MM / step))
    sim.move_to(n * step, "approach", None, travel_step=step)
    kept = {n: copy.deepcopy(sim)}
    for k in range(n - 1, -1, -1):
        sim.move_to(k * step, "approach", None, travel_step=step)
        kept[k] = copy.deepcopy(sim)
    if not catches(kept[0], step):
        return {"last_catch_mm": None, "first_miss_mm": 0.0, "nut_at_stop_deg": float(sim.nut.deg)}
    lo, hi = 0, n
    if catches(kept[n], step):
        raise RuntimeError(f"still latches {NEAR_MM} mm short of the stop")
    while hi - lo > 1:
        m = (lo + hi) // 2
        lo, hi = (m, hi) if catches(kept[m], step) else (lo, m)
    return {"last_catch_mm": round(lo * step, 4), "first_miss_mm": round(hi * step, 4), "nut_at_stop_deg": float(sim.nut.deg)}
