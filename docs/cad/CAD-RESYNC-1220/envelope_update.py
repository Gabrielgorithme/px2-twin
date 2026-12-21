"""CAD-RESYNC-1220: the trigger-zone envelope re-extracted for SLOT-TBONE's saved MidPlateV2 slot (T-bone reliefs).

SEAR-BACKER's docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json holds the plate silhouettes seen along y (frame B,
clip x -245..-165, z -60..40) with the 4.05 x 2.05 dog-bone slot. The only CAD change since its read in those parts is
SLOT-TBONE's Sketch19 edit of SliderBody_MidPlateV2 (mirror following): the four r 0.75 relief centres moved
(slot_poly_tbone, CAD within 0.0005 mm, data/cad_snapshots/2026-12-20_SLOT-TBONE.json). The other five parts' files are
unchanged (SHA-256 below). So the new file is the 12-20 one with the slot hole of both MidPlateV2 silhouettes replaced
by slot_poly_tbone (docs/hss_fatigue/slot_geom.py); the plates' SHA-256 at this task's read equal SLOT-TBONE's
read-back (b04fe3b2 / 6011308b), which found the saved Sketch19 within 0.0005 mm of slot_poly_tbone. Each source's
SHA-256 / mtime is taken from the CAD folder now. The old file stays (superseded_by in derived.json).

    python docs/cad/CAD-RESYNC-1220/envelope_update.py
        -> docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-21.json, docs/cad/CAD-RESYNC-1220/envelope_check.json
Labels: measured in CAD (slot from the saved sketch, checked on the STEP copy).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "docs" / "hss_fatigue"))
sys.path.insert(0, str(REPO))
import slot_geom as SG  # noqa: E402

PX2 = Path("C:/Users/gabri/OneDrive/PX2")
OLD = REPO / "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json"
NEW = REPO / "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-21.json"
SLOT_C = Point(-204.56, 12.16)


def main() -> dict:
    d = json.loads(OLD.read_text(encoding="utf-8"))
    slot = SG.slot_poly_tbone()
    sw = json.loads((HERE / "sw_export_2026-12-21.json").read_text(encoding="utf-8"))
    report = {"slot_poly_tbone_area_mm2": round(slot.area, 4),
              "plate_sha256_now_vs_SLOT-TBONE": {k: sw[k]["sha256"][:12] for k in ("SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2")},
              "plate_volume_mm3_now": {k: sw[k]["mass_props"].get("volume_mm3") for k in ("SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2")}}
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
                    old_area = Polygon(ring).area
                    continue
                ints.append(ring)
            ext = Polygon(p["exterior"])
            if ext.contains(SLOT_C):
                ints.append([[round(v, 4) for v in c] for c in slot.exterior.coords])
            polys.append({"exterior": p["exterior"], "interiors": ints})
        assert replaced == 1, (n["name"], replaced)
        before = unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0) for q in n["silhouette_B_clipped"]]).area
        n["silhouette_B_clipped"] = polys
        after = unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0) for q in polys]).area
        n["area_in_clip_mm2"] = round(after, 2)
        report[n["name"]] = {"slot_hole_before_mm2": round(old_area, 4), "slot_hole_after_mm2": round(slot.area, 4),
                             "area_before_mm2": round(before, 3), "area_after_mm2": round(after, 3),
                             "delta_mm2": round(after - before, 3)}
    files = []
    for f in d["source"]["files"]:
        p = PX2 / f["cad"]
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        files.append({"cad": f["cad"], "sha256": h,
                      "mtime": dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
                      "basis": ("hashed by CAD-RESYNC-1220 at its read (record 2026-12-21_resync1220; SLOT-TBONE's saved "
                                "T-bone slot, STEP copy sw_export_2026-12-21.json)" if h != f["sha256"]
                                else "unchanged since SEAR-BACKER's / CAD-STALE's read (same SHA-256)")})
    d["source"] = {"what": d["source"]["what"], "read_on": dt.datetime.now().strftime("%Y-%m-%dT%H:%M"),
                   "task": "CAD-RESYNC-1220",
                   "how": "docs/cad/CAD-RESYNC-1220/envelope_update.py: SEAR-BACKER's 12-20 extraction with the MidPlateV2 "
                          "slot hole replaced by SLOT-TBONE's saved T-bone slot (slot_poly_tbone; plate SHA-256 = SLOT-TBONE's "
                          "read-back); the only change in those parts", "files": files,
                   "previous": "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json"}
    NEW.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    report["sources"] = [(f["cad"], f["sha256"][:12], f["basis"][:24]) for f in files]
    (HERE / "envelope_check.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    main()
