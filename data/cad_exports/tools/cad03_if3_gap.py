"""CAD-03 C3-2 (IF-3): TriggerSpringSupport clearance before and after the +0.2306 mm z move of its locating hole.

Derived from CAD reads already in the repository, no SolidWorks needed:
- the support's side-face outline from the CAD-01 trigger-zone envelope (pre-edit pose, z hole 12.8194),
- the trigger and sear sections from the CAD-02 as-built latch geometry (px2_twin.sims.latch_contact.asbuilt_geometry).
The support is translated by dz = 13.05 - 12.8194 (MidPlateV2 Sketch10 point moved, no rotation: CAD-03 edits snapshot).
The trigger is swept about its pivot from -30 to +30 deg in 0.25 deg steps.

Run from the repository root: python -m data.cad_exports.tools.cad03_if3_gap  (or python data/cad_exports/tools/cad03_if3_gap.py)
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

import make_asbuilt_geometry as M  # noqa: E402
from px2_twin.sims.latch_contact import asbuilt_geometry as g  # noqa: E402


def main():
    parts = g.load_asbuilt()
    env = json.loads((ROOT / "data" / "cad_snapshots" / "2026-11-30_trigger_zone_envelope.json").read_text(encoding="utf-8"))
    nb = next(n for n in env["neighbours"] if n["name"] == "TriggerSpringSupport-1")
    lo = next(l for l in nb["side_faces_B"][0]["loops"] if l["outer"])
    sup0 = Polygon(M._envelope_loop_points(lo))
    dz = 13.05 - 12.8194
    sup1 = affinity.translate(sup0, 0, dz)
    trig = parts["TriggerLeft-1"]
    piv = trig.pivot_B
    sear = parts["Sear-1"]
    out = {"dz_mm": round(dz, 4)}
    sections = {"trigger y0 section": 1.0, "trigger lobe |y|5.0": 5.0, "trigger |y|3.8": 3.8}
    for nm, y in sections.items():
        P = Polygon(trig.section(y).outer.points(1e-5))
        g0, g1 = [], []
        for a in np.arange(-30, 30.01, 0.25):
            Q = affinity.rotate(P, a, origin=tuple(piv))
            g0.append(Q.distance(sup0))
            g1.append(Q.distance(sup1))
        out[nm] = {"before_min": round(min(g0), 4), "after_min": round(min(g1), 4), "after_max": round(max(g1), 4)}
    sp = Polygon(sear.section(3.0).outer.points(1e-5))
    out["sear (saved pose)"] = {"before": round(sp.distance(sup0), 4), "after": round(sp.distance(sup1), 4)}
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
