"""CAD-RESYNC-MOUNT: how far forward an ordinary shot's string comes over the bolt guide on today's model.

BOLTGUIDE-WALLS' path method (docs/cad/BOLTGUIDE-WALLS/height.py: the twin's own string path, p2_sized, EA 222.5 kN) over
the whole ring-down for four bolts, and the gap to today's guide mesh (guide_real.MESH_SET). The path has no guide in its
way: a gap below 0 is overlap, not a force. Whether it touches and how hard is task STRING-FRONT. Writes string_front.json.

    python docs/cad/CAD-RESYNC-MOUNT/string_front.py
"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
BUILD, EA_KN, BOLTS = "p2_sized", 222.5, (154, 190, 250, 400)
Z_DRAWN, D_DRAWN = 25.389, 3.0  # the string as his CAD sketch has it
Y_MAX = 6.0


def main() -> None:
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.sims.bolt import design, guide_real
    from px2_twin.twin import service as svc
    from px2_twin.twin.string_spec import string_spec

    d_real = string_spec()["runs"]["string_primary"]["d_mm"]
    gc = guide_real.RealClearance(guide_real.load())

    @lru_cache(maxsize=None)
    def need(ix: int, iy: int, d: float) -> float:
        design.STRING_R = d / 2  # z_needed reads the module's radius
        return gc.z_needed(ix * 0.05, iy * 0.1)

    def gaps(p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        k = [(int(round(x / 0.05)), int(round(abs(y) / 0.1))) for x, y in p[:, :2]]
        return (p[:, 2] - np.array([need(*i, d_real) for i in k]), Z_DRAWN - np.array([need(*i, D_DRAWN) for i in k]))

    svc.SERVICE.warm(BUILD)
    c, out = TestClient(app), {}
    for gr in BOLTS:
        r = c.post("/api/twin/timeline", json={"build": BUILD, "ea_kN": EA_KN, "ringdown": True, "n": None,
                                               "include_shapes": True, "bolt_gr": gr})
        r.raise_for_status()
        rows = []
        for s in r.json()["samples"]:
            if s["phase"] not in ("launch", "after_shot"):
                continue
            pts = []
            for sid, sh in (s.get("shapes") or {}).items():
                p = np.asarray(sh.get("points_B") or [], float)
                if "primary" not in sid or len(p) < 2:
                    continue
                pts += [a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / 0.25)))[:, None]
                        for a, b in zip(p[:-1], p[1:])]
            d = np.vstack(pts)
            d = d[np.abs(d[:, 1]) <= Y_MAX]
            if not len(d):
                continue
            g_sim, g_drawn = gaps(d)
            i = int(d[:, 0].argmax())
            assert s["coord_unit"] == "s"
            rows.append((s["coord_value"] * 1e3, *d[i], g_sim.min(), g_drawn.min()))
        a = np.array(rows, float)
        far = int(a[:, 1].argmax())
        x = a[:, 1]
        first = next(i for i in range(1, len(x) - 1) if x[i] > -60 and x[i] >= x[i - 1] and x[i] > x[i + 1])
        fin = lambda v: None if math.isinf(v) else round(float(v), 3)  # noqa: E731
        out[f"{gr}_gr"] = {"farthest_x": round(float(x[far]), 2), "at_ms": round(float(a[far, 0]), 1),
                           "string_centre_z_there": round(float(a[far, 3]), 3),
                           "first_swing_x": round(float(x[first]), 2), "first_swing_ms": round(float(a[first, 0]), 1),
                           "swings_onto_the_round": int(((x[1:] > guide_real.FOOT_X[0]) & (x[:-1] <= guide_real.FOOT_X[0])).sum()),
                           "gap_simulated_height_real_string": fin(a[:, 4].min()),
                           "gap_simulated_height_real_string_at_farthest": fin(a[far, 4]),
                           "gap_drawn_string": fin(a[:, 5].min()), "gap_drawn_string_at_farthest": fin(a[far, 5]),
                           "samples": len(a), "until_ms": round(float(a[-1, 0]), 1)}
        print(gr, out[f"{gr}_gr"], flush=True)
    doc = {"label": "simulated string path, no guide in its way; a gap below 0 is overlap", "build": BUILD, "ea_kN": EA_KN,
           "mesh": guide_real.MESH_SET, "slope_foot_round_x": guide_real.FOOT_X, "real_string_d_mm": d_real,
           "drawn_string": {"d_mm": D_DRAWN, "centre_z": Z_DRAWN}, "bolts": out}
    Path(__file__).with_name("string_front.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
