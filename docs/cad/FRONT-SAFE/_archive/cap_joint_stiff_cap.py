"""FRONT-SAFE: tension in the two M3 cap screws with a real joint: loose faces that only push, screws tightened first.

Load on the cap: cap_load.json (sum of the two pads = everything the axle puts on the cap). Cap = stiff plate on the real split face (20 x 8 mm less
the bore and the holes), face stiffness kf (push only), one spring per screw, tightened to a preload. The stiff cap overstates the prying: upper value.
    python docs/cad/FRONT-SAFE/cap_joint.py      -> cap_joint.json
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
XS = np.array([-6.507, 6.507])
h = 0.1
x, z = [a.ravel() for a in np.meshgrid(np.arange(-10 + h / 2, 10, h), np.arange(-4 + h / 2, 4, h))]
k = (abs(x) > 3.025) & (np.hypot(abs(x) - 6.507, z) > 1.55)
x, z, dA = x[k], z[k], h * h
AS = 5.03      # M3 stress area, mm2


def solve(Fy, Mx, Mz, pre, kf=7000.0, ks=3.0e5):
    """plate motion q = [lift, rot x, rot z]; returns screw tensions, open share of the face."""
    B = np.c_[np.ones_like(x), -z, x]                       # lift of a point of the cap away from the clamp
    Bs = np.c_[np.ones(2), np.zeros(2), XS]
    P = np.array([Fy, Mx, Mz])
    q0 = np.linalg.solve(kf * dA * B.T @ B, -pre * Bs.sum(0))   # tightened, no load: face alone balances the preload
    q = q0.copy()
    for n in range(200):
        d = B @ q
        c = d <= 0 if d.any() else d == 0
        T = pre + ks * Bs @ (q - q0)
        T = np.maximum(T, 0)
        R = P - Bs.T @ T - kf * dA * B[c].T @ d[c]
        K = kf * dA * B[c].T @ B[c] + ks * Bs.T @ Bs
        dq = np.linalg.solve(K, R)
        q += dq * (1.0 if n < 30 else 0.5)
        if np.abs(dq).max() < 1e-10:
            break
    return T, 1 - c.mean(), float(np.hypot(q[1], q[2]))


def strip(Le, tau):
    """inner thread M3x0.5 in the clamp, ISO/VDI 2230 shear area at the screw's outer edge, one pitch lost at the ends"""
    A = math.pi * 3.0 * ((Le - 0.5) / 0.5) * (0.25 + (3.0 - 2.675) * math.tan(math.radians(30)))
    return A, A * tau


def clamp_of(torque_Nm, mu):
    """screw pull from the tightening torque, countersunk 90 deg head 5.5 on a 3.1 hole"""
    return 1000 * torque_Nm / (0.16 * 0.5 + 0.58 * 2.675 * mu + (5.5 + 3.1) / 4 * mu * math.sqrt(2))


# ISO 898-1 yield; ISO 10642 table: least breaking load of an M3 countersunk screw (its head is the weak place)
CLASS = {"8.8": (640, 3220), "10.9": (940, 4180), "12.9": (1100, 4910)}
TORQUE = 1.2


def main():
    L = json.loads((HERE / "cap_load.json").read_text())
    A, y = strip(2.9, 0.577 * 460)
    out = {"label": "load simulated; joint by hand on a stiff cap (upper value), friction 0.10 to 0.20 assumed", "torque_Nm": TORQUE,
           "clamp_N": {f"friction {m}": round(clamp_of(TORQUE, m)) for m in (0.10, 0.14, 0.20)},
           "thread": dict(engaged_mm=2.9, yields_at_N=round(y), breaks_at_N=round(A * 331)), "rows": []}
    for name in L:
        if name[0] not in "to":
            continue
        p = L[name]["pads"]
        F, M = np.array([v["F_N"] for v in p.values()]), np.array([v["M_Nmm"] for v in p.values()])
        Fy, Mx, Mz = F[:, 1].sum(), M[:, 0].sum(), M[:, 2].sum() + XS @ F[:, 1]
        side = float(np.hypot(F[:, 0].sum(), F[:, 2].sum()))
        for mu in (0.10, 0.14, 0.20):
            pre = clamp_of(TORQUE, mu)
            r = [solve(Fy, Mx, Mz, pre, kf) for kf in (2500., 7000., 20000.)]
            T, op, turn = max(r, key=lambda a: a[0].max())
            t = float(T.max())
            shear = side / 2 / 4.47                             # all of it on the two thread cores, none on friction
            twist = pre * (0.08 + 0.58 * 2.675 * mu) * 16 / math.pi / 2.387**3
            bend = 210000 * 1.19 * r[1][2] / 4.0                # skin of a screw bent along by the leaning cap over about 4 mm, middle stiffness
            swing = (t - pre) / 2 / AS + 210000 * 1.19 * turn / 4.0 / 2       # softest joint, bending counted
            limit = 0.85 * (150 / 3 + 45) * (2e6 / 25000) ** (1 / 3)          # VDI 2230, rolled thread, 25 000 swings
            vm = math.sqrt((t / AS) ** 2 + 3 * (shear + 0.5 * twist) ** 2)
            d = dict(case=name, friction=mu, clamp_N=round(pre), pull_on_cap_N=round(float(Fy)), sideways_N=round(side), screw_N=round(t), open_share=round(max(float(a[1]) for a in r), 2),
                     grip_mu02_N=round(0.2 * max(0.0, float(min(a[0].sum() for a in r) - Fy))), screw_vm_MPa=round(vm), bend_skin_MPa=round(bend), u_fatigue_25000=round(swing / limit, 2),
                     u_thread=round(t / y, 2), u={k: [round(vm / a, 2), round(t / b, 2)] for k, (a, b) in CLASS.items()})
            out["rows"].append(d)
            print(d)
    (HERE / "cap_joint.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
