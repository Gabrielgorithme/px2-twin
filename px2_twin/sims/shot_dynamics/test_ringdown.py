"""TWIN-RING tests: the shot run on past BAL-03's end (shot_dynamics.ringdown) continues BAL-03's own run without a
seam, stops on a stated reason (settled, or the model's valid end) and returns only samples past BAL-03's end; the
options it uses leave every default run of BAL-11's module unchanged."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.losses import LossOptions, simulate_losses
from px2_twin.sims.shot_dynamics.model import simulate
from px2_twin.sims.shot_dynamics.ringdown import (REASONS, SETTLE_FRAC, dry_fields, dry_table, ring_fields, ring_table,
                                                  ringdown, string_tangent)
from px2_twin.sims.shot_dynamics.sim import GRAIN_G, _row, simulate_kwargs, timeline

X_L = -183.135
E = 19.567
Z_L = 25.5


@pytest.fixture(scope="module")
def ctx():
    d = load_preset("frozen_2026_11_29")
    s = solve_family(d, load_snapshot(), 1.25, 3.5236)
    f = s.fields(300e3)
    kw = simulate_kwargs()
    bolt, dry = simulate(f, 250 * GRAIN_G, E, X_L, **kw), simulate(f, 0.0, E, X_L, **kw)
    base = {"E_shot_J": E, "latched_string_x_B": X_L, "dt_us": kw["dt_us"],
            "rows": [_row(bolt, {}, None).model_dump()], "timeline": [x.model_dump() for x in timeline(f, bolt, Z_L)],
            "dry_fire": _row(dry, {}, None).model_dump(),
            "dry_fire_timeline": [x.model_dump() for x in timeline(f, dry, Z_L)]}
    fr = ring_fields(s, 300e3, ring_table(s))
    return {"s": s, "f": f, "base": base, "bolt": ringdown(fr, s, base, 250.0), "dry": ringdown(fr, s, base, None)}


def test_defaults_of_the_loss_module_are_unchanged(ctx):
    """The TWIN-RING options are off by default: no history, no stop_reason key, BAL-03's numbers."""
    r = simulate_losses(ctx["f"], ctx["s"], LossOptions(), 154 * GRAIN_G, E, X_L)
    a = simulate(ctx["f"], 154 * GRAIN_G, E, X_L)
    assert r.history == {} and "stop_reason" not in r.flags
    assert math.isclose(r.v_bolt_mps, a.v_bolt_mps, rel_tol=1e-9)


@pytest.mark.parametrize("case", ["bolt", "dry"])
def test_ringdown_continues_bal03_without_a_seam(ctx, case):
    s = ctx[case]["summary"]
    seam = s["seam_vs_bal03"]
    tl = ctx["base"]["timeline" if case == "bolt" else "dry_fire_timeline"]
    assert seam["n"] == len(tl)  # every BAL-03 timeline sample was compared
    assert seam["Tp_N"] < 0.5 and seam["beta_mm"] < 1e-3 and seam["nock_x_mm"] < 1e-3, seam


@pytest.mark.parametrize("case", ["bolt", "dry"])
def test_ringdown_samples_are_past_the_audited_end_and_stop_on_a_stated_reason(ctx, case):
    r = ctx[case]
    s, smp = r["summary"], r["samples"]
    t = [x["time_s"] for x in smp]
    assert t and t[0] > s["audited_end_ms"] * 1e-3 and all(b > a for a, b in zip(t, t[1:]))
    assert t[-1] <= s["run_end_ms"] * 1e-3 + 1e-9
    assert s["stop_reason"] in REASONS and s["stop_reason_text"] == REASONS[s["stop_reason"]]
    assert s["energy_residual_max_J"] <= s["residual_tol_J"]
    if s["settled"]:
        assert s["end_tip_fraction"] <= SETTLE_FRAC + 1e-9 and s["end_nock_fraction"] <= SETTLE_FRAC + 1e-9
        assert s["run_end_ms"] - s["settled_t_ms"] >= s["settle_quiet_ms"] - 0.02
    else:
        assert s["stop_reason"] in ("left_tables", "extrapolated", "residual", "cap")
    for k in ("Tp_N", "Ts_N", "pin_N", "clamp_N"):
        p = s["peaks_after_audited_end"][k]
        assert p["t_ms"] > s["audited_end_ms"] * (1 - 1e-12)
    # the peaks are over every 10 us record, so no sample (200 us apart) exceeds them
    for k in ("Tp_N", "Ts_N"):
        assert s["peaks_after_audited_end"][k]["value"] >= max(x[k] for x in smp) - 1e-9
    pin = max(math.hypot(*x["pin_load_xy_N"]) for x in smp)
    assert s["peaks_after_audited_end"]["pin_N"]["value"] >= pin - 1e-6


def test_dry_fire_ends_inside_the_stretch_table(ctx):
    """The dry fire goes past brace by several mm of beta; its run ends no later than the table's edge."""
    s = ctx["dry"]["summary"]
    assert s["audited_end_ms"] == pytest.approx(ctx["base"]["dry_fire"]["t_exit_ms"])
    assert s["beta_min_mm"] >= -6.0 - 0.5
    assert s["stop_reason"] != "cap"


# ---------------------------------------------------------------------------------------- DRYFIRE-RING
@pytest.fixture(scope="module")
def dry_ctx(ctx):
    """The dry fire on its own table (solved past-brace poses, string far in front of brace): the twin's step and half of it."""
    s, cad = ctx["s"], load_snapshot()
    from px2_twin.sims.draw_force.sim import _build_cam_polylines

    d = load_preset("frozen_2026_11_29")
    polys = _build_cam_polylines(cad.cam, step=d.solver.cam_polyline_step_mm)
    f = dry_fields(s, 300e3, dry_table(s, d, cad, polys))
    half = dict(ctx["base"], dt_us=ctx["base"]["dt_us"] / 2)
    return {"f": f, "a": ringdown(f, s, ctx["base"], None), "b": ringdown(f, s, half, None, dt_after_us=0.5)}


def test_dry_fire_settles_closes_energy_and_half_step_agrees(dry_ctx):
    a, b = dry_ctx["a"]["summary"], dry_ctx["b"]["summary"]
    for s in (a, b):
        assert s["stop_reason"] == "settled" and s["energy_residual_max_J"] <= s["residual_tol_J"], s["stop_reason_text"]
        assert s["beta_min_mm"] >= s["beta_solved_mm"]  # never past the solved poses
    # the motion at half the step, over the first 100 ms: within 3 mm at the nock, about 2 % of its first swing (157 mm).
    # Later the slack string's catches amplify any difference, so on this stiff-string build the settle time itself moves
    # with the step (247 / 269 / 279 ms at 1 / 0.5 / 0.25 us); on p2_sized at the twin's EA it does not (ring.json)
    ta, xa = (np.array([v(x) for x in dry_ctx["a"]["samples"]]) for v in (lambda x: x["time_s"], lambda x: x["nock_B"][0]))
    tb, xb = (np.array([v(x) for x in dry_ctx["b"]["samples"]]) for v in (lambda x: x["time_s"], lambda x: x["nock_B"][0]))
    m = ta < 0.1
    assert m.sum() > 500 and abs(xa[m] - np.interp(ta[m], tb, xb)).max() < 3.0
    assert a["beta_min_mm"] == pytest.approx(b["beta_min_mm"], rel=0.01)
    for k, v in a["first_stop_peaks_N"].items():
        assert v == pytest.approx(b["first_stop_peaks_N"][k], rel=0.01), k


def test_dry_fire_first_stop_is_the_load_cases(dry_ctx, ctx):
    """The first stop is DRYFIRE-EA-LOAD's run (model.simulate past brace on the solved poses): same peaks within 1 %."""
    r = simulate(dry_ctx["f"], 0.0, E, X_L, dry_fire_past_brace=True, **simulate_kwargs())
    pk = dry_ctx["a"]["summary"]["first_stop_peaks_N"]
    row = _row(r, {}, None)
    for k in ("Tp", "Ts"):
        assert pk[k] == pytest.approx(row.stop_peaks[k], rel=0.01), k


def test_string_tangent_is_the_familys_on_the_static_curve(dry_ctx):
    """Where the string leaves the cam: at the static draw it is the family's own tangent point."""
    f = dry_ctx["f"]
    i = [len(f.beta) // 3, 2 * len(f.beta) // 3]
    want = [f.fam.pts[k]["primary_tangent_xy"] for k in i]
    got = string_tangent(f, f.beta[i], np.asarray(f.fam.s, float)[i])
    assert abs(got - want).max() < 0.3  # drawing tolerance, mm
