"""CAM-STRONGER: does any other part pass where the new metal sweeps? Same method and CAD export as CAM-H1-OVAL's
envelope.py: every part's mesh in the LeftCam frame, Load and Preload, its nearest radius from the axle inside the bands
of the added metal (cable side z -0.6..0, string side z 0.1..0.6, 0.2 mm beyond each), whatever the cam angle.
The pad reaches r 25.6 mm at most (its corner by the H1 boss), the post blend r 18.0 mm (inside the post's own flange).
  python docs/cam_stronger/envelope.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_h1_oval.envelope import CAM, EXP, T, rt  # noqa: E402

out = {"label": "geometric, CAD export 2026-12-07_p2"}
for cfg in ("Load", "Preload"):
    Rc, Tc = rt(T[CAM][cfg])
    rows = {"pad z -0.8..0.2": [], "string floor z -0.1..0.8": []}
    for name, c in T.items():
        if name == CAM or c.get("kind") != "part" or not c.get("mesh") or c[cfg].get("suppressed"):
            continue
        m = trimesh.load(EXP / c["mesh"], force="mesh")
        P = np.vstack([m.vertices, m.sample(20000)]) if len(m.faces) else m.vertices
        R, t = rt(c[cfg])
        q = (P @ R + t - Tc) @ Rc.T
        r = np.hypot(q[:, 0], q[:, 1])
        for k, (a, b) in zip(rows, ((-0.8, 0.2), (-0.1, 0.8))):
            s = r[(q[:, 2] > a) & (q[:, 2] < b)]
            if len(s) and s.min() < 45:
                rows[k].append(dict(part=name, r_min_mm=round(float(s.min()), 2), r_max_mm=round(float(s.max()), 2)))
    out[cfg] = {k: sorted(v, key=lambda x: x["r_min_mm"])[:10] for k, v in rows.items()}
    print(cfg, json.dumps(out[cfg], indent=0))
Path(__file__).with_name("envelope.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
