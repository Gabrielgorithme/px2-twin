"""DRY-LOADS part C: a stop that takes the bow's energy past brace, as a pad on the limbs, in BAL-03's shot model.

    python docs/dryfire/stop_study.py [out.json]   (default docs/dryfire/stop_study.json; about 6 min, < 0.3 GB)

p2_sized, knob (b), E 35, EA 222.5 kN (and 158.9 / 270.2 for the band), solved past-brace poses (``past_brace``).
The pad acts on each limb at a point P (place 1: the limb tip, i.e. the axle / tip clamp nose; place 2: the limb at
70 % of its free length from the root) and pushes against P's motion past brace. It enters the model as a generalised
force on beta added to the bow potential's slope (dUc), both sides:
    F_beta(beta) = 2 * r * F_pad,  F_pad = k_pad * (r * (-beta_gap - beta))   for beta < -beta_gap
with r = |dP/dbeta| from the solved poses (mm of travel of P per mm of beta, taken constant over the contact; checked
below). Spring only (no damper): the elastic upper bound of the pad force; a damper lowers the peaks further.
Tp and Ts stay the model's own (the pad is on the limb, not on the cam, so the cam's Newton-Euler that gives Ts holds).
Everything simulated on assumed inputs; pad stiffness from the pad's modulus and size (assumed, sources in the handoff).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(Path(__file__).resolve().parent))

DL = [0.5 * i for i in range(0, 41)]  # to 20 mm of extra string: beta to about -20 mm


def point_on_limb(p, frac: float) -> np.ndarray:
    xy = np.asarray(p.limb_xy, float)
    if frac >= 1.0 or len(xy) == 0:
        return np.asarray(p.axle_xy, float)
    s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    return np.array([np.interp(frac * s[-1], s, xy[:, 0]), np.interp(frac * s[-1], s, xy[:, 1])])


def with_pad(f, r: float, k_pad: float, beta_gap: float):
    """Add the pad to the solved fields in place (copy first) and return them."""
    xu = np.asarray(f.tab.xu)
    h = float(f.tab.h)
    pen = np.clip(-beta_gap - xu, 0.0, None)  # mm of beta past the contact
    f_beta = 2.0 * r * k_pad * r * pen  # N
    duc = np.asarray(f.tab.cols[f.ix["dUc"]]) - f_beta
    f.tab.cols[f.ix["dUc"]] = duc.tolist()
    f.tab.cols[f.ix["Uc"]] = (np.asarray(f.tab.cols[f.ix["Uc"]]) + 1e-3 * r * k_pad * r * pen ** 2).tolist()
    return f


def main(out_path: str) -> None:
    import copy

    from dry_loads_study import setup_case
    from px2_twin.sims.shot_dynamics.model import family_beta, simulate
    from px2_twin.sims.shot_dynamics.past_brace import fields_past_brace, past_wrap_table, solve_past_brace
    from px2_twin.sims.shot_dynamics.sim import GRAIN_G, simulate_kwargs

    kw = simulate_kwargs()
    t0 = time.time()
    design, cad, polys, setup, e_shot, x_l, _ = setup_case("b", 35.0)
    fam = setup.family
    poses = solve_past_brace(setup, design, cad, polys, DL)
    tab = past_wrap_table(fam, family_beta(fam), setup.cam_polyline, poses, s_min=-80.0)
    betas = np.array([p.beta_mm for p in poses])
    res: dict = {"E_shot_J": e_shot, "places": {}, "runs": []}
    for place, frac in (("tip", 1.0), ("limb70", 0.7)):
        pts = np.array([point_on_limb(p, frac) for p in poses])
        d = np.hypot(*(pts - pts[0]).T)
        # travel per beta, from brace to beta -4 and -4 to -8 (constant-r check)
        r1 = float(np.interp(4.0, -betas, d) / 4.0)
        r2 = float((np.interp(8.0, -betas, d) - np.interp(4.0, -betas, d)) / 4.0)
        dirv = pts[np.searchsorted(-betas, 6.0)] - pts[0]
        res["places"][place] = {"r_0_4": round(r1, 4), "r_4_8": round(r2, 4), "travel_at_beta_-6_mm": round(float(np.interp(6.0, -betas, d)), 3),
                                "direction_deg_B": round(float(np.degrees(np.arctan2(dirv[1], dirv[0]))), 2),
                                "P_at_brace_B": pts[0].round(3).tolist()}
    print(res["places"], flush=True)
    base = {ea: fields_past_brace(setup, ea * 1e3, tab, poses, float(cad.limb.free_length_mm)) for ea in (158.9, 222.5, 270.2)}

    def run(place, k_pad, gap_beta, ea=222.5, bolts=(0.0, 154.0)):
        r = 0.5 * (res["places"][place]["r_0_4"] + res["places"][place]["r_4_8"])
        f = with_pad(copy.deepcopy(base[ea]), r, k_pad, gap_beta) if k_pad > 0 else base[ea]
        row = {"place": place, "k_pad_N_per_mm": k_pad, "gap_beta_mm": gap_beta, "gap_at_P_mm": round(r * gap_beta, 3), "EA_kN": ea}
        for gr in bolts:
            rr = simulate(f, gr * GRAIN_G, e_shot, x_l, dry_fire_past_brace=(gr == 0.0), **kw)
            hb = np.asarray(rr.history["beta_mm"], float)
            ht = np.asarray(rr.history["t_s"], float)
            first = ht <= (rr.stop_peaks_t_ms.get("Ts", 0.0) * 1e-3 + 0.6e-3)  # the first stop
            bmin = float(hb[first].min()) if first.any() else float(hb.min())
            f_pad = k_pad * r * max(0.0, -gap_beta - bmin)
            row["dry" if gr == 0.0 else f"{gr:g}gr"] = {"Tp": round(rr.stop_peaks["Tp"], 1), "Ts": round(rr.stop_peaks["Ts"], 1),
                                                       "pin": round(rr.stop_peaks["pin"], 1), "beta_min": round(bmin, 3),
                                                       "pad_peak_N_per_side": round(f_pad, 1),
                                                       "pad_energy_J_both": round(1e-3 * k_pad * (r * max(0.0, -gap_beta - bmin)) ** 2, 3),
                                                       "v_exit_mps": round(float(rr.v_exit_mps), 3) if gr else None}
        res["runs"].append(row)
        print(row, f"{time.time() - t0:.0f}s", flush=True)

    for place in ("tip", "limb70"):
        run(place, 0.0, 0.0)
        for k in (500.0, 1000.0, 2000.0, 4000.0):
            for gap in (3.0, 4.0, 5.0):
                run(place, k, gap)
    for ea in (158.9, 270.2):  # band ends, the tip pad at its middle setting
        run("tip", 0.0, 0.0, ea)
        run("tip", 2000.0, 4.0, ea)
    res["secs"] = time.time() - t0
    Path(out_path).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("done", res["secs"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / "stop_study.json"))
