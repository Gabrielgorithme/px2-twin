"""PLATE-FIX: SliderBody_OutPlateV2's outline inner corner by the front screws (frame B x -3.3, z 0; IDEAS / FE-MOVE3
decisions 12-14). Gabriel's CAD has R1.5 there (FE-MOVE3 decision 14: the 12-12 STEP; the 'sharp corner' was a stale
12-04 FE input). This script:

  scan   every timeline sample through FE-MOVE3's stations (moving_outplate_v2, the 12-12 shape; same loads as
         docs/fe/fe_move/move3_cycle.py, share 0.5, E35 timeline) read at the surface nodes within 2.5 mm of the corner:
         which sample loads the corner most, and its station-mesh value (h 1.25 there: coarse)
  solve  that sample's loads on the 12-12 STEP (move3.peak_case: pins as flat patches, mu 0.2, the pivot reaction as a
         bearing load) with the corner refined (h 0.25 -> h_peak 0.125, the two-density check read in a box around it);
         local CalculiX (Winder's window closed 12-15 17:00), the global mesh coarser (h 2.0) to stay under 3 GB

    python docs/fe/platefix/outplate_corner.py scan|solve   -> docs/fe/platefix/outplate_corner.json
"""
from __future__ import annotations

import gc
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "docs" / "fe" / "fe_move"))
sys.path.insert(0, str(REPO / "docs" / "trigger_hw"))

OUT = HERE / "outplate_corner.json"
CKPT = HERE / "ckpt.json"
CORNER_XZ = (-3.31, 0.0)
CORNER_BOX = [[-5.8, 10.0, -2.5], [-0.8, 13.0, 2.5]]


def _res() -> dict:
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"task": "PLATE-FIX"}


def _save(res: dict) -> None:
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


def scan() -> dict:
    import move3 as M3
    import move3_cycle as MC
    from px2_twin.twin import fe_moving as MV
    from tools import fe
    from tools.fe.case import settings
    cdir = settings()["cache"] / "moving_outplate_v2"
    meta = json.loads((cdir / "meta.json").read_text(encoding="utf-8"))
    z = np.load(cdir / "stations.npz")
    surf = z["surf_nodes"]
    X = fe.load(meta["mesh_fe_key"]).fields()["nodes"][surf].astype(np.float64)
    near = np.hypot(X[:, 0] - CORNER_XZ[0], X[:, 2] - CORNER_XZ[1]) <= 2.5
    Xc = X[near]
    del X
    paths = []
    for i in range(len(meta["paths"])):
        paths.append(np.asarray(z[f"path_{i}"][near], dtype=np.float64))   # slice first: only the corner's nodes
        gc.collect()
    rows = []
    for i, s in enumerate(M3.timeline()):
        S6, info = MC.field(meta, paths, s)
        if not info:
            continue
        vm = MV.vm6(S6)
        j = int(np.argmax(vm))
        rows.append(dict(i=i, phase=f"{s.get('phase')}/{s.get('segment')}", vm_MPa=round(float(vm[j]), 2),
                         at=Xc[j].round(2).tolist(), **{k: info[k] for k in ("xR", "N1", "N2", "pivot_N_per_plate",
                                                                               "pivot_deg") if k in info},
                         latched=info.get("latched")))
    best = max(rows, key=lambda r: r["vm_MPa"])
    res = _res()
    res["scan"] = dict(label="simulated (FE-MOVE3 stations x each sample's solved loads, E35 timeline, share 0.5 bound; "
                             "station mesh h 1.25 at the corner: coarse)", n_nodes_near=int(near.sum()),
                       n_samples=len(rows), worst=best, top5=sorted(rows, key=lambda r: -r["vm_MPa"])[:5])
    _save(res)
    print(json.dumps(res["scan"]["worst"]), flush=True)
    return res


def solve() -> dict:
    import move3 as M3
    from tools import fe
    res = _res()
    w = res["scan"]["worst"]
    if w.get("latched"):
        raise SystemExit("worst corner sample is latched: peak_case has no latched pins; extend before solving")
    xR, n1, n2 = w["xR"], w["N1"], w["N2"]
    piv = None
    if w.get("pivot_N_per_plate"):
        th = math.radians(w["pivot_deg"])
        piv = (w["pivot_N_per_plate"] * math.cos(th), w["pivot_N_per_plate"] * math.sin(th))
    c = M3.peak_case(f"platefix_corner_s{w['i']}", xR + 20.0, n1, xR, n2, piv_xz=piv, peak_box=CORNER_BOX)
    c["name"] = f"platefix_outplate_corner_s{w['i']}"
    c["material"] = "7075-T6"
    c["allowable"] = 503.0
    c["h"] = 2.0
    c["refine"] = c["refine"] + [dict(at=[CORNER_XZ[0], M3.Y_MID, CORNER_XZ[1]], r=2.5, h=0.25)]
    c["h_peak"] = 0.125
    c["converge"] = True
    r = fe.checkpoint_solve(CKPT, c["name"], c, where="local", timeout_s=3600.0)
    res["solve"] = dict(fe_key=r["key"], sample=w["i"], n_nodes=r.get("n_nodes"), peak_vm_MPa=round(float(r["peak_vm_MPa"]), 2),
                        peak_at_B=[round(float(v), 3) for v in r["peak_at"]], converged=r.get("converged"),
                        change_pct=r.get("change_pct"), convergence=r.get("convergence"),
                        peaks_by_pass=[round(float(p["vm"]), 2) for p in r.get("peaks_by_pass", [])],
                        load=dict(xF=xR + 20.0, N1=n1, xR=xR, N2=n2, pivot_xz_per_plate=piv, share=M3.SHARE, mu=M3.MU),
                        label="simulated, E35 timeline sample (the twin's default), share 0.5 bound")
    _save(res)
    print(json.dumps(res["solve"]), flush=True)
    return res


if __name__ == "__main__":
    {"scan": scan, "solve": solve}[sys.argv[1]]()
