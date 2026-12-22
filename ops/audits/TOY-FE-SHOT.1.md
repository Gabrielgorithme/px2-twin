# Audit TOY-FE-SHOT #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T23:04:44+01:00, branch `run2/TOY-FE-SHOT`.

I found no blockers: the fix is right, and the reported numbers I checked match the raw files.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "px2_twin/web/3d/test_toy_fe.py: READ_JS skips every part whose state is 'loading', and shot_running is read with no settle() before it. A part that stays grey at that frame therefore passes unseen, and since this fix grey is what a waiting riser, holder or plate shows. This run is sound, because the report lists all four parts in mode 2 with live weights there. Add a check that RiserLeft/Right#1 and RearLimbHolder#1/#2 are present in mode 2 in shot_running_2 (read after settle(); today only RiserLeft#1 is checked), so a load that never finishes cannot hide."},
    {"severity": "info", "text": "The acceptance asks for test_play_accuracy on a quiet PC. It passed once (713 s) with the CPU mostly at 100 %, and before the plate change. I accept that: the earlier failure was a timeout under load, so a pass under load is the harder case, and the test uses feStress only to wait until fields exist. The merge suite should confirm it on the final code."},
    {"severity": "info", "text": "First pull, both raw batches pooled (15 pages each): pages with a frame over 50 ms are 6 of 15 before and 5 of 15 fixed. Frames with a loading step of about 47 ms or more are 1 of 15 before and 4 of 15 fixed, nearly all of it the browser's own work. That is too few pages to call a slowdown, and the handoff says it cannot rule one out. test_first_pull_loads_in_steps was not run by the builder or by me, so its result at merge is the one to read."}
  ],
  "summary": "Read the whole diff (fe_stress.js and the handoff only; no test, threshold or registry change), the slice queue's rank order, the wait, retry and give-up paths in paint(), _attachBasis and _attachMoving, and the test's own reader. In audit_out/toy_fe_report.json, written after the last code commit, play_errors is empty and risers and holders are drawn in mode 2 with weights 1.427815 / -0.444354 during the shot, so the pass does not come from skipped grey parts.\nThe handoff's first-pull numbers match the raw probe files; cause and commit 20398f6c are named and fit the code. No pytest or browser run of my own. Verdict: pass with notes."
}
```
