# Audit SMALL-EDITS-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T11:23:52+01:00, branch `run2/SMALL-EDITS-CAD`.

The work holds: every change is in the CAD and my own SolidWorks check of the whole bow agrees with the handoff. One older issue deserves follow-up. The lever's mid arms now just touch the trigger at the rear stop, where the established fact says 0.525 mm clear.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Lever mid arms against the trigger halves at the rear stop, same before and after this task: docs/established/CAD-GAB2C.md says 0.525 mm clear, but today's CAD shapes give about zero. My recomputation from the builder's old and new triangles, with the rear pin at x -183.52: a contact sliver about 0.05 mm deep near x -210.4, z -41.7. The gap is 0.05 mm at -183.48, 0.23 mm at -183.40 and 1.14 mm at -183.00. The mid arm moves rearward there at about 2.2 mm per mm of carriage travel, so any travel past the stop (play, wear, lever pulled hard) pushes the trigger tip rearward, the pull direction, just as the nut latches. Action: read the distance back in SolidWorks at the rear stop with the trigger at its real rest angle, find what changed since 12-05, give the mid arm's trigger pocket back about 0.5 mm, and supersede the CAD-GAB2C fact."},
    {"severity": "info", "text": "swing.py holds the nut and trigger at rest. Their own swing against the sear and stop screw rests on SMALL-PARTS' earlier check, as the script says. The crank ring's -3.5 mm rows against the handle woods and bones in swing.json come from the handle being drawn down, not folded, and are not a clash in use."},
    {"severity": "info", "text": "The swing ran on the rehearsal copy's shapes, not the saved files. This is acceptable: the saved files match in volume, and the folded gaps I read on them agree."},
    {"severity": "info", "text": "SHOPPING_LIST.md lines 156 and 165 still mention the sear plates from his own steel (P35) and the P18 pin, both now out. The new section at the top is correct."},
    {"severity": "info", "text": "The snap-back over-yield at the crank holes (LEVER-RING: u 1.70 arm, 1.91 mid arm, elastic) is reduced by this change, not cured. This handoff does not repeat it; it stays recorded in LEVER-RING's handoff."}
  ],
  "summary": "Verified: the 23 changed and 2 new files match the recorded SHA-256, the other 218 are unchanged, NutV2 is still 9614f194, and the backup zip tests good and holds the old files. PX2 opened in SolidWorks and closed unsaved: 0 errors in Preload and Load; magnet gap 2.40 / 2.39, sear to block 0.437, roller 0.20, stop screw to nut 8.42 and to sear 3.35 mm, and three M3x8 socket heads all match. The final sear solve reads u 0.765 at most, under 0.85.\nVerdict: pass. The edit scripts' changed checks are not weakened, and the only engineering point is the mid arm to trigger contact at the rear stop, which was there before this task."
}
```
