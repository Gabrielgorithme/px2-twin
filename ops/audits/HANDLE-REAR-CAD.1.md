# Audit HANDLE-REAR-CAD #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T16:32:56+01:00, branch `run2/HANDLE-REAR-CAD`.

The round 1 blocker is fixed, and I found nothing new that blocks the merge.

- **The fix holds in SolidWorks:** I tested a fresh copy of his saved part. `Plate_T`, `PlateTop_Z`, `Half_W@Boss_Plate` and `Low_Z@Sketch_EndFace` each take ±0.1 and ±0.5 mm with 0 errors. The volume returns to within 0.013 mm³, and the tied sizes follow correctly.
- **Hand check:** thickening the plate by 0.1 mm should add about 18.4 × 21.1 × 0.1 = 38.8 mm³. SolidWorks gives 39.1.
- **All 83 sizes:** I re-ran the builder's script and got the same result. Only the two `MidRim_C` sizes give errors, and round 1 found them failing in the backup part too. The other 12 "FAIL" lines rebuild with 0 errors and only touch the script's 0.05 mm³ return limit.
- **Shape unchanged:** the old and new STEP files match face by face (147 faces). My reader's 16 442 mm³ was an integration error: a mesh of the same STEP gives 16 315, then 16 303 when refined, heading towards SolidWorks' 16 295.
- **Files and assembly:** all nine CAD hashes in the snapshot match his files, and the backup zip tests good. `PX2` rebuilds with 0 errors in Preload; I did not save it or try the other handle positions.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "MidRim_C and MidRim_C_OtherFace on HandleBowPiece still give a rebuild error at any value other than 0.6 (tried +/-0.1 and +/-0.5). Round 1 found the same on the backup part, so it predates this task, and the handoff says so."},
    {"severity": "info", "text": "bow_sizes.py prints 14 FAIL, but 12 of them rebuild with 0 errors and only meet its 0.05 mm3 return limit through a drift carried over the run. The handoff and CHANGE_LOG explain this correctly."},
    {"severity": "info", "text": "The cause of the 15:45 ActivateDoc3 hang is still unknown, as the handoff says. My own opens were without a window, so I did not re-test opening the part in a window."}
  ],
  "summary": "Round 1 blocker fixed: on my own copy of his saved HandleBowPiece (0957e954), Plate_T, PlateTop_Z, Half_W and Low_Z take +/-0.1 and +/-0.5 with 0 errors and return within 0.013 mm3; the 83-size sweep reproduces, with only the two MidRim_C sizes in error, as before the task.\nOld and new STEP are identical face by face (147), all 9 snapshot hashes match his files, the backup zip tests good, and PX2 rebuilds with 0 errors in Preload (not saved). Verdict: pass with info notes."
}
```
