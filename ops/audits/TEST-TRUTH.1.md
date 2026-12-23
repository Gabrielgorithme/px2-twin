# Audit TEST-TRUTH #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T12:17:08+01:00, branch `run2/TEST-TRUTH`.

I read the full diff, re-ran the new clearance tests, and recomputed the main depths with my own inside test and distance code. No blockers.

- **Test edits:** the guard-flagged change in `test_toy_latch.py` is stricter. The old line ended in `or True`; the new one compares the whole Play strip and masks only the physics ms/frame reading. The stow floor is now pinned to PASS with a positive margin.
- **Mutations:** I took the four failures from the handoff table and did not re-run them.
- **Clearance depths:** on p2_sized with mesh 12-21, sampled more coarsely than the builder's run, I get:

| Contact | My depth (mm) | Handoff (mm) |
|---|---|---|
| Cable in knob screw | 2.30 | 2.33 |
| Cable in LeftCam | 1.20 | 1.20 |
| String in slider plates, raw timeline answer | 1.94 | 1.94 |

- **One new point:** the slider-plate contact appears only in the raw timeline answer. With `smooth: true`, which `tools/twin_motion_check.py` says the viewer requests, the string clears both plates by about 0.31 mm during pull-away.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "STRING-PATH-REAL: settle the slider-plate contact on both timeline answers. On p2_sized, mesh 12-21, the 1.94 mm string-in-PlateSliderV3/_M contact during pull-away appears only in the raw answer (string at x -182.83 with a different wrap). In the cached answers with smooth: true, which tools/twin_motion_check.py says the viewer requests, the string clears both plates by about 0.31 mm in the same segment. The handoff table does not say which answer it used. Decide which path is right before proposing any change to the plates. The knob-screw contact (about 2.3 mm) and the LeftCam contact (1.20 mm) are present in the smooth answer too."},
    {"severity": "info", "text": "string_clearance.py --url asks for p2_pick without smooth, so it checks a slightly different string path from the one the viewer shows. This was already so before this task."},
    {"severity": "info", "text": "The new margin line in test_twin1b.py was not reached by its mutation, because the status assertion fails first. The handoff says so. The stow floor check as a whole did fail (value -7.71 against limit -2.4)."},
    {"severity": "info", "text": "The mutation failures are taken from the handoff table and were not re-run in this audit. The `or True` in build_cad11.py:432 is already queued in run2/specs/CAD-RESYNC-NEXT.md."}
  ],
  "summary": "Read the full diff: both `or True` are gone, the flagged strip comparison is stricter, the stow floor is pinned to PASS with a positive margin, and mutation failures are quoted for each check; test_string_clearance.py re-run, 6 passed.\nMy own ray-parity depth check on p2_sized, mesh 12-21, gives 2.30 mm in the knob screw at coarser sampling (handoff 2.33), 1.20 mm in LeftCam and 1.94 mm in the slider plates on the raw answer only. Pass with notes."
}
```
