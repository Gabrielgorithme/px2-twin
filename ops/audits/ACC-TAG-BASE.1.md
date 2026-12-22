# Audit ACC-TAG-BASE #1 — PASS
Run 2, 2026-12-22T20:10:59+01:00, branch `run2/ACC-TAG-BASE`.

The branch passes, with nothing blocking. The cause is named as merge `20398f6c`, which did introduce `slices.js` and its one-step-per-frame queue. The fix changes only how the steps are paced when no frame is drawn.

- **Fix logic:** the no-wait mode starts only after a full 1 s with no frame, and the next frame drawn ends it. Hidden pages keep their 100 ms timer. The step contents are untouched, so the look is unchanged.
- **Test integrity:** every assertion is kept and one is added. The new wait in `acc_check.js` is bounded and hides no failure.
- **Sanity check:** at about one step per second, 55 queued fields needing several steps each cannot land within the check's 10 s window. That matches the builder's 0 of 43 parts painted after 60 s.
- **Play's first pull:** the builder had not run `test_first_pull_loads_in_steps`. I ran it on this commit and it passed in 219.7 s. The longest loading step was 41.2 ms of CPU against the 50 ms limit.

I did not re-run the three `test_accuracy_tag` passes. They rest on the builder's handoff and the orchestrator's own pass.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The handoff's open item (Next steps 1) is closed: the auditor ran test_toy_loads.py::test_first_pull_loads_in_steps on 004261e1 and it passed in 219.7 s; longest loading step 41.2 ms CPU against the 50 ms limit (measured, one run)."},
    {"severity": "info", "text": "test_accuracy_tag took 79 / 371 / 51 s over the builder's three runs and the spread was not investigated. A future timeout of this test on a loaded PC may be about run time, not the accuracy marks."}
  ],
  "summary": "Read the whole diff: the cause (merge 20398f6c, which introduced slices.js) fits the code, the fix only changes queue pacing after 1 s without a frame, and all assertions are kept with one added. Ran the Play first-pull test the builder had left unrun: 1 passed; the three accuracy-test passes are taken from the handoff and the orchestrator's run, not repeated. PASS."
}
```
