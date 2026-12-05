"""TWIN-RING tests: the shot run on past BAL-03's end (shot_dynamics.ringdown) continues BAL-03's own run without a
seam, stops on a stated reason (settled, or the model's valid end) and returns only samples past BAL-03's end; the
options it uses leave every default run of BAL-11's module unchanged."""

from __future__ import annotations

import math

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.losses import LossOptions, simulate_losses
from px2_twin.sims.shot_dynamics.model import simulate
from px2_twin.sims.shot_dynamics.ringdown import (REASONS, SETTLE_FRAC, ring_fields, ring_table, ringdown)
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
