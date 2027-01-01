"""CAD-RESYNC-KNOB: bar, knob and screw in contact under the screw's squeeze alone, the latched bow, the design shot and the dry fire, for the twin's stress pictures and Effort rows.
KNOB-B-CHECK's own model (docs/dryfire/knob_b/model.py, case P_fine: smallest knob, D16.6, the one in his CAD; 0.02 of play; about 4.2 kN of clamp), whose dry fire is taken from the cache.
New here: the same mesh at 1, 580 and 1520 N. Half bar, mirror plane y -0.05, frame B, mm, N, MPa. Simulated on assumed loads; the 1520 and 580 N solves are one density.

    python docs/cad/CAD-RESYNC-KNOB/knob_solve.py      -> knob_solve.json     (Winder; cached)"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
import numpy as np  # noqa: E402

from docs.dryfire.knob_b import model as B  # noqa: E402

OUT, T = HERE / "knob_solve.json", B.T
SHOT_DIR, LATCHED_DIR = T.D, np.array([0.904, 0.427]) / np.hypot(0.904, 0.427)               # direction of the cable at the knob: CAD-RESYNC-MOUNT mount_solve.py PULL
RUNS = {"dry": ("P_fine", 5050.0, SHOT_DIR), "clamp": ("K_clamp", 1.0, SHOT_DIR), "shot": ("K_shot", 1520.0, SHOT_DIR), "latched": ("K_latched", 579.64, LATCHED_DIR),
        "shot_coarse": ("K_shot_coarse", 1520.0, SHOT_DIR), "clamp_coarse": ("P_clamp", 1.0, SHOT_DIR)}
for n, Ts, _ in RUNS.values():
    B.CASES.setdefault(n, dict(B.C0 if n.endswith("coarse") else B.F0, geo={}, Ts=Ts))


def main(names):
    from tools import fe
    for k in names:
        n, Ts, d = RUNS[k]
        T.D = d
        try:
            r = fe.solve(B.case(n), where="winder", timeout_s=7200, quiet=True)
        finally:
            T.D = SHOT_DIR
        row = B.M.read(n, r)
        assert k != "dry" or row["key"] == "c56f16834d2d846d", row["key"]                     # KNOB-B-CHECK's own solve, not a new one
        f = T.sc.increments(r)[-1][1]
        row["edges"] = {q: B.edge(f, b, lim) for b, q, lim in ((0, "arm round the knob", 460), (1, "knob", 460), (2, "screw", 940))}
        d_ = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated on assumed loads; one density, the dry fire two (docs/dryfire/knob_b/results.json P, P_fine)"}
        d_[k] = dict(row, Ts_N=Ts, pull=list(d))
        OUT.write_text(json.dumps(d_, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", k, row["key"], row["n_nodes"], round(row["solve_s"]), "s", row["load_fraction"], row["warnings"], row["screw_section"], row["edges"], flush=True)
        for q, v in row["spots_MPa"].items():
            print("   ", q, v, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or list(RUNS))
