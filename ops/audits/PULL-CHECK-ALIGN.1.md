# Audit PULL-CHECK-ALIGN #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T14:30:19+01:00, branch `run2/PULL-CHECK-ALIGN`.

The branch passes. I re-solved the governing pull myself and found no blockers. My own run of `tests/test_golden.py` hit my 280 s limit with no output, so that edit is checked by reading only.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "Guard flag (5 < pull < 45 replaced by >= 10 N in test_sim.py): not a weakened check. The floor is tighter, and the 45 N cap is still enforced on the same preset by the latch_trigger_pull PASS assertion. The acceptance lines ask for the old bound to go."},
    {"severity": "info", "text": "tests/test_golden.py is not among the targeted tests, and my run of it hit my 280 s limit with no output, so I did not see it pass. By reading, its one added id (latch_trigger_pull_min on frozen_2026_11_29) matches the FAIL at 2.3 N that test_sim.py asserts on the same preset. The merge suite must confirm it."},
    {"severity": "info", "text": "latch_trigger_pull no longer warns under 15 N at the run's own load. The new row covers the low side at the lighter judged case, and the handoff lists the status changes."},
    {"severity": "info", "text": "CAD_BENCH_REST_DEG = -0.80 is a fixed label, not read from the CAD. It matches the CAD measurement in the CAD-RESYNC-LAST handoff (reads of 12-22 and 12-25), and this handoff says to re-judge the row if the rest moves."}
  ],
  "summary": "Checked the diff, ledger rows 1 and 2, the spring inputs against real_load.py, the superseded 10.3 N in real_load.json and the rest angle. Re-solved p2_sized: 14.17 N, break 3.541 deg at 331 N / mu 0.05 / r 38 mm, identical from the second pull, a full latch run and half the trigger step; 16.7 N at 363 N; removing the trigger spring drops it to 10.6 N, the 3.5 N expected from 134.4/38.\nThe 10 N FAIL / 15 N WARN logic, the named load case and the old -> new list meet the acceptance, and the recorded facts are correct and labelled simulated. The golden test was checked by reading only. PASS-WITH-NOTES."
}
```
