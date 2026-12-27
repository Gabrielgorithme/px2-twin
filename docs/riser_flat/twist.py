"""RISER-FLAT: the middle joint's twist in a dry fire and a shot, one riser half as a stiff plate, with two ridges (today) and one (flat top).

    python -m docs.riser_flat.twist      -> twist.json
Hand calculation solved by numbers, not FE: friction above and below under the four M4x18, the ridge flank(s) stop outward movement only (and lift with the same force, 45 degrees),
each shank touches its hole after 0.05 mm, the two halves meet after 0.25 mm. Loads simulated (joint.end_loads, cable); friction, preload and the three stiffnesses assumed."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

from docs.riser_flat import joint as J

C = np.mean(J.M4, 0)
XR = np.linspace(-305.0, -251.0, 28)          # points along a ridge
Y_FLANK, Y_IN, GAP, PLAY = 1.9, 0.2, 0.25, 0.05


def loads(load):
    lc = J.M.FT.holder_load(J.R.LOADS[load])
    F = [(x, 30.0, f[0], f[1]) for (_, _, f), x in zip(J.end_loads(lc), J.ENDS)]
    return F + [(-242.7, 5.2, J.CABLE[load] * J.PULL[0], 0.0)]


def solve(load, ridges, mu, N, kr=2.0e5, ks=2.0e4, kf=2.0e5, kw=3.0e5):
    """Least energy; friction as slip against a constant force (regularised by kf). kr: one ridge's stiffness sideways, ks one shank, kw the halves meeting, N/mm."""
    ld = loads(load)
    p = np.array(J.M4)
    pts = np.vstack([p + 2.8 * np.array([np.cos(a), np.sin(a)]) for a in np.arange(6) * np.pi / 3])          # each screw's pressure ring
    cap = 2 * mu * N / 6                       # both faces
    k = 2 * kf / len(pts)
    mv = lambda q, x, y: (q[0] - q[2] * (y - C[1]), q[1] + q[2] * (x - C[0]))  # noqa: E731

    def E(v):
        q = v / np.array([1, 1, 20.0])
        w = -sum(fx * mv(q, x, y)[0] + fy * mv(q, x, y)[1] for x, y, fx, fy in ld)
        d = np.hypot(*mv(q, pts[:, 0], pts[:, 1]))
        w += np.where(d < cap / k, 0.5 * k * d**2, cap * d - 0.5 * cap**2 / k).sum()
        w += 0.5 * ridges * kr / len(XR) * (np.maximum(mv(q, XR, Y_FLANK)[1], 0) ** 2).sum()
        w += 0.5 * ks * (np.maximum(np.hypot(*mv(q, p[:, 0], p[:, 1])) - PLAY, 0) ** 2).sum()
        w += 0.5 * kw / len(XR) * (np.maximum(-mv(q, XR, Y_IN)[1] - GAP, 0) ** 2).sum()
        return w

    v = np.zeros(3)
    for _ in range(4):
        v = minimize(E, v, method="Nelder-Mead", options=dict(xatol=1e-9, fatol=1e-7, maxiter=20000, maxfev=20000)).x
    q = v / np.array([1, 1, 20.0])
    r = kr / len(XR) * np.maximum(mv(q, XR, Y_FLANK)[1], 0)
    s = ks * np.maximum(np.hypot(*mv(q, p[:, 0], p[:, 1])) - PLAY, 0)
    seat = np.hypot(*mv(q, np.array(J.ENDS), 30.0))
    return dict(turn_mrad=round(1000 * q[2], 2), limb_seat_moves_mm=np.round(seat, 3).tolist(), each_ridge_N=round(float(r.sum())), worst_shank_N=round(float(s.max())),
                halves_meet_N=round(float((kw / len(XR) * np.maximum(-mv(q, XR, Y_IN)[1] - GAP, 0)).sum())))


if __name__ == "__main__":
    out = {}
    for load in ("dry", "shot"):
        m = sum((x - C[0]) * fy - (y - C[1]) * fx for x, y, fx, fy in loads(load)) / 1000
        out[load] = dict(twist_Nm=round(m, 1))
        for mu, N in ((0.15, 3500.0), (0.10, 2500.0)):
            for name, n in (("two ridges, today", 2), ("one ridge, flat top", 1)):
                for lab, kw in (("", {}), (", ridge half as stiff", dict(kr=1e5)), (", ridge twice as stiff", dict(kr=4e5)), (", shank half as stiff", dict(ks=1e4))):
                    out[load][f"{name}, friction {mu}, {N / 1000} kN{lab}"] = solve(load, n, mu, N, **kw)
    Path(__file__).with_name("twist.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for a, b in out.items():
        for c, d in b.items():
            print(a, c, d)
