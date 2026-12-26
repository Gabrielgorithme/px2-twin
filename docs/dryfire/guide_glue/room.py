"""GUIDE-GLUE: GUIDE-HOLD's room.py (carriage swept under the guide, nut) for a guide 0.5 mm deeper. -> room.json

    python -m docs.dryfire.guide_glue.room"""
from docs.dryfire.guide_glue import shapes
from docs.dryfire.guide_glue.branch import REPO
from docs.dryfire.guide_hold import room, shapes as gh

import json

if __name__ == "__main__":
    gh.DEEPER, gh.REPO, room.HERE = shapes.DEEPER, REPO, REPO / "scratch/gg"
    room.main()
    d = json.loads((room.HERE / "room.json").read_text(encoding="utf-8"))
    keep = {k: d[k] for k in ("label", "carriage_under_the_guide", "top_of_the_plates_slot_to_the_new_underside", "nut_when_it_turns", "top_side")}
    keep["walls_in_the_strip"] = {"over the pockets (roof)": round(23.0 - shapes.ROOF, 2), "over them, at a corner relief": round(23.0 - shapes.ROOF - 0.29 * shapes.RC, 2),
                                  "under the rear pocket": round(shapes.z_under(shapes.LUGS["rear"][0]) - shapes.DEEPER - 19.1, 2), "under it, at a corner relief": round(shapes.z_under(shapes.LUGS["rear"][0]) - shapes.DEEPER - 19.1 - 0.29 * shapes.RC, 2)}
    (REPO / "docs/dryfire/guide_glue/room.json").write_text(json.dumps(keep, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(keep["walls_in_the_strip"]))
