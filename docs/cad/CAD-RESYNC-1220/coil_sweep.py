"""CAD-RESYNC-1220 (spec, coordinator note 12-20 ~11:45): the sear-spring coil to the trigger sweep, re-measured on this
task's read, with the coil where SEAR-BACKER put it and the trigger's real y extent.

- y extents (mesh set px2_2026-12-21, frame B): coil y -0.525..5.075 (0.3 mm along pin D since SEAR-BACKER), triggers
  -5.25..0 and 0..5.25: the coil lies wholly inside the trigger's y band, so the in-plane (x, z) distance is the real one.
- seated (SEAR-CAD spring_s18 model, unchanged): the OD 7 coil on the Ø3 pin D pushed to the pin along 258.4 deg (axis
  0.6 mm off the pin), against pind_s15.env()'s trigger sweep (today's environment files): the governing reading.
- as drawn: the coil vertices of SearSpring#1 in the mesh set (within 4.6 mm of the pin D axis), convex hull in (x, z),
  against the same sweep. The CAD draws the coil concentric with the pin; the 0.6 mm radial play is not drawn.

    python docs/cad/CAD-RESYNC-1220/coil_sweep.py -> docs/cad/CAD-RESYNC-1220/coil_sweep.json
Labels: simulated 2D (sweep and seated coil); measured (as-drawn coil from the CAD mesh).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in ("docs/sear_cad", "docs/trig_stops", "docs/trigger_hw", "docs/sear_chk", "docs/trig_stops2", "."):
    sys.path.insert(0, str(ROOT / p))

import numpy as np  # noqa: E402
from shapely.geometry import MultiPoint, Point  # noqa: E402

import pind_s15 as P  # noqa: E402
import spring_s18 as S  # noqa: E402
from tools.fe import twin  # noqa: E402

MESH = "px2_2026-12-21"
PIN_D = (-210.50, 12.25)


def main():
    E, _ = P.env()
    seated = Point(S.axis(PIN_D)).buffer((S.SP["D"] + S.SP["d"]) / 2, 64)
    V = np.asarray(twin.part_mesh("SearSpring#1", MESH, merged=True).vertices)
    r = np.hypot(V[:, 0] - PIN_D[0], V[:, 2] - PIN_D[1])
    coil = V[r <= 4.6]
    hull = MultiPoint([(x, z) for x, _, z in coil]).convex_hull
    boxes = {x["node"]: x["bbox_B"] for x in json.loads((ROOT / "data/meshes" / MESH / "parts.json").read_text())["parts"]}
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "rule_mm": 0.2, "mesh_set": MESH,
           "y_extent_B": {"coil": [round(float(coil[:, 1].min()), 3), round(float(coil[:, 1].max()), 3)],
                          "TriggerLeft#1": [boxes["TriggerLeft#1"][0][1], boxes["TriggerLeft#1"][1][1]],
                          "TriggerRight#1": [boxes["TriggerRight#1"][0][1], boxes["TriggerRight#1"][1][1]]},
           "seated_model": {"coil_axis_B": [round(v, 3) for v in S.axis(PIN_D)],
                            "to_trigger_sweep_mm": round(seated.distance(E["trigger_sweep"]), 4)},
           "as_drawn": {"coil_centre_B": [round(hull.centroid.x, 3), round(hull.centroid.y, 3)],
                        "coil_outer_r_mm": round(float(r[r <= 4.6].max()), 3),
                        "to_trigger_sweep_mm": round(hull.distance(E["trigger_sweep"]), 4)},
           "earlier": {"SEAR-CAD 12-19 (seated)": 0.235, "SEAR-MARGIN 12-20 (seated, today's environment files)": 0.172}}
    (HERE / "coil_sweep.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
