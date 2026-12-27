# Audit LEVER-RING #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T00:04:50+01:00, branch `run2/LEVER-RING`.

The round 1 blockers are both fixed, and the diff since then opens no new defect. I didn't open SolidWorks. The edit scripts have still never run there, and the handoff says so.

- **Punch hole:** I rebuilt the new arm from `lever_geo.py`. The Ø1.5 hole wall is 7.772 mm², from z -6.351 to -8. The corrected check in `arms_edit.py` also gives 7.772. The Ø3 bore is 55.135 mm², matching 5.85 mm of length, and the total volume is 15459.5 mm³ against 15459.07 ± 0.3 expected on the CAD's own number.
- **Rear screw:** I put both screw hole positions through the recorded placement of the right mid arm.
  - The old hole is 0.0002 mm from `M3x8-1`, so the script names the right screw. The new hole is 5.73 mm away, as designed.
  - The loop check now allows the pin and that one screw to move. The final check compares the screw with the new hole's axis, plus its height and direction, so it holds whether the screw moves on opening or on a rebuild.
  - The front screw is still not allowed to move.
- **Scope:** the branch adds only `docs/cad/LEVER-RING/` and the handoff. No protected file or test is touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "data/cad_sync/reference.json still holds the 2026-12-05 place of the front tie screw (A. Arm-1/M3x8-2), 2.15 mm off its hole. The reads of 12-12 to 12-25 have it on the hole's axis, so the live CAD is right and asm_edit.py is not affected; only that reference row is old."},
    {"severity": "info", "text": "The five edit scripts have never run in SolidWorks (stated in the handoff). This round's checks were made on the lever_geo.py solid and the recorded transforms, so the rehearsal on copies in SMALL-EDITS-CAD is the first real run."}
  ],
  "summary": "Round 2: both blockers are fixed. Rebuilding the lever_geo solid gives a punch hole wall of 7.772 mm2, equal to the corrected check, and a 3 mm bore of 55.135 mm2.\nRecorded transforms put M3x8-1 0.0002 mm from the old hole and 5.73 mm from the new one; the loop and final checks no longer contradict each other in either opening state. No new defect in the diff: pass."
}
```
