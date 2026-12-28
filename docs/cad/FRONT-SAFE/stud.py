"""FRONT-SAFE: the cushion without a hole and with a printed stud instead of the M3, from his CAD solid; volumes for the edit script, room round the stud.
Stud, about the old hole's axis (part x -0.5, y 0), standing in the holder's 3.1 hole (3.0 thick, unchanged):
neck 3.0 dia x 3.1, head 4.4 dia narrowing to 2.6 over 3.5.      python docs/cad/FRONT-SAFE/stud.py  -> LimbCushion_new.step, stud.json
"""
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cam_dot import REF, SOLIDS, mesh, place  # noqa: E402

X, NECK_D, NECK_L, HEAD_D, TIP_D, HEAD_L = -0.5, 3.0, 3.1, 4.4, 2.6, 3.5


def main():
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    v = occ.importShapes(str(SOLIDS / "LimbCushion.step"))
    old = occ.getMass(3, v[0][1])
    v, _ = occ.fuse(v, [(3, occ.addCylinder(X, 0, 0, 0, 0, 7.5, 1.25))])        # the hole opens in the flat z 7.5
    occ.synchronize()
    out = {"label": "CAD volumes and distances", "old_mm3": round(old, 3), "closed_mm3": round(occ.getMass(3, v[0][1]), 3)}
    s = occ.addCylinder(X, 0, 0.0, 0, 0, -NECK_L, NECK_D / 2)
    h = occ.addCone(X, 0, -NECK_L, 0, 0, -HEAD_L, HEAD_D / 2, TIP_D / 2)
    v, _ = occ.fuse(v, [(3, s), (3, h)])
    occ.synchronize()
    out["with_stud_mm3"] = round(occ.getMass(3, v[0][1]), 3)
    out["stud_mm3"] = round(math.pi * NECK_D**2 / 4 * NECK_L + math.pi * HEAD_L / 12 * (HEAD_D**2 + HEAD_D * TIP_D + TIP_D**2), 3)
    gmsh.write(str(HERE / "LimbCushion_new.step"))
    gmsh.finalize()
    inst = {i["name"]: (p, place(i["transform"])) for p, q in REF.items() for i in q.get("instances", [])}
    room = {}
    for n in range(1, 5):
        M = inst[f"A. Riser-1/LimbCushion-{n}"][1]
        a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        pts = np.array([[X + r * math.cos(t), r * math.sin(t), z] for z, r in ((-3.2, 2.2), (-5, 1.75), (-6.6, 1.3), (-6.6, 0.5)) for t in a])
        w = pts @ M[:3, :3].T + M[:3, 3]
        best = []
        for k, (p, T) in inst.items():
            if "LimbCushion" in k or "FrontLimbHolder" in k or "M3x8" in k:
                continue
            try:
                m = mesh(p)
            except ValueError:
                continue
            m.apply_transform(T)
            if (m.bounds[0] > w.max(0) + 8).any() or (m.bounds[1] < w.min(0) - 8).any():
                continue
            best.append((round(float(trimesh.proximity.closest_point(m, w)[1].min()), 2), k))
        room[f"cushion {n}"] = sorted(best)[:3]
    out["nearest_parts_cocked"] = room
    (HERE / "stud.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


main()
