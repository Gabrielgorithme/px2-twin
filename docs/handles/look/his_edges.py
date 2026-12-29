"""HANDLE-LOOK: his language of edges, read on the exported solids of his own parts beside the bow piece -> his_edges.json. simulated, geometry.
Bevel = plane face whose two long neighbours turn less than 75 degrees each at the shared edge and more than 100 deg... kept simple: width = area / longest edge, angle = turn to each long neighbour. Rounds = cylinder faces, by radius, convex or hollow not told apart.
Run: python docs/handles/look/his_edges.py"""
import collections
import json
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FILES = {"Tensioner (as he drew its edges)": ROOT / "docs/cad/TENSIONER-CHAMFER/Tensioner_chamfer.step", "Rear limb holder": ROOT / "docs/cad/HOLDER-PINHOLE/RearLimbHolder_new.step", "Front limb holder": ROOT / "docs/fe/inputs/riser/FrontLimbHolder_1.step",
         "Riser": ROOT / "docs/fe/inputs/riser/RiserLeft_1.step", "HandleMiddle (bow body right above the block)": ROOT / "scratch/look/HandleMiddle.step", "HandleLeft (bow body, side)": ROOT / "scratch/look/HandleLeft.step"}
G, out = gmsh.model, {}
for name, f in FILES.items():
    gmsh.initialize(["g", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    G.occ.importShapes(str(f))
    G.occ.synchronize()
    nrm = lambda s, p: np.array(G.getNormal(s, G.getParametrization(2, s, p)))
    bev, rnd = collections.Counter(), collections.Counter()
    for _, s in G.getEntities(2):
        es = G.getAdjacencies(2, s)[1]
        L = sorted(((G.occ.getMass(1, e), e) for e in es), reverse=True)
        a = G.occ.getMass(2, s)
        kind = G.getType(2, s)
        if kind == "Cylinder":
            lo, hi = G.getParametrizationBounds(2, s)
            uv = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2]
            k = max(abs(np.array(G.getPrincipalCurvatures(2, s, uv)[0])).max() if False else 0, abs(G.getCurvature(2, s, uv)[0]))
            if k > 1e-6 and hi[0] - lo[0] < 6.2:
                rnd[round(1 / k, 1)] += L[0][0]
        if len(L) < 3 or a / L[0][0] > 6 or a / L[0][0] > 0.6 * L[0][0]:
            continue
        t = []
        for l, e in L[:2]:
            fs = [q for q in G.getAdjacencies(1, e)[0] if q != s]
            if len(fs) != 1:
                continue
            lo, hi = G.getParametrizationBounds(1, e)
            p = G.getValue(1, e, [(lo[0] + hi[0]) / 2])
            t.append(round(float(np.degrees(np.arccos(np.clip(nrm(s, p) @ nrm(fs[0], p), -1, 1))))))
        if len(t) == 2 and all(15 < q < 75 for q in t) and 60 <= sum(t) <= 130:
            bev[(round(float(a / ((L[0][0] + L[1][0]) / 2) / np.sqrt(2)), 1), tuple(sorted(t)))] += L[0][0]
    gmsh.finalize()
    out[name] = {"file": str(f.relative_to(ROOT)).replace("\\", "/"), "bevels, leg mm (45 deg) and angles: length mm": {f"{k[0]} {k[1]}": round(v) for k, v in bev.most_common(12)}, "rounds, radius mm: length mm": {str(k): round(v) for k, v in rnd.most_common(12)}}
    print(name, json.dumps(out[name], indent=0), flush=True)
(HERE / "his_edges.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
