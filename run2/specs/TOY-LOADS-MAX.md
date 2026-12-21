# TOY-LOADS-MAX: in Play, the loads shown while the trigger is still are the true upper bound

## Why
TOY-LOADS audit (12-18): the trigger-still loads are called a bound, but the return-sense loads are up to 1.27 x higher, so Play can show u 0.33 where 0.42 is possible.

## Inputs to use, not re-derive
- `docs/handoffs/TOY-LOADS.md:123` (nut-sear and sear-trigger forces, pull sense); `px2_twin/web/3d/test_toy_loads.py`; the trigger pack's pull and return rows.

## Lock lines
DESIGN_LOCK "Gabriel's two rules".

## Files
- Read: above
- Change: Play's live-load code for the trigger-still state, its test, the note's wording, `docs/handoffs/TOY-LOADS-MAX.md`
- Must not change: the pack; other states; the colour scale

## Numeric rules
- Ledger #23, design target: u <= 0.85 (u < 1 is the fail line) (display only: no verdict changes)

## Steps
1. Use the larger of the pull and return rows at the held trigger angle. Output: diff.
2. Compare over every pack row. Output: the largest ratio, and shown = max in each row.

## Done when
In every pack row the shown load equals the larger sense; the test fails when the pull row alone is used.

## Size and budget
- Size: 0.5 agent-hours.
- Test budget: 20 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: light

## Depends on
- none

## Out of scope; stop and park if
A shown u goes over 1: report the row and park.
