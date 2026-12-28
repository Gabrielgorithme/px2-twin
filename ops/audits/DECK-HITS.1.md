# Audit DECK-HITS #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T16:01:00+01:00, branch `run2/DECK-HITS`.

The outer plates hold and I found no blocker, so this passes with four info notes.

- **Geometry:** `OutPlateV2` in the FE is his current CAD. The SHA-256 is the same in the 12-25 and 12-27 records, and every FE node lies within 0.024 mm of the 12-27 export outline.
- **Strip stiffness:** by hand the first mode is about 800 to 900 Hz, against 798 Hz in the model. The give under 100 N at mid-strip is about 2.5 mm by hand, against 2.7 mm (beam) and 2.9 mm (FE).
- **Worst run:** I integrated the first six modes of the 400 gr run again with a separate Newmark scheme. They match within 0.2 %. Re-evaluating the builder's stress fit gives the same 167 MPa peak at the slot's rear end.
- **Front lock:** in all 53 runs the string never gets further forward than x 4.0, and the lock starts at x 6.4. It is not touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The recorded 'at most' for the top strip and the slot's front end (u 0.34 and 0.36) covers the 32 saved bolt runs at 1 % damping. In strength.json the repeat of draw 11 gives 0.35 and 0.38 at 1 %, and the 0.3 % damping set gives up to 0.41 and 0.46. All are far under 0.85, so the verdict does not change."},
    {"severity": "info", "text": "The rear end's 0.38 and 0.61 are for the 32 bolt runs at 1 % assumed damping. The 18 input sets average 0.40, the draw 11 repeat gives 0.62, and 0.3 % damping gives 0.58 average and 0.80 worst. Only the four-way pile-up passes 0.85, at 0.87, and the handoff says so."},
    {"severity": "info", "text": "The handoff says the taps give 'about 1 %' of their stress at cocking's worst spot. The FE fields give 2.6 to 3.6 % there: 4.4 of 168 MPa with the load at x -43, 20 of 567 MPa at x -100. That is about 6 MPa beside cocking's 262 MPa, so cocking's u 0.78 is unaffected."},
    {"severity": "info", "text": "The two FE cases with the string on the plate's outer edge were not solved. The 1.05 hand factor stands in for them, and its torsion estimate (10 MPa shear, 17 MPa von Mises per 100 N) checks out by hand. The handoff discloses it."}
  ],
  "summary": "Checked the plate geometry against the 12-27 CAD export and SHA-256, the strip's frequency and give by hand, the worst run's first six modes with an independent Newmark integration (within 0.2 %), and the string's reach in all 53 runs (x 4.0 at most, front lock from x 6.4).\nThe plates hold: governing u 0.61 at the upper slot's rear end with every shot as the worst run, target 0.85, no shape change needed. Pass with info notes only; no change made to the branch."
}
```
