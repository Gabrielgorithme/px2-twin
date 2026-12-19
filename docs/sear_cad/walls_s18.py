"""SEAR-CAD session 18: plate walls of the proposed edits (simulated 2D on the plates read back 12-19).
  - new pin D hole Ø3 at flatface_s18.PIN_D1 in all six slider plates: wall to each plate's outline and to its other
    holes (rule >= 1.0 mm, session 15);
  - backer bar slots in the two plates flanking the sear (SliderBody_MidPlateV2-1, MirrorSliderBody_MidPlateV2-2):
    the backer outline (real rubber profile, flatface_s18.json "blocks"/"pick") grown by 0.05 mm fit; wall to the
    plate's outline and holes (rule >= 1.0 mm);
  - the old stop dowel hole B(-202.50, 14.18) and the old pin D hole against the new block + backer.
    python docs/sear_cad/walls_s18.py  -> docs/sear_cad/walls_s18.json
Labels: geometry simulated (2D) on measured plate outlines (CAD read-back 12-19).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon, box

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flatface_s18 as S  # noqa: E402
import flatface_s17 as F  # noqa: E402
import pind_s15 as P  # noqa: E402


def main():
    J = json.loads((HERE / "flatface_s18.json").read_text())
    pk, blk = J["pick"], J["blocks"][J["pick"]["variant"]]
    SC, PS, base, sear0, pre = S.setup()
    th = math.radians(pk["theta_deg"])
    er, n = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
    r, t = np.array(blk["r"]), np.array(blk["t"])
    front = [np.array(PS) + rr * er for rr in r]
    back = [q + tt * n for q, tt in zip(front, t)]
    bk2 = [q + pk["backer_mm"] * n for q in back]
    block = Polygon([tuple(q) for q in front] + [tuple(q) for q in back[::-1]])
    backer = Polygon([tuple(q) for q in back] + [tuple(q) for q in bk2[::-1]])
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "pin_D_new": list(S.PIN_D1), "plates": {}}
    hole_new = Point(S.PIN_D1).buffer(1.5, 64)
    slot = backer.buffer(0.05, join_style=2)
    for k, pl in P.plates().items():
        outer = Polygon(pl.exterior.coords)
        holes = [Polygon(h.coords) for h in pl.interiors]
        row = {"pinD_hole_to_outline": round(outer.exterior.distance(hole_new), 2),
               "pinD_hole_to_nearest_hole": round(min(hole_new.distance(h) for h in holes), 2)}
        if "MidPlateV2" in k:
            row["backer_slot_to_outline"] = round(outer.exterior.distance(slot), 2)
            row["backer_slot_inside_outline"] = bool(outer.contains(slot))
            row["backer_slot_to_nearest_hole"] = round(min(slot.distance(h) for h in holes), 2)
        out["plates"][k] = row
        print(k, row, flush=True)
    out["old_stop_dowel_hole_vs_block_backer_mm"] = round(Point(P.DOWEL0).buffer(1.5).distance(block.union(backer)), 3)
    out["old_pinD_hole_vs_block_backer_mm"] = round(Point(P.PIN_D0).buffer(1.5).distance(block.union(backer)), 3)
    out["block_area_mm2"] = round(block.area, 2)
    out["backer_area_mm2"] = round(backer.area, 2)
    out["backer_len_mm"] = round(float(np.linalg.norm(back[-1] - back[0])), 2)
    print({k: v for k, v in out.items() if k != "plates"}, flush=True)
    (HERE / "walls_s18.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
