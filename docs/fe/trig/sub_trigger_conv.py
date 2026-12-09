"""FE-TRIG trigger secondary peaks, local two-density pair (continuation 2; separate file so sub_trigger.py keeps its
cache keys: tools/fe hashes the geometry module's source).

The service case of sub_trigger (fine density h_pocket 0.28, h_bore 0.6) with curvature sizing off and four balls r 0.35
on the release-block hole and the pocket K-fillet interior (both sides), at h 0.28 then 0.14 mm. Everything else is
equal between the two passes, so only the ball regions halve. Why curvature off: a ball lowers gmsh's MeshSizeMin to
0.7 h_ball, and with curvature sizing on, the small radii elsewhere then get elements small enough that the high-order
pass aborts (ScaledJac), which is what stopped the 0.14 mm balls before. Why a ball at all: without one, MeshSizeMin is
h/10 = 0.20 mm and clamps any field below it.

Results go to trigger_results.json under local_ball_study.
"""

from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.trig import loads, sub_trigger  # noqa: E402

OUT = sub_trigger.OUT
BALLS = ((-197.65, 1.50, -1.16), (-198.43, -1.64, -1.24), (-198.52, 0.35, -1.91), (-198.52, -0.35, -1.91))


def case_for(hb: float) -> dict:
    cfg = loads.CASES["600_mu030"]
    c = sub_trigger.build_service_case(f"trig_600_service_b{int(round(hb * 100)):02d}", cfg["N_st"], h_pocket=0.28,
                                       h_bore=0.6, g_pocket=0.8,
                                       refine=[{"at": list(b), "r": 0.35, "h": hb} for b in BALLS])
    c["curvature"] = 0
    return c


def extract(r) -> dict:
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    nb = np.full(len(X), -1)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    d_bc = np.full(len(X), np.inf)
    for lo, hi in sub_trigger.BLOCK_BC_BOXES:
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        dd = np.maximum(np.maximum(lo - X, X - hi), 0.0)
        dd[:, 1] = 0.0
        d_bc = np.minimum(d_bc, np.linalg.norm(dd, axis=1))

    def max_in(mask):
        i = int(np.argmax(np.where(mask, vm, -1.0)))
        return {"vm_MPa": round(float(vm[i]), 1), "at_B": [round(float(v), 3) for v in X[i]],
                "d_patch_mm": round(float(d_bc[i]), 3)}

    al = nb <= 1
    out = {
        "key": r["key"], "n_nodes": r["n_nodes"], "n_elements": r["n_elements"], "mem_GB": round(r["mem_GB"], 3),
        "solve_s": round(r["solve_s"], 1), "max_disp_mm": round(r["max_disp"], 4),
        "equilibrium": loads.equilibrium_summary(r),
        "fix1_Rx_N": round(float(r["reactions"].get("FIX1", [0, 0, 0])[0]), 3),
        "neck_bend_7075": max_in(al & (X[:, 0] > -201.5) & (X[:, 0] < -198.5) & (X[:, 2] > -4.0) & (X[:, 2] < -1.5)),
        "K_fillet_interior_7075": max_in(al & (X[:, 0] > -199.0) & (X[:, 0] < -197.1) & (X[:, 2] > -2.5) & (X[:, 2] < -1.2)
                                         & (np.abs(X[:, 1]) <= 2.9)),
        "K_fillet_all_7075": max_in(al & (X[:, 0] > -199.0) & (X[:, 0] < -197.1) & (X[:, 2] > -2.5) & (X[:, 2] < -1.2)),
    }
    for dmin in (0.0, 0.3, 0.45, 0.6):
        out[f"block_d{int(dmin * 100):02d}"] = max_in((nb == 2) & (d_bc >= dmin))
    del f
    gc.collect()
    return out


def main():
    rows = []
    for hb in (0.28, 0.14):
        case = case_for(hb)
        if "--mesh-only" in sys.argv:
            from tools.fe.case import normalise
            from tools.fe.mesh import build_mesh
            c = normalise(case)
            m, h = build_mesh(c, c["h"], c["refine"])
            print(hb, "nodes", len(m.nodes), "tets", len(m.tets), flush=True)
            continue
        r = fe.solve(case, where="winder", timeout_s=2400.0)
        row = {"h_ball_mm": hb, **extract(r)}
        rows.append(row)
        print("trig", hb, row["n_nodes"], row["mem_GB"], json.dumps({k: v for k, v in row.items() if isinstance(v, dict) and "vm_MPa" in v}), flush=True)
        del r
        gc.collect()
    if "--mesh-only" in sys.argv:
        return
    res = json.loads(OUT.read_text(encoding="utf-8"))
    keys = [k for k, v in rows[0].items() if isinstance(v, dict) and "vm_MPa" in v]
    res["local_ball_study"] = {
        "basis": "service 600 N mu 0.30, curvature sizing off, balls r 0.35 at " + json.dumps(BALLS) + ", h 0.28 -> 0.14 mm",
        "rows": rows,
        "change_pct": {k: round(100.0 * (rows[1][k]["vm_MPa"] - rows[0][k]["vm_MPa"]) / rows[1][k]["vm_MPa"], 2) for k in keys},
    }
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("change", json.dumps(res["local_ball_study"]["change_pct"]), flush=True)


if __name__ == "__main__":
    main()
