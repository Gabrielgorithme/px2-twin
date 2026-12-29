"""HANDLE-LOOK-CAD (from HANDLE-EASY-CAD): exact overlap (mm3) of the saved parts in their places in A. Handles (scratch/cad/places_new.json, read from the assembly), handle Down and Folded -> overlap.json. Simulated, geometry; every pair whose boxes meet, threads and bought parts left out."""
import json
import sys
from itertools import combinations
from pathlib import Path

import gmsh

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[2] / "scratch/easy_cad"
PARTS = {"HandleMiddle-1": "HandleMiddle", "HandleLeft-1": "HandleLeft", "HandleRight-1": "HandleRight", "HandleCheekLeft-1": "HandleCheekLeft", "HandleCheekRight-1": "HandleCheekRight", "HandleBowPiece-1": "HandleBowPiece", "HandleKey-1": "HandleKey",
         "HandleLinkLong-1": "HandleLinkLong_Left", "HandleLinkLong-2": "HandleLinkLong_Right", "HandleLinkShort-1": "HandleLinkShort", "HandlePinLong-1": "HandlePinLong", "HandlePinLong-2": "HandlePinLong", "HandlePinShort-1": "HandlePinShort", "HandlePinShort-2": "HandlePinShort",
         "HandleLever-1": "HandleLever", "HandleBoneLeft-1": "HandleBoneLeft", "HandleBoneRight-1": "HandleBoneRight", "HandleWoodMiddle-1": "HandleWoodMiddle", "HandleWoodLeft-1": "HandleWoodLeft", "HandleWoodRight-1": "HandleWoodRight"}
places = json.loads((CAD.parent / "cad/places_new.json").read_text())                 # this task, with the new parts
occ = gmsh.model.occ
out = {}
for pose, P in places.items():
    gmsh.initialize(["gmsh", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    S = {}
    for k, f in PARTS.items():
        if k in P and (CAD / f"{f}.step").exists():
            s = [e for e in occ.importShapes(str(CAD / f"{f}.step")) if e[0] == 3]
            t = P[k]
            occ.affineTransform(s, [t[0], t[3], t[6], t[9] * 1e3, t[1], t[4], t[7], t[10] * 1e3, t[2], t[5], t[8], t[11] * 1e3])
            S[k] = s
    occ.synchronize()
    B = {k: [min(occ.getBoundingBox(*e)[i] for e in s) if i < 3 else max(occ.getBoundingBox(*e)[i] for e in s) for i in range(6)] for k, s in S.items()}
    for a, b in combinations(S, 2):
        if any(B[a][i] > B[b][i + 3] or B[b][i] > B[a][i + 3] for i in range(3)):
            continue
        try:
            c, _ = occ.intersect(S[a], S[b], removeObject=False, removeTool=False)
            c = [e for e in c if e[0] == 3]
            v = sum(occ.getMass(*e) for e in c)
        except Exception as e:                                     # noqa: BLE001
            print(pose, a, b, "FAILED", str(e)[:80])
            out.setdefault(pose, {})[f"{a} / {b}"] = "failed"
            continue
        if v > 0.005:
            q = [round(x, 2) for x in occ.getCenterOfMass(*max(c, key=lambda e: occ.getMass(*e)))]
            out.setdefault(pose, {})[f"{a} / {b}"] = [round(v, 3), q]
            print(pose, a, b, round(v, 3), q, flush=True)
        if c:
            occ.remove(c, recursive=True)
    out.setdefault(pose, {})["parts"] = len(S)
    gmsh.finalize()
(HERE / "overlap.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
