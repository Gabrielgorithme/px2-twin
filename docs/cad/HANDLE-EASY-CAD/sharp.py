"""HANDLE-EASY-CAD: every sharp hollow edge of the saved parts (STEP), without SolidWorks -> sharp.json. An edge counts when the two faces beside it meet at more than 20 degrees with metal round the outside of the corner. simulated, geometry.
Run: python sharp.py [part ...]"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[2] / "scratch/easy_cad"
PARTS = ("HandleKey", "HandleBowPiece", "HandleLinkLong_Left", "HandleLinkShort", "HandleLever", "HandleMiddle", "HandleLeft", "HandleRight", "HandleCheekLeft", "HandleCheekRight", "HandleBoneLeft", "HandleBoneRight", "HandleWoodMiddle", "HandleWoodLeft", "HandleWoodRight")


def edges(f):
    gmsh.initialize(["gmsh", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    M = gmsh.model
    out = []
    try:
        M.occ.importShapes(str(f))
        M.occ.synchronize()
        s = M.getEntities(3)[0][1]
        for _, e in M.getEntities(1):
            fs = M.getAdjacencies(1, e)[0]
            if len(fs) != 2 or M.getType(1, e) == "Unknown":
                continue
            lo, hi = M.getParametrizationBounds(1, e)
            L = M.occ.getMass(1, e)
            if L < 0.02:
                continue
            hit = []
            for t in (0.25, 0.5, 0.75):
                p = np.array(M.getValue(1, e, [lo[0] + t * (hi[0] - lo[0])]))
                n = [np.array(M.getNormal(q, M.getParametrization(2, q, p))) for q in fs]
                d = 0.02
                # outward sense of each normal by asking which side is metal, a little inside each face: step along the normals and look
                a = np.degrees(np.arccos(np.clip(abs(n[0] @ n[1]), 0, 1)))
                if a < 20:
                    continue
                k = np.array([[i * n[0] + j * n[1] for j in (1, -1)] for i in (1, -1)]).reshape(4, 3)
                k = k / np.linalg.norm(k, axis=1)[:, None]
                full = sum(bool(M.isInside(3, s, (p + d * v).tolist())) for v in k)
                if full == 3:                                      # metal in three of the four corners: hollow
                    hit.append((p, a))
            if len(hit) >= 2:
                c = [np.array(M.getValue(1, e, [v])) for v in (lo[0], hi[0])]
                way = c[1] - c[0]
                out.append({"L_mm": round(float(L), 2), "angle": round(float(180 - hit[0][1]) if hit[0][1] < 89 else 90.0), "from": c[0].round(2).tolist(), "to": c[1].round(2).tolist(), "along": "xyz"[int(np.argmax(np.abs(way)))] if np.linalg.norm(way) > 0 and np.max(np.abs(way)) > 0.98 * np.linalg.norm(way) else "curve"})
    finally:
        gmsh.finalize()
    return sorted(out, key=lambda q: -q["L_mm"])


if __name__ == "__main__":
    f = HERE / "sharp.json"
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for n in sys.argv[1:] or PARTS:
        res[n] = edges(CAD / f"{n}.step")
        print(n, len(res[n]))
        for q in res[n][:14]:
            print("   ", q)
        f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
