"""STR-HAND: the hand-over model (px2_twin.core.string_handover) on a synthetic tension (no draw_force solve).

The tension stand-in is a linear spring on the string the half path consumes (plan length from the centre to a fixed cam
tangent point, plus the detour dL): consistent across the contact changes, as draw_force is.
What is checked is the model's own logic: the contact set sequence, exact arcs, force balance, continuity, the nut's
torque sign and the groove's play.
"""

from __future__ import annotations

import math
from types import SimpleNamespace

import pytest

from px2_twin.core import string_handover as SH

X0, Z0 = -183.135, 25.0831
TP = (-69.0, 21.0)  # a cam tangent point in front, outward


def _half_length(kink, x, dL):
    return SH.half_path(x, None, (x + kink[1], kink[0], kink[1]), TP)["length"] + dL


def _solver(kink, x, dL):
    """A spring on the string the half path consumes: Tp = 180 + 3 (L - L at the latched nut)."""
    L_ref = _half_length(SH.seat("nut").kink, X0, 0.0)
    return SimpleNamespace(Tp_N=180.0 + 3.0 * (_half_length(kink, x, dL) - L_ref), primary_tangent_xy=TP,
                           strain_pct=0.7, strain_total_pct=0.72, U_J=15.0)


def _model(over=4.6):
    design = SimpleNamespace(carriage=SimpleNamespace(hx=-2.8, zs=25.5, rear_stop_x_B=-183.52))
    cad = SimpleNamespace(cam=SimpleNamespace(primary_track_z_B=25.51))
    return SH.HandoverModel(design, cad, carriage="teeth", latched_x_B=X0, latched_z_B=Z0, nut_over_deg=over,
                            solver=_solver)


def test_teeth_seat_is_the_cad_read():
    t = SH.teeth_seat()
    assert t.name == "teeth" and t.edge_y_B == 6.0 and t.edge_r_mm == 1.5
    assert t.kink_y_B == pytest.approx(4.5) and t.kink_r_mm == pytest.approx(1.5 + t.offset_mm)


def test_nut_turn_moves_the_seat_rearward():
    x, z = SH.nut_seat_xz(4.6, X0, Z0)
    assert x < X0 - 0.5 and abs(z - Z0) < 0.3
    assert SH.nut_rel_deg_at(x, X0, Z0) == pytest.approx(4.6, abs=1e-6)


def test_phase_sequence_and_continuity():
    m = _model()
    tr = m.transitions()
    assert tr["nut_touch_x_B"] < tr["nut_on_sear_x_B"] < tr["teeth_release_x_B"]
    end = tr["teeth_release_x_B"] + 2.0 - (-2.8)
    xs = [-183.52 + 0.05 * k for k in range(int((end + 183.52) / 0.05) + 1)]
    ps = m.sweep(xs)
    order = []
    for p in ps:
        if not order or order[-1] != p.phase:
            order.append(p.phase)
    assert order == ["carriage", "carriage+nut turning", "carriage+nut", "nut"]
    # forces continuous across the contact changes (no step above 2 % of the latched nut force per 0.05 mm, except
    # the smooth rise itself), and the nut carries nothing until it stands on the sear
    f_lat = ps[-1].F_nut_N
    for a, b in zip(ps, ps[1:]):
        assert abs(b.F_nut_N - a.F_nut_N) < 0.06 * f_lat
        assert abs((b.F_nut_N + b.F_carriage_N) - (a.F_nut_N + a.F_carriage_N)) < 0.02 * f_lat
    assert all(p.F_nut_N == 0.0 for p in ps if p.phase in ("carriage", "carriage+nut turning"))
    assert all(p.F_carriage_N == 0.0 for p in ps if p.phase == "nut")


def test_force_balance_and_torque_sign():
    m = _model()
    p = m.pose(-180.0)
    assert p.phase == "carriage+nut" and p.dL_mm > 0
    # the cord's x pull on both supports = 2 Tp times (leg x - 0): the sum of the two supports
    leg = SH._unit3(p.half_path_B[-2], p.half_path_B[-1])
    assert p.F_nut_N + p.F_carriage_N == pytest.approx(2 * p.Tp_N * leg[0], rel=1e-9)
    assert p.nut_torque_Nmm > 0  # pushes the nut open: the sear holds it
    q = m.pose(m.transitions()["teeth_release_x_B"] + 2.8 + 1.0)
    assert q.phase == "nut" and q.nut_share == 1.0


def test_groove_play_keeps_the_cord_inside_the_groove(monkeypatch):
    monkeypatch.setattr(SH, "GROOVE_RIDE", True)
    m = _model()
    for x in (-180.3, -180.0, -178.0, -150.0):
        p = m.pose(x)
        gx, gz = X0 - SH.GROOVE_PLAY_MM, Z0
        assert math.hypot(p.centre_x_B - gx, p.centre_z_B - gz) == pytest.approx(SH.GROOVE_PLAY_MM, abs=1e-9)


def test_drawn_half_matches_the_model_path():
    m = _model()
    p = m.pose(-179.0)
    d = SH.drawn_half(-179.0 - 2.8, 25.5, X0, Z0, TP, 25.51)
    assert d["set"] == ["nut", "carriage"]
    assert d["centre"] == pytest.approx((p.centre_x_B, p.centre_z_B))
    assert d["points"][-1] == pytest.approx((TP[0], TP[1], 25.51))
    # nut only: the carriage tilted away
    assert SH.drawn_half(None, 25.5, X0, Z0, TP, 25.51)["set"] == ["nut"]


def test_table_lookup_is_exact_at_poses():
    m = _model()
    t = m.table(step_mm=0.5)
    for p in t["poses"]:
        r = SH.at(t, p["carriage_x_B"])
        assert r["F_nut_N"] == pytest.approx(p["F_nut_N"]) and r["phase"] == p["phase"]


def test_seat_function_reads_the_same_model():
    from px2_twin.core import string_seat as SS

    t = _model().table(step_mm=0.5)
    tr = t["transitions"]
    assert [x.name for x in SS.contact_set_at(t, tr["nut_on_sear_x_B"] - 2.0)] == ["teeth"]
    assert [x.name for x in SS.contact_set_at(t, tr["nut_on_sear_x_B"] + 0.5)] == ["nut", "teeth"]
    assert [x.name for x in SS.contact_set_at(t, tr["teeth_release_x_B"] + 0.5)] == ["nut"]


def test_transition_poses_carry_no_spike():
    m = _model()
    tr = m.transitions()
    on = m.pose(tr["nut_on_sear_x_B"] + 2.8)
    assert on.F_nut_N == 0.0 and on.F_carriage_N > 0 and on.contact_set == ["carriage", "nut"]
    rel = m.pose(tr["teeth_release_x_B"] + 2.8)
    assert rel.F_carriage_N == pytest.approx(0.0, abs=1e-3)  # bisection end


def test_window_prefetch_batches_the_carriage_poses_with_the_same_table(monkeypatch):
    """coord 12-20 (speed only): handover_window solves the carriage-held poses in one draw_force call; the table is
    the one the pose-by-pose solves give. draw_force is stood in by the synthetic solver, one probe per x (its probes
    are independent of each other, as draw_force's are)."""
    import copy

    from px2_twin.sims.draw_force import sim as DFS

    LP = 10.0
    calls: list[int] = []

    class _Design(SimpleNamespace):
        def model_copy(self, deep=False):
            return copy.deepcopy(self)

    def fake_solve(d, cad, probe_string_xs=None, length_kink_y=None, cam_polylines=None, kink_y=None, kink_r=None,
                   **_):
        calls.append(len(probe_string_xs))
        dL = LP - d.limbs_strings.delta_Lp_mm
        return None, [], [_solver((kink_y, kink_r), float(x), dL) for x in probe_string_xs], {}

    monkeypatch.setattr(DFS.SIM, "_solve", fake_solve)

    def table() -> dict:
        design = _Design(carriage=SimpleNamespace(hx=-2.8, zs=25.5, rear_stop_x_B=-186.6),
                         limbs_strings=SimpleNamespace(delta_Lp_mm=LP))
        cad = SimpleNamespace(cam=SimpleNamespace(primary_track_z_B=25.51))
        calls.clear()
        return SH.HandoverModel(design, cad, carriage="teeth", latched_x_B=X0, latched_z_B=Z0,
                                nut_over_deg=4.6).table(step_mm=0.25)

    t_fast = table()
    n_fast, carriage = len(calls), sum(1 for p in t_fast["poses"] if p["phase"] == "carriage")
    monkeypatch.setattr(SH, "_prefetch_carriage", lambda *a, **k: None)
    t_slow = table()
    assert carriage >= 5 and n_fast <= len(calls) - (carriage - 2)
    assert t_fast == t_slow
