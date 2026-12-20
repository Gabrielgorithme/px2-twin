"""SLOT-TBONE: assemble data/cad_snapshots/2026-12-20_SLOT-TBONE.json from this task's CAD read-back files
(docs/slot_tbone/data/, measured in CAD) and the FE table (docs/hss_fatigue/slot_table.json, simulated).

    python docs/slot_tbone/snapshot.py
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
D = REPO / "docs/slot_tbone/data"
J = lambda n: json.loads((D / n).read_text(encoding="utf-8"))  # noqa: E731
inv0, inv1 = J("inv_before.json"), J("inv_after.json")
changed = {k: {"before_sha256": inv0.get(k, [None] * 3)[2], "after_sha256": inv1.get(k, [None] * 3)[2],
               "size": [inv0.get(k, [None])[0], inv1.get(k, [None])[0]]}
           for k in sorted(set(inv0) | set(inv1)) if inv0.get(k, [0, 0, 0])[2] != inv1.get(k, [0, 0, 0])[2]}
cmp_, walls, swing = J("compare.json"), J("walls.json"), J("swing.json")
rb = J("readback_mp.json")
tbl = json.loads((REPO / "docs/hss_fatigue/slot_table.json").read_text(encoding="utf-8"))["cases"]
snap = {
    "task": "SLOT-TBONE", "date": "2026-12-20",
    "label": "measured in CAD (read back from disk after the save); FE rows simulated (CalculiX, h 0.08)",
    "approval": "Gabriel 12-20 ~17:50, 'T-bone slot, judge on average (Recommended)' (run2/lock/7_order_and_later.md)",
    "backup": {"zip": "C:/Users/gabri/OneDrive/PX2/_archive/SLOT-TBONE_before_2026-12-20.zip",
               "zip_sha256": "8023a08e35cd4bb05847aef859e8aaa98fd0763a90c78bd8a3191f19674b364f",
               "holds": ["Components/SliderBody_MidPlateV2.SLDPRT", "Components/MirrorSliderBody_MidPlateV2.SLDPRT",
                         "Assemblies/A. Slider.SLDASM"],
               "run_backup": "C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-20_SLOT-TBONE_run2.zip"},
    "read_before": {"sha256_match_SEAR_BACKER_after": True,
                    "sketch19_corner_dev_vs_SEAR_BACKER_mm_max": 0.0005, "sketch19": "fully defined, 0 rebuild errors"},
    "inventory": {"files_before": len(inv0), "files_after": len(inv1),
                  "identical": sum(1 for k in inv1 if inv0.get(k, [0, 0, 0])[2] == inv1[k][2]), "changed_or_added": changed},
    "edit": "SliderBody_MidPlateV2 Sketch19: rectangle 4.05 x 2.05 unchanged; the four r 0.75 reliefs moved as "
            "slot_poly_tbone (bearing end on the long walls at u1 - 0.75 tangent to the end wall, the front one at "
            "P_BACK + 2.00 as solved; free end on the u0 line at p0 + 0.75 / p1 - 0.75); free-end wall line -> "
            "construction; fully defined (D2 0.573 / D5 3.722 seat corner from pin D, D12 4.05, D19 2.05, D20 14.66 deg, "
            "D21 r 0.75 + 3 equal, D22 2.00 front relief centre from the back wall, tangencies); Cut-Extrude11 unchanged; "
            "MirrorSliderBody_MidPlateV2 (MirrorStock) rebuilt",
    "read_back": cmp_ | {"sketch19_status": "fully defined (swConstrainedStatus 3)", "volume_mm3": [12683.646, 12688.291],
                         "volume_change_mm3": 4.645, "volume_change_expected_exact_mm3": 4.6452,
                         "mirror_slot_hausdorff_vs_parent_mm": 0.0, "mirror_volume_mm3": 12688.291,
                         "whats_wrong": [], "sketch_entities_sketch_frame_mm": rb["segs"]},
    "walls_mm": {"before": {k: round(v[0], 4) for k, v in walls["before"].items()},
                 "after": {k: round(v[0], 4) for k, v in walls["after"].items()}, "rule": ">= 1.0"},
    "flat_in_slot": {"interference_mm3_both_plates": 0.0, "seat_face_gap_mm_max": 0.0003,
                     "front_and_free_end_gap_mm": 0.05, "end_wall_contact_mm": 2.0},
    "swing_deg": swing,
    "fe_408_tbone": tbl.get("tb408_h080"), "fe_408_old_slot": tbl.get("s408_h080"), "fe_600_tbone_cited": tbl.get("tb600_h080"),
}
out = REPO / "data/cad_snapshots/2026-12-20_SLOT-TBONE.json"
out.write_text(json.dumps(snap, indent=1) + "\n", encoding="utf-8", newline="\n")
print(out, len(changed), "changed")
