"""CAM-H1-OVAL: does the oval boss's extension clear every other part at any cam angle?

The cable layer of the LeftCam (part z -4.2..0) reaches r 30.85 mm from the axle today (H1 at 22.85 + R8) and
r 33.83 mm with the oval (L 4.0 toward part 82 deg). Every other part of the CAD-Z export (data/cad_exports/2026-12-07_p2,
Load and Preload) is put in the LeftCam's part frame and its mesh vertices and triangle samples inside the cable-layer
band (z -4.4..+0.2, i.e. 0.2 mm beyond the boss faces) are listed by their radius from the cam axle. A part with no
material in that band inside r 34.03 (33.83 + 0.2 mm rule) clears the oval at every cam angle, whatever the rotation.

  python docs/cam_h1_oval/envelope.py      -> docs/cam_h1_oval/envelope.json
"""
import json
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[2]
EXP = REPO / "data/cad_exports/2026-12-07_p2"
T = json.loads((EXP / "transforms.json").read_text(encoding="utf-8"))["components"]
CAM = "A. Cam-1/LeftCam-1"
R_OVAL, R_ROUND, RULE = 33.83, 30.85, 0.2


def rt(e):
    return np.array(e["R_rowvec"], float).reshape(3, 3), np.array(e["T_mm"], float)


def main():
    out = {}
    for cfg in ("Load", "Preload"):
        Rc, Tc = rt(T[CAM][cfg])
        rows = []
        for name, c in T.items():
            if name == CAM or c.get("kind") != "part" or not c.get("mesh") or c[cfg].get("suppressed"):
                continue
            m = trimesh.load(EXP / c["mesh"], force="mesh")
            pts = np.vstack([m.vertices, m.sample(20000, return_index=False)]) if len(m.faces) else m.vertices
            R, Tt = rt(c[cfg])
            pB = pts @ R + Tt
            pc = (pB - Tc) @ Rc.T  # inverse of p_B = p_cam @ Rc + Tc (Rc orthonormal)
            band = (pc[:, 2] > -4.4) & (pc[:, 2] < 0.2)
            if not band.any():
                continue
            r = np.hypot(pc[band, 0], pc[band, 1])
            r_in = r[r > 12.0]  # the axle hardware (bore 10, bearing, dowel, washers) is inside r 12
            if len(r_in) == 0:
                continue
            rmin = float(r_in.min())
            if rmin < 45.0:
                rows.append(dict(part=name, r_min_mm=round(rmin, 2), gap_to_oval_mm=round(rmin - R_OVAL, 2),
                                 gap_to_round_mm=round(rmin - R_ROUND, 2)))
        rows.sort(key=lambda x: x["r_min_mm"])
        out[cfg] = rows
        print(cfg, json.dumps(rows[:8]))
    out["note"] = ("CAD-Z export 2026-12-07 (before the 12-13 cam edit; the parts round the cam are unchanged since, "
                   "except the Tensioner wing +2.5 mm, not applied in Gabriel's CAD); band z -4.4..0.2 of the cam frame; "
                   "material with r > 12 mm only; geometric, simulated poses = the CAD's Load / Preload")
    (Path(__file__).parent / "envelope.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
