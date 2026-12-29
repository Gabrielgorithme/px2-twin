"""Drawn part against the studied shape, both ways: every mesh corner (these lie on the exact surface) to the nearest spot of the other surface, mm. Runs outside SolidWorks.
python docs/cad/HANDLE-LOOK-CAD/against.py <name> <drawn.step> <studied.step> -> compare.json"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "HANDLE-EASY-CAD"))
from compare import near  # noqa: E402

# x, |y|, z of boxes
PLACES = {"HandleBowPiece": {"rim of the middle screw's opening": ([10.05, 0, -6.5], [33, 6.6, 6.6]), "slot's mouth, top and its two rounds": ([36.5, 0, -13.2], [41, 5, -9]), "slot's mouth, low side": ([28, 4.1, -24.5], [37.2, 5, -21.5]), "nose's upright front edges, filed": ([0, 2.4, -21.7], [1, 3.6, -16.7]), "arm's foot, where the rounds meet": ([10, 8, 4.8], [13.4, 10.7, 7.2]), "nose's tip": ([9, 2.4, -28.8], [10, 3.2, -27.8])},
          "HandleBoneLeft": (_h := {"run-outs, outside": ([-62, 7, -27.1], [-55.2, 9.6, -20]), "run-outs, outside, at the slot": ([-33.5, 8, -2.2], [-31, 9.3, 0]), "run-outs, inside": ([-62, 0, -27.1], [-55.2, 5, -20]), "run-outs, inside, front": ([2, 0, 6], [6, 5.3, 8])}), "HandleBoneRight": _h,
          "HandleKey": {"crown's end edges, whole length": ([20, 6.5, 12.3], [31, 7.1, 13.3]), "run-outs, first bar": ([9, 14, -2.9], [9.7, 14.5, 2.9])},
          "HandleLever": {"run-outs, face": ([10, 2, -10.8], [12, 3.5, -8]), "run-outs, face, at the lip": ([15.3, 2.2, -1.5], [17.4, 3.4, -.5]), "lip": ([10.5, 5, -4.2], [25.5, 6, -2])}}
TMP = HERE.parents[2] / "scratch/cad"


def surface(f):
    gmsh.initialize(["gmsh", "-nopopup"])
    try:
        for k, v in (("General.Terminal", 0), ("Mesh.MeshSizeFromCurvature", 100), ("Mesh.MeshSizeMax", 0.8), ("Mesh.Algorithm", 5), ("Mesh.Binary", 1)):
            gmsh.option.setNumber(k, v)
        s = [e for e in gmsh.model.occ.importShapes(str(f)) if e[0] == 3]
        gmsh.model.occ.synchronize()
        v = sum(gmsh.model.occ.getMass(*e) for e in s)
        gmsh.model.mesh.generate(2)
        t = TMP / f"_{Path(f).stem}.stl"
        gmsh.write(str(t))
    finally:
        gmsh.finalize()
    m = trimesh.load(t)
    m.merge_vertices()
    return m, v


def far(a, b, places=None):
    g = near(b)
    p = np.asarray(a.vertices)
    d = np.concatenate([g(q) for q in np.array_split(p, len(p) // 20000 + 1)])
    o = {"spots": len(p), "max": round(float(d.max()), 4), "over_0.02": int((d > .02).sum()), "worst": []}
    if places:                                                     # known differences: name -> box; the rest must keep 0.02
        left = np.ones(len(p), bool)
        for n, (lo, hi) in places.items():
            w = np.all((np.abs(p) * [0, 1, 0] + p * [1, 0, 1] >= lo) & (np.abs(p) * [0, 1, 0] + p * [1, 0, 1] <= hi), axis=1)
            o[n] = round(float(d[w & left].max(initial=0)), 3)
            left &= ~w
        o["everywhere_else"] = round(float(d[left].max()), 4)
        d = np.where(left, d, 0)
    seen = []
    for i in np.argsort(-d):
        if d[i] < .01 or len(seen) >= 12:
            break
        if all(np.linalg.norm(p[i] - s) > 1.5 for s in seen):
            seen.append(p[i])
            o["worst"].append([*np.round(p[i], 2).tolist(), round(float(d[i]), 3)])
    return o


if __name__ == "__main__":
    n, a, b = sys.argv[1:4]
    f = HERE / "compare.json"
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    (A, va), (B, vb) = surface(a), surface(b)
    res[n] = {"volume_drawn_mm3": round(va, 2), "volume_studied_mm3": round(vb, 2), "drawn_to_studied": far(A, B, PLACES.get(n)), "studied_to_drawn": far(B, A, PLACES.get(n))}
    print(n, json.dumps(res[n], indent=0))
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
