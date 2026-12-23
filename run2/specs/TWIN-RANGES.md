# TWIN-RANGES: each main output of the twin shows its likely range, on click

## Why
Gabriel 12-22: "do the twin and also what's needed for the twin to be accurate". The 12-22 reviews: without a range nobody can tell a good match from a bad one (`TWIN_FIRSTSHOTS` section 4 item 6, `TWIN_ACCURACY` S3).

## Inputs to use, not re-derive
- `docs/reviews/TWIN_ACCURACY_2026-12-22.md` sections 2 and 4 (S3); `docs/reviews/TWIN_FIRSTSHOTS_2026-12-22.md` section 4 items 3 and 6; `docs/strings/CORD_STIFFNESS_2026-12-22.md` (cord ranges); `data/twin/measured_inputs.json`.

## Lock lines
DESIGN_LOCK rule 1 (labels: assumed, simulated, measured), rule 2 (caveats are a quiet marker explained on click), "Design target and limits".

## Files
- Change: a new study under `docs/twin/RANGES/`, its data file under `data/twin/`, the readouts that show it, their tests, `docs/handoffs/TWIN-RANGES.md`
- Must not change: nominal values, limits, simulators' results, colours, layout at rest

## Numeric rules
None new: a range is information, never a pass or fail.

## Steps
1. Inputs and their bands, each with its source or labelled assumed: limb E, limb thickness, string and cable length, cord EA, friction, tip mass. Output: table.
2. The build run once per input and side; slopes stored. Output: data file with commit and command.
3. Combined range for latch force, stored energy, bolt speed and energy, hand force, limb strain. Output: value, low, high, largest contributor.
4. On click on each readout: the range and its largest contributor. Output: before / after picture.
5. A small file format for measured points and their overlay on the draw curve, hidden while the file is empty. Output: format, test with an example file kept in the tests.
6. The Play trigger gauge still calls 15 N the floor (`toy/trigger_gauge.js` `FLOOR_N`, its label, tooltip and comments; `toy/mode.js` pull_floor_N). His rule since 12-21: 10 N minimum, 15 N target (`0_rules_and_sources.md` row 1). Mark at 10 N, text "min 10 N, target 15 N, cap 45 N", source renamed; `test_toy_trigger.py` checks all three. Output: before / after crop.

## Done when
Each of the main outputs explains its range on click, and a scale or chronograph reading has a place to go.

## Size and budget
- Size: 2.5 agent-hours.
- Test budget: 20 min.
- Memory class: medium
- Audit tier hint: full

## Depends on
- TWIN-HONEST: same readouts and labels.

## Out of scope; stop and park if
A range crosses a real limit: report it, change nothing.
