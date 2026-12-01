"""BAL-08 bolt plugin tests: masses, CAD reads, string-path geometry limits, fit checks that can fail,
and the launch rows against shot_energy (BAL-02) called directly."""

from __future__ import annotations

import json

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.bolt.design import (
    DESIGN_FILE,
    GRAIN_G,
    bolts_from,
    equivalent_kink_y,
    length_for_mass,
    load_designs,
    read_guide,
    read_nut,
    read_spring,
    slack_at_release,
    string_path_round,
    string_path_sharp,
    string_shaft_clearance,
)
from px2_twin.sims.bolt.sim import SIM, BoltSim
from px2_twin.sims.draw_force.sim import SIM as DRAW
from px2_twin.sims.shot_energy.elastic import ElasticFields
from px2_twin.sims.shot_energy.energy import ShotPath, launch
from px2_twin.sims.shot_energy.masses import latest_cad_export, load_mass_model, virtual_mass

X_LATCH = -183.135  # latch_contact, frozen preset (STR-11 positions_string_x_B.latched)
CAM_T_LATCH = np.array([-64.62, 31.95])  # draw_force primary tangent point near the latch, frozen preset (simulated)


def test_masses_hit_154_250_400_gr():
    doc = load_designs()
    for b, d in zip(bolts_from(doc), doc["designs"]):
        gr = b.mass_g() / GRAIN_G
        assert gr == pytest.approx(d["target_gr"], rel=0.005), b.id
        assert length_for_mass(b, d["target_gr"] * GRAIN_G) == pytest.approx(b.length, abs=0.1)
    # one drawing, three materials: same tang and point, mass in the ratio of the densities at equal length
    b154, b250, b400 = bolts_from(doc)
    assert b154.volumes()["tang"] == b250.volumes()["tang"] == b400.volumes()["tang"]


def test_cad_reads():
    nut = read_nut()
    assert nut["groove_width"] == pytest.approx(3.0, abs=1e-6)  # CAD_CHANGES section 10: slot R 1.5
    assert nut["groove_centre_y"] == pytest.approx(0.0, abs=1e-6)
    assert nut["claw_face_y"] == pytest.approx(3.4, abs=1e-6)  # NutV2 6.8 mid-plane
    assert nut["groove_floor_z"] == pytest.approx(22.5, abs=0.06)  # CAD_CHANGES section 10: floor z_B 22.5 latched
    exp = latest_cad_export()
    g = read_guide(exp)
    assert g["rear_x"] == pytest.approx(-172.15, abs=0.05)
    assert 3.5 < g["trough_R"] < 3.65
    assert all(s["fit_rms"] < 0.02 for s in g["sections"])
    assert g["bottom_slope"] > 0  # the trough rises forward (BoltGuide pose 0.183 deg)
    sp = read_spring(exp)
    assert sp["front_x"] == pytest.approx(-169.90, abs=0.05)
    assert sp["nose_bottom_z"] > 30.0


def test_string_path_limits():
    xr = X_LATCH + 1.5
    for a in (0.8, 1.25, 1.4):
        # corner radius 0 is draw_force's construction exactly; its equivalent kink is the half width
        assert string_path_round(xr, a, CAM_T_LATCH, 0.0)["half_length"] == pytest.approx(
            string_path_sharp(xr, a, CAM_T_LATCH)["half_length"], abs=1e-9)
        assert equivalent_kink_y(xr, a, CAM_T_LATCH, 0.0) == pytest.approx(a, abs=1e-6)
        # rounding the end shortens the path: the equivalent kink falls, the slack at release grows
        assert equivalent_kink_y(xr, a, CAM_T_LATCH, a) < equivalent_kink_y(xr, a, CAM_T_LATCH, 0.5 * a) < a
        assert slack_at_release(xr, a, CAM_T_LATCH, 3.5236, a) > slack_at_release(xr, a, CAM_T_LATCH, 3.5236, 0.0) > 0
    # a square nock as wide as the nut's kink leaves no slack
    assert slack_at_release(xr, 3.5236, CAM_T_LATCH, 3.5236, 0.0) == pytest.approx(0.0, abs=1e-9)


def test_string_shaft_clearance_sign():
    xr = X_LATCH + 1.5
    ok = string_shaft_clearance(xr, 1.25, 12.0, 5.0, CAM_T_LATCH)
    assert ok > 1.0
    # a fat shaft or a short tang puts the shaft in the string
    assert string_shaft_clearance(xr, 1.25, 12.0, 12.0, CAM_T_LATCH) < 0
    assert string_shaft_clearance(xr, 1.25, 2.0, 5.0, CAM_T_LATCH) < 0
    # a longer tang only helps (the string leaves the nock outward)
    assert string_shaft_clearance(xr, 1.25, 20.0, 5.0, CAM_T_LATCH) > ok


@pytest.fixture(scope="module")
def frozen():
    design = load_preset("frozen_2026_11_29")
    cad = load_snapshot()
    out, _ = DRAW.run(design, cad, {})
    return design, cad, out


def _up(out):
    return {"draw_force": out, "shot_energy": {"latched_string_x_B": X_LATCH}}


def test_plugin_frozen(frozen):
    design, cad, out = frozen
    res, checks = SIM.run(design, cad, _up(out))
    st = {c.id: c.status for c in checks}
    for cid in ("bolt_nock_fits_groove", "bolt_tang_clears_groove_floor", "bolt_string_on_tang",
                "bolt_string_clears_shaft", "bolt_mass_on_target"):
        assert st[cid] == "PASS", cid
    # interface findings, reported as WARN with their numbers
    assert st["bolt_spring_reaches_bolt"] == "WARN" and res.rows[0].spring_gap_mm > 2.0
    assert st["bolt_string_clears_guide"] == "WARN" and res.guide_over_string_mm[1] > 1.0
    assert len(res.findings) == 3
    n = res.nock
    assert n.clearance_per_side_nominal_mm == pytest.approx(0.25, abs=1e-9)
    assert n.rear_face_x_B == pytest.approx(X_LATCH + 1.5, abs=1e-9)
    assert n.centre_y_B == 0.0
    assert 0.0 < n.kink_y_equivalent_B < n.kink_y_sharp_B == 1.25
    assert n.slack_at_release_mm > n.slack_at_release_square_end_mm > 0
    # the frozen preset runs on STR-11's build-string energy; efficiency rises with bolt mass
    assert all(r.E_shot_J == pytest.approx(19.567, abs=1e-3) for r in res.rows)
    effs = [r.efficiency for r in res.rows]
    assert effs == sorted(effs) and all(0.8 < e < 1.0 for e in effs)
    assert [r.target_gr for r in res.rows] == [154.0, 250.0, 400.0]
    # every energy figure is labelled
    assert "assumed" in res.provenance and "simulated" in res.provenance


def test_launch_rows_are_shot_energy_unchanged(frozen):
    design, cad, out = frozen
    res, _ = SIM.run(design, cad, _up(out))
    mm = load_mass_model(design, cad)
    vm = virtual_mass(out, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
    path = ShotPath(out, vm)
    s_l = path.s_at_x(X_LATCH)
    f = ElasticFields(path)
    for r in res.rows:
        d = launch(path, r.mass_g, s_l, e_shot_j=19.5667, fields=f)
        assert r.v_mps == pytest.approx(d["v_mps"], abs=2e-3)
        assert r.method == d["method"]
        assert r.KE_bolt_J == pytest.approx(0.5 * r.mass_g * 1e-3 * r.v_mps ** 2, rel=1e-9)


def _variant(tmp_path, **tang):
    doc = json.loads(DESIGN_FILE.read_text(encoding="utf-8"))
    doc["tang"].update(tang)
    p = tmp_path / "bolts_variant.json"
    p.write_text(json.dumps(doc), encoding="utf-8")
    s = BoltSim()
    s.design_file = p
    return s


def test_checks_can_fail(frozen, tmp_path):
    design, cad, out = frozen
    # a tang as wide as the groove less the bands: no clearance left
    _, ch = _variant(tmp_path, thickness_mm=2.85, plan_end_radius_mm=1.425).run(design, cad, _up(out))
    assert {c.id: c.status for c in ch}["bolt_nock_fits_groove"] == "FAIL"
    # a tang the full height of the shaft: its bottom corners sit in the groove floor
    _, ch = _variant(tmp_path, height_mm=5.0).run(design, cad, _up(out))
    assert {c.id: c.status for c in ch}["bolt_tang_clears_groove_floor"] == "FAIL"
    # a 2 mm tang: the shaft end meets the string
    _, ch = _variant(tmp_path, length_mm=2.0).run(design, cad, _up(out))
    assert {c.id: c.status for c in ch}["bolt_string_clears_shaft"] == "FAIL"


def test_editing_the_bolt_file_changes_the_cache_key(tmp_path):
    design = load_preset("frozen_2026_11_29").model_dump()
    k0 = SIM.design_cache_slice(design)
    s = _variant(tmp_path, length_mm=13.0)
    assert s.design_cache_slice(design) != k0
    assert SIM.design_cache_slice(design) == k0
