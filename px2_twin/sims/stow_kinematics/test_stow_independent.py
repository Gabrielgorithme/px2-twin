"""STOW-01 tests: the sim against an independent route (independent.py, which does not import sim.py),
against the CAD as built, and the as-built plate input.

Each test names the mutation of sim.py it was run against (docs/stow/stow.md, section Tests, has the
mutation runs and their results).
"""

from __future__ import annotations

import json
import math
from functools import lru_cache

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.stow_kinematics import independent as I
from px2_twin.sims.stow_kinematics.sim import SIM as STOW_SIM

PRESETS = ["frozen_2026_11_29", "asbuilt_2026_12_01"]


@lru_cache(maxsize=None)
def _run(preset: str, steps: int | None = None):
    cad = load_snapshot()
    design = load_preset(preset)
    if steps is not None:
        design = design.model_copy(update={"solver": design.solver.model_copy(update={"stow_steps": steps})})
    df, _ = DRAW_SIM.run(design, cad, {})
    out, checks = STOW_SIM.run(design, cad, {"draw_force": df})
    inp = I.inputs_from(design, df.brace.x_B, string_r=float(cad.hook_pin_r_mm))
    rings = I.sim_plate_rings_C(design.carriage.dx, design.carriage.zF - design.carriage.zR)
    return design, out, {c.id: c for c in checks}, inp, rings


@pytest.mark.parametrize("preset", PRESETS)
def test_poses_match_closed_form(preset):
    """Mutations caught: M1 rear-pin branch flipped (d2x = d1x + sqrt), M2 tilt sign flipped,
    M3 closer rod placed with the upright pose (tilt 0)."""
    _, out, _, inp, _ = _run(preset)
    n = len(out.samples) - 1
    for i in (0, n // 2, n):
        s = out.samples[i]
        ps = I.pose(inp, s.progress)
        closer = ps.to_B([inp.closer_C])[0]
        assert abs(s.rear_pin_x_B - ps.rear[0]) < 1e-9
        assert abs(s.front_pin_x_B - ps.front[0]) < 1e-9 and abs(s.front_pin_z_B - ps.front[1]) < 1e-9
        assert abs(s.tilt_deg - ps.tilt_deg) < 1e-9
        assert abs(s.closer_rod_x_B - closer[0]) < 1e-9 and abs(s.closer_rod_z_B - closer[1]) < 1e-9


@pytest.mark.parametrize("preset", PRESETS)
def test_stowed_pose_against_cad_as_built(preset):
    """The sim's stowed pose against the CAD saved stow pose (asbuilt snapshot linkage.pins_at_stow_B).
    Known offset: the sim places the front arc from the simulated brace, 0.0376 mm behind the CAD arc centre;
    the bound 0.05 mm is that offset plus 0.0124. Mutation caught: M4 arc swept to 105 deg instead of arc_deg."""
    _, out, _, _, _ = _run(preset)
    a1 = json.loads(I.SNAP_ASBUILT.read_text(encoding="utf-8"))
    pins = {k: v["value"] for k, v in a1["linkage"]["pins_at_stow_B"].items()}
    assert abs(out.stowed_rear_pin_x_B - pins["rear_pin"][0]) < 0.05
    assert abs(out.stowed_front_pin_B[0] - pins["front_pin"][0]) < 0.05
    assert abs(out.stowed_front_pin_B[1] - pins["front_pin"][1]) < 0.05
    assert abs(out.stowed_closer_rod_B[0] - pins["closer_rod"][0]) < 0.05
    assert abs(out.stowed_closer_rod_B[1] - pins["closer_rod"][1]) < 0.05
    assert abs(out.stowed_tilt_deg - a1["linkage"]["carriage_tilt_stow_deg"]["value"]) < 0.01


@pytest.mark.parametrize("preset", PRESETS)
def test_crank_margin_closed_form(preset):
    """crank margin = crank R + midarm L - |pivot - rear pin| at the stowed pose.
    Mutation caught: M5 margin evaluated at the catch pose (first sample) instead of the stowed one."""
    _, out, checks, inp, _ = _run(preset)
    ps = I.pose(inp, 1.0)
    assert abs(out.crank_reach_margin_mm - I.crank_margin(inp, ps)) < 1e-9
    assert checks["stow_crank_margin"].value == round(I.crank_margin(inp, ps), 2)


@pytest.mark.parametrize("preset", PRESETS)
def test_stowed_top_independent(preset):
    """Top z of the placed plate at stow. Mutation caught: M6 plate rotated by -tilt."""
    _, out, _, inp, rings = _run(preset)
    assert abs(out.stowed_top_z_B - I.stowed_top(inp, rings, I.pose(inp, 1.0))) < 1e-9


@pytest.mark.parametrize("preset", PRESETS)
def test_clearance_matches_exact_distance(preset):
    """Plate-to-string distance at mid-stow and stowed: the sim's 64-gon string (shapely buffer) reads at most
    1.5 * (1 - cos(pi/64)) = 0.0018 mm more than a true circle. Mutation caught: M7 string centre at
    z = zs - zR (carriage frame value used in B)."""
    _, out, _, inp, rings = _run(preset)
    n = len(out.samples) - 1
    for i in (n // 2, n):
        s = out.samples[i]
        c, _, _ = I.clearance_at(inp, rings, s.progress, (inp.brace_x, inp.zs))
        assert -1e-6 <= s.plate_to_string_clr_mm - c <= 1.5 * (1 - math.cos(math.pi / 64)) + 1e-6


@pytest.mark.parametrize("preset", PRESETS)
def test_return_clearance_against_step_free_minimum(preset):
    """The check is a sample minimum over |tilt| > 2 deg. It must not be below the step-free minimum and
    may exceed it only by what one step of tilt allows (0.06 mm at 360 steps, measured 0.057).
    Mutations caught: M8 tilt exclusion 2.0 -> 0.5 deg; M9 minimum taken over all samples (no exclusion)."""
    _, out, checks, inp, rings = _run(preset)
    exact, p_at, p_excl = I.min_clearance_continuous(inp, rings, (inp.brace_x, inp.zs))
    assert out.min_return_clearance_mm >= exact - 2e-3
    assert out.min_return_clearance_mm - exact < 0.06
    # the minimum sits on the exclusion boundary (documented in docs/stow/stow.md)
    assert abs(p_at - p_excl) < 1e-6
    assert abs(out.min_return_clearance_at - p_excl) <= 1.0 / (len(out.samples) - 1) + 1e-12


@pytest.mark.parametrize("preset", PRESETS)
def test_lever_floor_against_exact(preset):
    """Front-slot bottom where the front pin is under the lever tip: the sample minimum is above the exact
    continuous value by less than one step of arc (Rc * step * sin(phi*) / ... bounded by Rc * step).
    Mutation caught: M10 slot half-width left out of the floor value."""
    design, out, _, inp, _ = _run(preset)
    exact, _ = I.lever_floor_exact(inp)
    step = math.radians(design.stow.arc_deg / design.solver.stow_steps)
    assert exact - 1e-9 <= out.slot_bottom_min_z_under_lever_B <= exact + inp.Rc * step + 1e-9


def test_convergence_step_halved_twice():
    """Checks at 360, 720, 1440 steps on the as-built preset: every check moves by less than its margin.
    Mutation caught: M11 stow_steps ignored (n fixed at 30) -> return clearance moves 0.6 mm."""
    vals = {}
    for steps in (360, 720, 1440):
        _, _, checks, _, _ = _run("asbuilt_2026_12_01", steps)
        vals[steps] = checks
    for cid in ("stow_top_height", "stow_return_clearance", "stow_crank_margin", "stow_lever_floor"):
        v = [vals[s][cid].value for s in vals]
        m = min(abs(vals[s][cid].margin) for s in vals)
        assert max(v) - min(v) < m, (cid, v, m)
    _, _, _, inp, rings = _run("asbuilt_2026_12_01")
    exact, _, _ = I.min_clearance_continuous(inp, rings, (inp.brace_x, inp.zs))
    assert abs(vals[1440]["stow_return_clearance"].value - exact) <= 0.02


def test_asbuilt_plate_input():
    """The as-built PlateSliderV3 outline lands on the three CAD pins (residual < 1e-3 mm), keeps the CAD face
    area, and differs from the plate the sim uses (Hausdorff > 3 mm): the input difference is real and stays
    documented, not adopted. The sim's plate area (398.0 mm2, docs/stow/stow.md 3.2) is pinned so a change of
    the sim's plate input is seen; when CORE replaces it with the as-built outline, update this test and the doc.
    Mutation caught: M13 sim plate built from the as-built outline (area 352 + bar)."""
    from shapely.geometry import Polygon

    from px2_twin.sims.stow_kinematics.asbuilt_plate import load_asbuilt_plate_C

    poly, meta = load_asbuilt_plate_C()
    assert meta["pin_fit_residual_mm"] < 1e-3
    assert abs(meta["det"] - 1.0) < 1e-9
    assert abs(poly.area - 352.35) < 0.05
    _, out, _, _, _ = _run("asbuilt_2026_12_01")
    sim_plate = Polygon(out.plate_local_with_bridge_C)
    assert abs(sim_plate.area - 397.98) < 0.05
    assert sim_plate.exterior.hausdorff_distance(poly.exterior) > 3.0


def test_seat_contact_at_catch_is_by_construction():
    """At the catch the sim puts the string centre on the seat point (hx, zs - zR); the wall of the as-built
    hook is then at the string surface (|clearance| < 0.02 mm). Mutation caught: M12 catch rear pin x =
    brace_x + hx (sign of hx flipped) -> the plate is 5.6 mm off the string at catch."""
    _, out, _, inp, _ = _run("asbuilt_2026_12_01")
    s0 = out.samples[0]
    assert abs(s0.string_seat_x_B - inp.brace_x) < 1e-9 and abs(s0.string_seat_z_B - inp.zs) < 1e-9
    rings_ab, _ = I.asbuilt_plate_rings_C()
    c, _, _ = I.clearance_at(inp, rings_ab, 0.0, (inp.brace_x, inp.zs))
    assert abs(c) < 0.02
