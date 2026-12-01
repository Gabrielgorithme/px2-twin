"""STR-10 rework (audit STR-10.1): the rear-holder profile has a committed source, and the tables keep
invalid runs out of the results."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from px2_twin.sims.draw_force.root import REAR_HOLDER_MESH_SN
from px2_twin.sims.string_opt.root_tables import tables

ROOT = Path(__file__).resolve().parents[3]


def test_rear_holder_points_come_from_the_export():
    """Finding 4: docs/strings/root_geometry.py re-reads the RearLimbHolder slice from export 2026-11-30_v1
    and gives the tuple root.py uses."""
    spec = importlib.util.spec_from_file_location("root_geometry", ROOT / "docs/strings/root_geometry.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    pts = mod.rear_holder_sn()
    assert len(pts) == len(REAR_HOLDER_MESH_SN)
    for a, b in zip(pts, REAR_HOLDER_MESH_SN):
        assert abs(a[0] - b[0]) < 1.5e-3 and abs(a[1] - b[1]) < 1.5e-3


def _case(cid, group, peak, valid=True, first=2.1, wdu=-0.001):
    pt = dict(hook_N=peak * 1.15, strain_bending_pct=1.05, strain_total_pct=1.06, string_x_B=-186.3)
    return dict(
        case=dict(id=cid, group=group, model="root+tip", E=40.0), peak_hook_N=peak, stored_energy_J=20.0,
        fill_factor=0.27, stroke_mm=145.6, peak_strain_bending_pct=1.02, peak_strain_total_pct=1.03,
        cam_rotation_deg=85.3, work_minus_dU_J=wdu, n_points=3, draw_first_mm=first, draw_last_mm=145.6,
        min_draw_step_mm=0.5, interval_closure_mJ=-1.0, starts_at_brace=first < 3.0,
        closes_W_dU_10mJ=abs(wdu) <= 0.010, valid=valid,
        brace=dict(Tp_N=20.0, Ts_N=25.0, x_B=-38.0, rear_R_N_per_limb=50.0),
        full=dict(draw_mm=145.6, crown_s=19.99), rear_stop=pt,
    )


def test_invalid_runs_are_not_listed_against_the_limits():
    doc = dict(results={
        "root+tip_tpu100w15_E40": _case("root+tip_tpu100w15_E40", "tpu", 632.0),
        "root+tip_tpu100w15_E35": _case("root+tip_tpu100w15_E35", "tpu", 560.0, valid=False, first=23.5, wdu=0.1038),
    })
    md = tables(doc)
    lim = md.split("### 9.")[1].split("###")[0]
    assert "root+tip_tpu100w15_E40" in lim and "600 N overload: EXCEEDED" in lim
    assert "root+tip_tpu100w15_E35" not in lim
    bad = md.split("### Not results")[1]
    assert "root+tip_tpu100w15_E35" in bad and "23.5" in bad and "+103.8 mJ" in bad
    assert "**NO**" in md.split("### 5.")[1].split("### 6.")[0]
