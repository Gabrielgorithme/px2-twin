"""SEAR-EDGE: FE-SEAR-1219's latched case (600 N mu 0.30, 7075-T6 sear) re-solved on Gabriel's Sear after the R0.75
bull-nose rounds on its 28 centre/cheek layer-step edges (SEAR-EDGE s2, Components/Sear.SLDPRT SHA-256 adea466f...),
with a per-spot convergence check at FE-SEAR-1219's 22 not_converged spots (18 former step spots, 4 load holes).

Model: exactly FE-SEAR-1219's (docs/fe/sear_1219/latched.py: loads, pivot pin, cosine bearings of the nose dowel and
roller axle on the two cheek bands of their holes, 7075-T6, straight-sided C3D10), on the new STEP
docs/fe/inputs/Sear_2026-12-21.step (read-only SolidWorks export of the saved file), placed in frame B by the same map.
Three densities, one solve each (tools/fe, Winder, cached by input hash):
  A: global h 0.8, a ball of h 0.2 on every spot (FE-SEAR-1219's registered radius);
  B: A + a ball r 0.4 of h 0.1 at A's peak in each spot;
  C: A + a ball r 0.4 of h 0.05 at the same places.
A spot is converged when its peak (max von Mises inside the spot's radius) changes by < 5 % from B to C.
    python docs/fe/sear_edge/latched.py   -> docs/fe/sear_edge/latched.json   (checkpoint scratch/fe_sear_edge_ckpt.json)
Labels: geometry measured (CAD STEP); loads simulated (latch twin, 2D); stresses simulated (CalculiX C3D10, tools/fe).
"""
import gc
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA  # noqa: E402
from tools import fe  # noqa: E402
from docs.fe.sear_1219 import latched as L  # noqa: E402
from docs.fe.sear_1219 import geom as G0  # noqa: E402

STEP = ROOT / "docs" / "fe" / "inputs" / "Sear_2026-12-21.step"
STEP_SHA256 = "2c8d34051c30e74307dfa16e003f1c4b246f05e17bf33480a1a7c496a5f9658c"
CKPT = ROOT / "scratch" / "fe_sear_edge_ckpt.json"
OUT = HERE / "latched.json"
LIMIT = 460.0            # 7075-T6 static at 600 N (run2/lock/2_build.md)
FATIGUE = FATIGUE_7075_25K_MPA  # 7075-T6 at R 0, 25 000 cycles, at 408 N (was 369.8)
F_FAT = 408.0 / 600.0    # linear scaling of the 600 N field to the fatigue load
H_BALL = {"A": None, "B": 0.1, "C": 0.05}
R_BALL = 0.4


def geo(gmsh):
    occ = gmsh.model.occ
    vols = [d for d in occ.importShapes(str(STEP)) if d[0] == 3]
    c, s = math.cos(math.radians(G0.FIT_DEG)), math.sin(math.radians(G0.FIT_DEG))
    T = G0.FIT_T
    occ.affineTransform(vols, [-c, -s, 0.0, T[0], 0.0, 0.0, -1.0, T[1], s, -c, 0.0, T[2]])
    if len(vols) > 1:
        occ.fuse(vols[:1], vols[1:])
    occ.synchronize()


def spots():
    """FE-SEAR-1219's 22 not_converged spheres: (name, at_B, radius_mm, kind)."""
    out = []
    for e in L.NC:
        kind = "hole" if "hole" in e["region"] else "step"
        out.append((e["region"], [float(v) for v in e["at_B"]], float(e["radius_mm"]), kind))
    return out


def case(stage, peaks=None):
    base = L.case(name=f"sear_edge_latched_600_mu030_{stage}")
    base["geometry"] = {"py": "docs.fe.sear_edge.latched:geo", "args": {}, "cache_tag": "searedge_" + STEP_SHA256[:16]}
    base["not_converged"] = []
    base["converge"] = False
    ref = [dict(at=at, r=r, h=0.2) for _, at, r, _ in spots()]
    ref += [dict(at=L._pose(L.SPOTS[k][0], sg), r=L.SPOTS[k][1], h=0.2) for k in L.SPOTS for sg in (1.0, -1.0)]
    if stage != "A":
        ref += [dict(at=p, r=R_BALL, h=H_BALL[stage]) for p in peaks]
    base["refine"] = ref
    return base


def post(r):
    f = r.fields()
    X, vm = np.asarray(f["nodes"], float), np.asarray(f["vm"], float)
    rec = lambda i: {"vm_MPa": round(float(vm[i]), 1), "at_B": [round(float(v), 3) for v in X[i]]}
    out = {"key": r["key"], "n_nodes": int(len(X)), "peak_vm_MPa": r.peak_vm, "peak_at": r.peak_at,
           "warnings": r.warnings, "reaction_audit": r.reaction_audit, "spots": []}
    for name, at, rad, kind in spots():
        m = np.linalg.norm(X - np.asarray(at), axis=1) < rad
        out["spots"].append({"region": name, "kind": kind, **rec(int(np.argmax(np.where(m, vm, -1.0))))})
    order, peaks = np.argsort(-vm), []
    for i in order[:40000]:
        if all(np.linalg.norm(X[i] - X[j]) > 1.5 for j in peaks):
            peaks.append(int(i))
        if len(peaks) == 10:
            break
    out["local_peaks"] = [rec(i) for i in peaks]
    del f, X, vm
    gc.collect()
    return out


def run(stage, peaks=None):
    r = fe.checkpoint_solve(CKPT, stage, case(stage, peaks), where="winder", post_fn=post, timeout_s=5400.0)
    p = r.get("checkpoint_post") or post(r)
    print(f"[{stage}] key {p['key']} nodes {p['n_nodes']} peak {p['peak_vm_MPa']:.1f} at {p['peak_at']}", flush=True)
    return p


def main():
    A = run("A")
    peaks = [s["at_B"] for s in A["spots"]]
    B = run("B", peaks)
    C = run("C", peaks)
    rows = []
    for a, b, c in zip(A["spots"], B["spots"], C["spots"]):
        ch = (c["vm_MPa"] - b["vm_MPa"]) / c["vm_MPa"] * 100.0
        vm = c["vm_MPa"]
        rows.append({"region": c["region"], "kind": c["kind"], "A": a["vm_MPa"], "B": b["vm_MPa"], "C": vm,
                     "at_B_C": c["at_B"], "change_B_to_C_pct": round(ch, 2), "converged": abs(ch) < 5.0,
                     "u_static_600N": round(vm / LIMIT, 3), "u_fatigue_408N": round(vm * F_FAT / FATIGUE, 3)})
        print(json.dumps(rows[-1]), flush=True)
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "step": str(STEP.relative_to(ROOT).as_posix()),
           "step_sha256": STEP_SHA256, "limit_static_MPa": LIMIT, "limit_fatigue_MPa": FATIGUE, "fatigue_scale": F_FAT,
           "latch_row": L.LATCH_ROW, "stages": {"A": A, "B": B, "C": C}, "spots": rows}
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
