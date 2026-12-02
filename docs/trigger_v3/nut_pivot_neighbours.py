"""TRIG-14: does the trigger or the sear reach TriggerSpringSupport-1 over their travel (task line SUP 06:55 (4),
re-read after CAD-03, SUP 14:15 (2))?

Support outline: CAD-01 trigger-zone envelope (data/cad_snapshots/2026-11-30_trigger_zone_envelope.json,
neighbours "TriggerSpringSupport-1", y -5.5 face, exact lines and arcs; merged), translated by +0.2306 mm in z: the
CAD-03 move of the support (data/cad_snapshots/2026-12-01_CAD-03_edits.json on origin/task/CAD-03, not merged when
this was run: support_transform_T_mm 12.8194 -> 13.05). Its y band is +-5.5: it spans every y of the trigger halves
(+-5.25), the as-built sear (+-5.25) and the v3 sear plates (centre +-3.45, cheeks |y| 3.55..5.30), so the plan-view
distance is the distance.

Sweep: trigger -30..+30 deg and sear -45..+2 deg (the latch sim's sear limits), sim angles, 0.25 deg steps; each part
alone about its own pivot from the design's outline. Prints the least distance and the angle where it occurs.

    python docs/trigger_v3/nut_pivot_neighbours.py <out.json>
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
DZ_CAD03 = 13.05 - 12.8194


def support(dz=DZ_CAD03):
    from make_asbuilt_geometry import _envelope_loop_points
    env = json.loads((ROOT / "data/cad_snapshots/2026-11-30_trigger_zone_envelope.json").read_text(encoding="utf-8"))
    nb = next(n for n in env["neighbours"] if n["name"] == "TriggerSpringSupport-1")
    lo = next(lo for lo in nb["side_faces_B"][0]["loops"] if lo["outer"])
    pts = np.asarray(_envelope_loop_points(lo), float) + [0.0, dz]
    return Polygon(pts)


def main(out):
    import nut_pivot_cases as C
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact.sim import _place_b, _resolve_latch_geometry
    sup0, sup = support(0.0), support()
    res = {"support": {"source": "envelope neighbours TriggerSpringSupport-1, y -5.5 face", "dz_CAD03_mm": round(DZ_CAD03, 4),
                       "bbox_after": [round(v, 4) for v in sup.bounds]}, "rows": []}
    for dsg in ("asbuilt16", "v3a16", "v3b16", "v3c17", "legacy17"):
        d = C.build(dsg, None, 0.15, 1.0)
        sp, tp, nr, sr, tr = _resolve_latch_geometry(d, load_snapshot())
        for part, piv, poly, rng in (("trigger", tp, tr, np.arange(-30.0, 30.0001, 0.25)),
                                     ("sear", sp, sr, np.arange(-45.0, 2.0001, 0.25))):
            for lbl, s in (("CAD-03 (support +0.2306 z)", sup), ("before CAD-03", sup0)):
                dist = [(float(Polygon(_place_b(piv, poly, a)).buffer(0).distance(s)), float(a)) for a in rng]
                dm, am = min(dist)
                d0 = float(Polygon(_place_b(piv, poly, 0.0)).buffer(0).distance(s))
                res["rows"].append({"design": dsg, "part": part, "support": lbl, "least_mm": round(dm, 4), "at_deg": am,
                                    "at_0_mm": round(d0, 4), "range_deg": [float(rng[0]), float(rng[-1])]})
                print(dsg, part, lbl, f"least {dm:.4f} at {am:+.2f} deg; at 0 deg {d0:.4f}", flush=True)
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
