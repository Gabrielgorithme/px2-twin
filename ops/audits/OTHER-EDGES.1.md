# Audit OTHER-EDGES #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T16:19:21+01:00, branch `run2/OTHER-EDGES`.

I checked the branch against the current CAD, the cached solves and the acceptance lines, and found no blockers. The changes behave as the handoff says.

- **Shapes:** I compared each old and new STEP by boolean. Only the stated spots change:

| Part | Change |
|---|---|
| Carriage plates | −0.396 mm³ each |
| Front spacer | +0.371 mm³ |
| Each trigger half | +13.08 mm³ and −1.84 mm³ |

- **CAD match:** the plate and spacer files in OneDrive have the same hashes as SMALL-EDITS-CAD's list. That task changed only the trigger halves' pin holes, away from these edits.
- **Operations:** the trigger's 45° bevel already exists on the outer side of both halves, 0.5 deep, so the added edges reuse that pass. The other three edges follow an outline pass the part already has.
- **Strength:** I re-read the peaks from the raw CalculiX files. The right plate goes from 285.8 to 285.7 MPa (283.3 on the coarse mesh), and the left from 232.1 to 230.6 MPa. Reactions balance the applied load, and the solved mesh has the R3.0 rounds: its nodes sit 0.246 and 0.049 mm from the old corners, against 0.245 and 0.045 expected.
- **Clearance:** the stow swing at a five times finer step gives 0.512 mm today and 0.395 mm after, as recorded.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The trigger STEPs are cut from the 12-27 export, before SMALL-EDITS-CAD opened the release block's pin holes from 1.0 to 1.1 mm. His files are now 3394.84 / 3284.10 mm3, not 3395.10 / 3284.30. OTHER-EDGES-CAD should expect the 1.0 / 1.1 hole difference against the STEPs and compare the +11.23 mm3 change, as the handoff already says for the tip."},
    {"severity": "info", "text": "The final R3.0 solve keys (9e27d7fd86f7c7d4, 60edd08628e937ee, df7fb407c0aeee3b) are recorded only as constants in plate_same_points.py. plate_ckpt.json holds only an R5 solve, and plate_fe.json, which plate_fe.py says it writes, is not in the branch. The cached solves exist and reproduce the recorded peaks."},
    {"severity": "info", "text": "The left plate was solved on PLATE-CORNER-FILLET's r 0.75 shape with the rounds cut in (960.20 mm3), not on PlateSliderV3_soft.step (959.56 mm3). It is the same basis as today's 232.1 MPa row, so the comparison holds."}
  ],
  "summary": "Verified by boolean old/new comparison of all five STEPs, CAD hashes, a re-read of the raw CalculiX fields (right 285.8 -> 285.7 MPa, coarse 283.3; left 232.1 -> 230.6), load balance, and a finer stow swing (0.512 -> 0.395 mm).\nThe trigger's existing 0.5 x 45 bevel is on the outer side of both halves, so no operation is added; strength and function stay as today. Pass, with info notes only."
}
```
