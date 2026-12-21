# TOY-ACC-PER-QUANTITY: each allowed difference between Play and the timeline names its own quantity and size, and the cushion rounding tie is gone

## Why
TOY-ACC audits (12-20): a row's bound applies to every quantity of the same unit, so E1's 21.5 N also covers the hand force (actual 3.06 N). PLAY-CUSHIONS (12-21) added E10 for a tie in the timeline's own cushion rule.

## Inputs to use, not re-derive
- Table: `docs/handoffs/TOY-ACC.md` (E1-E10); parser and `judge()`: `px2_twin/web/3d/test_toy_accuracy.py:86-150`.
- E10's cause: `px2_twin/core/cycle_smooth.py` `cushion_poses` picks one of two path segments at a vertex by rounding (0.081 deg seen at samples 24 and 168, bound 0.06); port in `px2_twin/web/3d/toy/cushions.js`.

## Lock lines
DESIGN_LOCK "Gabriel's two rules" (nothing visible changes); `run2/lock/5_test_edits.md`.

## Files
- Read: above
- Change: `test_toy_accuracy.py`, the table in `docs/handoffs/TOY-ACC.md`, `cycle_smooth.py` (tangent at vertices only), `cushions.js`, `docs/handoffs/TOY-ACC-PER-QUANTITY.md`
- Must not change: other cushion geometry; T-state bounds; no row may get a larger size than it has now

## Numeric rules
- TOY-ACC's T-state bounds (0.1 % of scale)

## Steps
1. Give the cushion rule a continuous tangent at path vertices, the same in Python and JS; remove E10. Output: largest pose change on the timeline (expected under 0.25 deg). This re-keys the twin builds once: do it first.
2. Split the rows so each size belongs to one quantity and its segments. Output: new table, each size the measured one rounded up.
3. Mutations: a 5 N hand-force error and a 0.3 deg cushion error each fail the walk. Output: both failures quoted.

## Done when
E10 is gone; no row covers a quantity by its unit alone; both mutations fail; the walk passes.

## Size and budget
- Size: 1.25 agent-hours.
- Test budget: 30 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
The tangent change moves a cushion by more than 0.3 deg or 0.1 mm: it is a visible change, park.
