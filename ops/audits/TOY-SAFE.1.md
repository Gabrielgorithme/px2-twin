# Audit TOY-SAFE #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T14:31:09+01:00, branch `run2/TOY-SAFE`.

TOY-SAFE passes with notes. The Safe stop is right for the pocket the twin currently draws, the trigger can't fire on Safe at 45 N, and Fire is unchanged. I made one text-only `audit fix:` commit in the handoff (3 lines), because it still said SAFE-POCKET-CAD had not run.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "At the CAD resync that brings in SAFE-POCKET-CAD's R2.15 pocket, check that Play's trigger pack reports safety.available true, shape 'pick' and stop 1.29 deg. Until then Play draws the 12-22 pocket and stops at 1.87 deg, 0.58 deg later than his current CAD. If the new mesh misses the 0.2 deg shape match, the switch refuses Safe instead of guessing."},
    {"severity": "info", "text": "The fact to record says 'today's CAD pocket'. Read it as 'the pocket in the px2_2026-12-22 export (R2.08)': his CAD has had the R2.15 pocket since SAFE-POCKET-CAD. The value 1.87 deg is correct for what Play shows now. I corrected the same wording in the handoff."},
    {"severity": "info", "text": "The trigger pack's cache key hashes .py files, and I found no reference to docs/safe_new/safe_real.json in toy_pack.py. If only that JSON is regenerated, Play would probably keep the old stop until something else triggers a re-bake."},
    {"severity": "info", "text": "The Safe stop in Play is nominal. SAFE-REAL's everything-worst build on this pocket is -0.90 deg at 408 N, so it would fire on Safe. The switch's note and the handoff both say so."},
    {"severity": "info", "text": "The handoff says no test has a result after the merge with main. I ran the safety tests on the merged code and they passed. I did not run test_outline_merge.py, test_toy_loads.py, test_perf.py or test_toy_accuracy.py, so read those in the merge suite."},
    {"severity": "info", "text": "The flagged skipif in test_toy_safety.py only skips when no Edge or Chrome is installed. It is on a new test, which ran and passed here, so no check is weakened."}
  ],
  "summary": "Rotated the 12-22 trigger mesh against the 4 mm bolt with my own script at y 3.0, 4.1 and 5.0: stop 1.83 deg against the pack's 1.87 (1.07 + 0.80), below the 3.71 deg release; slide 3.0 mm from the bolt's grooves. On the merged code, 7 trigger-model safe/fire checks and both test_toy_safety.py tests passed (real browser: 45 N stops with no release, Fire still shoots).\nVerdict: pass with notes. One 'audit fix:' commit changes 3 handoff lines, because SAFE-POCKET-CAD has since put the R2.15 pocket in his CAD; no code or number changed."
}
```
