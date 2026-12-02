"""STR-12 rework 3: the process-wide memo of DrawForceSim._solve returns what a fresh solve returns, and copies."""

from __future__ import annotations

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force import sim as df_sim
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM


def test_memo_hit_equals_fresh_solve_and_is_a_copy():
    d = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    out1, checks1 = DRAW_SIM.run(d, cad, {})
    out2, checks2 = DRAW_SIM.run(d, cad, {})  # memo hit
    raw_out, raw_checks, _, _ = DRAW_SIM._solve_raw(d, cad)  # no memo
    assert out1.model_dump_json() == out2.model_dump_json() == raw_out.model_dump_json()
    assert [c.model_dump_json() for c in checks1] == [c.model_dump_json() for c in checks2] \
        == [c.model_dump_json() for c in raw_checks]
    assert out1 is not out2 and out1.points[0] is not out2.points[0]
    # a caller that mutates its result does not change the next one
    hook0 = out2.points[0].hook_N
    out1.points[0].hook_N = -1.0
    checks1[0].value = "mutated"
    out3, checks3 = DRAW_SIM.run(d, cad, {})
    assert out3.points[0].hook_N == hook0
    assert checks3[0].value == checks2[0].value


def test_memo_key_sees_every_design_change():
    d = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    out_a, _ = DRAW_SIM.run(d, cad, {})
    d2 = d.model_copy(deep=True)
    d2.limbs_strings.E_GPa = d.limbs_strings.E_GPa + 1.0
    out_b, _ = DRAW_SIM.run(d2, cad, {})
    assert out_b.peak_hook_N != out_a.peak_hook_N
    assert len(df_sim._SOLVE_MEMO) <= df_sim._SOLVE_MEMO_MAX


def test_memo_is_bypassed_while_a_module_function_is_swapped():
    """string_opt.mesh_track swaps _build_cam_polylines (no input changes): no memo read or write inside."""
    from px2_twin.sims.string_opt import mesh_track as mt

    d = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    twin, _ = DRAW_SIM.run(d, cad, {})  # fills the memo on the twin track
    n = len(df_sim._SOLVE_MEMO)
    with mt.primary_track("mesh"):
        assert not df_sim._module_pristine()
        mesh, _ = DRAW_SIM.run(d, cad, {})
    assert len(df_sim._SOLVE_MEMO) == n
    assert mesh.model_dump_json() != twin.model_dump_json()
    assert df_sim._module_pristine()
    again, _ = DRAW_SIM.run(d, cad, {})
    assert again.model_dump_json() == twin.model_dump_json()
