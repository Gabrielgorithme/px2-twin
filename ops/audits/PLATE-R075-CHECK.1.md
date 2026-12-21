# Audit PLATE-R075-CHECK #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T17:40:22+01:00, branch `run2/PLATE-R075-CHECK`.

I found no blockers. I checked everything without SolidWorks, so I didn't use Winder's.

- **CAD hashes:** I hashed both plate files in OneDrive myself. They match the before and after hashes in `docs/mfg/PLATE-R075-CHECK_corners.json` (2ea9d6a4… for PlateSliderV3_M, d0f6faed… for PlateSliderV3). The volumes, 913.0306 and 959.9656 mm³, match PLATE-FIX's 12-15 CAD read, so the corner that was rated is the one in his current CAD. Nothing was edited, so there are no rebuild errors, mates or backup to check.
- **Corner geometry:** I recomputed the three edges from their recorded end points. The straight edges come to 0.690 and 2.881 mm. The curved one comes to 3.934 mm on R3 (a 3.658 mm chord over 75.1°). The kink between the two head walls is 14.9°, and each line is square to its wall's normal. The chain matches PLATE-FIX decision 6, the head pocket floor 4.2 mm deep, and MARGIN-SWEEP's "window corner r0.75" row, which cites PLATE-FIX. So the table covers every corner either study rates. The other corners PLATE-FIX rates (OutPlateV2 R1.5, the riser) are on other parts or don't depend on the cutter.
- **Stresses:** at E40 the converged peaks in `docs/fe/platefix/corners.json` are 347.64 MPa with r 0.75 (fine mesh, +0.8 %) and 397.41 MPa with r 0.5 (+2.6 %). Scaled by 37/40 these give 321.6 and 367.6 MPa. Against ledger #24 in `0_rules_and_sources.md` (7075-T6 yield 460 MPa, fatigue 338 MPa at 25 000 cycles), the ratios are 0.951 fatigue and 0.699 yield with r 0.75, and 1.09 with r 0.5. The E40 ratio is 1.03, the estimate at the twin's 371.7 N is 291 MPa (ratio 0.86), and the left plate estimate is 0.62. All of these match the handoff and are labelled correctly.
- **Machining note:** the "Machinable internal corners" line the note cites exists in `run2/lock/6_solidworks.md`. The branch touches nothing under `run2/`, `ops/` or `docs/established/`, and no test was changed.

The corner's fatigue ratio of 0.951 is over the 0.85 design target but under the fail line of 1.0. The builder reports this honestly and correctly leaves the fix to Gabriel, since the task was read-only and r 0.75 is already his largest cutter.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "PlateSliderV3_M window corner (lane face to head wall chain) is at fatigue u 0.951 with r 0.75 at E37 against 338 MPa (ledger #24): over the 0.85 design target, and r 0.75 is already his largest cutter, so the cutter can't fix it. Queue a geometry study (e.g. a thicker lane at the window, or a machinable 3D blend cut with the r 0.75 mill) and ask Gabriel before any CAD change (lock: 'A short margin is fixed with geometry first'; a new plate CAD change is his)."},
    {"severity": "info", "text": "Left plate PlateSliderV3 rated only by estimate (u about 0.62, FE-COCK 0.65 x ratio), not solved; same cutter note covers it. Should the right plate's geometry change, the left needs its own check because it is not a mirror (tapped M2.5)."},
    {"severity": "info", "text": "docs/audit_next_run/material_7075.md row 49 calls the 321.6 MPa 'max principal'; corners.json and this handoff say peak von Mises. The handoff is right per the source file; the material_7075 label is the inconsistent one."},
    {"severity": "info", "text": "Corner coordinates in PLATE-R075-CHECK_corners.json are in each SLDPRT's part frame (declared in the file), not frame B. Acceptable for a CAD read-back; use the transform before mapping them onto FE frame-B points."}
  ],
  "summary": "Checked the CAD hashes myself (both match before/after), recomputed the chain lengths and kink angle from the JSON end points, matched the volumes to PLATE-FIX's CAD read, and recomputed 321.6/367.6 MPa and u 0.951/0.699/1.09 from corners.json and ledger #24. Acceptance met. PASS-WITH-NOTES: the 0.951 vs 0.85 target needs a geometry follow-up for Gabriel."
}
```
