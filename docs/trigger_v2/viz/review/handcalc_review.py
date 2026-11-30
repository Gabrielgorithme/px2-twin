"""Reviewer hand calcs (provenance: ASSUMED formulas on simulated loads).

1. R9a on the release spine: Ø2 tail dowel rolling over the stoned blade spine (R = edge break) under the latched
   N_st, from the saved trigger-pull frames where the contact sits within 0.05 mm of the corner (twin corner metric).
2. R9a with width misalignment (the rule asks for it; Gate 3 assumed uniform load): line contact tilted by theta over
   the dowel length, linear load-deflection k_l = pi E* / (2 ln(4R/b) - 1), triangular load when the tilt gap exceeds
   the approach.
3. R9c nut blade bond: friction direction at the release (dowel leaves outward, toward the pocket end with no wall).
4. Lock pin shear (sear plates), from the torque the cheeks carry.

    python docs/trigger_v2/viz/review/handcalc_review.py <runs_dir_with_nominal_runs> <out.json>
"""
import gzip
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from window_analysis import geom_of, st_dist  # noqa: E402

E_STAR = 1.0 / (2 * (1 - 0.30 ** 2) / 210000.0)      # steel on steel, MPa
ALLOW = 3000.0
OVER = 600.0 / 517.0


def p0_line(F, L, R):
    return math.sqrt(F / L * E_STAR / (math.pi * R))


def misaligned(F, L, R, theta):
    """Peak line load and p0 for a cylinder on a flat tilted by theta (rad) over length L."""
    q_u = F / L
    b = math.sqrt(4 * q_u * R / (math.pi * E_STAR))
    k_l = math.pi * E_STAR / (2 * math.log(4 * R / b) - 1)            # N/mm per mm of approach
    if theta * L <= 2 * q_u / k_l:                                     # full length stays in contact: trapezoid
        q_max = q_u + k_l * theta * L / 2
        Lc = L
    else:                                                              # triangle over Lc
        Lc = math.sqrt(2 * F / (k_l * theta))
        Lc = min(Lc, L)
        q_max = 2 * F / Lc
    return {"theta_mrad": theta * 1e3, "loaded_len_mm": round(Lc, 2), "q_max_Nmm": round(q_max, 1),
            "p0_MPa": round(math.sqrt(q_max * E_STAR / (math.pi * R))), "uniform_p0_MPa": round(p0_line(F, L, R))}


def main(runs_dir, out):
    rep = {"spine": [], "misalignment": {}, "allow_MPa": ALLOW}
    runs = sorted(Path(runs_dir).rglob("*.json.gz"))
    Nmax = {"ns": 0.0, "st": 0.0}
    for p in runs:
        d = json.load(gzip.open(p, "rt"))
        if d["summary"]["case"] not in ("nominal", "v3_nominal", "edge_break0.05", "edge_break0.20"):
            continue
        g = geom_of(d)
        eb = d["perturbation"].get("edge_break_mm", d["nominal_parameters"].get("edge_break_mm", 0.1))
        held = [f for f in d["frames"] if f["phase"] == "trigger_pull" and f["contact_st_B"]]
        on = [(f["trigger_deg"], f["N_st_N"]) for f in held if (st_dist(f, g) if st_dist(f, g) is not None else 9) < 0.05]
        N = max([n for _, n in on], default=0.0)
        Nmax["ns"] = max(Nmax["ns"], d["summary"]["N_ns"]); Nmax["st"] = max(Nmax["st"], d["summary"]["N_st"])
        Rp = 1.0 / (1.0 / 1.0 + 1.0 / eb)
        rep["spine"].append({"run": p.name, "mu": d["mu"], "edge_break_mm": eb, "frames_on_spine": len(on),
                             "trigger_deg_on_spine": [on[0][0], on[-1][0]] if on else None, "N_st_on_spine": N,
                             "p0_517N_MPa": round(p0_line(N, 5.4, Rp)) if N else 0, "p0_600N_MPa": round(p0_line(N * OVER, 5.4, Rp)) if N else 0})
    Fns, Fst = Nmax["ns"] * OVER, Nmax["st"] * OVER
    rep["loads_600N_worst"] = {"N_ns": round(Fns, 1), "N_st": round(Fst, 1)}
    # tilt between the contacting axes: plate-hole position +-0.02 (each plate) over the pin span, plus H7/h6 play
    # over the bore length. Spans: nut pin between the 4 mm MidPlates (gap 7 -> centres 11 mm); sear / trigger pins
    # between the 2 mm plates (gap 11 -> centres 13 mm); bores 6.6 (nut), 10.5 (sear, 3 plates), 10.5 (trigger).
    tilt = {"nut_plates": 0.04 / 11.0, "sear_plates": 0.04 / 13.0, "trig_plates": 0.04 / 13.0,
            "nut_play": 0.016 / 6.6, "sear_play": 0.016 / 10.5, "trig_play": 0.016 / 10.5}
    ns_rss = math.sqrt(tilt["nut_plates"] ** 2 + tilt["sear_plates"] ** 2 + tilt["nut_play"] ** 2 + tilt["sear_play"] ** 2)
    st_rss = math.sqrt(tilt["sear_plates"] ** 2 + tilt["trig_plates"] ** 2 + tilt["sear_play"] ** 2 + tilt["trig_play"] ** 2)
    rep["misalignment"] = {
        "tilt_sources_rad": {k: round(v, 5) for k, v in tilt.items()},
        "ns_nose_dowel_on_nut_blade": [misaligned(Fns, 6.4, 1.5, t) for t in (0.001, 0.002, ns_rss, 0.004, 0.006)],
        "st_tail_dowel_on_trigger_blade": [misaligned(Fst, 5.4, 1.0, t) for t in (0.001, 0.002, st_rss, 0.004, 0.006)],
        "rss_tilt_mrad": {"ns": round(ns_rss * 1e3, 2), "st": round(st_rss * 1e3, 2)},
        "note": "one tilt component (about the contact tangent) matters; worst case adds the components, RSS shown",
    }
    # bond: nut blade 3.05 x 6.6 bonded; at release the dowel leaves outward over the catch edge -> friction drags the
    # insert toward the periphery end of the pocket, which has no 7075 wall (generator: blade ends 0.05 inside R8)
    A = 3.05 * 6.6
    rep["R9c_nut_blade_release"] = {"friction_N_mu0.30_600N": round(0.30 * Fns, 1), "bond_area_mm2": A,
                                    "bond_shear_MPa": round(0.30 * Fns / A, 1), "limit_MPa": 10.0,
                                    "direction": "outward (toward the open pocket end) while the dowel leaves the notch"}
    # lock pin: cheek torque = N_ns x arm (arm = r sin(beta) with r 6.5, beta 33 deg, friction ignored), 600 N
    arm = 6.5 * math.sin(math.radians(33.0))
    T = Fns * arm
    F = T / 4.3
    rep["lock_pin"] = {"cheek_torque_Nmm": round(T), "pin_force_N": round(F), "shear_per_plane_MPa": round(F / 2 / (math.pi * 0.75 ** 2)),
                       "bearing_cheek_MPa": round(F / 2 / (1.5 * 1.75)), "bearing_centre_MPa": round(F / (1.5 * 7.0))}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
