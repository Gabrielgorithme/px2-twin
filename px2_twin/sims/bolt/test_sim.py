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
    GuideClearance,
    slack_at_release,
    string_path_round,
    string_path_sharp,
    string_shaft_clearance,
    string_z_at_nock,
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
    sp = read_spring(exp, x_from=X_LATCH + 1.5)
    assert sp["front_x"] == pytest.approx(-169.90, abs=0.05)
    # audit #1 F2: the contact is the underside hump over the tang, not the upturned lead-in lip at the front
    assert sp["lip_bottom_z"] > 30.0
    assert sp["hump_z"] == pytest.approx(28.21, abs=0.05)
    assert sp["hump_x"] == pytest.approx(-174.2, abs=0.3)


def test_string_z_over_the_guide():
    """Audit #1 F1: where the string bears on the nock is set by the BoltGuide wall tops once it is over them."""
    exp = latest_cad_export()
    gc = GuideClearance(exp)
    # mid-guide, centred on a wall top: the cord centre sits 1.5 above the section's highest point
    top = [r["wall_top"] for r in read_guide(exp)["sections"] if r["x"] == -110.0][0]
    assert gc.z_needed(-110.0, 3.3) == pytest.approx(top + 1.5, abs=0.03)
    # off the guide (beyond its sides, behind its rear end): nothing to clear
    assert gc.z_needed(-110.0, 6.0) == -np.inf
    assert gc.z_needed(-175.0, 0.0) == -np.inf
    # at the latch the string runs behind the guide's rear end: not lifted above its free z (24.93..25.39)
    z0, _ = string_z_at_nock(gc, X_LATCH + 1.5, 1.25, CAM_T_LATCH)
    assert z0 < 25.0
    # 20 mm into the stroke it rides on the walls, above the Ø5 axis (25.56 there)
    z20, at = string_z_at_nock(gc, X_LATCH + 21.5, 1.25, CAM_T_LATCH)
    assert 26.2 < z20 < 26.6 and abs(at[1]) == pytest.approx(3.4, abs=0.1)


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
    # interface findings on the CAD-01 export, kept as numbers; no longer checks (TWIN-REVIEW-FIX: BoltSpring left the
    # CAD and BOLT-G's guide clears the string, both audited 12-06)
    assert "bolt_spring_reaches_bolt" not in st and "bolt_string_clears_guide" not in st
    assert 0.6 < res.spring_gap_mm < 0.8
    assert res.rows[0].spring_gap_mm == pytest.approx(res.spring_gap_mm, abs=1e-12)
    assert res.guide_over_string_mm[1] > 1.0
    assert len(res.findings) == 4
    n = res.nock
    # the string's z at the nock over the whole stroke (audit #1 F1): below the axis at the latch, above it over the guide
    assert 0.0 < n.string_offset_below_axis_mm[0] < n.string_offset_below_axis_mm[1] < 0.6
    assert 0.5 < n.string_lift_off_stroke_mm < 2.0 and n.string_crosses_axis_stroke_mm < 2.0
    assert 0.75 < n.string_above_axis_over_guide_mm[1] < 0.9
    assert n.string_above_axis_walls_cut_mm[1] < 0.0
    assert 0.9 < n.string_z_margin_mm < n.string_z_margin_latch_mm
    assert res.string_at_nock[0].stroke_mm == 0.0 and res.string_at_nock[-1].stroke_mm > 140.0
    # lateral play in the trough (audit #1 F3)
    assert n.lateral_play_mm == pytest.approx(1.068, abs=0.01)
    assert n.cant_groove_contact_deg[0] > n.cant_groove_contact_deg[1] > n.cant_groove_contact_deg[2] > 5.0
    # the energy case's strain is stated (audit #1 F4)
    assert res.E_shot_strain_pct is not None and res.E_shot_strain_pct[0] > 0.77
    assert "0.77" in res.E_shot_basis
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


def test_offset_csv_is_the_plugins(frozen):
    """docs/ballistics/bolt_string_offset_frozen_2026_11_29.csv feeds the pitching-moment table of bolt.md section 3
    (audit BAL-08.2 F5): it must be the plugin's own string-at-nock output, not a stale copy."""
    from pathlib import Path

    design, cad, out = frozen
    res, _ = SIM.run(design, cad, _up(out))
    csv = Path(__file__).resolve().parents[3] / "docs" / "ballistics" / "bolt_string_offset_frozen_2026_11_29.csv"
    rows = np.genfromtxt(csv, delimiter=",", names=True, skip_header=1)
    assert len(rows) == len(res.string_at_nock)
    got = np.array([[q.stroke_mm, q.axis_z_B, *q.z_band_B, *q.z_band_walls_cut_B] for q in res.string_at_nock])
    want = np.c_[rows["travel_mm"], rows["axis_z_B"], rows["z_lo_drawn"], rows["z_hi_drawn"], rows["z_lo_cut"],
                 rows["z_hi_cut"]]
    assert np.allclose(got, want, atol=1e-3)
    off = rows["z_lo_drawn"] - rows["axis_z_B"]
    assert off[rows["travel_mm"] >= 7.5].min() > 0.8  # nose-down over the guide, the offset the moment table uses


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
    # a 2 mm tall tang holds the string at the latch but not once the guide walls lift it (audit #1 F1)
    r, ch = _variant(tmp_path, height_mm=2.0).run(design, cad, _up(out))
    assert r.nock.string_z_margin_latch_mm > 0
    assert {c.id: c.status for c in ch}["bolt_string_on_tang"] == "FAIL"


def test_editing_the_bolt_file_changes_the_cache_key(tmp_path):
    design = load_preset("frozen_2026_11_29").model_dump()
    k0 = SIM.design_cache_slice(design)
    s = _variant(tmp_path, length_mm=13.0)
    assert s.design_cache_slice(design) != k0
    assert SIM.design_cache_slice(design) == k0


def test_ea_sweep_file_and_the_diameter_pick():
    """docs/ballistics/bolt_bal03_ea_sweep.txt feeds bolt.md sections 3 and 5 (audit BAL-08.3 F6): forces, moments and
    hold-downs across string EA 150-600 kN and zeta 0.02-0.2. Check one stiff-end row against BAL-03's model, and that
    the Ø5 pick (smallest largest moment) holds on every row of the file."""
    from pathlib import Path

    from px2_twin.sims.shot_dynamics.build import solve_family
    from px2_twin.sims.shot_dynamics.model import simulate

    txt = (Path(__file__).resolve().parents[3] / "docs" / "ballistics" / "bolt_bal03_ea_sweep.txt").read_text("utf-8")
    rows = [[c.strip() for c in ln.split("|")] for ln in txt.splitlines() if ln.count("|") == 14 and " B" in ln]
    assert len(rows) == 27  # 3 EA x 3 zeta x 3 masses
    for r in rows:
        d5, d6, d7 = float(r[8]), float(r[10]), float(r[11])
        assert d5 < d6 < d7, r
    row = next(r for r in rows if r[0] == "600" and r[1] == "0.05" and r[2] == "B400")
    fam = solve_family(load_preset("frozen_2026_11_29"), load_snapshot(), 0.585, 3.5236)
    res = simulate(fam.fields(600e3), 25.927, 19.567, X_LATCH, zeta=0.05, dt_us=0.5, record_every_us=0.5)
    h = res.history
    v, t, c = np.array(h["v_bolt_mps"]), np.array(h["t_s"]), np.array(h["contact"], bool)
    F = 25.927e-3 * np.gradient(v, t)
    tr = h["bolt_s_mm"][0] - np.array(h["bolt_s_mm"])
    f_snap = F[c & (tr < 0.99)].max()
    assert abs(f_snap - float(row[4].split("@")[0])) < 1.0
    assert f_snap > 600.0  # the stiff end of the band exceeds the 600 N nut-overload case (bolt.md section 5)


# ------------------------------------------------------------------ BOLT-VANES
# BOLT-WING's tables (docs/cad/BOLT-WING/options.txt, "Complete bolt held at its target mass", option A), assumed
BOLT_WING_A = {"B154": (180.7, 5.13, 14.2, 4.04, 11.2), "B250": (191.9, 6.29, 16.4, 4.94, 12.9),
               "B400": (178.1, 5.46, 15.3, 4.44, 12.4)}
# BOLT-NOCK (acceptance: fletch within 0.02 g of the CAD, rods re-netted to 154 / 250 / 400 gr): rod length and the
# margins with the CAD fletch (saddle cut flat 1.0 above the axis, vanes counted outside the saddle) and the groove
BOLT_NOCK = {"B154": (183.0, 5.43, 14.8, 4.29, 11.7), "B250": (193.3, 6.49, 16.8, 5.11, 13.2),
             "B400": (179.0, 5.58, 15.6, 4.53, 12.7)}
CAD_FLETCH_G = 0.690 + 0.06  # BoltFletch 556.1 mm3 PLA + CA (measured, CAD; BOLT-VANES)


def test_vanes_match_bolt_wing():
    from px2_twin.sims.bolt.design import static_margin

    doc = load_designs()
    for b in bolts_from(doc):
        L, cal, pct, cal5, pct5 = BOLT_NOCK[b.id]
        assert b.length == pytest.approx(L, abs=0.05)
        assert b.vane_mass_g() == pytest.approx(CAD_FLETCH_G, abs=0.02)  # BOLT-NOCK: the CAD fletch (was 0.871)
        assert b.mass_g() / GRAIN_G == pytest.approx({"B154": 154.0, "B250": 250.0, "B400": 400.0}[b.id], rel=0.005)
        assert b.mass_g() == pytest.approx(b.rod_mass_g() + b.vane_mass_g(), rel=1e-12)
        sm, sm5 = static_margin(b), static_margin(b, 5.0)
        assert sm["margin_cal"] == pytest.approx(cal, abs=0.05) and sm["margin_pct_L"] == pytest.approx(pct, abs=0.15)
        assert sm5["margin_cal"] == pytest.approx(cal5, abs=0.05) and sm5["margin_pct_L"] == pytest.approx(pct5, abs=0.15)
        # the lighter fletch and longer rod move the CG forward: never below BOLT-WING's option A table
        assert sm["margin_cal"] >= BOLT_WING_A[b.id][1] and sm5["margin_cal"] >= BOLT_WING_A[b.id][3]
        assert b.foc_pct() < 0.0  # the vanes bring the CG behind the middle
    # the bare rods are unstable (BOLT-WING: -16.9 to -18.7 cal at the old lengths)
    assert all(static_margin(b)["margin_cal"] < -15.0 for b in bolts_from(doc, with_vanes=False))


def test_fletch_mesh_tips():
    b = bolts_from(load_designs())[0]
    m = b.vanes.mesh_local()
    V = np.array(m["positions"]).reshape(-1, 3)
    assert len(m["indices"]) % 3 == 0 and max(m["indices"]) == len(V) - 1
    r = np.hypot(V[:, 1], V[:, 2])
    assert r.max() == pytest.approx(np.hypot(10.5, 0.4), abs=1e-3)  # tip radius 2.5 + 8, half the 0.8 thickness
    assert V[:, 2].min() >= -0.4 - 1e-9  # upper half only: the saddle's edges at phi +-90 deg, nothing below the axis
    assert V[:, 0].min() == pytest.approx(29.0) and V[:, 0].max() == pytest.approx(65.0)
    tips = {t["phi_deg"]: t for t in m["tips"]}
    assert tips[0.0]["tip_te"] == pytest.approx((29.0, 0.0, 10.5))
    assert tips[60.0]["tip_le"] == pytest.approx((41.0, 10.5 * np.sin(np.pi / 3), 5.25))


def test_static_margin_warns(frozen, tmp_path):
    design, cad, out = frozen
    res, ch = SIM.run(design, cad, _up(out))
    st = {c.id: c for c in ch}
    assert st["bolt_static_margin"].status == "PASS" and st["bolt_static_margin"].value > 5.0
    assert res.fletch is not None and all(r.static_margin_cal > 5.0 and r.vane_mass_g > 0.7 for r in res.rows)
    # vanes 2 high: the margin falls under 2 cal -> WARN only (the criterion is assumed), never FAIL
    doc = json.loads(DESIGN_FILE.read_text(encoding="utf-8"))
    doc["vanes"]["height_mm"] = 2.0
    p = tmp_path / "bolts_small_vanes.json"
    p.write_text(json.dumps(doc), encoding="utf-8")
    s = BoltSim()
    s.design_file = p
    _, ch = s.run(design, cad, _up(out))
    c = {c.id: c for c in ch}["bolt_static_margin"]
    assert c.status == "WARN" and c.value < 2.0


def test_nock_groove_and_cad_saddle():
    """BOLT-NOCK: the groove and the flat-cut saddle against the SolidWorks reads (measured, CAD 2026-12-11)."""
    doc = load_designs()
    bs = {b.id: b for b in bolts_from(doc)}
    b = bs["B250"]
    vg, xg = b.groove_cut()
    assert vg == pytest.approx(3460.936 - 3460.442, abs=0.01)  # Cut-NockGroove removed 0.494 mm3 in SolidWorks
    assert 0.0 < xg < 0.35
    # rod masses as SolidWorks reads them (same densities except Ti 4.43 vs 4.4288)
    for k, g in (("B154", 9.2328), ("B250", 15.4473), ("B400", 25.1761)):
        assert bs[k].rod_mass_g() == pytest.approx(g, rel=5e-4)
    # the fletch solid as the CAD counts it: saddle above the flat + vanes outside the saddle = 556.1 mm3
    v = b.vanes
    assert v.saddle_volume() + len(v.phis) * v.vane_volume() == pytest.approx(556.1, abs=1.5)
    m = v.mesh_local()
    V = np.array(m["positions"]).reshape(-1, 3)
    assert V[:, 2].min() == pytest.approx(1.0, abs=1e-3)  # the drawn saddle ends on the CAD's flat 1.0 above the axis
    # the drawn tang end: groove 0.35 deep at z -0.45, the round end's apex at xi 0 elsewhere
    t = b.tang_end_mesh_local()
    T = np.array(t["positions"]).reshape(-1, 3)
    mid = T[np.abs(T[:, 1]) < 1e-9]
    assert mid[np.argmin(np.abs(mid[:, 2] + 0.45)), 0] == pytest.approx(0.35, abs=1e-6)
    assert mid[np.argmin(np.abs(mid[:, 2] - 1.5)), 0] == pytest.approx(0.0, abs=1e-9)
    assert T[:, 0].max() == pytest.approx(0.5 * b.t) and np.abs(T[:, 2]).max() == pytest.approx(0.5 * b.h)
