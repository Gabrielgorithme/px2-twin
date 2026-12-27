# Audit HANDLE-CAD-BODY #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T16:08:52+01:00, branch `run2/HANDLE-CAD-BODY`.

The three parts pass the audit. I found no blocker, only two follow-ups for later handle tasks. I saved nothing in SolidWorks, and the branch is unchanged.

- **Files:** all 7 changed CAD files match their recorded SHA-256. The backup zip is intact and holds the "before" files. No other part or assembly in the backup has changed.
- **Parts:** HandleStock, HandleLeft, HandleRight and HandleMiddle each have 1 body and 0 errors, with nothing suppressed. Volumes, masses and materials match the record.
- **Against the backup:** my own comparison finds only 30.3 mm³ (right) and 106.4 mm³ (middle) of added metal, both at the removed screw. Nothing is added on the left, so no new clash is possible.
- **Against the solved shape:** I find the same patches as the handoff. The right part is 0.78 % over and the middle 0.52 % under, against a 0.5 % rule.
- **PX2 in Preload and Load:** only one M4x30 moved, plus 0.003 mm on the arm in Load. The only errors shown are A. Handles, and A. Slider in Preload.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "HandleCheekLeft and HandleCheekRight: round the outer corner of the step (frame B x about -282, z 5.7) to at least R1.5 before or in HANDLE-CAD-ASM. The body pocket has the cutter's R1.5 there and the cheeks are sharp: my boolean of the saved parts gives an overlap of 0.65 mm3 (left) and 0.67 mm3 (right), so the cheeks would not seat as drawn. HANDLE-CAD-ASM's spec does not list this and tells the worker to park when an overlap needs a changed part."},
    {"severity": "follow_up", "text": "HandleStock: delete Sketch16 once HandleSwivel is out of A. Handles. It is the last leftover of the old grip in the four trees, kept only because the swivel refers to it. HANDLE-CAD-ASM's spec does not mention it, so it would stay as a dead sketch inherited by all three parts."},
    {"severity": "info", "text": "The spec's 0.5 % volume rule is missed by a little: right +0.78 %, middle -0.52 %. The handoff says so openly. My own comparison finds the same patches: the filled cross M4 seat on the right, and the bores near x -291 that the solve had plugged in the middle. HANDLE-GRIP's solve used the old front corner, as result_clean/NOTES.md says."},
    {"severity": "info", "text": "Fillet_TopRound on HandleStock fails when Body_H, Flat_T, Corner_L or Tip_Y changes by about 0.2 to 1 mm in the wrong direction (builder's edit tests, not repeated here). CHANGE_LOG records it with the way to remake it, and five other named dimensions passed on the first try."},
    {"severity": "info", "text": "Shopping line P44 still says quantity 0 'until the handle has the CAD go', although the material change is applied in the CAD. HANDLE-CAD-ASM updates the order list."}
  ],
  "summary": "Read-only on the saved files: 7 SHA-256 and the backup zip match the record, the 4 parts have 1 body and 0 errors with volumes, masses and materials as recorded, HandleLinkLong has 7075-T6 in both configurations, and PX2 in Preload and Load shows only the listed moves, with errors only on A. Handles and the A. Slider line the handoff calls older.\nMy own STEP exports, booleans against the backup and distance check against the solve confirm the only added metal is 30.3 mm3 (right) and 106.4 mm3 (middle), and that the cheeks fit their pockets except at one sharp corner. Verdict: pass with notes."
}
```
