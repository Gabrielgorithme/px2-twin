"""End-to-end golden regression and DAG cache tests for PX2 Digital Twin."""

from __future__ import annotations

import math
import time

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, apply_overrides, load_preset


def test_end_to_end_golden_presets():
    eng = TwinEngine()
    cad = load_snapshot()

    res_b = eng.run(load_preset("cad_baseline"), cad=cad)
    assert math.isclose(res_b.summary["peak_hook_N"], 1053.5, abs_tol=5.0)
    assert math.isclose(res_b.summary["stored_energy_J"], 44.38, abs_tol=0.3)
    assert res_b.summary["fail_count"] > 0

    res_f = eng.run(load_preset("frozen_2026_11_29"), cad=cad)
    assert math.isclose(res_f.summary["peak_hook_N"], 517.0, abs_tol=8.0)
    assert math.isclose(res_f.summary["stored_energy_J"], 19.8, abs_tol=0.5)
    assert 15.0 <= res_f.summary["carriage_max_flank_MPa"] <= 18.0
    assert res_f.summary["beam_worst_flank_MPa"] < 60.0
    assert res_f.summary["stowed_top_z_B"] <= 23.0
    assert res_f.summary["latch_captured"] is True
    assert res_f.summary["latch_released"] is True
    assert res_f.summary["latch_max_interf_mm"] < 0.05
    # FAILs on the frozen baseline come only from the checks added for the trigger redesign, and are real:
    # - latch_corner_contact (brief v2 section 5.2): the sear nose corner carries both latch contacts;
    # - latch_hold_angle (R6, decision D11): the latched trigger has a +1.82 deg self-opening tendency
    #   (the same number latch_self_hold reports as a WARN).
    # - lever_rear_stop_angle (CORE-02, new row): with the frozen lever (R 85, L 126.75) the crank opens to
    #   148.07 deg at the rear stop, past the 135 deg where the lever plates meet the handles in the CAD.
    # - rear_pin_bending_stiff / _loose (TRIG-22, run2/DESIGN_LOCK.md section 5): the Ø3 rear carriage pin bends
    #   644 / 1367 MPa (simulated) against the 500 MPa pin limit under the midarm pull to the rear stop.
    # - latch_trigger_pull_min (PULL-CHECK-ALIGN, new row; Gabriel 12-21, 10 N hard minimum at 331 N, mu 0.05): the
    #   Run 1 placeholder springs (30 / 15 N mm) give 2.3 N (simulated); the current build reads 10.3 N.
    fails_f = {c.id for c in res_f.checks if c.status == "FAIL"}
    assert fails_f == {"latch_corner_contact", "latch_hold_angle", "lever_rear_stop_angle",
                       "rear_pin_bending_stiff", "rear_pin_bending_loose", "latch_trigger_pull_min"}, fails_f


def test_dag_cache_hits_and_mu_sensitivity():
    eng = TwinEngine()
    cad = load_snapshot()
    d_mu2 = load_preset("frozen_2026_11_29")

    res1 = eng.run(d_mu2, cad=cad)
    assert all(not hit for hit in res1.cache_hits.values())
    assert math.isclose(res1.summary["carriage_max_flank_MPa"], 17.0, abs_tol=0.5)

    # Changing plates_sliders.mu should reuse draw_force, stow_kinematics, and latch_contact
    d_mu0 = apply_overrides(d_mu2, {"plates_sliders.mu": 0.0})
    res2 = eng.run(d_mu0, cad=cad)
    assert res2.cache_hits["draw_force"] is True
    assert res2.cache_hits["stow_kinematics"] is True
    assert res2.cache_hits["latch_contact"] is True
    assert res2.cache_hits["carriage_statics"] is False
    assert res2.cache_hits["slider_beam"] is False
    assert math.isclose(res2.summary["carriage_max_flank_MPa"], 15.4, abs_tol=0.5)


def test_cad_carriage_at_517N_reproduces_232_MPa():
    """Today's carriage geometry at 517 N (20 mm limbs +20 primary, mu=0.2) -> ~233 MPa flank, ~311 N hand (in B frame)."""
    eng = TwinEngine()
    cad = load_snapshot()
    d = apply_overrides(
        load_preset("cad_baseline"),
        {
            "limbs_strings.limb_width_mm": 20.0,
            "limbs_strings.E_GPa": 35.0,
            "limbs_strings.delta_Lp_mm": 20.0,
        },
    )
    res = eng.run(d, cad=cad, targets=["carriage_statics"])
    assert math.isclose(res.summary["carriage_max_flank_MPa"], 233.15, abs_tol=12.0)
    assert math.isclose(res.summary["max_hand_force_N"], 310.6, abs_tol=15.0)


def test_finer_steps_and_string_continuity():
    eng = TwinEngine()
    cad = load_snapshot()
    res = eng.run(load_preset("frozen_2026_11_29"), cad=cad)

    df = res.sims["draw_force"]
    cs = res.sims["carriage_statics"]
    sk = res.sims["stow_kinematics"]
    lc = res.sims["latch_contact"]

    assert len(df["points"]) >= 250
    assert len(cs["points"]) >= 250
    assert len(sk["samples"]) >= 350
    assert len(lc["frames"]) >= 100
    # slider_beam stays a light sim (no solver loop): its own CPU time, the median of 3 re-runs on this run's carriage
    # statics, under 100 ms. CPU time of this thread, not wall time, so a loaded PC (shards, agents, SolidWorks) does
    # not fail it (the wall-time form bounced BOLT-G on 12-05 and had to be skipped whenever PX2_TWIN_CACHE_DIR was
    # set; audit P-D 12-21 made it hold everywhere).
    sb = eng.sims["slider_beam"]
    up = {"carriage_statics": eng.sims["carriage_statics"].OutputModel.model_validate(cs)}
    design = load_preset("frozen_2026_11_29")
    cpu = []
    for _ in range(3):
        t0 = time.thread_time()
        sb.run(design, cad, up)
        cpu.append(time.thread_time() - t0)
    assert sorted(cpu)[1] < 0.100, cpu  # the median: no more lenient than the old single reading

    # No 360-deg cam wrap jump between brace and first draw point
    assert abs(df["points"][0]["phi_deg"] - df["brace"]["phi_deg"]) < 5.0

    # String position strictly decreases from brace toward nut and cam tangent evolves smoothly
    sxs = [p["string_x_B"] for p in df["points"]]
    assert all(sxs[i] > sxs[i + 1] for i in range(len(sxs) - 1))

    ptgs = [p["primary_tangent_xy"] for p in df["points"]]
    max_d_ptg = max(
        math.hypot(ptgs[i + 1][0] - ptgs[i][0], ptgs[i + 1][1] - ptgs[i][1])
        for i in range(len(ptgs) - 1)
    )
    assert max_d_ptg < 0.8
