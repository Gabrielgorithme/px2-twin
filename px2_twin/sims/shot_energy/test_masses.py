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
    cad_grip_variant,
    grip_case,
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
        "limb_free_mass_per_side", "limb_tip_rigid_mass_per_side", "cam_mass", "cam_I_axle",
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


def test_override_must_state_provenance_and_source():
    """Audit BAL-01 #1 finding 2: nothing becomes 'measured' (or anything else) by default."""
    with pytest.raises(ValueError, match="provenance"):
        _mm(overrides={"cam_mass": {"value": 22.0}})
    with pytest.raises(ValueError, match="provenance"):
        _mm(overrides={"cam_mass": {"value": 22.0, "provenance": "validated", "source": "bench"}})
    with pytest.raises(ValueError, match="source"):
        _mm(overrides={"cam_mass": {"value": 22.0, "provenance": "measured"}})
    with pytest.raises(ValueError, match="source"):
        _mm(overrides={"cam_mass": {"value": 22.0, "provenance": "measured", "source": "  "}})
    with pytest.raises(ValueError, match="unknown"):
        _mm(overrides={"cam_mas": {"value": 22.0, "provenance": "assumed", "source": "typo"}})
    with pytest.raises(ValueError, match="bolt_mass_candidates_gr"):
        _mm(overrides={"bolt_mass_candidates_g": {"value": [20.0], "provenance": "assumed", "source": "what-if"}})
    mm = _mm(overrides={"cam_mass": {"value": 22.0, "provenance": "assumed", "source": "what-if"}})
    assert mm.items["cam_mass"].provenance == "assumed" and mm.items["cam_mass"].source == "what-if"


def test_override_of_derived_item_takes_effect(draw_out):
    """Audit BAL-01 #1 finding 2: a measured cam inertia must reach the model, not be recomputed away."""
    meas = {"provenance": "measured", "source": "bifilar pendulum (test value)"}
    mm = _mm(overrides={"cam_I_axle": {"value": 9999.0, **meas}})
    assert mm.v("cam_I_axle") == 9999.0
    assert mm.items["cam_I_axle"].provenance == "measured"
    # the radius of gyration follows, and keeps the weakest label (cam_mass is still assumed)
    assert math.isclose(mm.v("cam_radius_of_gyration") ** 2 * mm.v("cam_mass"), 9999.0)
    assert mm.items["cam_radius_of_gyration"].provenance == "assumed"
    # it changes the virtual mass by exactly the inertia difference times the cam rate squared
    post = DESIGN.limbs_strings.secondary_post_B
    base = _mm()
    vm0 = virtual_mass(draw_out, base, post, CAD.limb.free_length_mm, CAD.hook_pin_y_B)
    vm1 = virtual_mass(draw_out, mm, post, CAD.limb.free_length_mm, CAD.hook_pin_y_B)
    d_i = 9999.0 - base.v("cam_I_axle")
    phi = np.radians([p.phi_deg for p in draw_out.points])
    w = local_quadratic_derivative(np.array(vm0.draw_mm), phi, half=vm0.deriv_half_window)[-1]
    assert math.isclose(vm1.terms_g["cam"][-1] - vm0.terms_g["cam"][-1], 2 * d_i * w * w, rel_tol=1e-6)
    # a pair that disagrees is refused; a pair that agrees is accepted
    with pytest.raises(ValueError, match="disagree"):
        _mm(overrides={"cam_I_axle": {"value": 9999.0, **meas}, "cam_radius_of_gyration": {"value": 10.0, **meas}})
    k = math.sqrt(9999.0 / base.v("cam_mass"))
    ok = _mm(overrides={"cam_I_axle": {"value": 9999.0, **meas}, "cam_radius_of_gyration": {"value": k, **meas}})
    assert ok.items["cam_radius_of_gyration"].provenance == "measured"
    # an inertia below m |c|^2 is impossible
    with pytest.raises(ValueError, match="negative"):
        _mm(overrides={"cam_I_axle": {"value": 100.0, **meas}})

    # tip rest mass: the total follows
    mm = _mm(overrides={"tip_rest_mass": {"value": 40.0, **meas}})
    assert mm.v("tip_rest_mass") == 40.0 and mm.items["tip_rest_mass"].provenance == "measured"
    assert math.isclose(mm.v("tip_assembly_total"), 40.0 + mm.v("cam_mass"))
    assert mm.items["tip_assembly_total"].provenance == "assumed"
    with pytest.raises(ValueError, match="disagree"):
        _mm(overrides={"tip_rest_mass": {"value": 40.0, **meas}, "tip_assembly_total": {"value": 70.0, **meas}})

    # limb section and limb masses
    mm = _mm(overrides={"limb_area": {"value": 100.0, **meas}})
    assert mm.v("limb_area") == 100.0
    assert math.isclose(mm.v("limb_free_mass_per_side"), 2 * 182.0 * 100.0 * 1.90e-3)
    assert math.isclose(mm.v("limb_tip_rigid_mass_per_side"), 2 * 50.0 * 100.0 * 1.90e-3)
    assert mm.items["limb_free_mass_per_side"].provenance == "assumed"  # density still assumed
    mm = _mm(
        overrides={
            "limb_free_mass_per_side": {"value": 70.0, **meas},
            "limb_tip_rigid_mass_per_side": {"value": 19.0, **meas},
        }
    )
    assert mm.v("limb_free_mass_per_side") == 70.0 and mm.items["limb_free_mass_per_side"].provenance == "measured"
    vm2 = virtual_mass(draw_out, mm, post, CAD.limb.free_length_mm, CAD.hook_pin_y_B)
    r_free = vm2.terms_g["limb_free"][-1] / vm0.terms_g["limb_free"][-1]
    r_rigid = vm2.terms_g["limb_tip_rigid"][-1] / vm0.terms_g["limb_tip_rigid"][-1]
    assert math.isclose(r_free, 70.0 / base.v("limb_free_mass_per_side"), rel_tol=1e-9)
    assert math.isclose(r_rigid, 19.0 / base.v("limb_tip_rigid_mass_per_side"), rel_tol=1e-9)


def _all_inputs_measured(mm):
    """Every scalar or list item of a resolved model, overridden with its own value as 'measured'."""
    meas = {"provenance": "measured", "source": "test: every input measured"}
    raw = json.loads(MASS_DATA_FILE.read_text(encoding="utf-8"))["items"]
    return {k: {"value": mm.v(k), **meas} for k in raw}


def test_derived_label_needs_every_input_measured():
    """Audit BAL-01 #2 finding 1: the preset width scaling and the snapshot free length are inputs
    too, and they are assumed. With every item of the mass file measured, the derived limb items
    are still not."""
    meas = {"provenance": "measured", "source": "test"}
    ov = _all_inputs_measured(_mm())
    mm = _mm(overrides=ov)
    raw = json.loads(MASS_DATA_FILE.read_text(encoding="utf-8"))["items"]
    for k in raw:
        assert mm.items[k].provenance == "measured", k
    # 25 mm stock section scaled by a rule to 20 mm: not a measurement of the 20 mm strip
    assert mm.items["limb_area"].provenance == "assumed"
    # 2 x lambda x free length, and the free length is draw_force's convention (assumed)
    assert mm.items["limb_free_mass_per_side"].provenance == "assumed"
    # depends on limb_area
    assert mm.items["limb_tip_rigid_mass_per_side"].provenance == "assumed"
    # items whose every input is in the mass file do become measured
    assert mm.items["tip_rest_mass"].provenance == "measured"
    assert mm.items["cam_I_axle"].provenance == "measured"
    assert mm.items["bolt_mass_candidates_g"].provenance == "measured"
    # values untouched
    base = _mm()
    for k in ("limb_area", "limb_free_mass_per_side", "limb_tip_rigid_mass_per_side", "tip_rest_mass", "cam_I_axle"):
        assert math.isclose(mm.v(k), base.v(k), rel_tol=1e-12), k

    # the auditor's case: density and 25 mm section measured
    mm = _mm(overrides={"limb_density": {"value": 1.95, **meas}, "limb_area_25mm_stadium": {"value": 119.6, **meas}})
    for k in ("limb_area", "limb_free_mass_per_side", "limb_tip_rigid_mass_per_side"):
        assert mm.items[k].provenance == "assumed", k

    # the 20 mm section measured directly: the rigid tip mass follows (density, section and length
    # all measured), the free mass still carries the assumed free length
    mm = _mm(overrides={**ov, "limb_area": {"value": 96.0, **meas}})
    assert mm.items["limb_area"].provenance == "measured"
    assert mm.items["limb_tip_rigid_mass_per_side"].provenance == "measured"
    assert mm.items["limb_free_mass_per_side"].provenance == "assumed"
    # a weighed limb is entered directly
    mm = _mm(overrides={"limb_free_mass_per_side": {"value": 70.0, **meas}})
    assert mm.items["limb_free_mass_per_side"].provenance == "measured"

    # no other section rule escapes: stadium and rectangular sections come from the DesignSpec alone
    for mode in ("stadium", "rectangular"):
        d2 = DESIGN.model_copy(update={"limbs_strings": DESIGN.limbs_strings.model_copy(update={"section_mode": mode})})
        mm = load_mass_model(d2, CAD, cad_export=None, overrides=ov)
        assert mm.items["limb_area"].provenance == "assumed", mode
        assert mm.items["limb_free_mass_per_side"].provenance == "assumed", mode


def test_override_unit_must_be_the_items_own():
    """Audit BAL-01 #2 finding 2: a unit other than the item's is refused, not stored and ignored."""
    meas = {"provenance": "measured", "source": "test"}
    with pytest.raises(ValueError, match="unit"):
        _mm(overrides={"limb_density": {"value": 1900.0, "unit": "kg/m^3", **meas}})
    with pytest.raises(ValueError, match="unit"):
        _mm(overrides={"bolt_mass": {"value": 300.0, "unit": "gr", **meas}})
    with pytest.raises(ValueError, match="unit"):
        _mm(overrides={"cam_I_axle": {"value": 9.999, "unit": "kg*mm^2", **meas}})  # derived item
    with pytest.raises(ValueError, match="unit"):
        _mm(overrides={"limb_area": {"value": 1.0, "unit": "cm^2", **meas}})
    # the item's own unit, or none, is accepted and the item keeps its unit
    base = _mm()
    for k, v in (("bolt_mass", 19.44), ("limb_density", 1.95), ("cam_I_axle", 9999.0)):
        a = _mm(overrides={k: {"value": v, "unit": base.items[k].unit, **meas}})
        b = _mm(overrides={k: {"value": v, **meas}})
        assert a.v(k) == b.v(k) == v and a.items[k].unit == b.items[k].unit == base.items[k].unit, k
    # a misspelt key ('units') is refused, not ignored
    with pytest.raises(ValueError, match="unknown keys"):
        _mm(overrides={"bolt_mass": {"value": 300.0, "units": "gr", **meas}})


def test_override_value_must_be_usable():
    """Audit BAL-01 #2, remark under the findings: NaN and a negative density were accepted."""
    meas = {"provenance": "measured", "source": "test"}
    for k, v in (
        ("cam_mass", float("nan")), ("cam_mass", float("inf")), ("cam_mass", 0.0), ("cam_mass", "22"), ("cam_mass", True),
        ("cam_mass", [22.0]), ("limb_density", -1.9), ("limb_area", -95.0), ("cam_I_axle", float("nan")),
        ("tip_rest_mass", -1.0), ("limb_free_mass_per_side", 0.0), ("cam_com_local", [1.0]),
        ("cam_com_local", [float("nan"), 0.0]), ("cam_com_local", 1.0), ("tip_rest_com_local", [1.0, 2.0, 3.0]),
        ("bolt_mass_candidates_gr", [154, -200]), ("bolt_mass_candidates_gr", []),
    ):
        with pytest.raises(ValueError):
            _mm(overrides={k: {"value": v, **meas}})
    # a CoM may be negative or on the axle; a candidate list may change length
    mm = _mm(
        overrides={
            "cam_com_local": {"value": [0.0, -1.5], **meas},
            "bolt_mass_candidates_gr": {"value": [300, 350], **meas},
        }
    )
    assert mm.v("cam_com_local") == [0.0, -1.5] and len(mm.v("bolt_mass_candidates_g")) == 2


def test_derivative_window_is_in_mm_of_draw(draw_out):
    vm = virtual_mass(draw_out, _mm(), DESIGN.limbs_strings.secondary_post_B, CAD.limb.free_length_mm, CAD.hook_pin_y_B)
    assert vm.deriv_half_window == round(2.0 / DESIGN.solver.draw_step_mm) == 4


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
    """Tip angle taken from LimbClamp-1 agrees with the straight tip end of the Load limb mesh,
    and the snapshot axle offset (40, 7.76) is recovered from that mesh."""
    tr = json.loads((CAD01 / "transforms.json").read_text(encoding="utf-8"))["components"]
    c = tr["A. Riser-1/25mm Limb-1"]
    r = np.asarray(c["Load"]["R_rowvec"], float).reshape(3, 3)
    v = _stl_vertices(CAD01 / c["mesh"]) @ r + np.asarray(c["Load"]["T_mm"], float)
    edge = v[np.abs(v[:, 2] - v[:, 2].max()) < 0.01][:, :2]
    root = np.asarray(CAD.limb.clamp_B, float)
    edge = edge[np.argsort(np.hypot(*(edge - root).T))]
    end, start = edge[-1], edge[-2]  # last mesh segment = the 50 mm straight at the tip (the clamp grips 30 to 50)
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


@needs_cad01
def test_cad01_tip_clamp_grip():
    """Audit BAL-01 #1 finding 1: the CAD limb runs 50 mm past the free-length end of draw_force and the
    clamp parts cover 30 to 50 mm of it."""
    mm = load_mass_model(DESIGN, CAD, cad_export=CAD01)
    assert math.isclose(mm.v("limb_tip_rigid_length"), 50.0, abs_tol=0.01)
    grip = mm.v("cad_tip_clamp_grip")
    assert math.isclose(grip["start_mm"], 30.0, abs_tol=0.01)
    assert math.isclose(grip["end_mm"], 50.0, abs_tol=0.01)
    assert math.isclose(grip["limb_end_mm"], 50.0, abs_tol=0.01)
    # snapshot with the limb free up to the grip: the rigid length read back from the meshes follows
    cad2, rigid = cad_grip_variant(CAD, mm)
    assert math.isclose(cad2.limb.free_length_mm, 212.0, abs_tol=0.01) and math.isclose(rigid, 20.0, abs_tol=0.01)
    mm2 = load_mass_model(DESIGN, cad2, cad_export=CAD01)
    assert math.isclose(mm2.v("limb_tip_rigid_length"), 20.0, abs_tol=0.01)
    assert math.isclose(mm2.v("cad_tip_clamp_grip")["start_mm"], 0.0, abs_tol=0.01)
    # same physical limb: free + rigid mass unchanged
    tot = lambda m: m.v("limb_free_mass_per_side") + m.v("limb_tip_rigid_mass_per_side")  # noqa: E731
    assert math.isclose(tot(mm), tot(mm2), rel_tol=1e-4)
    # the tip rest sits at the same place in B: its CoM moves by the 30 mm shift in the tip frame
    assert math.isclose(mm.v("tip_rest_com_local")[0] - mm2.v("tip_rest_com_local")[0], 30.0, abs_tol=0.01)


@needs_cad01
def test_grip_case_virtual_mass():
    """Moving the grip to where the CAD has it (draw_force rerun) barely changes the bow virtual mass.
    Value recorded in docs/ballistics/masses.md section 4."""
    gc = grip_case(DESIGN, CAD, (100.0, 145.6), cad_export=CAD01)
    assert math.isclose(gc["values"][-1], 160.40, abs_tol=0.5)
    assert math.isclose(gc["rigid_length_from_cad_mm"], gc["rigid_length_mm"], abs_tol=0.01)


@needs_cad01
def test_cad_records_cannot_be_overridden_and_labels_hold_with_cad01():
    meas = {"provenance": "measured", "source": "test"}
    with pytest.raises(ValueError, match="record"):
        load_mass_model(DESIGN, CAD, cad_export=CAD01, overrides={"cad_tip_clamp_grip": {"value": {"limb_not_gripped_mm": 10.0}, **meas}})
    base = load_mass_model(DESIGN, CAD, cad_export=CAD01)
    mm = load_mass_model(DESIGN, CAD, cad_export=CAD01, overrides=_all_inputs_measured(base))
    for k in ("limb_area", "limb_free_mass_per_side", "limb_tip_rigid_mass_per_side"):
        assert mm.items[k].provenance == "assumed", k
        assert math.isclose(mm.v(k), base.v(k), rel_tol=1e-12), k


# ---------------------------------------------------------------- BAL-07 (audit BAL-01 #3 observations)


@needs_cad01
def test_tip_angle_cad_load_cannot_be_overridden():
    """Observation 1: the tip angle is used inside the CAD swap to place tip_rest_com_local, before any
    override is seen. An override would show -13.12 'measured' with the CoM still placed at -25.00."""
    meas = {"provenance": "measured", "source": "test"}
    with pytest.raises(ValueError, match="record read from the CAD export"):
        load_mass_model(DESIGN, CAD, cad_export=CAD01, overrides={"tip_angle_cad_load": {"value": -13.12, **meas}})
    # the CoM is moved directly instead
    mm = load_mass_model(DESIGN, CAD, cad_export=CAD01, overrides={"tip_rest_com_local": {"value": [38.0, 2.0], **meas}})
    assert mm.v("tip_rest_com_local") == [38.0, 2.0] and mm.items["tip_rest_com_local"].provenance == "measured"


@needs_cad01
def test_tip_rest_aluminium_mass_cannot_be_overridden():
    """Observation 1: the aluminium mass of the tip rest feeds only the 7075 sensitivity case, not the
    tip mass; an override would change the label and nothing computed."""
    meas = {"provenance": "measured", "source": "test"}
    with pytest.raises(ValueError, match="record read from the CAD export"):
        load_mass_model(DESIGN, CAD, cad_export=CAD01, overrides={"tip_rest_aluminium_mass": {"value": 20.0, **meas}})


@needs_cad01
def test_cad01_cam_com_local_and_m_eq_at_100mm(draw_out):
    """Observation 2a: the cam CoM is placed in the cam frame with _rot(-phi). Pinned values from the
    generator on the merged BAL-01 code (docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json
    and virtual_mass_frozen_2026_11_29.csv). With _rot(phi) instead, m_eq at 100 mm moves by -1.97 g."""
    mm = load_mass_model(DESIGN, CAD, cad_export=CAD01)
    c = mm.v("cam_com_local")
    assert math.isclose(c[0], -2.3940, abs_tol=1e-3) and math.isclose(c[1], 0.4257, abs_tol=1e-3)
    vm = virtual_mass(draw_out, mm, DESIGN.limbs_strings.secondary_post_B, CAD.limb.free_length_mm, CAD.hook_pin_y_B)
    assert math.isclose(float(np.interp(100.0, vm.draw_mm, vm.bow_total_g)), 74.13, abs_tol=0.5)
    assert math.isclose(float(np.interp(100.0, vm.draw_mm, vm.terms_g["cam"])), 19.73, abs_tol=0.1)


def test_derivative_window_is_in_mm_at_a_second_draw_step(draw_out):
    """Observation 2b: at a 0.25 mm draw step the window is still +-2 mm, i.e. 8 samples, and the
    result agrees with the 0.5 mm run."""
    from px2_twin.sims.draw_force.sim import SIM

    d2 = DESIGN.model_copy(update={"solver": DESIGN.solver.model_copy(update={"draw_step_mm": 0.25})})
    out2, _ = SIM.run(d2, CAD, {})
    mm = _mm()
    post = DESIGN.limbs_strings.secondary_post_B
    vm2 = virtual_mass(out2, mm, post, CAD.limb.free_length_mm, CAD.hook_pin_y_B)
    vm1 = virtual_mass(draw_out, mm, post, CAD.limb.free_length_mm, CAD.hook_pin_y_B)
    assert vm2.deriv_half_window == round(2.0 / 0.25) == 8
    assert vm1.deriv_half_window == 4
    assert abs(vm2.bow_total_g[-1] / vm1.bow_total_g[-1] - 1) < 0.002


def test_string_density_range_is_the_band_run():
    """Observation 3: the string range in the data file is the band the sensitivity run uses."""
    from px2_twin.sims.shot_energy.masses import SENSITIVITY_CASES

    run = sorted(
        v
        for label, fn in SENSITIVITY_CASES
        if label.startswith("strings ")
        for v in {fn(None)["string_primary_linear_density"], fn(None)["string_secondary_linear_density"]}
    )
    raw = json.loads(MASS_DATA_FILE.read_text(encoding="utf-8"))["items"]
    for k in ("string_primary_linear_density", "string_secondary_linear_density"):
        assert raw[k]["range"] == [run[0], run[-1]] == [4.0, 6.9], k
        assert _mm().items[k].range == [4.0, 6.9], k
