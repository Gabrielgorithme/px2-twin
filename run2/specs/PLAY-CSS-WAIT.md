# PLAY-CSS-WAIT: Play opens with its style loaded; the look test keeps what it saved

## Why
Two browser tests fail now and then and sent DRYFIRE-COUNT back twice (12-25), a branch with documents only:
- `test_toy_polish.py::test_play_selftest[desktop]`: the first-use hint measured 1600 px wide. `toy/mode.js` adds `toy.css` and goes on without waiting for it, so the hint is placed unstyled. He can see that flash too.
- `ws_v/a/test_va_look.py::test_dark_cue_materials_and_remembered`: 2 failures in 3 runs: the second visit finds the theme but not the colour choice, written last. Likely: the browser ends before localStorage reaches the disk (not proven).

## Inputs to use, not re-derive
- `C:/PX2work/run2_state/logs/tests_failed_20261225_183737.txt`, `tests_failed_20261225_172131.txt`

## Files
- Change: `px2_twin/web/3d/toy/mode.js` (or where the hint is placed), `px2_twin/web/3d/ws_v/a/test_va_look.py` or its self-check page, `docs/handoffs/PLAY-CSS-WAIT.md`
- Must not change: any limit or assert of the two tests; how Play or the page looks once loaded

## Steps
1. Reproduce each: delay `toy.css` by a second; run the look test 5 times.
2. Play waits for its style sheet (with a time-out, so a missing file does not block it) before it places anything measured. A test with the delayed sheet, red before, green after.
3. The look test: find the real cause; make the first visit end only once its choices are stored (for example close the browser properly over CDP). The second visit must still read them from the profile.
4. Both files 5 times in a row, once beside another load.

## Done when
5 of 5 green for both, and the delayed-sheet test is in the suite.

## Size and budget
- Size: 1 agent-hour. Test budget: 20 min. Memory class: medium. needs_sw: none. Audit tier hint: light

## Out of scope; stop and park if
A retry that hides the failure.
