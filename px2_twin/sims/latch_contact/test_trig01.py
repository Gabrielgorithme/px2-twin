"""TRIG-01 (rule R14, review B4): the trigger pull is solved as contact-constrained statics, so the break angle and
the latched contact do not depend on the solver steps."""
import math

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.latch_contact import sim as S

PRESET = "trigger_v3_candidate"


def _latched_sim(mu: float):
    d = load_preset(PRESET)
    d.latch.mu = mu
    sim = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    sim.reset()
    sim.move_to(0.0, "approach", None, travel_step=0.05)
    sim.relax(60)
    sim.move_to(sim.tMax, "pull_away", None, travel_step=0.05)
    sim.relax(60)
    assert sim.captured()
    sim.t = min(sim.kin.tAvail, 120.0)
    sim.set_pose()
    sim.fired = True
    return sim, d


def _run(mu: float, travel: float, trig: float):
    d = load_preset(PRESET)
    d.latch.mu = mu
    d.solver.latch_convergence_check = False
    d.solver.latch_travel_step_mm = travel
    d.solver.latch_trigger_step_deg = trig
    return TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]


@pytest.mark.parametrize("mu", [0.05, 0.30])
def test_break_and_latch_are_step_independent(mu):
    a = _run(mu, 0.05, 0.125)
    b = _run(mu, 0.0125, 0.03125)          # quarter step
    assert a["captured"] and b["captured"]
    assert a["sear_break_deg"] == b["sear_break_deg"]
    assert a["trigger_neutral_angle_deg"] == b["trigger_neutral_angle_deg"]
    assert abs(a["latched_N_st_N"] - b["latched_N_st_N"]) <= 0.1
    # the break is a lattice point, not a grid point
    q = S._LatchSim.BREAK_LATTICE_DEG
    assert abs(a["sear_break_deg"] / q - round(a["sear_break_deg"] / q)) < 1e-9


def test_frictionless_finger_torque_matches_virtual_work():
    """Limiting case mu = 0: the contact-force balance must give the same finger torque as the virtual work of the
    string, the sear spring and the trigger return spring along the pull path (workless rigid contacts)."""
    sim, d = _latched_sim(0.0)
    ref = sim._pose_ref()
    checked = 0
    for deg in (0.5, 1.0, 1.5, 2.0, 2.5):
        assert sim._pull_pose(deg, ref)
        ref = sim._pose_ref()
        tau, info = sim._finger_torque(deg, 517.0, 0.0, d.latch)
        assert tau is not None and math.isfinite(tau)
        vw = -(info["tau_ret"] * info["dt"] + info["tau_str"] * info["dn"] + info["tau_spr"] * info["ds"]) / info["dt"]
        assert tau == pytest.approx(vw, rel=0.03, abs=2.0), (deg, tau, vw)
        checked += 1
    assert checked == 5


def test_more_friction_never_breaks_earlier():
    """Friction opposes the run-away, so the break angle is monotone in mu at a fixed geometry."""
    brk = [_run(mu, 0.05, 0.25)["sear_break_deg"] for mu in (0.0, 0.15, 0.30)]
    assert brk[0] <= brk[1] <= brk[2]


def test_held_on_the_flat_at_low_friction():
    """Review B4 symptom: at mu 0.15 and a 0.03125 deg step the old solver let the sear go at 2.656 deg while the
    contact was still on the flat (hold angle -2.06 deg). The pose at that angle must be held at any mu >= 0."""
    sim, d = _latched_sim(0.0)
    ref = sim._pose_ref()
    for deg in (0.0, 1.0, 2.0, 2.656):
        assert sim._held_at(deg, ref, 517.0, 0.0, d.latch), deg
        ref = sim._pose_ref()


@pytest.mark.parametrize("mu", [0.15, 0.30])
def test_pull_statics_conserve_energy_with_friction(mu):
    """Conservation check: along the pull path the finger work equals the work against the string, the springs and
    the Coulomb dissipation mu * N * |slip| at both contacts (rigid contacts: no normal approach)."""
    sim, d = _latched_sim(mu)
    ref = sim._pose_ref()
    for deg in (0.0, 1.0, 2.5, 3.25):
        assert sim._pull_pose(deg, ref)
        ref = sim._pose_ref()
        tau, i = sim._finger_torque(deg, 517.0, mu, d.latch)
        assert tau is not None and math.isfinite(tau)
        w_in = tau * i["dt"]
        loads = i["tau_str"] * i["dn"] + i["tau_spr"] * i["ds"] + i["tau_ret"] * i["dt"]
        diss = mu * (i["N_ns"] * abs(i["slip_ns"]) + i["N_st"] * abs(i["slip_st"]))
        assert diss > 0.0
        assert abs(w_in + loads - diss) <= 0.005 * abs(w_in) + 2.0, (deg, w_in, loads, diss)
        assert abs(i["appr_ns"]) < 0.01 and abs(i["appr_st"]) < 0.01, (deg, i["appr_ns"], i["appr_st"])


# ---- exact sear-trigger contact (tail dowel circle on the blade's true lines and arcs) ----
def _body(px, py, deg=0.0):
    import numpy as np
    return S._Body("b", px, py, deg, np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]))


def test_exact_contact_known_answers():
    """Circle against a line, an arc and across their tangent point: gap, point and normal in closed form."""
    chain = [{"type": "line", "name": "face", "p0": [-2.0, 0.0], "p1": [0.0, 0.0]},
             {"type": "arc", "name": "break", "c": [0.0, -0.1], "r": 0.1, "p0": [0.0, 0.0], "p1": [0.1, -0.1]},
             {"type": "line", "name": "spine", "p0": [0.1, -0.1], "p1": [0.1, -0.6]}]
    trig = _body(0.0, 0.0)
    # dowel r 1 centred 1.25 above the face: gap 0.25, normal straight up, contact at the foot
    e = S._ExactST((0.0, 0.0), 1.0, chain).eval(_body(-1.0, 1.25), trig)
    assert e["feature"] == "face" and e["gap"] == pytest.approx(0.25, abs=1e-12)
    assert (e["x"], e["y"], e["ux"], e["uy"]) == pytest.approx((-1.0, 0.0, 0.0, 1.0), abs=1e-12)
    # on the break at 30 deg from the face normal: touching (centre at 1.1 from the arc centre)
    a = math.radians(30.0)
    e = S._ExactST((0.0, 0.0), 1.0, chain).eval(_body(1.1 * math.sin(a), -0.1 + 1.1 * math.cos(a)), trig)
    assert e["feature"] == "break" and e["gap"] == pytest.approx(0.0, abs=1e-12)
    assert (e["ux"], e["uy"]) == pytest.approx((math.sin(a), math.cos(a)), abs=1e-12)
    assert (e["x"], e["y"]) == pytest.approx((0.1 * math.sin(a), -0.1 + 0.1 * math.cos(a)), abs=1e-12)
    # the normal is continuous through the tangent point (the faceted outlines jump by several degrees there)
    n = [S._ExactST((0.0, 0.0), 1.0, chain).eval(_body(x, 1.0), trig) for x in (-1e-6, 1e-6)]
    assert abs(math.atan2(n[1]["ux"], n[1]["uy"]) - math.atan2(n[0]["ux"], n[0]["uy"])) < 2e-6
    # past the free end of the chain the model says so
    assert S._ExactST((0.0, 0.0), 1.0, chain).eval(_body(-4.0, 1.0), trig)["on_end"]
    # rotated and translated trigger: same contact seen in the world
    t2 = _body(5.0, -3.0, 40.0)
    c, s = math.cos(math.radians(40.0)), math.sin(math.radians(40.0))
    e = S._ExactST((0.0, 0.0), 1.0, chain).eval(_body(5.0 - 1.0 * c - 1.25 * s, -3.0 - 1.0 * s + 1.25 * c), t2)
    assert e["gap"] == pytest.approx(0.25, abs=1e-12) and (e["ux"], e["uy"]) == pytest.approx((-s, c), abs=1e-12)


def test_exact_features_lie_on_the_exported_outlines():
    """The generator's contact features are the ones its outlines are built from: the preset uses the exact contact,
    and the exact touching pose differs from the faceted one by no more than the facets' chord sag."""
    sim, d = _latched_sim(0.15)
    assert sim.st_exact is not None
    ref = sim._pose_ref()
    for deg in (0.0, 2.0, 3.5, 4.5):
        assert sim._pull_pose(deg, ref) and sim._st_mode == "exact"
        ref = sim._pose_ref()
        s_exact = sim.searB.deg
        e = sim.st_exact.eval(sim.searB, sim.trigB)
        assert abs(e["gap"]) < 1e-9
        assert S._deepest(sim.searB, sim.trigB) is None          # inscribed facets do not overlap at true contact
        s_poly = sim._first_contact(sim.searB, sim.trigB, True, sim._sear_open_sign(), ref["sear"])
        sim.searB.set(s_exact)
        arm = math.hypot(e["x"] - sim.searB.px, e["y"] - sim.searB.py)
        assert abs(s_poly - s_exact) * S.DEG * arm < 0.005, (deg, s_poly, s_exact)
    assert sim.st_fallback_poses == 0


def test_spec_without_generator_features_keeps_the_polygon_contact():
    d = load_preset("cad_baseline")
    assert S._resolve_st_exact(d) is None


def test_no_one_point_force_spike_on_the_edge_break():
    """With faceted outlines the finger force at mu 0.30 read 15.17 / -13.82 / +26.11 / 14.52 N at 3.51074 ..
    3.51367 deg (2^-10 deg apart): a one-point spike at a facet transition, read as a run-away. With the exact
    contact the force is smooth there."""
    sim, d = _latched_sim(0.30)
    ref = sim._pose_ref()
    for deg in (1.0, 2.0, 3.0, 3.4):
        assert sim._pull_pose(deg, ref)
        ref = sim._pose_ref()
    q, f = 2.0 ** -10, []
    for j in range(round(3.5 / q), round(3.52 / q) + 1):
        assert sim._pull_pose(j * q, ref)
        ref = sim._pose_ref()
        tau, i = sim._finger_torque(j * q, 517.0, 0.30, d.latch)
        f.append(tau * i["tg"] / d.latch.trigger_finger_radius_mm)
    assert min(f) > 0.0
    assert max(abs(b - a) for a, b in zip(f, f[1:])) < 0.2, f


@pytest.mark.parametrize("mu", [0.15, 0.30])
def test_break_is_independent_of_the_hold_lattice(mu, monkeypatch):
    """The break found on the default 2^-6 deg hold lattice equals the one found on 2^-8."""
    a = _run(mu, 0.05, 0.125)
    assert S._LatchSim.HOLD_SCAN_DEG == 2.0 ** -6
    monkeypatch.setattr(S._LatchSim, "HOLD_SCAN_DEG", 2.0 ** -8)
    b = _run(mu, 0.05, 0.125)
    assert a["st_contact_model"] == "exact" and a["st_fallback_poses"] == 0
    assert a["sear_break_deg"] == b["sear_break_deg"]


def test_oversize_trigger_body_keeps_the_exact_face_and_edge_break(tmp_path):
    """As-built instance with the trigger's 7075 outline milled 0.02 oversize: the body stands proud of the blade
    spine, so the spine is dropped from the exact chain; the face and the release-edge break are still exact."""
    import json
    from px2_twin.core.paths import SNAPSHOTS_DIR
    from px2_twin.sims.latch_contact import trigger_v3 as G

    d = load_preset(PRESET)
    raw = json.loads((SNAPSHOTS_DIR / d.latch.profile_spec_file).read_text(encoding="utf-8"))
    assert [c["name"] for c in S._resolve_st_exact(d)["chain"]] == ["face", "release_edge_break", "spine"]
    params = {**raw["parameters"], "tol_offset_mm": {"nut": 0.0, "sear": 0.0, "trigger": 0.02}}
    p = tmp_path / "oversize.json"
    p.write_text(json.dumps({**raw, **G.generate(params), "parameters": params}))
    d.latch.profile_spec_file = str(p)
    assert [c["name"] for c in S._resolve_st_exact(d)["chain"]] == ["face", "release_edge_break"]
    # outlines that do not come from the stated parameters: no exact contact at all
    params_bad = {**raw["parameters"], "st_engagement_mm": raw["parameters"].get("st_engagement_mm", 0.85) + 0.3}
    p.write_text(json.dumps({**raw, "parameters": params_bad}))
    assert S._resolve_st_exact(d) is None
