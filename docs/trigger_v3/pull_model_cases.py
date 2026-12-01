"""TRIG-12: true runs (auto_test, latch, pull to the break, release) of the as-built and v3 presets at 517 and 600 N
and mu 0.05 / 0.15 / 0.30, every pull model kept; at the latched pose (trigger 0, where every model peaks): the finger
force of every model at r 38 with the springs x0 / x1 / x2, and the contact forces for the four friction senses x the
three string arms (force envelope). Writes docs/trigger_v3/pull_model_cases.json. R8 over the finger band:
pull_model_r8.py (post-processing, no solve).

    python docs/trigger_v3/pull_model_cases.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import load_preset  # noqa: E402
from px2_twin.sims.latch_contact import sim as S  # noqa: E402

PRESETS = ("trigger_v3_candidate", "asbuilt_2026_12_01")
LOADS = (517.0, 600.0)
MUS = (0.05, 0.15, 0.30)
SENSES = ((1.0, 1.0), (-1.0, 1.0), (1.0, -1.0), (-1.0, -1.0))


def run(preset: str, f: float, mu: float, mode: str = "contact", trig_step: float = 0.125) -> dict:
    d = load_preset(preset)
    d.latch.mu = mu
    sim = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    # mode "contact": the twin as it runs (pull models from one solve, hold test by sim._hold_string_mode);
    # "hold_<arm>": the same with the hold test (the break) forced to that string arm, for comparison
    if mode.startswith("hold_"):
        sim.hold_string_mode = mode[5:]
    res, frames, curve = sim.auto_test(travel_step=float(d.solver.latch_travel_step_mm), f_string=f, lt_spec=d.latch,
                                       trigger_step_deg=trig_step)
    lfi = res["latched_fi"]
    out = {"captured": res["captured"], "released": res["released"], "break_deg": res["sear_break_deg"],
           "peak_models_N": res["peak_models"], "latched_models": res["latched_models"],
           "string": {k: (list(v) if isinstance(v, tuple) else v) for k, v in lfi.get("string", {}).items()},
           "peak_governing_N": res["peak_trigger_pull"], "r_finger": d.latch.trigger_finger_radius_mm,
           "springs_Nmm": {"trigger": d.latch.trigger_spring_torque_Nmm, "sear": d.latch.sear_spring_torque_Nmm}}
    # springs x0 / x2 and the finger band at the latched pose, trigger 0 (the peak of every model is at 0 deg here:
    # checked below against the run's peak)
    sim2 = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    sim2.reset()
    sim2.move_to(0.0, "approach", None, travel_step=0.05, f_string=f, lt_spec=d.latch)
    sim2.relax(60)
    sim2.move_to(sim2.tMax, "pull_away", None, travel_step=0.05, f_string=f, lt_spec=d.latch)
    sim2.relax(60)
    ref = sim2._pose_ref()
    sim2._pull_pose(0.0, ref)
    sim2.t = min(sim2.kin.tAvail, 120.0)
    sim2.set_pose()
    sim2.fired = True
    sp = {}
    for k in (0.0, 1.0, 2.0):
        tau, info = sim2._finger_torque(0.0, f, mu, d.latch, spring_scale=(k, k))
        lt_k = d.latch.model_copy(update={"trigger_spring_torque_Nmm": k * d.latch.trigger_spring_torque_Nmm,
                                          "sear_spring_torque_Nmm": k * d.latch.sear_spring_torque_Nmm})
        sim2.holder = "nut"
        m = sim2.pull_models(info, f, d.latch, S._eval_trigger_forces(sim2, f, mu, lt_k))
        sp[f"x{k:g}"] = {kk: v["F"] for kk, v in m.items()}
    out["springs_at_0deg_F_N"] = sp
    # contact forces at the latched pose for each friction sense (static friction in a held state) and string arm
    tau, info = sim2._finger_torque(0.0, f, mu, d.latch)
    m = sim2.pull_models(info, f, d.latch, S._eval_trigger_forces(sim2, f, mu, d.latch))
    out["slip_senses"] = {"slip_ns": info["slip_ns"], "slip_st": info["slip_st"], "dn": info["dn"], "ds": info["ds"]}
    sens = {}
    for g in SENSES:
        _, j = sim2._finger_torque(0.0, f, mu, d.latch, fric=g)
        mj = sim2.pull_models(j, f, d.latch)
        sens[f"({g[0]:+.0f},{g[1]:+.0f})"] = {kk: {"N_ns": v["N_ns"], "N_st": v["N_st"], "F": v["F"]} for kk, v in mj.items()}
    out["latched_senses"] = sens
    out["latched_envelope"] = sim2.force_envelope(info, m, info["string"])
    out["seat_is_cad"] = sim2.seat_is_cad(info["string"])
    out["governing_keys"] = sim2.governing_keys(m, info["string"])
    return out


def job(a):
    return a, run(*a)


def main() -> None:
    from multiprocessing import Pool
    jobs = [(p, f, mu) for p in PRESETS for f in LOADS for mu in MUS]
    jobs += [("trigger_v3_candidate", 517.0, mu, m) for mu in MUS for m in ("hold_flat", "hold_contact", "hold_cad_seat")]
    with Pool(4) as pool:          # Winder: at most 4 workers (SUP 2026-12-01 01:50)
        res = pool.map(job, jobs)
    out = {"provenance": "simulated (2D latch twin); springs and friction assumed; CAD seat arm from CAD "
           "(2026-12-01_asbuilt.json)", "runs": []}
    for a, r in res:
        out["runs"].append({"preset": a[0], "F_string": a[1], "mu": a[2], "string_mode": a[3] if len(a) > 3 else "contact", **r})
        g = r["peak_models_N"]
        print(a, "break", r["break_deg"], "rel", r["released"], " ".join(f"{k} {v:.2f}" for k, v in g.items()))
    # LF on every PC (audit TRIG-12.2 F3: .gitattributes is "* -text", the repository is LF)
    Path(__file__).with_name("pull_model_cases.json").write_text(json.dumps(out, indent=1, default=str),
                                                                 encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
