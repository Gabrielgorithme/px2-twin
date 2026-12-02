# TRIG-22 wip (session 2, CORE on WINDER, 2026-12-02)

Everything that edits no existing test is done; see `ops/reports/TRIG-22.md` (full report, numbers, acceptance).
The task is re-parked on the row/test question (ops/parked/TRIG-22.md, options a/b/c). It is Gabriel's
(SUP 2026-12-02 03:05).

## State of the branch

- The new rows are in `SliderBeamOutput.proposed_rows`, not in the scorecard. Every existing test passes:
  slider_beam 16, golden/drift/line_endings 135. Old outputs are bit-identical on 7 presets.
- slider_beam runs in about 45 ms (the 100 ms budget is in tests/test_golden.py::test_finer_steps_and_string_continuity).
- CAD request CAD-1796179167 is filed with the alternatives A1-A6.

## When Gabriel answers

- (a) In `sim.py`, append `rows` to `checks` instead of `proposed_rows`, two lines at the end of run(). Then:
  - restrict test_sim.py's all-PASS to the three original ids;
  - add rear_pin_bending_stiff and rear_pin_bending_loose to the golden frozen FAIL set;
  - in test_rear_pin.py, `test_old_rows_and_fields_are_first_and_unchanged` asserts exactly three checks; adapt it;
  - log the decision;
  - check that the frozen scorecard gains beam_flank_peak_hooks WARN (31.36).
- (b) Build the rows in px2_twin/core from `proposed_rows` or from the fields, as core_targets does. Golden still
  gains the two FAIL ids.
- (c) Leave as is. Delete nothing; `proposed_rows` stays as data.

Then: run the slider_beam tests and golden, update the report's Acceptance line for finding 1, and submit.
