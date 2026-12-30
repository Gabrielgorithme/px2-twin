# DRYFIRE-RING: a dry fire keeps moving until it settles, in the timeline and in Play, from a computed motion

## Why
Gabriel 12-21, after PLAY-RING-SETTLE: "Why does the dry fire stop early? Thats not a priority but it should last as well". Both views stop at 6.84 ms, 0.17 ms after the string crosses brace, because the twin's dry-fire run ends there: past brace its bow pose was a straight-line guess.

## Inputs to use, not re-derive
- `past_brace.py` (repaired by DRYFIRE-EA-LOAD): solved poses past brace; its study runs reach 8.5 ms and cover the first string stop.
- `docs/handoffs/DRYFIRE-EA-LOAD.md` and `DRY-LOADS.md`: after the first stop the string goes slack and is thrown forward (over 100 mm in some runs), off the table. That rebound is not modelled.
- `ringdown.py`: the bolt's ring-down, its settle test (5 % of the first swing for 20 ms, cap 200 ms) and its damping. The twin asks for `dry_fire_ringdown` already (`twin/service.py`, `core/cycle_adapters.py`).
- `docs/handoffs/PLAY-RING-SETTLE.md`: how Play and the timeline time the wobble, before/after table.

## Lock lines
`run2/lock/2_build.md` (search "Dry fire"); DESIGN_LOCK "Gabriel's two rules": honest labels, no visible change beyond the one he asked for.

## Files
- Read: above
- Change: `px2_twin/sims/shot_dynamics/` (past-brace use, a slack string, the dry ring-down) with its tests, the dry-fire part of `core/cycle_adapters.py`, `twin/service.py` and `web/3d/toy/shot_play.js`, the dry-fire texts, `docs/dryfire/ring/` (new), `docs/handoffs/DRYFIRE-RING.md`
- Must not change: every bolt-shot number and motion; the dry-fire loads of DRYFIRE-EA-LOAD (first-stop peaks) and the load case (G3, Gabriel's); the shot before brace; the slow-motion setting

## Numeric rules
- Ledger row 13, real limit: step and half step agree, energy closes
- Display: motion ends by `ringdown.py`'s own settle test, or at its cap with that said

## Steps
1. Say what the model needs after the first stop: a string that can go slack and catch again, poses over the whole range reached, damping (its source or `assumed`). Output: a short list with what exists already.
2. Build the smallest model that carries limbs, cams and string to rest. A slack string carries no tension; its drawn curve is a drawing, not a result, and is labelled so. Check: energy closes, half step agrees, the first-stop peaks equal DRYFIRE-EA-LOAD's.
3. Feed it to the timeline and to Play through the same path as the bolt's ring-down, same clock. Correct the texts that say the motion is not modelled, and say what is assumed. No drawn part passes through another without being reported.
4. Table before/after: end time, seconds on screen, swing left at the end, timeline and Play. A test fails on today's code.

## Done when
Dry, both views run past brace to the settle test, end within one timeline sample of each other and come to rest without a jump; the bolt shots are byte-equal in their numbers; the labels say what is simulated and on which assumptions.

## Size and budget
- Size: 3 agent-hours.
- Test budget: 45 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- DRYFIRE-EA-LOAD: its repaired past-brace poses.

## Out of scope; stop and park if
No motion is invented to fill the time. If the rebound cannot be computed honestly in this size, land the part that can (to the end of the first stop, about 8 ms), and park with what is missing. Part strength in a dry fire is DRYFIRE-REJUDGE's.
