# BOW-JUMP: the drawn bow no longer jumps when the carriage hooks let the string go

## Why
TIMELINE-GAPS and coord/play-accuracy-2 (12-23): in Play the bow (limbs, cams, cables) jumps by about 1.6 mm at the moment the hooks hand the string to the nut (1.3 mm before the 12-23 merges). Left out there because it needs the bow's whole pose on the hooks. Gabriel wants the twin to show a functional crossbow; a jump is a pose neither solve has.

## Inputs to use, not re-derive
- `docs/handoffs/TIMELINE-GAPS.md`, `docs/handoffs/TOY-ACC.md` (rows E1 to E7), `px2_twin/twin/timeline_gaps.py` (the timeline already cocks on Play's hooks table), `px2_twin/web/3d/toy/mode.js`, `latch.js`, `live_sample.js`, `px2_twin/decock/` (the way back uses the same states).
- The hooks table and the hand-over table of the toy pack: which columns each has. Agent's estimate: about 20 columns plus the string shapes, in Python and in JS.

## Lock lines
DESIGN_LOCK "Gabriel's two rules" (nothing else in the look changes); ledger rows of the string force and strain channels stay as they are.

## Files
- Change: the toy pack builder, Play's sampler, `timeline_gaps.py`, their tests, the TOY-ACC table, `docs/handoffs/BOW-JUMP.md`
- Must not change: forces and strains already established; any limit; the shot after the break

## Numeric rules
- Drawn limb tip, cam and cable points move by no more per 1 mm of lever travel across the hand-over than they do just before and just after it (guideline: at most 0.1 mm of extra step), in Play and on the timeline, cocking and de-cocking.
- Play against timeline: TOY-ACC's tolerances, no new exception row.

## Steps
1. Measure the jump per part, at the hand-over, both ways. Output: table (part, mm).
2. Say what causes it: two solves of the same state, or states that really differ (string on two hooks against string on one nut). If part of it is real motion, it is drawn over the lever travel where it happens.
3. Give the hooks table the missing pose columns from the same solve as its forces; no blending between two solves unless both are within the tolerance above.
4. A test on the step across the hand-over, both ways, on `p2_sized` and `p2_pick`.

## Done when
The step across the hand-over is within the rule above in Play and on the timeline, with a test, and nothing else in the pictures or numbers moved.

## Size and budget
- Size: 2.5 agent-hours.
- Test budget: 25 min (`test_toy_accuracy`, `test_toy_loads`, `test_toy_decock`, `test_timeline_gaps`)
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- nothing open: PLAY-DECOCK and TOY-SAFE are merged.

## Out of scope; stop and park if
New bow physics, the shot. If the two solves differ by more than 1 % in force, park with the numbers.
