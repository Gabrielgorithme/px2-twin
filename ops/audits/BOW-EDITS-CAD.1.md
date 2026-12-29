# Audit BOW-EDITS-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T22:15:40+01:00, branch `run2/BOW-EDITS-CAD`.

The edits are correctly in his CAD and nothing I found blocks the merge. SolidWorks was released to w3-35 with my documents closed.

- **Files:** all 25 changed or new files, the 6 archived ones and `NutV2` match their recorded hashes. The backup zip tests good and holds the old versions.
- **SolidWorks:** eight of the edited parts and PX2 (Preload) open with no rebuild errors. The only messages are rebuild and equation warnings, and I found the same equation warning in the pre-task copy of the middle plate.
- **Lever and trigger:** I re-ran `tools.trigger_room` on the saved CAD's triangles. It gives 2.49 / 1.94 / 1.27 mm and prints `ok`.
- **Clamp in a dry fire:** I recomputed the 304 MPa from the solver's fields and it holds away from the pressed patch. The border of that patch still reaches 483 to 539 MPa, which matches the dent Gabriel accepted.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "px2_twin/effort/rows.json, geometry.json and rows_hand.json still describe the removed axle caps, the old axle number (1696 MPa instead of 1652) and the lever pivot as '3x33 Dowel'. CAD-RESYNC-BOW must replace the cap rows with a solid-clamp row, otherwise the twin judges parts that no longer exist and leaves out the clamp that carries the load."},
    {"severity": "info", "text": "The clamp fact '304 MPa, u 0.66' is true only away from the pressed patch. I recomputed it from the cached field: 304 MPa over all corner nodes pressed under 100 MPa. On the border between the bore wall and the R0.5 (z -9.0) the same solve gives 483 MPa at a tension-leading node with no plastic strain, and up to 539 MPa on the patch. The handoff describes the over-yield metal beside the patch as compression only. This matches the rim AXLE-CAP-FLUSH already recorded (417 / 494 MPa) and the dent Gabriel accepted, so no choice changes."},
    {"severity": "info", "text": "The block 'corner_read_apart_from_the_pressed_patch' in clamp_fe.json is not written by the committed clamp_fe.py, so the 304 / 485 / 603 MPa split cannot be regenerated from the script. The bore wall's highest plastic strain in the dry fire is 6.4 % near the bore's mouth (the study had 5.5 % on its finer mesh); the handoff quotes only the 2.7 % at the hole's end."},
    {"severity": "info", "text": "arm_fe.json is one density with u 0.74 to 0.83 away from the hole edge at the 2708 N snap-back. That load is an upper bound, and BODY-PINS solved the similar arm at two densities, so it is acceptable as labelled."},
    {"severity": "info", "text": "PlateArm, PlateMidarmV2, the middle plate and the outer plate were edit-tested on one or two named dimensions instead of three. Their added dimensions are named and round, no errors came up, and the 'no' marks on the two arms come from older sketches that are not fully defined."},
    {"severity": "info", "text": "The handoff does not state the 'every screw reachable' part of the whole-bow check. This task only removed screws and moved the trigger's lower M3x4 by 0.25 mm."}
  ],
  "summary": "Verified: hashes of all 25 changed or new files, 6 archived files and NutV2; backup zip good with the old versions; 8 edited parts and PX2 (Preload) opened in SolidWorks with no errors, only warnings; trigger_room re-run on the saved CAD's triangles (2.49 / 1.94 / 1.27 mm, ok); swing.json, screw counts and assembly and stringing sheets read; 304 MPa recomputed from the solver's field.\nVerdict: pass with notes. The approved edits are in his CAD, and the drawn clamp behaves like the audited study."
}
```
