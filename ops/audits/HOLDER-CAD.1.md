# Audit HOLDER-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-26T15:07:43+01:00, branch `run2/HOLDER-CAD`.

The task passes. I found no blockers, and two points need follow-up.

**CAD, read live in SolidWorks**
- All seven file hashes match the change log, and the backup zip holds the "before" versions.
- `A. Riser` rebuilds with 0 errors in Load and Preload. I did not rebuild `PX2`; its 0 errors come from the builder's record.
- Both holders are fully constrained, and all six hole axes sit on the riser's.
- The holder weighs 34.99 g. The exported STEP has the same volume as the saved part (12958 mm³), and its hash is the one used in the governing solve.
- The `AssemblyNote` property asks for 12.9 screws with threadlocker, and the order list says the same.

**Dry-fire result**
- The forces along the limb balance: pin 2726 N, friction 582 N and screws 613 N add up to 3921 N, against 3920 N applied.
- The average pressure in the pin hole is about 77 MPa by hand, so a 235 MPa peak at its edge is plausible.
- The two meshes give 225 and 235 MPa, which is within 5 %.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Rear limb holder M4x8 screws (K22, AssemblyNote): neither the order list nor the note gives a tightening torque, only 'tighten', while every result assumes 3500 N preload per screw. Add a torque (with threadlocker, friction range stated) to K22 and the AssemblyNote, because the joint friction and the screw and riser-thread stresses depend on it."},
    {"severity": "follow_up", "text": "Riser first thread edge at the rear M4 of the rear limb holder: 484 MPa, u 1.05 on 460 in a dry fire, and 444 MPa, u 0.97 in a normal shot (one density), in a model with bonded threads. HOLDER-SLIP, HOLDER-SHARE and HOLDER-CAD all left it unjudged as a model edge. Judge it once with a real countersink or unbonded first thread, static and 25 000 cycles, since the riser is the costly part and this spot is loaded every shot."},
    {"severity": "info", "text": "u 0.85 holds at the loosest H7/m6 fit (0.009 mm on the diameter). With twice that play the fine mesh gives 238 MPa, u 0.86: slightly over the 0.85 target, still no yield. The handoff states both."},
    {"severity": "info", "text": "The limb room at x1.5 and x1.8 load uses the frozen 11-29 build and assumed ringing factors, as the handoff says; the smallest front-end gap of 2.84 mm is far above the 0.5 mm park limit."},
    {"severity": "info", "text": "patch_audit on RiserStock reports one of 38 features that could not be compared and was not identified. The riser volume change (-313 mm3 for the larger hole) and the hole axes read as intended. PX2's 0 rebuild errors are taken from the builder's record; only A. Riser was rebuilt in this audit."}
  ],
  "summary": "Read the saved CAD live (hashes, backup, A. Riser 0 errors in both configurations, six hole axes aligned, 34.99 g, 12.9 note), matched the STEP volume and hash to the governing solve, and checked the results file.\nDry-fire forces balance by hand (3921 against 3920 N) and 225/235 MPa converge within 5 %, u 0.85: pass, with two follow-ups (screw torque, riser first thread edge)."
}
```
