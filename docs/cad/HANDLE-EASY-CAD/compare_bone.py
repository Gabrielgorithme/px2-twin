"""HANDLE-EASY-CAD: the drawn grip halves and side woods against HANDLE-MILL-PLAN's final shapes (scratch/handle_final/final_bone_<side>.ply, halves.wood), both ways, in the half's own frame (x front, y sideways, z up the grip) -> compare.json. python compare_bone.py right left
Expected to differ: R1 round on the slots' longer front ends (not in the final mesh), the stop edge's round (R0.5 there), no threads in either."""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

import compare as C

FINAL = Path("C:/PX2work/scratch/handle_final")
c6, s6 = np.cos(np.radians(6)), np.sin(np.radians(6))
u = lambda q: (q[:, 0] + 36.73) * c6 + (q[:, 2] + 15.83) * s6
v = lambda q: -(q[:, 0] + 36.73) * s6 + (q[:, 2] + 15.83) * c6
Y = lambda q: np.abs(q[:, 1])
rad = lambda q, x, z: np.hypot(q[:, 0] - x, q[:, 2] - z)
top = lambda q: q[:, 2] - (9 / np.cos(np.radians(18)) + q[:, 0] * np.tan(np.radians(18)))
CARRY = {
    "inside face": lambda q: np.abs(Y(q) - 4.2) < .005,
    "pin bores": lambda q: ((np.abs(rad(q, -53.01, -18.8) - 4.01) < .015) | (np.abs(rad(q, -36.73, -15.83) - 4.01) < .015)) & (Y(q) < 9.1),
    "key slots, flanks": lambda q: (((np.abs(np.abs(v(q)) - 3.55) < .01) & (u(q) > 10) & (u(q) < 19)) | (((np.abs(v(q) - 7.55) < .01) | (np.abs(v(q) - 13.25) < .01)) & (u(q) > 21) & (u(q) < 35))) & (Y(q) > 5.3) & (Y(q) < 8),
    "key slots, end walls": lambda q: (((np.abs(u(q) - 7.8) < .01) | (np.abs(u(q) - 21.3) < .01)) & (np.abs(v(q)) < 1.5) | (((np.abs(u(q) - 19.0) < .01) | (np.abs(u(q) - 37.1) < .01)) & (v(q) > 9.6) & (v(q) < 11.2))) & (Y(q) > 5.3) & (Y(q) < 8),
    "stop flat": lambda q: (np.abs(top(q)) < .02) & (Y(q) < 5.85) & (q[:, 0] > -31) & (q[:, 0] < -8),
    "room for the side plates, floor": lambda q: (np.abs(Y(q) - 6.9) < .005) & (q[:, 0] < 4),
    "lever pin bore": lambda q: (np.abs(rad(q, 9.2, -3.05) - 3) < .01) & (Y(q) < 9.1),
}

if __name__ == "__main__":
    f = C.HERE / "compare.json"
    res = json.loads(f.read_text(encoding="utf-8"))
    for s in sys.argv[1:] or ("right", "left"):
        n = "HandleBone" + s.capitalize()
        a, va = C.solid(C.CAD / f"{n}.step")
        b = trimesh.load(FINAL / f"final_bone_{s}.ply", process=False)
        b = trimesh.Trimesh(b.vertices[:, [0, 2, 1]] * [1, -1 if s == "right" else 1, 1], b.faces, process=False)      # the file is in (x, z, |y|)
        res[n] = {"volume_cad_mm3": round(va, 1), "volume_planned_mm3": round(abs(b.volume), 1), "cad_to_planned": C.far(a, b, CARRY), "planned_to_cad": C.far(b, a)}
        print(n, json.dumps(res[n], indent=1), flush=True)
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
