# TOY-FE-SHOT: in Play, some stress colours are not scaled during the shot, or the test is behind

## Why
`px2_twin/web/3d/test_toy_fe.py::test_toy_fe` fails on an assertion on main (12d116bb here, 604df09f on Winder): 8 or more mismatches in state `shot_running`, for example `RiserLeft#1 status not_scalable != live scaled`, `uFeScale 1 != 1.427815`, the same for `RearLimbHolder#1`. Either Play stopped scaling those colours by the live load, so Gabriel sees wrong stress during the shot, or a deliberate change left the test behind. Cause not known.
`test_toy_accuracy.py::test_play_accuracy` also failed (websocket timeout on a PC at full load here; no reason kept from Winder).

## Inputs to use, not re-derive
- `px2_twin/web/3d/toy/fe_live.js` (lines about `not_scalable`), `toy/shot_play.js`, `test_toy_fe.py`; merges to look at first: DRYFIRE-RING 84e1a778 (12-22 08:53), PLAY-CONTACT-FREEZE 55c8eda1, PLAY-FIRST-PULL-SMOOTH 20398f6c, and the field registry entries of the riser and holder.

## Lock lines
`run2/DESIGN_LOCK.md` rule 1 (honest numbers), rule 2 (look locked), "Tests: who may change what".

## Files
- Change: `px2_twin/web/3d/toy/` where the cause is; `docs/handoffs/TOY-FE-SHOT.md`
- Must not change: assertions and tolerances of the two tests; the registry to get a pass; the smooth first pull (PLAY-FIRST-PULL-SMOOTH's numbers)

## Steps
1. Reproduce once; list every mismatching part, state, value shown against value expected. Output: table.
2. The merge that did it, by the code or by one or two runs of older commits, never a long bisect. Output: commit and line.
3. Page wrong: fix it, and say what Gabriel saw and for how long. A deliberate, recorded change: quote it and park with the exact test edit proposed, not made.
4. `test_toy_accuracy.py` once with little else running (CPU under about 50 %). It passes: say so. It fails on an assertion: name it and park that part, no fix here.

## Done when
`test_toy_fe.py` passes with its assertions as they are, and `test_play_accuracy` has a verdict from a quiet PC.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 25 min.
- Audit tier hint: full

## Depends on
- LIMB-DRAW-OFF: it changes the FE drawing code.

## Out of scope; stop and park if
The fix would change the look or slow the first lever pull.
