"""SEAR-BACKER: CAD-STALE's trigger-zone envelope re-extracted for this task's saved MidPlateV2 slot.

docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-19.json holds the plate silhouettes seen along y (frame B, clip
x -245..-165, z -60..40). The only CAD change since its read in those parts is Sketch19 of SliderBody_MidPlateV2 (and
its derived mirror): the backer slot, a through hole in the 2.0 mm wall, from the 8-sided slot to the 4.05 x 2.05
rectangle with four r 0.75 reliefs. Every other feature of both plates is unchanged (inventory_diff: only the slot's
plane faces 48 -> 44), the other five parts' files are unchanged (SHA-256 below equal to CAD-STALE's).
So the new file is the 12-19 one with, in the two MidPlateV2 silhouettes, the old slot hole (10.089 mm2) replaced by
the new slot read back from the saved Sketch19 (measured in CAD, docs/sear_backer/geom_check.py SLOT_CAD, Ø1.5 reliefs),
and each source's SHA-256 / mtime taken from the CAD folder now. The old file stays (superseded_by in derived.json).

    python docs/sear_backer/envelope_update.py  -> docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json
Labels: measured in CAD.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon, mapping
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import geom_check as GC  # noqa: E402

PX2 = Path("C:/Users/gabri/OneDrive/PX2")
OLD = REPO / "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-19.json"
NEW = REPO / "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json"
SLOT_C = Point(-204.56, 12.16)


def main() -> dict:
    d = json.loads(OLD.read_text(encoding="utf-8"))
    slot = GC.slot_new()
    report = {}
    for n in d["neighbours"]:
        if "MidPlateV2" not in n["name"]:
            continue
        polys = []
        replaced = 0
        for p in n["silhouette_B_clipped"]:
            ints = []
            for ring in p.get("interiors", []):
                if Polygon(ring).contains(SLOT_C) or Polygon(ring).distance(SLOT_C) < 1.0:
                    replaced += 1
                    continue
                ints.append(ring)
            ext = Polygon(p["exterior"])
            if ext.contains(SLOT_C):
                ints.append([list(map(lambda v: round(v, 4), c)) for c in slot.exterior.coords])
            polys.append({"exterior": p["exterior"], "interiors": ints})
        assert replaced == 1, (n["name"], replaced)
        before = unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0) for q in n["silhouette_B_clipped"]]).area
        n["silhouette_B_clipped"] = polys
        after = unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0) for q in polys]).area
        n["area_in_clip_mm2"] = round(after, 2)
        report[n["name"]] = {"area_before_mm2": round(before, 3), "area_after_mm2": round(after, 3), "delta_mm2": round(after - before, 3)}
    files = []
    for f in d["source"]["files"]:
        p = PX2 / f["cad"]
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        files.append({"cad": f["cad"], "sha256": h,
                      "mtime": dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
                      "basis": ("hashed by SEAR-BACKER after its save (slot re-read from the saved Sketch19)" if h != f["sha256"]
                                else "unchanged since CAD-STALE's read (same SHA-256)")})
    d["source"] = {"what": d["source"]["what"], "read_on": dt.datetime.now().strftime("%Y-%m-%dT%H:%M"), "task": "SEAR-BACKER",
                   "how": "docs/sear_backer/envelope_update.py: CAD-STALE's 12-19 extraction with the MidPlateV2 slot hole "
                          "replaced by the saved Sketch19 slot (the only change in those parts)", "files": files,
                   "previous": "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-19.json"}
    NEW.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    report["sources"] = [(f["cad"], f["basis"][:20]) for f in files]
    print(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    main()
