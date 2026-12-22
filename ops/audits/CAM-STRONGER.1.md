# Audit CAM-STRONGER #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T16:39:45+01:00, branch `run2/CAM-STRONGER`.

The work passes: I found no blocker.

- **Geometry:** I compared the s13 solid with the base STEP myself. It adds 62.17, 1.46, 6.51 and 2.37 mm³, removes nothing and is one body of 6313.04 mm³, which matches the edit steps. His LeftCam and MirrorLeftCam hashes match the recorded ones.
- **Stresses:** I recomputed the peaks from the cached stress fields, searching the whole part. The shot gives 341 MPa today (fine mesh) and 254 MPa on s13 at both densities. The dry fire gives 754 MPa today and 566 MPa on s13.
- **Load:** Ts 1415.75 N matches `shot_load.json` on the `run2/DRYFIRE-REJUDGE` branch, which is not merged into this one.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Queue the SolidWorks edit of LeftCam/MirrorLeftCam to s13. At Ts 1415.75 N (limb E 37) today's cam is at u 1.02 in fatigue in the normal 190 gr shot (simulated, two densities), over the 338 MPa allowable, so it should not be machined as it stands. After the edit, compare the exported STEP with docs/fe/inputs/LeftCam_STRONGER_s13.brep."},
    {"severity": "follow_up", "text": "In that CAD task, run one confirming shot solve on the real SolidWorks export with run_fe_bal.py's split hook load, refined at the hub step and at the pad's run-out by the window tip (1.27, 11.25, -0.52). The R1 round on the pad edge (step 4) was never in the FE, the CAD lobe round will differ from the loft, and the run-out is touchy: s12 read 499-538 MPa at the groove end (1.61, 11.27, -0.6) and s9 read 337 MPa at its run-out after small shape changes."},
    {"severity": "follow_up", "text": "Settle which cord stiffness the cam margin >= 1.3 (#26) is judged at. s13 has 1.32 at EA 222.5, but the handoff gives 1.29 at EA 272 (Ts 1449 N), and DRYFIRE-REJUDGE takes EA 313 as the real cord's stiff end. Extrapolating its Ts trend gives about 1475 N and a margin near 1.27 (auditor's hand estimate). u stays under 0.85 in every case."},
    {"severity": "info", "text": "The 1415.75 N shot load comes from docs/dryfire/rejudge/shot_load.json on run2/DRYFIRE-REJUDGE (commit 06f897a5), not merged into this branch. I read it there: 1415.749 N at E 37, EA 222.5. If that audit changes it, u scales linearly."},
    {"severity": "info", "text": "The handoff's string gap of 1.032 mm cites clear_fe1212_*.json, but those files read 1.074 mm for both today and s7. The 1.032 is CAM-FLOOR's established value. Both are over the 1.0 mm guideline and the new metal does not touch the corner that sets it."},
    {"severity": "info", "text": "Dry fire still yields the cam in the linear solve: u 1.23 on s13 against 1.64 today, one density, at 3005 N. The handoff reports it plainly as not met; the load case is with Gabriel."}
  ],
  "summary": "Checked independently: s13 minus the base STEP (four added volumes match the edit steps, nothing removed), his CAD hashes, whole-part peaks recomputed from the cached stress fields (shot 341 -> 254 MPa, dry fire 754 -> 566 MPa), the 1415.75 N load at its source, margin 338/(254 x 1.0084) = 1.32, and that no protected file changed.\nThe acceptance lines are met and no recorded fact is materially wrong: PASS-WITH-NOTES, no commit made by me."
}
```
