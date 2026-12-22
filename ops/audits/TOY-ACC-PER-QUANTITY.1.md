# Audit TOY-ACC-PER-QUANTITY #1 — PASS
Run 2, 2026-12-22T06:04:33+01:00, branch `run2/TOY-ACC-PER-QUANTITY`.

I found no blockers. The E10 rounding tie is fixed at its source, the exception table is tighter than before, and the walk test can now fail on small errors.

- **Test guard flag:** the changed assert in `test_toy_accuracy.py` isn't a weakening. It still needs at least 5 causes, each with a non-zero size and a cause. The check around it got stricter: exact quantities, one segment each, signed sizes, no duplicates, and no cushion row allowed.
- **Exception sizes:** I compared the old and new tables with my own script. All 99 signed sizes fall inside the old row's segments and quantities, and none is larger than the old size.
- **Hand-force mutation:**
  - In latch/close, a -5 N error on the smallest gap (+2.24 N) gives -2.76 N. No negative size is listed there, so it fails.
  - In draw/draw, +2.65 N becomes -2.35 N against a listed -0.469 N, so it fails too.
- **Cushion mutation:** 0.3 deg is well above the closer cushion's 0.06 deg bound, and no cushion exception is left to hide it.
- **Cushion angle:** blending between bisectors can move the angle by at most half the largest turn between segments, 0.249 / 2 = 0.125 deg. The reported 0.110 deg fits, and the new -2.191 deg is the mean of the old -2.150 and -2.231 deg. Pin positions are untouched.
- **Python and JS:** the two versions of the tangent rule match on reading. I had no Node here to run the JS alone, so its numerical agreement rests on the builder's walk.
- **Tests I ran:** all 14 tests in `tests/test_twin_motion_check.py` pass, including the new vertex test.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [{"severity": "info", "text": "tests/test_twin_motion_check.py was changed (new vertex test) but is not in the targeted test list; the auditor ran the whole file: 14 passed."}],
  "summary": "Checked the diff, the flagged assert (stricter, not weakened), all 99 signed sizes against main's table by script (none larger, none outside the old segments/quantities), and the 5 N / 0.3 deg mutation logic by hand.\nThe 0.110 deg cushion change is under the 0.125 deg half-turn limit and -2.191 deg is the mean of the two old values; Python and JS laws match by reading, motion tests pass (14). PASS."
}
```
