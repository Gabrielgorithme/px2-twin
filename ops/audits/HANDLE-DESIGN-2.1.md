# Audit HANDLE-DESIGN-2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T15:48:51+01:00, branch `run2/HANDLE-DESIGN-2`.

The rework clears both blockers from round 1, and I found no new C1 defect in the diff. The branch is unchanged and clean, and no protected file is touched.

- **Inside corners:** my own scan of `option2.glb`, plus slices through the bone, bolt and core, found no sharp upright inside corner. The bones' rear groove, the bolt's waist and the core's bolt room are now R3.
- **Hub into base plate:** no sharp hollow edge is left there. The radii in the build log (R2.5 shrinking to R0.8) match `DESIGN.md`.
- **Clearance:** I swung the left bone's hub-side points past the base every 10 degrees. The smallest gap was 0.12 mm, with no contact.
- **Strength:** the solved base, hub and lock bodies have the same volume, and the same centre where I compared it, as the final ones. That covers the 25 252 mm³ bone and the 23 085 mm³ base.
- **Hand checks:** 272 MPa over 460 gives u 0.59. Scaled to cocking (23.6 / 55.4, against 338 MPa) it gives 0.34, as recorded. The masses match the volumes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "When option 2 goes to CAD: the bones pass the R0.8 round between hub and base plate with only about 0.12 mm of air near the folded end (my check on the export, every 10 degrees; 0.2 mm elsewhere). His mill holds 0.03 to 0.05 mm and the pin has play, so break the inner edge of the bones' tail or open the side gap a little, or the bones may rub on that round."},
    {"severity": "info", "text": "The lock solves use a bone with the R3 edge also rounded along the wood seam, 40 mm from the lock. This is disclosed, and the solved bone has the same volume as the final one (25252 mm3), so it does not affect the lock stresses."},
    {"severity": "info", "text": "corners.py gives no radii for the right-hand bone, wood and pad because the mirrored bodies lose their cylinder faces in the STEP. Their sharp-edge check does run, and they mirror the left parts."}
  ],
  "summary": "Checked both round 1 blockers with my own scan of the exported GLB (no sharp upright inside corner, hub-to-plate edges rounded), a swing clearance check, and a comparison of the solved bodies with the final ones; DESIGN.md radii match the export.\nStress, cocking and mass figures agree with the solve logs and hand checks (272 MPa, u 0.59): PASS-WITH-NOTES."
}
```
