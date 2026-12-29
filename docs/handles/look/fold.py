"""HANDLE-LOOK: the fold with the soft-edged bow piece against every part that moves past it, 47 positions, and the parts that stand still beside it -> fold.json. simulated, exact meshes.
Same positions and solids as docs/cad/HANDLE-EASY-CAD/fold_cad.py (the saved parts; outer walnut and lever as planned). The old bow piece runs beside it as the control.
The bolts stand where they are drawn: the outer two 0.85 deeper with the new piece.  Run: python docs/handles/look/fold.py [old] [new]"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_s = importlib.util.spec_from_file_location("fold_cad", ROOT / "docs/cad/HANDLE-EASY-CAD/fold_cad.py")
Q = importlib.util.module_from_spec(_s)
sys.modules["fold_cad"] = Q
_s.loader.exec_module(Q)
F, K, W = Q.F, Q.K, Q.F.W
C, L = F.C, F.L


def solid(step, T):
    K.CAD = step.parent
    m, _ = K.solid(step)
    m.apply_transform(T)
    return W.A.man(m)


print("reading the planned parts", flush=True)
N, _ = F.parts()
for n, (step, comp) in Q.SWAP.items():
    print(n, flush=True)
    N[n] = solid(Q.CAD / f"{step}.step", Q.HALF if n.startswith("bone") else Q.place(comp))
BOWS = {"old": N["bow piece"], "new": solid(ROOT / "scratch/look/bow_new.step", Q.place("HandleBowPiece-1"))}
T = L.D["travel"]
poses = [(0, 0), (1, 0), (0, 0.6), (1, T / 2), (0, T), (1, T)] + [(float(s), min(T, max(L.lift(float(s)), T if s < 0.13 else 0) + 0.05)) for s in np.r_[0.004, np.linspace(0, 1, 41)[1:-1], 0.996]]
seen = {json.dumps(p) for p in poses}
f = HERE / "fold.json"
out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
out |= {"label": "simulated, exact meshes of the saved parts", "positions": len(poses), "mm3": {k: round(v.volume(), 1) for k, v in BOWS.items()}}
for tag in sys.argv[1:] or BOWS:
    b = BOWS[tag]
    hit, gap = {}, {}
    for s, d in poses:
        for n, m in N.items():
            if n == "bow piece" or n.startswith("M6") or W.KIND[n] == "bow":
                continue
            q = m.transform(np.asarray(W.S.where(W.KIND[n], s, d))[:3, :4])
            if W.near(q, b, 3.0):
                g, v = q.min_gap(b, 3.0), (q ^ b).volume()
                if v > hit.get(n, [0.02])[0]:
                    hit[n] = [round(v, 3), round(s, 3), round(d, 2)]
                if g < gap.get(n, [3.0])[0]:
                    gap[n] = [round(g, 3), round(s, 3), round(d, 2)]
    E, _h = W.his_bow()
    E |= {n: N[n] for n in ("body left", "body middle", "body right")}
    still = {e: [round((b ^ q).volume(), 3), round(b.min_gap(q, 3.0), 3)] for e, q in E.items() if W.near(b, q, 3.0)}
    out[tag] = {"moving parts: overlap mm3, way, pull": hit, "moving parts: least gap mm (under 3), way, pull": dict(sorted(gap.items(), key=lambda t: t[1][0])), "parts that stand still: overlap mm3, gap mm": still}
    print(tag, json.dumps(out[tag], indent=1), flush=True)
f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
