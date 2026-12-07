"""Quick check of PlateArm GLB angle_deg (50, 60, 75, 85) and PlateSliderV3 notch faces."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from tools.fe.case import normalise  # noqa: E402
from tools.fe.mesh import build_mesh  # noqa: E402

META = json.loads((REPO / "docs" / "fe" / "cocking" / "geom_meta.json").read_text(encoding="utf-8"))
R = np.array(META["carriage"]["R_c2b"])
t = np.array(META["carriage"]["t_c2b"])

for node, y_sign in [("PlateSliderV3#1", 1.0), ("PlateSliderV3_M#1", -1.0)]:
    c = normalise(dict(name="t_ps", geometry={"part": node}, material="7075-T6", h=1.0,
                       fix=[fe.fix(fe.cyl([-19.133, 0, 6.013], [0, 1, 0], 2.49, tol=0.1))]))
    m, _ = build_mesh(c, c["h"], [])
    cen_B = m.bf_centroid
    cen_C = (cen_B[:, [0, 2]] - t) @ R
    in_notch = (cen_C[:, 0] > -4.8) & (cen_C[:, 0] < -0.5) & (cen_C[:, 1] > 16.0) & (cen_C[:, 1] < 22.0) & (np.abs(cen_B[:, 1]) > 8.15) & (np.abs(cen_B[:, 1]) < 9.95)
    print(node, "notch inner-wall faces:", int(in_notch.sum()), "area:", round(float(m.bf_area[in_notch].sum()), 2), flush=True)
    if in_notch.any():
        print("  C bounds:", np.round(cen_C[in_notch].min(0), 2).tolist(), np.round(cen_C[in_notch].max(0), 2).tolist(), flush=True)
        print("  B center:", np.round(cen_B[in_notch].mean(0), 2).tolist(), flush=True)
    on_outer = (cen_C[:, 0] > -4.5) & (cen_C[:, 0] < 1.0) & (cen_C[:, 1] > 16.0) & (cen_C[:, 1] < 22.5) & (np.abs(cen_B[:, 1] - y_sign * 10.0) < 0.05)
    print(node, "notch outer-face faces:", int(on_outer.sum()), "area:", round(float(m.bf_area[on_outer].sum()), 2), flush=True)

for node in ["PlateArm#1", "PlateArm_ M#1"]:
    for ang in [45, 55, 65, 75, 85, 35]:
        try:
            c = normalise(dict(name="t_arm", geometry={"part": node, "angle_deg": ang}, material="6061-T6", h=3.0,
                               fix=[fe.fix(fe.cyl([-229.887, 0, 5.973], [0, 1, 0], 1.52, tol=0.1))]))
            m, _ = build_mesh(c, c["h"], [])
            print(f"{node} angle_deg={ang} -> OK: {len(m.nodes)} nodes, {len(m.tets)} tets", flush=True)
            break
        except Exception as e:
            print(f"{node} angle_deg={ang} -> FAIL: {str(e).splitlines()[0][:80]}", flush=True)
