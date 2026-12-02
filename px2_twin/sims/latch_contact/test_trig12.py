"""TRIG-12: the trigger-pull models settled (docs/trigger_v3/pull_model.md).

- the energy test takes the string work from the string travel of the pose solve and the finger torque from the
  force balance; it fails with the old string torque (F x string height above the pivot), see
  test_work_balance_rejects_the_flat_string_arm;
- legacy and statics reduce to the same pull at mu 0 with the same string arm, and the legacy evaluator is the
  statics with the nut-sear friction sense reversed;
- the reported pull is never below any model's (R8 judged on the larger pull until audited);
- the CAD string-seat arm is recomputed from the CAD snapshot.
"""
from __future__ import annotations

import math

import pytest

from px2_twin.sims.latch_contact import sim as S
from px2_twin.sims.latch_contact.test_trig01 import _latched_sim

F = 517.0


def _path(mu: float, b_deg: float, h: float = 1.0 / 32, mode: str | None = None):
    sim, d = _latched_sim(mu)
    lt = d.latch
    ref = sim._pose_ref()
    rows = []
    for j in range(int(round(b_deg / h)) + 1):
        deg = j * h
        assert sim._pull_pose(deg, ref)
        ref = sim._pose_ref()
        tau, i = sim._finger_torque(deg, F, mu, lt, string_mode=mode)
        assert tau is not None and math.isfinite(tau)
        rows.append({"deg": deg, "tau": tau * i["tg"], "sx": sim.sx, "nut": sim.nut.deg, "sear": sim.searB.deg,
                     "trig": sim.trigB.deg, "i": i})
    return rows, mu


def _residual(rows, mu):
    """finger work - (string work from the string travel + spring work + friction work), relative to finger work"""
    rad = math.radians
    w_f = sum(0.5 * (p["tau"] + q["tau"]) * rad(q["deg"] - p["deg"]) for p, q in zip(rows, rows[1:]))
    p, q = rows[0], rows[-1]
    assert q["nut"] < p["nut"]                           # the sear drives the nut closed: the string is pushed back
    w_str = F * abs(q["sx"] - p["sx"])
    i0 = p["i"]
    w_spr = -(i0["tau_spr"] * rad(q["sear"] - p["sear"]) + i0["tau_ret"] * rad(q["trig"] - p["trig"]))
    w_mu = sum(mu * 0.5 * sum(x["i"]["N_ns"] * abs(x["i"]["slip_ns"]) + x["i"]["N_st"] * abs(x["i"]["slip_st"])
                              for x in (u, v)) * rad(abs(v["trig"] - u["trig"])) for u, v in zip(rows, rows[1:]))
    return (w_f - (w_str + w_spr + w_mu)) / w_f


@pytest.mark.parametrize("mu", [0.0, 0.15, 0.30])
def test_work_balance_with_string_travel(mu):
    rows, mu = _path(mu, 1.0)
    assert abs(_residual(rows, mu)) < 0.005


def test_work_balance_rejects_the_flat_string_arm():
    # the test above must be able to fail: with the old string torque (517 x 8.5) it is off by more than 10 % at
    # mu 0 (audit TRIG-01.1 O1: +17 % over 0-1 deg)
    rows, mu = _path(0.0, 1.0, mode="flat")
    assert _residual(rows, mu) > 0.10


def test_string_torque_is_string_force_times_travel_per_nut_radian():
    sim, d = _latched_sim(0.15)
    ref = sim._pose_ref()
    assert sim._pull_pose(0.0, ref)
    tau0, info = sim._string_torque(F)
    n0, x0 = sim.nut.deg, sim.sx
    assert sim._pull_pose(0.5, sim._pose_ref())
    k = (sim.sx - x0) / math.radians(sim.nut.deg - n0)        # mm of string per radian of nut
    assert tau0 == pytest.approx(F * abs(k), rel=0.002)


def test_legacy_and_statics_agree_at_mu0_and_differ_by_the_nut_sear_friction_sense():
    for mu in (0.0, 0.15):
        sim, d = _latched_sim(mu)
        ref = sim._pose_ref()
        assert sim._pull_pose(0.0, ref)
        sim.holder = "nut"
        leg = S._eval_trigger_forces(sim, F, mu, d.latch)["F_trig"]
        r = d.latch.trigger_finger_radius_mm
        tau, i = sim._finger_torque(0.0, F, mu, d.latch, string_mode="flat")
        if mu == 0.0:
            assert tau * i["tg"] / r == pytest.approx(leg, rel=0.005)
        else:
            assert i["slip_ns"] > 0.0 and i["slip_st"] > 0.0
            tau_r, j = sim._finger_torque(0.0, F, mu, d.latch, string_mode="flat", fric=(-1.0, 1.0))
            assert tau_r * j["tg"] / r == pytest.approx(leg, rel=0.01)
            assert tau * i["tg"] / r > leg + 5.0               # the slip sense raises the pull


def test_reported_pull_is_the_largest_model():
    sim, d = _latched_sim(0.15)
    ref = sim._pose_ref()
    assert sim._pull_pose(0.0, ref)
    sim.holder = "nut"
    tau, info = sim._finger_torque(0.0, F, 0.15, d.latch)
    m = sim.pull_models(info, F, d.latch, S._eval_trigger_forces(sim, F, 0.15, d.latch))
    assert set(m) == {"statics", "statics_cad_seat", "statics_flat", "legacy"}
    k, g = sim.governing(m)
    assert all(g["F"] >= v["F"] for v in m.values())
    assert m["statics"]["F"] == pytest.approx(tau * info["tg"] / d.latch.trigger_finger_radius_mm, rel=1e-9)


def test_cad_string_seat_arm_from_the_snapshot():
    # read straight from the CAD snapshot (the as-built reader must not be imported elsewhere: TRIG-16 isolation test)
    import json
    from px2_twin.core.paths import SNAPSHOTS_DIR
    nut = json.loads((SNAPSHOTS_DIR / "2026-12-01_asbuilt.json").read_text())["latch_polygons"]["parts"]["NutV2-1"]
    cz = {(round(sg["c"][0], 4), round(sg["c"][1], 4))
          for layer in nut["layers"] for lo in layer["loops"] for sg in lo["segments"]
          if sg.get("type") == "arc" and any(abs(sg["r"] - r) < 1e-6 for r in (2.75, 2.25))}
    assert len(cz) == 1                                       # one groove centre for the R 2.75 and R 2.25 arcs
    (cx, czz), = cz
    assert czz - nut["pivot_B"][1] == pytest.approx(S.CAD_STRING_SEAT_ARM_MM, abs=1e-3)


# --- rework after audit TRIG-12.1 -------------------------------------------------------------------------------

def _latched_models(mu: float):
    sim, d = _latched_sim(mu)
    ref = sim._pose_ref()
    assert sim._pull_pose(0.0, ref)
    sim.holder = "nut"
    tau, info = sim._finger_torque(0.0, F, mu, d.latch)
    m = sim.pull_models(info, F, d.latch, S._eval_trigger_forces(sim, F, mu, d.latch))
    return sim, d, info, m


def test_governing_is_never_below_the_cad_arm_while_the_seat_is_not_the_cads():
    # F2: on v3 the contact arm (6.33, string on the floor) is below the CAD groove arm; the pull reported must not
    # take the lower string torque, whatever an audit concluded
    sim, d, info, m = _latched_models(0.15)
    s = info["string"]
    assert s["arm_contact"] < S.CAD_STRING_SEAT_ARM_MM - S.SEAT_MATCH_TOL_MM
    assert not sim.seat_is_cad(s)
    k, g = sim.governing(m, s)
    assert k != "statics"
    assert g["F"] >= m["statics_cad_seat"]["F"]
    if "tau_str" in g:
        assert g["tau_str"] >= F * S.CAD_STRING_SEAT_ARM_MM - 1e-6


def test_governing_rule_is_on_the_geometry():
    m = {"statics": {"F": 20.0, "N_ns": 1.0, "N_st": 1.0}, "statics_cad_seat": {"F": 20.1, "N_ns": 1.0, "N_st": 1.0},
         "statics_flat": {"F": 19.0, "N_ns": 1.0, "N_st": 1.0}, "legacy": {"F": 25.0, "N_ns": 1.0, "N_st": 1.0}}
    cad, tol, G = S.CAD_STRING_SEAT_ARM_MM, S.SEAT_MATCH_TOL_MM, S._LatchSim.governing
    assert G(m)[0] == "legacy"                                                    # seat unknown: largest
    assert G(m, {"arm_contact": cad - 0.5 * tol, "floor_on": False})[0] == "statics_cad_seat"
    assert G(m, {"arm_contact": cad + 2.0 * tol, "floor_on": False})[0] == "legacy"
    assert G(m, {"arm_contact": cad, "floor_on": True})[0] == "legacy"          # wedged on the floor: not the CAD seat
    assert G(m, {"arm_contact": None, "floor_on": False})[0] == "legacy"


@pytest.mark.parametrize("mu", [0.05, 0.30])
def test_reported_forces_are_the_envelope_of_senses_and_models(mu):
    # F3: N_ns / N_st reported (and read by the stress checks) are never below any model's, legacy included, and
    # cover the rest state: the nut settles onto the sear in the opening sense (the legacy sense) with the CAD arm
    sim, d, info, m = _latched_models(mu)
    s = info["string"]
    env = sim.force_envelope(info, m, s)
    for v in m.values():
        assert env["N_ns"] >= v["N_ns"] - 1e-9 and env["N_st"] >= v["N_st"] - 1e-9
    _, j = sim._finger_torque(0.0, F, mu, d.latch, fric=(-1.0, 1.0))
    n_ns_rest_cad = sim._finger_for_tau_str(j, F * S.CAD_STRING_SEAT_ARM_MM)[1]
    assert env["N_ns"] == pytest.approx(n_ns_rest_cad, rel=1e-9)
    assert env["N_ns"] > m["legacy"]["N_ns"] and env["N_ns"] > m["statics_cad_seat"]["N_ns"]
    assert env["N_st"] >= m["statics_cad_seat"]["N_st"] > m["legacy"]["N_st"]


# --- rework after audit TRIG-12.2 -------------------------------------------------------------------------------

def test_true_run_reports_the_governing_pull_and_the_force_envelope():
    # F2: what a true run reports (the scorecard rows latch_trigger_pull and latch_nut_sear_stress, the output
    # fields, the pull samples and the frames) is the largest pull of every model and the force envelope while the
    # simulated string seat is not the CAD's. Reverting any of these feeds to the legacy evaluator fails here; v3
    # at 517 N, mu 0.15: governing 35.9 N against legacy 27.5 N, N_ns 804.5 against 753.1 N (simulated)
    from px2_twin.core.engine import TwinEngine, load_preset
    d = load_preset("trigger_v3_candidate")
    d.latch.mu = 0.15
    d.solver.latch_convergence_check = False
    r = TwinEngine().run(d, targets=["latch_contact"])
    o = r.sims["latch_contact"]
    assert o["captured"] and o["released"]
    assert o["string_seat_is_cad"] is False
    assert o["string_arm_mm"]["contact"] < S.CAD_STRING_SEAT_ARM_MM - S.SEAT_MATCH_TOL_MM
    pm = o["peak_pull_models_N"]
    assert set(pm) == {"statics", "statics_cad_seat", "statics_flat", "legacy"}
    assert o["pull_model_governing"] not in ("legacy", "statics")
    assert o["peak_trigger_pull_N"] == pytest.approx(max(pm.values()), abs=0.006)
    assert o["peak_trigger_pull_N"] >= pm["statics_cad_seat"] - 0.006
    assert o["peak_trigger_pull_N"] > pm["legacy"] + 5.0
    # latched forces: the envelope, never below any model's, above legacy
    lm, env = o["latched_pull_models"], o["latched_force_envelope"]
    assert set(lm) == set(pm)
    for v in lm.values():
        assert o["latched_N_ns_N"] >= v["N_ns"] - 0.05 and o["latched_N_st_N"] >= v["N_st"] - 0.05
    assert o["latched_N_ns_N"] == pytest.approx(env["N_ns"], abs=0.051)
    assert o["latched_N_st_N"] == pytest.approx(env["N_st"], abs=0.051)
    assert o["latched_N_ns_N"] > lm["legacy"]["N_ns"] + 20.0 and o["latched_N_st_N"] > lm["legacy"]["N_st"] + 20.0
    assert o["nut_sear_line_load_Nmm"] == pytest.approx(o["latched_N_ns_N"] / o["nut_width_mm"], abs=0.11)
    # scorecard rows read the same numbers
    row = {c.id: c for c in r.checks}
    assert row["latch_trigger_pull"].value == pytest.approx(o["peak_trigger_pull_N"], abs=0.051)
    assert row["latch_nut_sear_stress"].value == pytest.approx(o["nut_sear_hertz_MPa"], abs=0.051)
    # pull samples and frames: governing pull and envelope forces, at every recorded pose
    curve = [s for s in o["trigger_curve"] if s["sear_held"]]     # the last sample is the break (no forces)
    assert len(curve) > 10
    for s in curve:
        assert s["F_trigger_N"] == pytest.approx(max(s["F_models_N"].values()), abs=0.006)
        assert s["F_trigger_N"] > s["F_models_N"]["legacy"]
    assert curve[0]["trigger_deg"] == 0.0
    assert curve[0]["N_ns_N"] == pytest.approx(o["latched_N_ns_N"], abs=0.5)
    assert curve[0]["N_st_N"] == pytest.approx(o["latched_N_st_N"], abs=0.5)
    pa = [f for f in o["frames"] if f["phase"] == "pull_away"][-1]
    assert pa["N_ns_N"] == pytest.approx(o["latched_N_ns_N"], abs=0.051)
    assert pa["F_trigger_N"] == pytest.approx(lm[o["pull_model_governing"]]["F"], abs=0.006)
    # every held frame: the latch taking the load (creep; the flat formula read 748.6-775.3 N here) and every pull
    # frame up to the last held pose before the break (the legacy evaluator read 0.93 x latched there)
    held = [f for f in o["frames"] if (f["phase"] == "pull_away" and f["N_ns_N"] > 0.0) or f["phase"] == "trigger_pull"]
    assert len(held) > 40
    assert min(f["N_ns_N"] for f in held) >= 0.99 * o["latched_N_ns_N"]


def test_last_held_frame_before_the_break_carries_the_envelope():
    # F2 (mutation M7): the frame of the last held pose before the break carries the envelope, not the legacy
    # evaluator (0.93 x the latched N_ns there). At mu 0.30 that pose is off the output grid (break 4.311 deg, last
    # held scan point 4.297 deg, grid 0.125 deg), so the run writes it as an extra frame
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    d = load_preset("trigger_v3_candidate")
    d.latch.mu = 0.30
    sim = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    res, frames, curve = sim.auto_test(travel_step=float(d.solver.latch_travel_step_mm), f_string=F, lt_spec=d.latch,
                                       trigger_step_deg=float(d.solver.latch_trigger_step_deg))
    last = [f for f in frames if f.phase == "trigger_pull"][-1]
    held = [s for s in curve if s.sear_held]
    assert held[-1].trigger_deg + 1e-6 < last.trigger_deg < res["sear_break_deg"]      # the extra pre-break frame
    assert last.N_ns_N >= 0.99 * res["latched_fi"]["N_ns"]
    assert last.N_st_N >= held[-1].N_st_N - 1.0                                       # N_st grows toward the break


def test_r9_n_st_restatement_is_not_below_what_the_frames_carry():
    """Audit TRIG-12.3 F1: N_st grows toward the break (easing-off sense), so no N_st-driven R9 figure may be restated
    with a factor below the run's own frames: worst-over-mu rows against the pre-break frame maximum over mu, spine
    rows against the largest per-pose ratio on the spine frames (review B2's criterion). Reads the committed outputs of
    docs/trigger_v3/pull_model_runmax.py and pull_model_r9.py (no solve)."""
    import json
    import re
    from pathlib import Path

    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
    runs = json.loads((root / "docs/trigger_v3/pull_model_runmax.json").read_text())["runs"]
    r9 = json.loads((root / "docs/trigger_v3/pull_model_r9.json").read_text())
    nst = {(r["F_string"], r["mu"]): r["N_st_pre_break"] for r in runs}
    assert len(nst) == 6
    for (f, mu), n in nst.items():
        frames = n["frames"]
        assert frames and n["pre_break_frame_max_N_st"] == max(p["N_st_N"] for p in frames)
        assert n["pre_break_frame_max_N_st"] >= n["latched_N_st"] - 1e-6
    # the run's frames carry more than the latched pose at mu 0.30 (the finding): x1.116 at 600 N
    assert nst[(600.0, 0.30)]["frame_max_over_latched"] > 1.10
    latched_leg = {f: max(v["legacy"]["N_st"] for k, v in r9["forces"].items() if k.startswith(f"{f:.0f}_"))
                   for f in (517.0, 600.0)}
    frame_top = {f: max(n["pre_break_frame_max_N_st"] for (ff, _), n in nst.items() if ff == f) for f in latched_leg}
    rows = [r for r in r9["rows"] if r["design"] == "v3 merged" and r["basis"].startswith("N_st")]
    assert len(rows) == 9
    for r in rows:
        f = float(re.match(r"N_st (\d+) N", r["basis"]).group(1))
        assert r["factor"] >= frame_top[f] / latched_leg[f] - 1e-4, r["item"]
        if "spine" in r["item"]:
            assert r["factor"] >= nst[(f, 0.30)]["spine_max_pose_ratio"] - 1e-4, r["item"]
            assert nst[(f, 0.30)]["spine_frames"] > 0
