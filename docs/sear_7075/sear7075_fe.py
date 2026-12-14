"""SEAR-7075: the FE-TRIG three-plate sear sub-model (docs/fe/trig/sub_sear.py, unchanged) re-solved with the three
sear plates in 7075-T6 instead of 4140. Pins, nose dowel and roller axle stay hardened steel. Same mesh, loads,
ties and supports as FE-TRIG; only the plate material changes. For each case it reads:
  - FE-TRIG's spots (extract_spots) and the max principal stress at the cheek and centre-plate peaks (fatigue);
  - the mean displacement of the nose dowel (|y| <= 3.2), roller axle (|y| <= 2.5) and pivot pin (|y| <= 5.25),
    frame B x / z, to feed the latch twin with the sear's compliance (sear7075_twin.py).
Steel cases are FE-TRIG's (same build_case: cache hit or a 5 s re-solve).

    python docs/sear_7075/sear7075_fe.py          -> docs/sear_7075/sear7075_fe.json
"""
from __future__ import annotations

import copy
import gc
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from tools import fe  # noqa: E402
from docs.fe.trig import geom, loads, sub_sear  # noqa: E402

OUT = Path(__file__).resolve().parent / "sear7075_fe.json"
CKPT = REPO / "scratch" / "sear7075_ckpt.json"
CASES = {c: (loads.CASES[c]["N_ns"], loads.CASES[c]["N_st"]) for c in ("600_mu030", "517_mu030")}  # FE-TRIG loads


def case(name, mat, N_ns, N_st, fine=False):
    kw = dict(h_lock=0.14, h_cheek=0.14, h_fork=0.11, h_global=1.50) if fine else dict(h_lock=0.28, h_cheek=0.28, h_fork=0.22)
    c = sub_sear.build_case(name, N_ns, N_st, **kw)
    if mat == "7075":
        c = copy.deepcopy(c)
        c["name"] = name
        c["material"][0] = {"name": "7075_T6", "E": loads.AL_E, "nu": loads.AL_NU, "Sy": 503.0}
        c["allowable"] = [503.0] + list(c["allowable"][1:])
    return c


def post(N_ns, N_st):
    def f_(r):
        f = r.fields()
        X, U, S = f["nodes"], f["disp"].astype(float), f["stress"].astype(float)
        nb = np.zeros(len(X), int)
        nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
        out = sub_sear.extract_spots(r, N_ns, N_st)

        def mean_u(body, ymax):
            m = (nb == body) & (np.abs(X[:, 1]) <= ymax)
            return [round(float(U[m, 0].mean()), 5), round(float(U[m, 2].mean()), 5)]
        out["u_mean_xz_mm"] = {"nose_dowel": mean_u(1, 3.2), "roller_axle": mean_u(3, 2.5), "pivot_pin": mean_u(2, 5.25)}

        def p1(i):
            s = S[i]
            T = np.array([[s[0], s[3], s[5]], [s[3], s[1], s[4]], [s[5], s[4], s[2]]])
            return float(np.linalg.eigvalsh(T)[-1])
        for k in ("sear_upper_converged", "sear_center_plate_smooth", "sear_fork_lug", "sear_bore_cheek_edge"):
            sp = out["spots"].get(k)
            if sp:
                i = int(np.argmin(np.linalg.norm(X - np.array(sp["at_B"]), axis=1)))
                sp["p1_MPa"] = round(p1(i), 1)
        # largest max principal in the cheeks / centre plate (same masks as extract_spots, lock-pin step excluded)
        sx, sz = geom.SEAR_PIVOT_B
        lx, lz = geom.SEAR_LOCK_PIN_B
        r_piv = np.hypot(X[:, 0] - sx, X[:, 2] - sz)
        step = (np.abs(np.abs(X[:, 1]) - 3.505) < 0.35) & (np.hypot(X[:, 0] - lx, X[:, 2] - lz) < 1.3)
        for tag, m in (("cheeks", (nb == 0) & (np.abs(X[:, 1]) > 3.5) & (X[:, 2] >= 4.8) & ~step & (r_piv > 1.7)),
                       ("centre_upper", (nb == 0) & (np.abs(X[:, 1]) <= 3.2) & (X[:, 2] >= 4.8) & (r_piv > 1.7))):
            idx = np.where(m)[0]
            vals = np.array([p1(i) for i in idx])
            j = int(np.argmax(vals))
            out[f"p1_max_{tag}"] = {"p1_MPa": round(float(vals[j]), 1), "at_B": [round(float(v), 3) for v in X[idx[j]]]}
        del f, X, U, S
        gc.collect()
        return out
    return f_


def main():
    res = {"provenance": "simulated (CalculiX C3D10 on Winder, FE-TRIG sear sub-model, tie mode); 7075-T6 E 71.7 GPa "
                         "nu 0.33 (assumed, handbook) for the three plates, pins steel E 210 GPa", "cases": {}}
    jobs = []
    for cn, (N_ns, N_st) in CASES.items():
        for mat in ("4140", "7075"):
            jobs.append((f"{mat}_{cn}", mat, N_ns, N_st, False))
    jobs.append(("7075_600_mu030_fine", "7075", *CASES["600_mu030"], True))
    only = sys.argv[1:]          # optional slot names to run (others are skipped; results kept in the JSON)
    if OUT.is_file():
        res["cases"].update(json.loads(OUT.read_text())["cases"])
    for slot, mat, N_ns, N_st, fine in jobs:
        if only and slot not in only:
            continue
        name = f"sear_600_mu030" if (mat == "4140" and slot.endswith("600_mu030")) else f"sear7075_{slot}"
        if mat == "4140" and slot.endswith("517_mu030"):
            name = "sear_517_mu030"
        r = fe.checkpoint_solve(CKPT, slot, case(name, mat, N_ns, N_st, fine), where="winder",
                                post_fn=post(N_ns, N_st), timeout_s=1800.0)
        res["cases"][slot] = r["checkpoint_post"]
        print(slot, r["key"], json.dumps({k: res["cases"][slot][k] for k in ("max_disp_mm", "u_mean_xz_mm")}),
              res["cases"][slot]["spots"]["sear_upper_converged"], flush=True)
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        del r
        gc.collect()


if __name__ == "__main__":
    main()
