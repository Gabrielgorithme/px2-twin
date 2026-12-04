"""SLIDE-CHK tests: per-slider flank pressure at every carriage point on the drawn pins (per_slider.py)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.slider_beam import per_slider as PS
from px2_twin.sims.slider_beam.sim import SIM as BEAM_SIM
from px2_twin.sims.slider_beam.trig22 import rear_pin_design

ROOT = Path(__file__).resolve().parents[3]
# CAD-C as built (data/twin/builds/p2_pick.json rear_pin)
D5 = {"dowel_d_mm": 5.0, "slider_bore_mm": 5.0, "slider_across_flats_mm": 6.1, "slot_width_mm": 6.2}


@pytest.fixture(scope="module")
def run():
    cad = load_snapshot()
    d = load_preset("str03_pick_camD_30x5")
    df, _ = DRAW_SIM.run(d, cad, {})
    cs, _ = CAR_SIM.run(d, cad, {"draw_force": df})
    out3, chk3 = BEAM_SIM.run(d, cad, {"carriage_statics": cs})
    out5, chk5 = BEAM_SIM.run(d, cad, {"carriage_statics": cs}, rear_pin=D5)
    return cad, d, cs, out3, chk3, out5, chk5


def test_every_point_every_slider(run):
    _, _, cs, _, _, out5, _ = run
    ps = out5.per_slider
    assert ps.rear_pin_d_mm == 5.0 and ps.front_pin_d_mm == 3.0 and ps.rear_wall_mm == pytest.approx(0.55)
    lens = {p.path: p.n_points for p in ps.paths}
    assert lens == {"points": len(cs.points), "hook_points": len(cs.hook_points),
                    "overtravel_points": len(cs.overtravel_points)}
    for p in ps.paths:
        assert [s.id for s in p.sliders] == ["D1_slider_2x2_neg", "D1_slider_2x1_neg", "D1_slider_2x1_pos",
                                             "D1_slider_2x2_pos", "D2_slider_2x2_neg", "D2_slider_4.3x0_neg",
                                             "D2_slider_4.3x0_pos", "D2_slider_2x2_pos"]
        for s in p.sliders:
            assert len(s.p_peak_MPa) == len(s.p_mean_MPa) == len(s.load_N) == p.n_points
            assert all(pk >= pm - 1e-3 for pk, pm in zip(s.p_peak_MPa, s.p_mean_MPa))


def test_slider_loads_balance_the_pin_load(run):
    """Sum of the slider net loads on each pin = the load on the pin (-N1 front, -N2 rear), at every point."""
    _, d, cs, _, _, _, _ = run
    m = PS.PerSliderModel(d, rear_pin_design(d, D5))
    for pts in (cs.points, cs.hook_points, cs.overtravel_points):
        ev = m.evaluate(pts)
        n1 = np.array([p.N1_N for p in pts])
        n2 = np.array([p.N2_N for p in pts])
        assert np.allclose(ev["D1"]["net_N"].sum(axis=1), -n1, atol=1e-6 * max(1.0, np.abs(n1).max()))
        assert np.allclose(ev["D2"]["net_N"].sum(axis=1), -n2, atol=1e-6 * max(1.0, np.abs(n1).max()))


def test_same_method_as_slider_beam_on_its_geometry(run):
    """On slider_beam's own geometry (3.0 rear pin, preset midarm bands) the model gives slider_beam's flank values
    within 2 % (its flank edges carry a full node of foundation, here half: the integral is exact)."""
    _, _, _, out3, _, out5, _ = run
    for c in out5.per_slider.cross_check:
        pin = c.id[:2]
        sb = out3.D1 if pin == "D1" else out3.D2
        f = next(x for x in sb.flanks if (x.flank_y_range[0] < 0) == (c.id.endswith("neg"))
                 and ("2x2" in x.name) == ("2x2" in c.id))
        assert c.twin_on_slider_beam_geometry_p_peak_MPa == pytest.approx(f.p_peak_MPa, rel=0.02)
        assert c.twin_on_slider_beam_geometry_p_mean_MPa == pytest.approx(f.p_mean_MPa, rel=0.02)
        assert c.slider_beam_p_peak_MPa == f.p_peak_MPa


def test_python_port_reproduces_the_bench_page_javascript():
    """per_slider.bench_beam = the bench page's beam() run in Edge (bench_js_run.py) on the same inputs."""
    rec = json.loads((ROOT / "docs/carriage/SLIDE-CHK/bench_js_fulldraw.json").read_text(encoding="utf-8"))
    for pin in ("D1", "D2"):
        a = rec["inputs"][pin]
        py = PS.bench_beam(a["d"], a["across"], a["flat"], a["slider_E"], a["dowel_E"], a["sl"],
                           [tuple(t) for t in a["loads"]])
        for p, j in zip(py, rec["js"]["same_inputs"][pin]):
            assert p["n"] == j["n"]
            for k in ("load", "pMean", "pPeak"):
                # 1e-6: the page solves by banded Gauss without pivoting, the port by LAPACK; the Ø5 beam is stiff (2e-9 seen)
                assert p[k] == pytest.approx(j[k], rel=1e-6, abs=1e-9), (pin, p["n"], k)


def test_drawn_rear_pin_changes_only_the_rear_sliders_and_no_row(run):
    _, _, _, out3, chk3, out5, chk5 = run
    a = {s.id: s for s in next(p for p in out3.per_slider.paths if p.path == "points").sliders}
    b = {s.id: s for s in next(p for p in out5.per_slider.paths if p.path == "points").sliders}
    for k in a:
        if k.startswith("D1"):
            assert a[k].p_peak_MPa == b[k].p_peak_MPa
        else:
            assert a[k].p_peak_max_MPa != b[k].p_peak_max_MPa
    assert [c.id for c in chk3] == [c.id for c in chk5]  # per_slider adds no scorecard row
    assert out3.worst_flank_peak_MPa == out5.worst_flank_peak_MPa  # slider_beam's own D1/D2 unchanged


def test_pv_is_marked_assumed_with_its_source(run):
    ps = run[5].per_slider
    assert ps.speed_mps == PS.ASSUMED_SPEED_MPS and "assumed" in ps.speed_note
    assert ps.pv_limit_MPa_mps == 0.23 and "igus" in ps.pv_source
    for p in ps.paths:
        for s in p.sliders:
            assert s.pv_max_MPa_mps == pytest.approx(max(s.p_mean_MPa) * ps.speed_mps, rel=1e-3)


@pytest.mark.parametrize("preset", ["frozen_2026_11_29", "cad_baseline"])
def test_engine_output_identical_but_for_per_slider(preset):
    """slider_beam 1.4.0 only adds slider_beam.per_slider: with it removed (and TWIN-CHK's named additions removed as
    in test_twinchk), TwinEngine().run still hashes to the TWIN-1 reference. Keeps the byte-identity check that
    test_build / test_twinchk skip once slider_beam is past their reference."""
    import hashlib

    from px2_twin.core.engine import TwinEngine
    from px2_twin.twin.test_twinchk import ENGINE_REF, SD_EXPORT_KEYS

    ref = json.loads(ENGINE_REF.read_text(encoding="utf-8"))
    eng = TwinEngine()
    moved = {n: s.version for n, s in eng.sims.items()
             if n not in ("shot_dynamics", "slider_beam") and s.version not in ref["sim_versions"].get(n, [])}
    if moved or eng.sims["shot_dynamics"].version != "1.2.1" or eng.sims["slider_beam"].version != "1.4.0":
        pytest.skip(f"sim versions moved past this reference: {moved}")
    r = eng.run(load_preset(preset), preset_name=preset)
    d = r.model_dump(mode="json", exclude={"timings_ms", "cache_hits"})
    assert d["sims"]["slider_beam"].pop("per_slider")["paths"]
    sd = d["sims"]["shot_dynamics"]
    assert len(sd.pop("dry_fire_timeline")) > 50
    for t in sd["timeline"]:
        for k in SD_EXPORT_KEYS:
            assert t.pop(k) is not None
    d["checks"] = [c for c in d["checks"] if c["id"] != "bolt_energy_floor_target"]
    d["summary"]["pass_count"] -= 1  # TWIN-CHK's new PASS row, as test_twinchk removes it
    raw = json.dumps(d, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(raw.encode()).hexdigest() == ref["sha256"][preset]
