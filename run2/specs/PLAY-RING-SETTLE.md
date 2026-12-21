# PLAY-RING-SETTLE: after a shot in Play, the wobble runs on until everything has settled, like in the timeline

## Why
Gabriel 12-21: "Play mode needs to play the end of shot wobble for longer until it all settles, like the timeline does. Can this be a quick fix?" Keep it a quick fix: find the one cause, change that.

## Inputs to use, not re-derive
- Play: `px2_twin/web/3d/toy/shot_play.js` (`RING_SLOW` 1/20, `EASE_MS`, `SETTLE_WALL_S` 0.8 s, `P.tEnd_s`), `toy/mode.js` (dry-fire note, grab rule near line 1308), the toy pack `part=shot`.
- Timeline: `px2_twin/core/cycle_adapters.py` (`after_shot.ring_down`, `RING_SHARE`, `dry_fire_ringdown`).
- Both use `px2_twin/sims/shot_dynamics/ringdown.py`: ends when limb tip and nock stay under 5 % of their first swing for 20 ms, cap 200 ms.

## Lock lines
DESIGN_LOCK "Gabriel's two rules": honest labels; the look is locked, a visible change beyond the one he asked for ships off by default.

## Files
- Read: above
- Change: Play's replay code (and the toy shot pack's baking only if it is what cuts the motion short), `px2_twin/web/3d/test_toy_shot.py`, `docs/handoffs/PLAY-RING-SETTLE.md`
- Must not change: `ringdown.py` and every sim number; the timeline; the shot before the ring-down; the slow-motion setting

## Numeric rules
- none: display and replay length only

## Steps
1. Measure first, with numbers, for the 190 gr bolt, one other bolt and the dry fire. For Play and the timeline: the last ring-down time drawn (ms of bow motion), the seconds it takes on screen at the default speed, and the limb-tip and nock swing left at that moment. Output: one table.
2. Name the cause from the table. Check: Play's pack ending before the timeline's ring-down (thinning, `R.t1`); the dry fire ending at the audited run's end while the timeline has `dry_fire_ringdown`; the 0.8 s blend covering a wobble that is still visible; a faster clock on screen.
3. Fix that cause so that Play draws the ring-down to the timeline's end time and comes to rest the same way, with a bolt and dry. A drawn part that is not simulated keeps its "display only" label; a dry-fire text that is no longer true is corrected. Output: the same table, after.
4. A test compares Play's drawn end with the timeline's ring-down end, bolt and dry, and fails on today's code. Check that the lever can still be grabbed during the wobble.

## Done when
Bolt and dry: Play's wobble ends within one timeline sample of the timeline's, lasts at least as long on screen, and has no jump at rest; no sim number changed; the agreement walk (`test_toy_accuracy.py`) and the grab-again rule pass.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 30 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
The timeline and Play already match in time and on screen: park with the table, the ask then means a longer simulated wobble. Don't restyle or retime anything else.
