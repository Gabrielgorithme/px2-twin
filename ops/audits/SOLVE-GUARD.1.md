# Audit SOLVE-GUARD #1 — PASS-WITH-NOTES
Run 2, 2026-12-31T21:09:31+01:00, branch `run2/SOLVE-GUARD`.

I've finished checking the memory guard: I read the diff, tested the runner patch on a scratch copy and ran real solves. The verdict is below.

- **Runner patch:** it applies cleanly. With it, `test_winder_compute.py` passes 35 and `test_solve_host.py` passes 36.
- **Stored results:** I re-solved the four stored inputs with `where="local"`. Displacement and stress match to within 5e-8 of the maximum, and peak memory was 1.16 to 1.22 GB. I did not repeat the builder's live solve through the runner. Its log shows two of those four inputs solved that way.
- **Two solves at once:** I started two real local solves together, each with a careful peak of 5.6 GB and 13.0 GB of commit free. The second waited 2 s, said what it needed, then ran.
- **Hand check:** 1.2 × (5.6 + 4.6) + 4 = 16.2 GB, which matches the line it printed.
- **Flagged skip:** it is on a new test of a Windows-only mutex and it runs on this PC, so no check is weakened.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Land docs/handoffs/_log/SOLVE-GUARD_run2.patch on main right after this merge, run tests/test_winder_compute.py (35 pass) and restart the runner when both lanes are null. Until then the runner's first solve still starts without a memory check, and local solves count a runner solve only at what it already holds, so the 31 December near-exhaustion can still happen. The patch applies cleanly to this commit."},
    {"severity": "info", "text": "docs/fe/limb_root/root2d.py:178 calls ccx._run_local directly as its fallback when Winder fails, so that old study script skips the memory check and gives other solves no careful peak. It is not a where='local' solve; switch it to run_ccx(where='local') if it is used again."},
    {"severity": "info", "text": "The 1.5 GB floor applies to the careful peak only. After 15 min alone, a very small solve may start on an expected peak of 0.02 to 0.3 GB although it really takes about 1.2 GB. The 4 GB commit reserve covers this."},
    {"severity": "info", "text": "The skipif flagged in tests/test_solve_host.py is on a new test of a Windows mutex and runs on this PC. No existing test was weakened. In the patch, two fakes of run_here only take the two new arguments."}
  ],
  "summary": "Read the diff, runner and patch; on a scratch copy with the patch, 35 + 36 tests pass. Re-solved the four stored inputs locally (equal to 5e-8 of the maximum, peaks 1.16-1.22 GB) and raced two real local solves: the second waited and said why, and its 16.2 GB need matches a hand check.\nStart conditions, 12 GB stop, solver settings and cache keys are unchanged, and CALCULIX.md agrees with the code. The runner's live solve was checked from the builder's log, not repeated. PASS-WITH-NOTES: the runner's half takes effect only once the coordinator lands the patch."
}
```
