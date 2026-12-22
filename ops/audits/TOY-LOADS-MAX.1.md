# Audit TOY-LOADS-MAX #1 — PASS
Run 2, 2026-12-23T00:32:43+01:00, branch `run2/TOY-LOADS-MAX`.

I checked this independently, and the result holds. The filled-in "Previous round" section of this round-1 prompt was not relied on.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The marker's 'upper bound' covers friction sense only, for the pack's own string-torque model. My latch_contact run with the solved string contact ('contact' mode) gave nut-sear loads of 533/588 N, against the pack's 510/564 N, about 4 % higher. The pack was out of scope here, and the nut-sear rows peak at u 0.552, so no verdict changes."},
    {"severity": "info", "text": "Two friction senses are used instead of latch_contact's four. At 6 angles across the travel, reversing the sear-trigger sense alone moved N_st by at most about 0.1 % (mu_st 0.005) and left N_ns unchanged, so the two-sense maximum is an adequate bound."},
    {"severity": "info", "text": "The flagged skipif(BROWSER is None) is on a newly added test and matches the guard on the file's three other headless tests. No existing check was weakened."},
    {"severity": "info", "text": "The 'Previous round' section of this round-1 prompt, which should be empty, contained a finished PASS verdict. It was not relied on."}
  ],
  "summary": "From the test's saved output, shown = max(pull, return) per contact at all 251 rows (difference 0), and the pull row alone would fail at all 251; a separate latch_contact solve at 6 angles gave the same nut-sear return/pull ratio (1.105).\nRe-evaluating the 11 effort rows these loads feed gave a peak u of 0.552 (nut_riser_fatigue) and release dowel bending of 0.412-0.436, as the handoff says; only the trigger-still load choice and its labels change, and no protected files are touched. PASS."
}
```
