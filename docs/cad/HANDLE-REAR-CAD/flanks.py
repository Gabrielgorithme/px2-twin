"""The key slots' flanks on the saved grip halves: parallel faces that are almost, but not quite, in one plane = a step. From the STEP exports, exact surfaces."""
import json
import sys
from pathlib import Path

import build123d as b
import numpy as np

R = Path(__file__).resolve().parents[3]
out = {}
for n in ("HandleBoneLeft", "HandleBoneRight"):
    s = b.import_step(R / f"scratch/cad/{n}_a.step")
    F = []
    for f in s.faces():
        if f.geom_type == b.GeomType.PLANE and abs(f.normal_at().Y) < 1e-6:
            q, c = f.normal_at(), f.center()
            bb = f.bounding_box()
            F.append((np.array([q.X, q.Y, q.Z]), q.dot(c), f.area, [round(v, 2) for v in (*bb.min, *bb.max)]))
    steps, slot = [], []
    for i, p in enumerate(F):
        for r in F[i + 1:]:
            e = abs(p[1] - r[1])
            if p[0] @ r[0] > 1 - 1e-9 and 5e-4 < e < .15:
                steps.append([round(float(e), 4), p[3], r[3]])
    for p in F:                                                        # the slots' flanks: long faces through the web
        if p[3][4] - p[3][1] > 3:
            slot.append([round(float(v), 4) for v in (*p[0], p[1])] + [round(p[2], 1), p[3]])
    out[n] = {"almost coplanar pairs (step mm, box, box)": steps, "faces through the web": len(slot)}
    print(n, "planes", len(F), "almost coplanar:", steps)
    for t in slot:
        print("   ", t)
json.dump(out, open(Path(__file__).with_suffix(".json"), "w", newline="\n"), indent=1)
