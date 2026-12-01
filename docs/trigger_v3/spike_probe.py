"""TRIG-01: finger force on a 2^-10 deg lattice around the spurious break at 3.5117 deg (nominal, mu 0.30). Shows a one-point spike at a facet transition."""
import sys
sys.path.insert(0, r"C:\PX2work\wt\TRIG")
from px2_twin.sims.latch_contact.test_trig01 import _latched_sim
mu=0.30
sim, d = _latched_sim(mu); lt=d.latch
ref = sim._pose_ref()
for deg in [3.0, 3.25, 3.4, 3.45, 3.5]:
    sim._pull_pose(deg, ref); ref = sim._pose_ref()
q=2**-10
for j in range(int(3.500/q), int(3.525/q)+1):
    deg=j*q
    ok=sim._pull_pose(deg, ref); ref=sim._pose_ref()
    tau,i=sim._finger_torque(deg,517.0,mu,lt)
    for h in (2**-9, 2**-11):
        sim.PULL_DIFF_DEG=h
        t2,i2=sim._finger_torque(deg,517.0,mu,lt)
        sim._pull_pose(deg, ref)
        print(f"{deg:.5f} h={h:.5f} F {None if t2 is None else round(t2*i2['tg']/lt.trigger_finger_radius_mm,2)} ds {i2.get('ds',0):.3f} dn {i2.get('dn',0):.3f}")
    sim.PULL_DIFF_DEG=2**-9
