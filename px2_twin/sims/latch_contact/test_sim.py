"""Unit tests for latch_contact simulation plugin."""

from __future__ import annotations

import math

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.latch_contact.sim import SIM as LATCH_SIM
from px2_twin.sims.stow_kinematics.sim import SIM as STOW_SIM


def test_latch_contact_baseline_vs_frozen():
    cad = load_snapshot()

    # CAD baseline (STEP 2 rear curve)
    d_base = load_preset("cad_baseline")
    df_b, _ = DRAW_SIM.run(d_base, cad, {})
    sk_b, _ = STOW_SIM.run(d_base, cad, {"draw_force": df_b})
    out_b, _ = LATCH_SIM.run(d_base, cad, {"draw_force": df_b, "stow_kinematics": sk_b})
    assert out_b.captured is True
    assert out_b.released is True
    assert out_b.latch_t_mm is not None and math.isclose(out_b.latch_t_mm, 3.2, abs_tol=0.2)
    assert math.isclose(out_b.max_interf_mm, 0.52, abs_tol=0.05)

    # Frozen 2026-11-29 (closer rod at old D1, straight rear track + real trigger/sear forces)
    d_frz = load_preset("frozen_2026_11_29")
    df_f, _ = DRAW_SIM.run(d_frz, cad, {})
    sk_f, _ = STOW_SIM.run(d_frz, cad, {"draw_force": df_f})
    out_f, chk_f = LATCH_SIM.run(d_frz, cad, {"draw_force": df_f, "stow_kinematics": sk_f})
    assert out_f.captured is True
    assert out_f.released is True
    assert out_f.ok is True
    assert out_f.max_interf_mm < 0.05
    assert out_f.latch_t_mm is not None and math.isclose(out_f.latch_t_mm, 2.3, abs_tol=0.2)
    assert math.isclose(out_f.min_push_deg, 18.3, abs_tol=1.0)
    assert abs(out_f.th_latched_deg) < 2.0

    # Real mechanism force & trigger pull outputs
    assert out_f.latched_N_ns_N > 800.0
    assert out_f.latched_N_st_N > 400.0
    assert 5.0 < out_f.peak_trigger_pull_N < 45.0
    assert out_f.sear_break_deg is not None and 5.0 <= out_f.sear_break_deg <= 12.0
    assert out_f.mu_min_self_hold < d_frz.latch.mu
    assert len(out_f.trigger_curve) >= 20
    assert sum(1 for f in out_f.frames if f.phase in ("trigger_pull", "fire")) >= 40

    by_id = {c.id: c for c in chk_f}
    assert by_id["latch_capture"].status == "PASS"
    assert by_id["latch_release"].status == "PASS"
    assert by_id["latch_interference"].status == "PASS"
    assert by_id["latch_trigger_pull"].status == "PASS"
    assert by_id["latch_nut_pivot_discrepancy"].status == "WARN"


def test_latch_contact_cad_nut_z16_discrepancy():
    cad = load_snapshot()
    d_z16 = load_preset("frozen_cad_nut_z16")
    df_z, _ = DRAW_SIM.run(d_z16, cad, {})
    sk_z, _ = STOW_SIM.run(d_z16, cad, {"draw_force": df_z})
    out_z, chk_z = LATCH_SIM.run(d_z16, cad, {"draw_force": df_z, "stow_kinematics": sk_z})
    assert isinstance(out_z.captured, bool)
    by_id = {c.id: c for c in chk_z}
    assert by_id["latch_nut_pivot_discrepancy"].status == "PASS"


def test_latch_geometry_frame_b_alignment_and_phase_continuity():
    import numpy as np

    from px2_twin.core.frames import DEFAULT_NUT_ORIGIN_B, n_pts_to_b, n_to_b
    from px2_twin.sims.latch_contact.sim import _LatchSim, _build_latch_cfg, _to_world

    cad = load_snapshot()

    def js_place(pivot, poly_rel, deg_n):
        r = math.radians(-deg_n)
        c, s = math.cos(r), math.sin(r)
        return np.array([[pivot[0] + p[0] * c - p[1] * s, pivot[1] + p[0] * s + p[1] * c] for p in poly_rel])

    def sim_body_b(body):
        pts = body.g.poly
        wn = np.column_stack(
            [body.px + pts[:, 0] * body.c - pts[:, 1] * body.s, body.py + pts[:, 0] * body.s + pts[:, 1] * body.c]
        )
        return n_pts_to_b(wn, nut_origin_b=DEFAULT_NUT_ORIGIN_B)

    for preset in ("frozen_2026_11_29", "cad_baseline", "frozen_cad_nut_z16"):
        design = load_preset(preset)
        cfg = _build_latch_cfg(design, cad)
        sim = _LatchSim(cfg)
        sim.reset()
        sim.move_to(0.0, "approach", [], travel_step=0.05, f_string=517.0, lt_spec=design.latch)
        sim.relax(60)

        for body, piv, prel in (
            (sim.nut, design.latch.nut_pivot_B, cad.latch.nut_poly_rel),
            (sim.searB, cad.latch.sear_pivot_B, cad.latch.sear_poly_rel),
            (sim.trigB, cad.latch.trigger_pivot_B, cad.latch.trigger_poly_rel),
        ):
            sb = sim_body_b(body)
            jb = js_place(piv, prel, body.deg)
            dmax = max(float(np.min(np.hypot(sb[:, 0] - p[0], sb[:, 1] - p[1]))) for p in jb)
            assert dmax < 1e-3, f"{preset} {body.name} Frame B mismatch: {dmax}"

        sl_n = np.array([_to_world(sim.pose, p) for p in sim.slider_prep.poly])
        sl_b = n_pts_to_b(sl_n, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
        rp_b = n_to_b(sim.pose["x"], sim.pose["y"], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
        tilt_deg = -math.degrees(sim.pose["phi"])
        r = math.radians(tilt_deg)
        c, s = math.cos(r), math.sin(r)
        js_sl = np.array([[rp_b[0] + p[0] * c - p[1] * s, rp_b[1] + p[0] * s + p[1] * c] for p in cad.latch.slider_poly_C])
        dmax_sl = max(float(np.min(np.hypot(sl_b[:, 0] - p[0], sl_b[:, 1] - p[1]))) for p in js_sl)
        assert dmax_sl < 1e-3, f"{preset} slider Frame B mismatch: {dmax_sl}"

        df, _ = DRAW_SIM.run(design, cad, {})
        sk, _ = STOW_SIM.run(design, cad, {"draw_force": df})
        out, _ = LATCH_SIM.run(design, cad, {"draw_force": df, "stow_kinematics": sk})

        app_t = [f.t_mm for f in out.frames if f.phase in ("approach", "rear_stop")]
        assert all(app_t[i] >= app_t[i + 1] for i in range(len(app_t) - 1))

        pull_t = [f.t_mm for f in out.frames if f.phase == "pull_away"]
        assert all(pull_t[i] <= pull_t[i + 1] for i in range(len(pull_t) - 1))

        tp_frames = [f for f in out.frames if f.phase == "trigger_pull"]
        for i in range(1, len(tp_frames)):
            assert abs(tp_frames[i].nut_deg - tp_frames[i - 1].nut_deg) < 3.0
