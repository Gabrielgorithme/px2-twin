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
