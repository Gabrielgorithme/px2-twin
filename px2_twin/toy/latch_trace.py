"""TOY-LATCH-TAB: latch_contact's own stepping, recorded at every travel step (not only at its frame spacing).

latch_contact (px2_twin/sims/latch_contact/sim.py) moves the carriage in travel steps (``move_to``) and settles the
nut, sear and trigger after each step with its kinematic ``relax`` loop (wedging and friction-cone rule, springs as
angle nudges, no forces). Its frames are snapshots every 0.05 / 0.15 / 1.0 mm. This module runs the SAME sim object
(``_LatchSim`` built by the sim's own ``_build_latch_cfg``) with the same ``move_to`` and ``relax`` calls and records
the state after every relax that ``move_to`` makes (one per travel step), so the toy pack can be checked against
the sim between the build's frames, and so reversal runs (approach to a travel, then back) can be made.

Nothing here changes the sim: the recorder wraps the instance's ``relax`` and calls the original unchanged.
"""

from __future__ import annotations

import math
from typing import Any

from px2_twin.core.frames import DEFAULT_NUT_ORIGIN_B, n_to_b

DEG = math.pi / 180.0


def make_sim(design, cad):
    """The sim object latch_contact.run builds (same cfg), reset to its start (carriage at tMax, nut open)."""
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg, _LatchSim

    sim = _LatchSim(_build_latch_cfg(design, cad))
    sim.reset()
    return sim


CONTACT_MM = 0.01   # a pair counts as touching at a gap below this (the sim's relax leaves up to TOL 0.004 overlap)


def closer_contact(sim) -> dict[str, Any] | None:
    """The closer bushing against the nut at the sim's current pose, with the sim's own geometry functions: gap
    (``_bush_gap``: smallest signed distance of the bushing's points to the nut outline; negative = overlap) and, when
    they overlap, the sim's ``_deepest`` point. None when the build has no closer bushing."""
    from px2_twin.sims.latch_contact.sim import _deepest

    for body in sim.bush:
        if body.name == "closer bushing":
            d = _deepest(body, sim.nut)
            if d and d["depth"] > 0.0:
                p = n_to_b(d["x"], d["y"], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
                return {"gap": -float(d["depth"]), "x_B": float(p[0]), "z_B": float(p[1])}
            # apart (or touching within the relax tolerance): sim._bush_gap's arithmetic, keeping the nearest point
            import numpy as np

            nut, pts = sim.nut, body.g.pts
            wx = body.px + pts[:, 0] * body.c - pts[:, 1] * body.s
            wy = body.py + pts[:, 0] * body.s + pts[:, 1] * body.c
            lx = (wx - nut.px) * nut.c + (wy - nut.py) * nut.s
            ly = -(wx - nut.px) * nut.s + (wy - nut.py) * nut.c
            d_arr, _, _ = nut.g.sd_batch(lx, ly)
            k = int(np.argmin(d_arr))
            p = n_to_b(float(wx[k]), float(wy[k]), nut_origin_b=DEFAULT_NUT_ORIGIN_B)
            return {"gap": float(d_arr[k]), "x_B": float(p[0]), "z_B": float(p[1])}
    return None


def closer_rod_contact(sim) -> dict[str, Any] | None:
    """The closer rod (the kinematic pin the closer bushing sits on) against the nut: the sim's nut_contact (gap,
    outward normal); the contact point is the rod circle's point along that normal."""
    for pin in sim.kinematic_circles():
        if pin["name"] == "closer rod":
            ct = sim.nut_contact(pin["x"], pin["y"], pin["r"])
            px, py = pin["x"] - ct["nx"] * pin["r"], pin["y"] - ct["ny"] * pin["r"]
            p = n_to_b(px, py, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
            return {"gap": float(ct["gap"]), "x_B": float(p[0]), "z_B": float(p[1])}
    return None


def state(sim, seq: int, leg: int) -> dict[str, Any]:
    """The sim's state in the toy pack's terms (B frame, unrounded)."""
    rp = n_to_b(sim.pose["x"], sim.pose["y"], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    sb = n_to_b(sim.sx, sim.sy, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    cc = closer_contact(sim)
    cr = closer_rod_contact(sim)
    return {
        "seq": seq, "leg": leg, "t_mm": float(sim.t), "dir": int(sim.dir),
        "rear_pin_x_B": float(rp[0]), "rear_pin_z_B": float(rp[1]), "tilt_deg": float(-sim.pose["phi"] / DEG),
        "nut_deg": float(sim.nut.deg),
        "sear_deg": float(sim.searB.deg) if sim.searB is not None else None,
        "trigger_deg": float(sim.trigB.deg) if sim.trigB is not None else None,
        "string_x_B": float(sb[0]), "string_z_B": float(sb[1]),
        "holder": sim.holder, "held": bool(sim.held), "latched": bool(sim.latched),
        "closer_gap_mm": None if cc is None else cc["gap"],
        "closer_x_B": None if cc is None else cc["x_B"], "closer_z_B": None if cc is None else cc["z_B"],
        "closer_rod_gap_mm": None if cr is None else cr["gap"],
        "closer_rod_x_B": None if cr is None else cr["x_B"], "closer_rod_z_B": None if cr is None else cr["z_B"],
    }


def run_legs(design, cad, legs: list[tuple[float, str]], travel_step: float, sim=None) -> list[dict[str, Any]]:
    """Run ``move_to(target, phase)`` for each leg in turn (the sim's own calls, its own step schedule) and record
    the state after every travel step. legs e.g. [(0.0, "approach"), (40.0, "pull_away")] is the build's closing
    and pull-away stroke (auto_test also relaxes 60 iterations at the rear stop; pass (None, "relax60") for it)."""
    sim = make_sim(design, cad) if sim is None else sim
    rec: list[dict[str, Any]] = [state(sim, 0, -1)]
    orig = sim.relax
    leg_i = [0]

    def relax(iters: int) -> None:
        orig(iters)
        rec.append(state(sim, len(rec), leg_i[0]))

    for i, (target, phase) in enumerate(legs):
        leg_i[0] = i
        if phase == "relax60":
            orig(60)
            rec.append(state(sim, len(rec), i))
            continue
        sim.relax = relax
        try:
            sim.move_to(float(target), phase, None, travel_step=travel_step)
        finally:
            sim.relax = orig
    return rec
