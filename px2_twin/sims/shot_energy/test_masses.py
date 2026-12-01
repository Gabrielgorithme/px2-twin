"""Tests for the BAL-01 moving-mass model."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.paths import DATA_DIR
from px2_twin.core.engine import load_preset
from px2_twin.sims.shot_energy.masses import (
    GRAIN_G,
    MASS_DATA_FILE,
    load_mass_model,
    local_quadratic_derivative,
    span_ke_coeff,
    virtual_mass,
)

DESIGN = load_preset("frozen_2026_11_29")
CAD = load_snapshot()


def _mm(**kw):
    return load_mass_model(DESIGN, CAD, cad_export=kw.pop("cad_export", None), **kw)


def test_every_input_has_provenance_and_source():
    raw = json.loads(MASS_DATA_FILE.read_text(encoding="utf-8"))
    for key, item in raw["items"].items():
        assert item["provenance"] in ("assumed", "simulated", "measured"), key
        assert len(item["source"]) > 20, key
        assert "unit" in item, key


def test_handoff_values_are_assumed_without_cad_export():
    mm = _mm()
    assert mm.cad_export is None
    for key, q in mm.items.items():
        assert q.provenance == "assumed", key


def test_required_groups_present():
    mm = _mm()
    for key in (
        "limb_free_mass_per_side", "limb_clamped_mass_per_side", "cam_mass", "cam_I_axle",
        "tip_rest_mass", "string_primary_linear_density", "string_secondary_linear_density", "bolt_mass",
    ):
        assert key in mm.items


def test_bolt_and_budget_arithmetic():
    mm = _mm()
    assert math.isclose(mm.v("bolt_mass"), 154 * GRAIN_G, abs_tol=1e-3)
    assert math.isclose(mm.v("tip_rest_mass") + mm.v("cam_mass"), mm.v("tip_assembly_total"))
    area = mm.v("limb_area")
    assert math.isclose(area, 119.6 * 20.0 / 25.0)
    assert math.isclose(mm.v("limb_free_mass_per_side"), 2 * 182.0 * area * 1.90e-3, rel_tol=1e-9)
    assert math.isclose(mm.v("cam_I_axle"), mm.v("cam_mass") * mm.v("cam_radius_of_gyration") ** 2)


def test_measured_override_changes_label_and_value():
    mm = _mm(overrides={"limb_density": {"value": 2.0, "provenance": "measured", "source": "scale"}})
    assert mm.items["limb_density"].provenance == "measured"
    assert math.isclose(mm.v("limb_free_mass_per_side"), 2 * 182.0 * mm.v("limb_area") * 2.0e-3)
    # derived value keeps the weakest label: the section area is still assumed
    assert mm.items["limb_free_mass_per_side"].provenance == "assumed"


def test_cad_export_replaces_handoff_values(tmp_path):
    exp = tmp_path / "cad01_test"
    exp.mkdir()
    ax = list(CAD.load_pose.axle_B)
    comps = {
        "A. Cam-1": {"mass_g": 61.0, "com_B_mm": [ax[0], ax[1], 23.0], "Izz_com_gmm2": 1.0},
        "A. Cam-1/LeftCam-1": {"mass_g": 22.0, "com_B_mm": [ax[0], ax[1], 23.3], "Izz_com_gmm2": 8000.0},
        "A. Cam-1/LimbClamp-1": {"mass_g": 20.0, "com_B_mm": [ax[0] - 10.0, ax[1], 30.0], "Izz_com_gmm2": 3000.0},
        "A. Cam-1/6X25-1": {"mass_g": 19.0, "com_B_mm": [ax[0], ax[1], 23.3], "Izz_com_gmm2": 100.0},
        "__assembly__": {"mass_g": 1875.0},
    }
    (exp / "mass_properties.json").write_text(json.dumps({"components": comps}), encoding="utf-8")
    mm = load_mass_model(DESIGN, CAD, cad_export=exp)
    # CAD masses are CAD volume x database density: the export itself labels them assumed
    assert mm.items["cam_mass"].provenance == "assumed"
    assert "CAD-01 export" in mm.items["cam_mass"].source
    assert math.isclose(mm.v("cam_mass"), 22.0)
    assert math.isclose(mm.v("cam_radius_of_gyration") ** 2 * 22.0, 8000.0)
    # subassembly total = sum of children, not the subassembly row
    assert math.isclose(mm.v("tip_assembly_total"), 61.0)
    assert math.isclose(mm.v("tip_rest_mass"), 39.0)
    # parallel axis: 3000 + 100 + 20*(19*10/39)^2 + 19*(20*10/39)^2
    d1, d2 = 19 * 10 / 39, 20 * 10 / 39
    assert math.isclose(mm.v("tip_rest_radius_of_gyration") ** 2 * 39.0, 3100 + 20 * d1**2 + 19 * d2**2, rel_tol=1e-9)
    assert mm.items["tip_rest_com_local"].provenance == "assumed"
    assert mm.items["crossbow_total"].provenance == "assumed"
    for q in mm.items.values():
        assert q.provenance in ("assumed", "measured")
    # inputs the CAD cannot give stay assumed
    assert mm.items["limb_density"].provenance == "assumed"
    assert mm.items["string_primary_linear_density"].provenance == "assumed"


def test_rayleigh_cantilever_limit():
    """Uniform cantilever in its static shape, referred to the tip: m_eq = 33/140 m."""
    length, n_st = 182.0, 31
    s = np.linspace(0.0, length, n_st)
    shape = (3 * s**2 * length - s**3) / (2 * length**3)
    tip = np.linspace(0.0, 40.0, 81)
    y = tip[:, None] * shape[None, :]
    v = local_quadratic_derivative(tip, y, half=4)
    w = np.full(n_st, length / (n_st - 1))
    w[0] *= 0.5
    w[-1] *= 0.5
    m_eq = (v[40] ** 2 * w).sum() / length
    assert math.isclose(m_eq, 33.0 / 140.0, rel_tol=2e-3)


def test_span_limits():
    mu, length = 0.005, 120.0
    # pure translation
    assert math.isclose(float(span_ke_coeff(mu, np.array(length), np.array([0.6, 0.8]), np.zeros(2))), mu * length)
    # pure rotation about the start
    w = 0.01
    assert math.isclose(
        float(span_ke_coeff(mu, np.array(length), np.zeros(2), np.array([0.0, w]))), mu * length**3 / 3 * w * w
    )


@pytest.fixture(scope="module")
def draw_out():
    from px2_twin.sims.draw_force.sim import SIM

    out, _ = SIM.run(DESIGN, CAD, {})
    return out


def test_virtual_mass_frozen_build(draw_out):
    mm = _mm()
    post = DESIGN.limbs_strings.secondary_post_B
    res = {h: virtual_mass(draw_out, mm, post, CAD.limb.free_length_mm, CAD.hook_pin_y_B, half=h) for h in (2, 4, 8)}
    full = {h: r.bow_total_g[-1] for h, r in res.items()}
    mid = {h: float(np.interp(50.0, r.draw_mm, r.bow_total_g)) for h, r in res.items()}
    # derivative window halved twice: unchanged in value
    assert abs(full[2] / full[4] - 1) < 0.002 and abs(full[8] / full[4] - 1) < 0.002
    assert abs(mid[2] / mid[4] - 1) < 0.002 and abs(mid[8] / mid[4] - 1) < 0.002
    r = res[4]
    # near brace only the primary string centre piece is left (string length changes to second order)
    assert r.bow_total_g[0] < 1.0
    # nominal values recorded in docs/ballistics/masses.md
    assert math.isclose(full[4], 164.0, abs_tol=0.5)
    # each rigid term bounded by its physical mass times the largest point-speed coefficient squared (< 1.2^2)
    assert r.terms_g["tip_rest"][-1] < 2 * mm.v("tip_rest_mass") * 1.44
    assert r.terms_g["limb_free"][-1] < 2 * mm.v("limb_free_mass_per_side")


# ---------------------------------------------------------------- real CAD-01 export

CAD01 = DATA_DIR / "cad_exports" / "2026-11-30_v1"
needs_cad01 = pytest.mark.skipif(not (CAD01 / "mass_properties.json").exists(), reason="CAD-01 export not present")


@needs_cad01
def test_cad01_export_values():
    mm = load_mass_model(DESIGN, CAD, cad_export=CAD01)
    for q in mm.items.values():
        assert q.provenance == "assumed"
    # A. Cam-1 without the limbs = fix list #21 (63 g per side)
    assert math.isclose(mm.v("tip_assembly_total"), 63.0608, abs_tol=1e-3)
    assert math.isclose(mm.v("cam_mass"), 19.1679, abs_tol=1e-3)
    assert math.isclose(mm.v("tip_rest_mass"), 43.8929, abs_tol=1e-3)
    # the export's cam pose is the snapshot's Load pose
    assert mm.v("cad_pose_vs_snapshot")["axle_mm"] < 0.01
    assert mm.v("cad_pose_vs_snapshot")["phi_deg"] < 0.01
    # cam: Izz about CoM 7596.72 + m |c|^2, CoM (-70.09718, 45.03486) vs axle (-69.259, 47.317)
    c = np.array([-70.09718 + 69.259, 45.03486 - 47.317])
    assert math.isclose(mm.v("cam_I_axle"), 7596.72 + 19.167941 * float(c @ c), rel_tol=1e-3)
    assert math.isclose(math.hypot(*mm.v("cam_com_local")), float(np.hypot(*c)), rel_tol=1e-3)
    assert math.isclose(mm.v("tip_angle_cad_load"), -25.0, abs_tol=0.01)
    # 25 mm CAD limb: section x 290 mm sweep (58 + 182 + 50) = volume, i.e. the handoff 119.6 mm^2
    lim = mm.v("cad_limb_25mm")
    assert math.isclose(lim["volume_mm3"] / 290.0, mm.v("limb_area_25mm_stadium"), rel_tol=1e-3)


def _stl_vertices(path):
    import struct

    b = path.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84 : 84 + n * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    return np.unique(a["v"].reshape(-1, 3).astype(float).round(4), axis=0)


@needs_cad01
def test_cad01_tip_frame_matches_limb_mesh():
    """Tip angle taken from LimbClamp-1 agrees with the straight clamped end of the Load limb mesh,
    and the snapshot axle offset (40, 7.76) is recovered from that mesh."""
    tr = json.loads((CAD01 / "transforms.json").read_text(encoding="utf-8"))["components"]
    c = tr["A. Riser-1/25mm Limb-1"]
    r = np.asarray(c["Load"]["R_rowvec"], float).reshape(3, 3)
    v = _stl_vertices(CAD01 / c["mesh"]) @ r + np.asarray(c["Load"]["T_mm"], float)
    edge = v[np.abs(v[:, 2] - v[:, 2].max()) < 0.01][:, :2]
    root = np.asarray(CAD.limb.clamp_B, float)
    edge = edge[np.argsort(np.hypot(*(edge - root).T))]
    end, start = edge[-1], edge[-2]  # last mesh segment = the 50 mm inside the tip clamp
    assert math.isclose(float(np.hypot(*(end - start))), 50.0, abs_tol=0.05)
    ang = math.degrees(math.atan2(*(end - start)[::-1]))
    mm = load_mass_model(DESIGN, CAD, cad_export=CAD01)
    assert math.isclose(ang, mm.v("tip_angle_cad_load"), abs_tol=0.05)
    t = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    nrm = np.array([-t[1], t[0]])
    d = np.asarray(CAD.load_pose.axle_B, float) - start
    assert math.isclose(float(d @ t), CAD.limb.axle_offset_local[0], abs_tol=0.05)
    assert math.isclose(float(d @ nrm), CAD.limb.axle_offset_local[1], abs_tol=0.05)


@needs_cad01
def test_virtual_mass_with_cad01(draw_out):
    mm = load_mass_model(DESIGN, CAD, cad_export=CAD01)
    vm = virtual_mass(draw_out, mm, DESIGN.limbs_strings.secondary_post_B, CAD.limb.free_length_mm, CAD.hook_pin_y_B)
    # nominal recorded in docs/ballistics/masses.md
    assert math.isclose(vm.bow_total_g[-1], 160.57, abs_tol=0.5)
