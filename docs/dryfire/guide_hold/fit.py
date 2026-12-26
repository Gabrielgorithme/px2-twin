"""GUIDE-HOLD: the strip of one MidPlateV2 as a beam, fitted to the plate's solid FE (plate_fe.json). -> fit.json

    python -m docs.dryfire.guide_hold.fit

Two unknowns, the front end's turning spring and the web's bending stiffness; then the web's highest stress as a sum of the front end's force and moment
(three still loads, two unknowns), and the FE's stress over the beam's at the pockets and at the slot's rear end."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

from docs.dryfire.guide_hold import hold as H
from docs.dryfire.hits import parts

HERE = Path(__file__).resolve().parent
LOADS = {"mid_front": -34.7, "mid_middle": -100.0, "mid_rear": -166.1}


def main() -> None:
    fe = json.loads((HERE / "plate_fe.json").read_text(encoding="utf-8"))["cases"]
    s = H.sections()
    xs, h = s["xs"], (s["xs"][1] - s["xs"][0]) * 1e-3

    def still(x, kt, web):
        sp = s["p"].copy()
        sp[-H.N_WEB:, 1:] *= web
        K, _, B = H._km(sp, h, parts.AL7)
        K[-2, -2] += 1e8
        K[-1, -1] += kt
        F, q = np.zeros(len(K)), np.zeros(len(K))
        F[2 * int(np.abs(xs - x).argmin())] = -100.0
        q[2:] = np.linalg.solve(K[2:, 2:], F[2:])
        return q, B @ q * 1e-6

    def table(kt, web):
        o = {}
        for n, x in LOADS.items():
            q, _ = still(x, kt, web)
            a = np.array([[float(k), v] for k, v in fe[n]["strip_down_um_per_100N"].items()])
            o[n] = np.c_[a, -np.interp(a[:, 0], xs, q[::2]) * 1e6]
        return o
    b = minimize(lambda p: sum(((t[:, 2] - t[:, 1])**2).sum() / (t[:, 1]**2).sum() for t in table(*np.exp(p)).values()), np.log([5.0, 0.3]), method="Nelder-Mead")
    kt, web = (float(v) for v in np.exp(b.x))
    mid = (xs[1:] + xs[:-1]) / 2
    A, y, ratio = [], [], {}
    for n, x in LOADS.items():
        q, S = still(x, kt, web)
        A.append([-1e8 * q[-2], kt * q[-1]])
        y.append(fe[n]["spots"]["web"]["MPa"])
        S = np.abs(S)
        ratio[n] = {k: round(fe[n]["spots"][k]["MPa"] / float(S[m].max()), 2) for k, m in (("front pocket", np.abs(mid + 34.7) < 2.9), ("rear pocket", np.abs(mid + 166.1) < 2.9), ("slot's rear end", mid < -176))}
    A, y = np.array(A), np.array(y)
    w = np.linalg.lstsq(A / y[:, None], np.ones(3), rcond=None)[0]
    out = dict(label="simulated, one plate, still loads", turning_spring_Nm_per_rad=round(kt, 2), web_over_strip_stiffness=round(web, 3), deflection_um_x_fe_beam={n: t.round(0).tolist() for n, t in table(kt, web).items()},
               front_force_N_moment_Nm=A.round(3).tolist(), web_MPa_fe=y.tolist(), web_MPa_per_N_and_per_Nm=w.round(3).tolist(), web_MPa_fitted=(A @ w).round(0).tolist(), fe_over_beam=ratio)
    (HERE / "fit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
