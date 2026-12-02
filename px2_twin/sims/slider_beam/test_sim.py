"""Unit tests for slider_beam simulation plugin."""

from __future__ import annotations

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.slider_beam.sim import SIM as BEAM_SIM


def test_slider_beam_baseline_vs_frozen():
    cad = load_snapshot()

    # Baseline fails W300 limit and has 0.5 mm midarm clash
    d_base = load_preset("cad_baseline")
    df_b, _ = DRAW_SIM.run(d_base, cad, {})
    cs_b, _ = CAR_SIM.run(d_base, cad, {"draw_force": df_b})
    bm_b, chk_b = BEAM_SIM.run(d_base, cad, {"carriage_statics": cs_b})
    assert bm_b.worst_flank_peak_MPa > 200.0
    assert abs(bm_b.midarm_slider_overlap_mm - 0.5) < 0.05
    assert any(c.status == "FAIL" for c in chk_b)

    # Frozen passes W300 limit and has 0 overlap
    d_frz = load_preset("frozen_2026_11_29")
    df_f, _ = DRAW_SIM.run(d_frz, cad, {})
    cs_f, _ = CAR_SIM.run(d_frz, cad, {"draw_force": df_f})
    bm_f, chk_f = BEAM_SIM.run(d_frz, cad, {"carriage_statics": cs_f})
    assert bm_f.worst_flank_peak_MPa < 60.0
    assert bm_f.midarm_slider_overlap_mm == 0.0
    # scoped to the 3 original rows (run2/DESIGN_LOCK.md section 5, TRIG-22); the rear-pin rows FAIL, golden lists them
    assert all(c.status == "PASS" for c in chk_f if c.id in ("beam_flank_peak", "beam_dowel_bending", "beam_midarm_clash"))
