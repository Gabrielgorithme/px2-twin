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
from docs.dryfire.guide_hold.shapes import SCREW, UNDER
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
    A, y, ratio, sharp = [], [], {}, {}
    for n, x in LOADS.items():
        q, S = still(x, kt, web)
        A.append([-1e8 * q[-2], kt * q[-1]])
        y.append(fe[n]["spots"]["web"]["MPa"])
        S = np.abs(S)
        ratio[n] = {k: round(fe[n]["spots"][k]["MPa"] / float(S[m].max()), 2) for k, m in (("front pocket", np.abs(mid + 34.7) < 2.9), ("rear pocket", np.abs(mid + 166.1) < 2.9), ("slot's rear end", mid < -176))}
        if n != "mid_rear":  # with the 0.2 mm radius at the pocket's floor, fine mesh; sharp as drawn it does not converge
            k, c = ("front pocket", "mid_front_pocket_r") if n == "mid_front" else ("rear pocket", "mid_middle_rear_pocket_r")
            top = float(S[np.abs(mid - (-34.7 if n == "mid_front" else -166.1)) < 2.9].max())
            sharp[k.split()[0]] = round(fe[c[:-2]]["spots"][k]["MPa"] / fe[c]["spots"][k]["MPa"], 2)
            ratio[n][k] = round(fe[c]["spots"][k]["MPa"] / top, 2)
        else:
            rear = float(S[np.abs(mid + 166.1) < 2.9].max())
    # MPa = first x beam + second x N on that plate's lug. Front: the load stood in the pocket itself, so all of it is in the first. Rear: bending from mid_middle, the rest of mid_rear is the lug's.
    a = ratio["mid_middle"]["rear pocket"]
    pockets = dict(front=[ratio["mid_front"]["front pocket"], 0.0], rear=[a, round(max(fe["mid_rear"]["spots"]["rear pocket"]["MPa"] - a * rear, 0) / 100, 3)])
    g, xg = H.guide_section(UNDER)[:, 2], s["xg"]
    xm, holes = (xg[1:] + xg[:-1]) / 2, {}
    for (name, at), x in zip((("rear", -170.0), ("front", -14.5)), SCREW):  # guide_*_bend: 100 N at `at`, a cantilever
        k = np.abs(xm - x) < 2.2
        holes[name] = round(fe[f"guide_{name}_bend"]["spots"][f"guide {name} hole"]["MPa"] / float((0.1 * np.abs(xm[k] - at) / g[k]).max() * 1e-6), 2)
    # The same two numbers at the plate's own screw holes. Rear: bending from mid_holes, the rest of mid_thread_rear is the screw's press on the metal above the hole.
    # Front: that press as at the rear, where there is less metal above the hole; the rest is bending (the plate's cut twists the strip there, as at the front pocket).
    at = lambda x, S: float(np.abs(S)[np.abs(mid - x) < 2.2].max())  # noqa: E731
    xr, xf = SCREW
    a = fe["mid_holes"]["spots"]["rear screw hole"]["MPa"] / at(xr, still(-100.0, kt, web)[1])
    b = (fe["mid_thread_rear"]["peak_MPa"] - a * at(xr, still(xr, kt, web)[1])) / 100
    threads = dict(rear=[round(a, 2), round(b, 3)], front=[round((fe["mid_thread_front"]["peak_MPa"] - 100 * b) / at(xf, still(xf, kt, web)[1]), 2), round(b, 3)])
    # The guide between its 8 mm holds bends as a clamped beam, F L / 8: that part is already in the beams' own bending. Taken off only where the peak lies on the underside.
    press = {}
    for n, x in zip(("rear", "front"), SCREW):
        span = float(0.1 * 16.0 / 8 / g[np.abs(xm - x).argmin()] * 1e-6)
        press[n] = {k: round((c["peak_MPa"] - span * (abs(c["at"][2] - UNDER) < 0.1)) / 100, 3) for k, c in ((k, fe[f"guide_{n}_{k}"]) for k in ("up", "down"))} | dict(span_bending_MPa=round(span, 1))
    A, y = np.array(A), np.array(y)
    w = np.linalg.lstsq(A / y[:, None], np.ones(3), rcond=None)[0]
    out = dict(label="simulated, one plate, still loads", turning_spring_Nm_per_rad=round(kt, 2), web_over_strip_stiffness=round(web, 3), deflection_um_x_fe_beam={n: t.round(0).tolist() for n, t in table(kt, web).items()},
               front_force_N_moment_Nm=A.round(3).tolist(), web_MPa_fe=y.tolist(), web_MPa_per_N_and_per_Nm=w.round(3).tolist(), web_MPa_fitted=(A @ w).round(0).tolist(), fe_over_beam=ratio, pockets=pockets, pockets_sharp_over_rounded=sharp, screw_holes=threads, guide_holes_fe_over_beam=holes, guide_holes_MPa_per_N_of_the_pair=press)
    (HERE / "fit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
