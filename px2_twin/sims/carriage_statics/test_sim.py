"""Unit tests for carriage_statics simulation plugin."""

from __future__ import annotations

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM


def test_carriage_statics_frozen():
    cad = load_snapshot()
    design = load_preset("frozen_2026_11_29")
    df_out, _ = DRAW_SIM.run(design, cad, {})
    out, checks = CAR_SIM.run(design, cad, {"draw_force": df_out})

    assert 14.0 <= out.worst_flank_MPa <= 19.0
    assert 80.0 <= out.worst_bend_MPa <= 105.0
    assert 75.0 <= out.worst_hand_N <= 110.0
    assert 135.0 <= out.full_draw_lever_deg <= 145.0
    assert not out.jam_detected
    by_id = {c.id: c for c in checks}
    assert by_id["carriage_flank_pressure"].status == "PASS"
    assert by_id["carriage_no_jam"].status == "PASS"
    assert by_id["lever_full_draw_angle"].status == "WARN"
