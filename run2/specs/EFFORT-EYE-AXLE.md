# EFFORT-EYE-AXLE: the Effort view stops flattering the cable eye and the cam axle

## Why
CAD-RESYNC-LAST's audit (12-25) found two rows on the optimistic side. The cable eye is judged on 7200 N (u 0.70 in a dry fire) while DRYFIRE-SETTLE judges it on 4777 N (u 1.06, may break). The cam axle has no fatigue row, so the design shot shows u 0.24 where SHOT-CORD's table gives 0.62 in bending.

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-SETTLE.md` (cable table and "Does the cable eye deserve better data?"): 4777 N is the lower assumed eye strength. The break test decides; no new search and no home test.
- `docs/ballistics/cord/parts.json` (axle 951.6 MPa in bending); `docs/cad/CAD-RESYNC-LAST/effort_src.json`.

## Lock lines
`run2/lock/0_rules_and_sources.md` rule 28; `run2/lock/2_build.md` "Settled 12-24 (DRYFIRE-SETTLE)".

## Files
- Change: `px2_twin/effort/rows.json`, `px2_twin/effort/test_effort.py`, the tests that pin the changed rows, `docs/handoffs/EFFORT-EYE-AXLE.md`
- Must not change: loads, sims, any other row's allowable

## Numeric rules
- Ledger #28

## Steps
1. Cable eye: judge the row on 4777 N, labelled assumed, naming 7200 N as the other estimate. Do the same check for the string's eye (6000 N): same basis as DRYFIRE-SETTLE's, or say why not.
2. Cam axle: add a bolt-only fatigue row on the table's stress and limit; remove the skip in `test_rows_are_not_below_the_design_table`.
3. Anywhere else a page, card or scorecard row still shows the 7200 N verdict: list it, and move it when it is the same row's data.
4. Shot and dry fire, old against new, for both parts; one look at the Effort page.

## Done when
Page and DRYFIRE-SETTLE give the same u for the cable eye, the axle shows its fatigue u in the design shot, and no skip is left.

## Size and budget
- Size: 0.5 agent-hour. Test budget: 15 min. Memory class: medium. needs_sw: none. Audit tier hint: light

## Depends on
- CAD-RESYNC-LAST: it rewrote these rows and tests

## Out of scope; stop and park if
A new strength source, a change of the cord, or a limit made easier.
