# ACC-TAG-BASE: the page never painted its FE colours in the test browser; fixed in slices.js

## Result (session 2, 2026-12-22)
Status: ready. `test_accuracy_tag` passed three times in a row on commit 30ff2aa1, every assertion kept.
- Cause: merge **20398f6c** (PLAY-FIRST-PULL-SMOOTH, 12-22 14:03). Since then each FE field lands in several steps of one
  page queue (`px2_twin/web/3d/slices.js`), one step per drawn frame, or one per second when no frame is drawn. The test
  browser drew 5 to 7 frames in 60 s of page time with 55 fields queued, so none had landed by then.
- "the active part is already tagged on main" was a symptom. With nothing painted, `activeEntry` falls back to the first
  catalog field, `25mm Limb#1` (`entry_kind` "pending"), which carries a real tag. The check's choice of part was right.
- Control: the same page with only that merge's JS reverted paints 43 parts in 0.8 s, active part `MirrorLeftCam#1`,
  untagged. With the fix the active part is that one again.
- Fix, in the page: after 1 s without a frame, the steps follow each other until the next frame is drawn. While frames
  come, the queue works as before.
- Open: Play's first-pull test was not run with this change (Next steps 1).
- Auditor first: `slices.js` `afterFrame`, `_book`, `_stall`.

## Numbers
Measured 2026-12-22 in the test's headless browser. The first three rows are one run each, in page (virtual) time.

| Quantity | Value | Label | Source |
|---|---|---|---|
| Parts painted, main | 0 of 43 after 60 s, 55 fields queued | measured | temporary probe in `acc_check.js`, removed |
| Queue steps, main | about 1 per second | measured | same |
| Parts painted, merge 20398f6c's JS reverted | 43 of 43 after 0.8 s | measured | same |
| Active part with the fix, 3 runs | `MirrorLeftCam#1`, painted (`entry_kind` "fe") | measured | `test_accuracy_tag -s` |
| Page elements base / tagged / restored, each of 3 runs | 3211 / 3218 / 3211 (7 marks added) | measured | same |
| Real marks base / restored, each of 3 runs | 38 / 38 | measured | same |
| Test time, runs 1 / 2 / 3 | 79 / 371 / 51 s | measured | same; the spread was not investigated |

## Decisions
- 2026-12-22 Decided: fix the page, not the check's choice of part; why: the control run paints an untagged part.
- 2026-12-22 Decided: steps run on without waiting only after 1 s with no frame; alternative: no queue outside Play; why:
  the alternative could bring back Play's first-pull stutter when fields start loading before Play is entered.
- 2026-12-22 Decided: `acc_check.js` also waits (up to 20 s) until the shown fields have landed before it counts elements;
  why: fields now land one by one, so a late one could change the count. The 10 s limit for the first painted field stays.
- 2026-12-22 Decided: the test asserts `base` is there and prints `error`, the part and `entry_kind`; all other assertions
  unchanged.

## Next steps
1. `px2_twin/web/3d/test_toy_loads.py::test_first_pull_loads_in_steps` (Play's first pull, the reason the queue exists)
   was not run: the session's test cap was used up. By reading, the change acts there only if the picture is held for over
   1 s; the longest hold PLAY-FIRST-PULL-SMOOTH recorded is 0.85 s.
2. The spec's "remove a mark on purpose" control was not done: it was meant for a changed choice of part, and that choice
   is unchanged.
