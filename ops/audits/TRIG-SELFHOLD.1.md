# Audit TRIG-SELFHOLD #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T23:33:02+01:00, branch `run2/TRIG-SELFHOLD`.

I found no blockers; the audit verdict is PASS-WITH-NOTES. The new block is in his CAD as recorded, and an independent rigid hand calculation reproduces the hold improvement. The PX2 checks were read-only, and the file hashes were the same afterwards.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "CAD-RESYNC-NEXT must apply the handoff's whole build-spec table together: block face R4.0 and its new centre, FACE_R_MM, the cheek_strip() step, the sear turned 3.08 deg, and the sear and nut stops. The merged twin still shows the old block and a misplaced sear. Per the handoff, skipping cheek_strip() silently drops the exact roller contact and reads the pull 1.3 N too high."},
    {"severity": "follow_up", "text": "Update docs/trigger_hw/bench_sheet.md section 3 and tests 1, 2b and 5 for the new release block before the trigger is set up. The set-point hold, break and pull figures, the slopes per degree of rest and the 'never past -1.0 deg' cap all come from the old R6 face. At 331 N, mu 0.30 the break is now 4.05 deg at rest -0.80 and up to 4.43 deg over the tolerance draws, so a good build could be read against a stale range."},
    {"severity": "info", "text": "Roller-to-block contact at 600 N rises from u 0.76 to 0.84 (890 against 1063 MPa), just inside the 0.85 target. I recomputed 812 and 890 MPa from the listed loads. It is a hand Hertz value on a 5.4 mm contact length at the 600 N strength case; the bow latches at 331-408 N."},
    {"severity": "info", "text": "Every fe_block.json row carries a 'peak_in blind spot' warning (about 560-670 MPa inside the block). The listed positions are under the narrow load strip, not at the dowel-hole wall, and the handoff judges that spot with the Hertz row. The hole-wall values agree between the two densities (218.5 / 219.0 and 210.4 / 210.3 MPa)."},
    {"severity": "info", "text": "The longest nominal travel, 4.15 deg at rest -0.90, is over the 4 deg guideline of ledger #4 (old block 4.09). It is a guideline miss, stated in the handoff, not a breach."}
  ],
  "summary": "Verified: CAD, backup and STEP hashes match the record, his yes is on file, the saved STEP equals the copy used in the runs, and a read-only SolidWorks check gave BlockProfile dimensions as logged, 0 rebuild errors, 0 PX2 errors in Load and 0 interference at the block. My own rigid geometry check gives a half-travel hold of -0.41 deg old and -1.12 deg new, against the simulated -0.49 and -1.21; the target (-0.8) and ledger #1, #3 and #4 real limits are met at every bench rest, so PASS-WITH-NOTES with two follow-ups."
}
```
