"""SEAR-MARGIN: room for a rectangular hardened-steel backer (stock HSS flat t x h, faces parallel to today's bar's long
faces, back face on today's seat line) in the x-z plane: distance of each candidate outline to SEAR-CAD s18's
obstacles (plates' outline and holes, pin D coil set, S1 leg sweep, Run 1's environment) and to the sear's three layers
swept from +3 to -49 deg (read-back profiles, CAD-RESYNC-1219). Today's 8-sided bar is the reference row.
    python docs/sear_margin/bar_room.py  -> docs/sear_margin/bar_room.json
Labels: simulated 2D (outlines from CAD read-backs; conservative: every obstacle taken through the bar's whole length).
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
for p in ("docs/sear_cad", "docs/trig_stops", "docs/trigger_hw"):
    sys.path.insert(0, str(ROOT / p))
from shapely.geometry import Polygon  # noqa: E402
import hw_geom as H  # noqa: E402
import flatface_s18 as F18  # noqa: E402

OLD_CAD = np.array([[-206.848, 11.76], [-206.611, 11.633], [-203.349, 10.78], [-201.434, 12.386], [-204.696, 13.24],
                    [-204.933, 13.367], [-205.07, 14.231], [-206.986, 12.624]])   # BackerBar7075 section, CAD place (x, z)
U = np.array([-0.96743641, 0.25311418]); P = np.array([0.25311418, 0.96743641])   # along the long faces / towards the block
P_BACK = -41.042


def rect(t, h, u0):
    pts = [(u0, P_BACK), (u0 + h, P_BACK), (u0 + h, P_BACK + t), (u0, P_BACK + t)]
    return Polygon([tuple(a * U + b * P) for a, b in pts])


def main():
    SC, PS, base, sear0, pre = F18.setup()
    d = json.loads((ROOT / "docs/cad/CAD-RESYNC-1219/sear_cad_profiles_2026-12-20.json").read_text())
    lay = {}
    for k in ("cheek_p", "centre", "cheek_m"):
        o = d["plates"][k]["outline_B"][0]
        lay[k] = Polygon(o["exterior"], o["interiors"]).buffer(0)
    sweeps = {k: [H.place(g, "sear", float(s)) for s in np.arange(3.0, -49.01, -0.5)] for k, g in lay.items()}
    cands = {"today_8sided": Polygon(OLD_CAD)}
    for t, h in ((2.0, 4.0), (2.0, 3.0), (2.0, 5.0)):
        for u0 in np.arange(198.6, 200.01, 0.2):
            cands[f"hss_{t}x{h}_u{u0:.1f}"] = rect(t, h, u0)
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "rows": {}}
    for nm, g in cands.items():
        r = {k: round(float(o.distance(g)), 3) for k, o in base.items()}
        for k, sw in sweeps.items():
            r["sear_" + k] = round(min(float(s.distance(g)) for s in sw), 3)
        r["area_mm2"] = round(g.area, 3)
        out["rows"][nm] = r
        print(nm, r, flush=True)
    (HERE / "bar_room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
