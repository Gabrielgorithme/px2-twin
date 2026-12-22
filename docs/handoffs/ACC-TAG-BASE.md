# ACC-TAG-BASE: the page never painted its FE colours in the test browser; fixed in slices.js, page test not yet rerun

## Result (session 1, 2026-12-22)
Status: continue. The cause is shown by a control run. The fix is written and committed but **has not been run**: the
session's pytest cap refused the next run. The three passes in a row are still owed.
- Cause: merge **20398f6c** (PLAY-FIRST-PULL-SMOOTH, 12-22 14:03). Since then each FE field lands in several steps of one
  page queue (`px2_twin/web/3d/slices.js`), one step per drawn frame, or one per second when no frame is drawn. The test
  browser drew 5 to 7 frames in 60 s of page time with 55 fields queued, so none had landed by then.
- "the active part is already tagged on main" was a symptom. With nothing painted, `activeEntry` falls back to the first
  catalog field, `25mm Limb#1` (`entry_kind` "pending"), which carries a real tag. The check's choice of part was right.
- Control: the same page with only that merge's JS reverted paints 43 parts in 0.8 s, active part `MirrorLeftCam#1`,
  untagged.
- Fix, in the page: after 1 s without a frame, the steps follow each other until the next frame is drawn. While frames
  come, the queue works as before.
- Auditor first: `slices.js` `afterFrame`, `_book`, `_stall`.

## Numbers
Measured 2026-12-22 in the test's headless browser, one run each; times are page (virtual) time.

| Quantity | Value | Label | Source |
|---|---|---|---|
| Parts painted, main | 0 of 43 after 60 s, 55 fields queued | measured | temporary probe in `acc_check.js`, removed |
| Queue steps, main | about 1 per second | measured | same |
| Parts painted, merge 20398f6c's JS reverted | 43 of 43 after 0.8 s | measured | same |
| Parts painted, with the fix | not run | - | - |

## Decisions
- 2026-12-22 Decided: fix the page, not the check's choice of part; why: the control run paints an untagged part.
- 2026-12-22 Decided: steps run on without waiting only after 1 s with no frame; alternative: no queue outside Play; why:
  the alternative could bring back Play's first-pull stutter when fields start loading before Play is entered.
- 2026-12-22 Decided: `acc_check.js` also waits (up to 20 s) until the shown fields have landed before it counts elements;
  why: fields now land one by one, so a late one could change the count. The 10 s limit for the first painted field stays.
- 2026-12-22 Decided: the test asserts `base` is there and prints `error`, the part and `entry_kind`; all other assertions
  unchanged.

## Next steps
1. Run `px2_twin/web/3d/ws_v/a/test_va_black.py::test_accuracy_tag` three times, one at a time. This session's runs took
   97 s to 383 s each, so allow about 20 min (`test_budget_min`).
2. If a run fails on element counts, look first at fields or moving lines still landing after `priorityLoading` is empty.
3. Not checked: Play's first pull. The change acts there only if the picture is held for over 1 s; the longest hold
   PLAY-FIRST-PULL-SMOOTH recorded is 0.85 s.
