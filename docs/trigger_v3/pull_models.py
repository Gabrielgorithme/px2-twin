"""TRIG-01 side finding (for TRIG-04, R8): finger force from the contact-constrained statics (_finger_torque) vs the
legacy reported pull (_eval_trigger_forces), nominal trigger_v3_candidate at 517 N, along the pull.

    python docs/trigger_v3/pull_models.py [deg,deg,...]
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
from px2_twin.sims.latch_contact import sim as S  # noqa: E402
from px2_twin.sims.latch_contact.test_trig01 import _latched_sim  # noqa: E402

degs = [float(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "0,1,2,3").split(",")]
print("mu | trigger deg | statics F N | legacy F N | dsear/dtrig | dnut/dtrig")
for mu in (0.05, 0.15, 0.30):
    sim, d = _latched_sim(mu)
    ref = sim._pose_ref()
    for deg in degs:
        if not sim._pull_pose(deg, ref):
            print(mu, deg, "free")
            break
        ref = sim._pose_ref()
        tau, i = sim._finger_torque(deg, 517.0, mu, d.latch)
        sim.holder = "nut"
        leg = S._eval_trigger_forces(sim, 517.0, mu, d.latch)["F_trig"]
        f = tau * i["tg"] / d.latch.trigger_finger_radius_mm
        print(f"{mu} | {deg} | {f:.2f} | {leg:.2f} | {i['ds']:.3f} | {i['dn']:.3f}")
