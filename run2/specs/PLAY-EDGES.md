# PLAY-EDGES: going into and out of Play, and a failed download, must not leave the twin half working

## Why
A code review on 12-22 traced seven ways the page can go wrong. They were read, not run. Gabriel, 12-22: the twin comes first, "displaying a functional crossbow". His recent reports (string not shooting, lever that could not be grabbed, Reset that did not help) are the same kind of fault.

## Inputs to use, not re-derive
- `docs/twin/REVIEW_TWINCODE_2026-12-22.md`: findings 1, 2, 4, 5, 6, 7 with clicks, lines and proposed fixes. Finding 3 only if TOY-FE-SHOT did not already fix it.

## Lock lines
`run2/DESIGN_LOCK.md` rule 2 (look locked; speed work changes nothing visible), "Tests: who may change what".

## Files
- Change: `px2_twin/web/3d/` where each cause is, tests for them, `docs/handoffs/PLAY-EDGES.md`
- Must not change: simulators, data, existing assertions (step 4 only adds), the look

## Numeric rules
None.

## Steps
1. Reproduce each finding on the page by delaying or failing the request it names. Output: table finding / reproduced or not / what is seen. Not reproduced: say so and change nothing for it.
2. Fix the reproduced ones at their cause; a request that still fails after a few retries says so in plain words on the page. Output: one test per fix that fails before and passes after, sharing one browser and one server.
3. Play after a late answer, a failed file and a Reset: lever, trigger, string and bolt all work. Output: the same check after each.
4. `test_toy_fe.py` (TOY-FE-SHOT's auditor, 12-22): `READ_JS` skips a part still 'loading', and `shot_running` is read without `settle()`, so a part that stays grey passes unseen. Add, removing nothing: after `settle()`, RiserLeft#1, RiserRight#1, RearLimbHolder#1 and #2 are present in mode 2 in `shot_running_2`. Output: fails with one part's file blocked, passes without.

## Done when
Every finding is fixed with a test, or shown not to happen.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 25 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- TOY-FE-SHOT, TWIN-LABELS: the same page files.

## Out of scope; stop and park if
A fix would change the look or slow the first lever pull.
