"""TRIG-12: design levers of the pull (for TRIG-04). At the latched pose, trigger 0, the statics are
    F = [tau_str * (a / -ln) * (b / -ls) ... + spring terms] / r_finger
with tau_str the string torque, a/(-ln) the nut stage (sear-side over nut-side moment arm of the nut-sear force with
friction), b/(-ls) the sear stage. Prints each stage ratio, the share of F from the string, and dF for a 1 % change of
each lever; also F against the string arm. python docs/trigger_v3/pull_model_levers.py [preset] [F]
"""
import math, sys
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
from px2_twin.sims.latch_contact import sim as S  # noqa: E402
sys.path.insert(0, str(Path(__file__).parent))
from pull_model_study import latched  # noqa: E402

preset = sys.argv[1] if len(sys.argv) > 1 else "trigger_v3_candidate"
f = float(sys.argv[2]) if len(sys.argv) > 2 else 517.0
print("mu | arm mm | nut stage | sear stage | hold angle deg | F N | string share | dF per 1% of (string arm, nut stage, sear stage, r_finger) | dF per +0.1 mm string arm")
for mu in (0.0, 0.05, 0.15, 0.30):
    sim, d = latched(preset, mu, f)
    lt = d.latch
    r = lt.trigger_finger_radius_mm
    sim.holder = "nut"
    for mode in ("contact", "cad_seat"):
        tau, i = sim._finger_torque(0.0, f, mu, lt, string_mode=mode)
        L = i["lin"]
        F = tau * i["tg"] / r
        nut_stage = L["a"] / -L["ln"]
        sear_stage = L["b"] * L["tg"] / -L["ls"] if False else None
        n_ns = -i["tau_str"] / L["ln"]
        # string-driven part of the finger torque (springs off)
        fs = S._LatchSim._finger_for_tau_str({**i, "lin": {**L, "tau_spr": 0.0, "tau_ret": 0.0}}, i["tau_str"])[0] / r
        sear_stage = fs * r / (i["tau_str"] * nut_stage)
        hold = S._eval_trigger_forces(sim, f, mu, lt)["neutral_deg"]
        share = fs / F
        print(f"{mu} {mode} | {i['tau_str'] / f:.3f} | {nut_stage:.4f} | {sear_stage:.4f} | {hold:.2f} | {F:.2f} | {share:.3f} | "
              f"{0.01 * fs:.3f} {0.01 * fs:.3f} {0.01 * fs:.3f} {-0.01 * F:.3f} | {fs * 0.1 / (i['tau_str'] / f):.3f}")
