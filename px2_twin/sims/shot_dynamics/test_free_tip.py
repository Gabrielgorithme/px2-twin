"""SHOT-FREE-TIP tests: with the tip and cam held on the static path the new loop gives BAL-03's and BAL-11's loads, the
free model starts from draw_force's latched state and keeps its energy, and the recorded study is converged.

The build is the frozen preset with a rigid root (as test_past_brace); the recorded runs are today's bow."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM, _build_cam_polylines, _primary_wrap
from px2_twin.sims.shot_dynamics import free_tip as ft
from px2_twin.sims.shot_dynamics.build import solve_family
from px2_twin.sims.shot_dynamics.losses import LossOptions, simulate_losses
from px2_twin.sims.shot_dynamics.model import simulate

X_L, E, EA, G190 = -183.135, 19.567, 300e3, 190.0 * 0.06479891
RUNS = Path(__file__).resolve().parents[3] / "docs" / "ballistics" / "free_tip" / "runs.json"


@pytest.fixture(scope="module")
def ctx():
    d = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    s = solve_family(d, cad, 1.25, 3.5236)
    polys = _build_cam_polylines(cad.cam, step=d.solver.cam_polyline_step_mm)
    fam = s.family
    _, pr = SIM.solve_at_string_x(d, cad, [X_L], kink_y=fam.kink_y, length_kink_y=3.5236, cam_polylines=polys, kink_r=fam.pin_r)
    k = ft.make_case(s, d, cad, polys, pr[0], X_L, E, (fam.kink_y, fam.pin_r))
    return {"case": k, "s": s, "polys": polys, "f": s.fields(EA)}


def test_cam_contact_is_draw_forces_tangent(ctx):
    """Tangent and wrapped length on the interpolated pitch curve against draw_force's polyline search."""
    poly, fam = ctx["polys"][0], ctx["s"].family
    trk = ft.CamTrack(poly)
    for p, s in list(zip(fam.pts, fam.s))[::4]:
        ax, ph = np.array(p["axle_xy"]), math.radians(p["phi_deg"])
        w = _primary_wrap(*poly, fam.kink_y, fam.pin_r, ax, p["phi_deg"], fam.x_brace - s + fam.pin_r)
        cen = ((fam.x_brace - s + fam.pin_r) * 1e-3, fam.kink_y * 1e-3)
        al = ft.first_alpha(poly, trk, True, cen, fam.pin_r * 1e-3, tuple(ax * 1e-3), ph)
        u = np.array([math.cos(al + ph), math.sin(al + ph)])
        assert abs(abs(float(u @ np.asarray(w["u"]))) - 1.0) < 1e-5


@pytest.fixture(scope="module")
def lumped(ctx):
    return simulate(ctx["f"], G190, E, X_L, dt_us=0.5)


def test_locked_one_piece_is_the_lumped_model(ctx, lumped):
    o = ft.FreeTipOptions(n_primary=1, end="family", recover="mean", dt_us=0.5, t_max_ms=lumped.Ts_peak_t_ms + 0.1)
    r = ft.shoot_locked(ctx["case"], ctx["f"], G190, o)
    assert math.isclose(r.v_bolt_mps, lumped.v_bolt_mps, rel_tol=0.003)
    for a, b in (("Ts", lumped.Ts_peak_N), ("Tp", lumped.Tp_peak_N), ("pin", lumped.axle_peak_N), ("clamp", lumped.clamp_peak_N)):
        assert math.isclose(r.peaks[a], b, rel_tol=0.01), (a, r.peaks[a], b)


def test_locked_chain_is_the_chain_model(ctx, lumped):
    n = 2
    b = simulate_losses(ctx["f"], ctx["s"], LossOptions(string_segments=n), G190, E, X_L, dt_us=0.5)
    o = ft.FreeTipOptions(n_primary=n, end="family", recover="mean", dt_us=0.5, t_max_ms=lumped.Ts_peak_t_ms + 0.1)
    r = ft.shoot_locked(ctx["case"], ctx["f"], G190, o)
    assert math.isclose(r.v_bolt_mps, b.v_bolt_mps, rel_tol=0.005)
    assert math.isclose(r.peaks["Ts"], b.peaks["Ts"], rel_tol=0.02), (r.peaks["Ts"], b.peaks["Ts"])


def test_free_model_starts_latched_and_keeps_its_energy(ctx):
    k = ctx["case"]
    r = ft.shoot(k, EA, G190, ft.FreeTipOptions(n_primary=4, n_cable=4, dt_us=0.5, t_max_ms=1.5))
    st = r.info["latched"]
    assert math.isclose(st["Tp"], k["latched"]["Tp"], rel_tol=0.02)
    assert math.isclose(st["Ts"], k["latched"]["Ts"], rel_tol=0.02)
    assert r.residual_max_J < 1e-3
    assert not any(r.info["off_track"])


# ---------------------------------------------------------------- the recorded study (today's bow)
def _rec(**k) -> dict:
    want = dict(case="E37", gr=190.0, ea=222.5) | k
    extra = {"dt", "n_limb", "n_cable", "zeta", "zeta_wave", "split_ea", "bearing_mu", "limb_eta", "start", "tip", "arc"}
    hits = [r for r in json.loads(RUNS.read_text(encoding="utf-8")).values()
            if all(r.get(a) == b for a, b in want.items()) and not (extra - set(k)) & set(r)]
    assert len(hits) == 1, want
    return hits[0]


def test_recorded_limits():
    lum = _rec(kind="lumped")["peaks"]
    one = _rec(kind="locked", n=1, end="family")["peaks"]
    for a in ("Tp", "Ts", "pin", "clamp"):
        assert math.isclose(one[a], lum[a], rel_tol=0.01), a
    for n in (4, 8, 16):
        assert math.isclose(_rec(kind="locked", n=n, end="family", recover="mean")["peaks"]["Ts"],
                            _rec(kind="bal11", n=n)["peaks"]["Ts"], rel_tol=0.02), n


def test_recorded_peaks_converge_within_5_percent():
    r = [_rec(kind="free", n=n)["peaks"] for n in (8, 16, 24)]
    for a in ("Tp", "Ts", "pin", "clamp"):
        v = [x[a] for x in r]
        assert max(v) / min(v) < 1.05, (a, v)
    assert max(x["res_mJ"] for x in (_rec(kind="free", n=n) for n in (8, 16, 24))) < 1.0
