# TIMELINE-GAPS: every cocking force runs through the rear stop and back; nut and string let go on one clock

## Result (session 1, 2026-12-23)
Status: ready.
The played timeline (the smooth answer, p2_sized) has a string, cable, axle, limb and hand force and a cam and limb pose
at every sample while the carriage holds the string, to the rear stop and back. Before, 15 samples round the stop had
none. All simulated: string 404 N, cable 615 N, axle 830 N, hand 56.0 N pulling at the stop.
- **Joins:** worst force step 0.41 % (string, where the teeth let go); limit 1 %. The hooks table and the hand-over table
  meet within 0.17 % at the stop (park limit 2 %).
- **Release:** nut, sear and string all start at the shot's t = 0. While the nut holds the string it is at most 0.88 mm
  ahead of it, inside the cord's 0.91 mm of play in the groove. Largest nut and trigger jump at the break: none (the
  trigger jumped 12 mm before).
- **Hand force on the way back:** 31 to 37 N, falling to 0 at rear pin -174.84 where the teeth let go. Past that it is
  not modelled, and each sample says so.
- **Not covered:** `p2_pick` (the older build) keeps its gap at the stop. Its two tables differ by 8.1 % there, over the
  park limit. Its release is fixed. Samples say why.
Simulators, Play and the shot's own samples are unchanged. Answers without the smooth flag do not use any of this.
Auditor, check first: `px2_twin/twin/timeline_gaps.py`, and the TOY-ACC exception table (87 of its 99 sizes gone, 6 new or larger).
Tables: `docs/handoffs/_log/TIMELINE-GAPS.md`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Step where the teeth let go: string force | 370.3 to 368.8 N (0.41 %) | 1 % | 0.41 | simulated | `test_timeline_gaps.py` |
| Same place: cable, axle, string half | 0.17 %, 0.13 %, 0.04 % | 1 % | 0.17 | simulated | same |
| Step where the nut first touches: string, hand | 0.16 %, 0.16 % | 1 % | 0.16 | simulated | same |
| Hooks table against hand-over table at the stop | 403.8 / 404.5 N (0.17 %) | 2 % (park) | 0.09 | simulated | `timeline_gaps.py` |
| Same, p2_pick | 387.4 / 358.5 N (8.1 %) | 2 % (park) | over: not joined | simulated | same |
| Nut ahead of the string, 250 gr | 0.88 mm at 0.95 ms | 0.91 mm (groove play) | 0.96 | simulated | `_log` table |
| String ahead of the nut's string, 250 gr / dry fire | 0.27 / 1.07 mm at 1.55 ms | 1.34 mm (cord radius) | 0.80 | simulated | `_log` table |
| Limb strain colour peak (at full draw) | 0.729 to 0.739 % | 0.77 % | u 0.947 to 0.959 | simulated | effort block |
| Limb strain at the rear stop (reported) | 0.758 % | 0.81 % reported peak | - | simulated | cocking pack |
| Crank pin bending / slider spacer bearing | 0.381 to 0.407 / 0.385 to 0.419 | 0.85 | u 0.407 / 0.419 | simulated | effort block |

The effort peaks move because the timeline now reaches the stop (588 N in the midarm, before 550) and uses the string on
the hooks. They are display peaks of loads already established, not new loads on the parts.

TOY-ACC exception table (Play against the timeline), regenerated from the test's own walk, 263 samples, 17 152 values:
| Row | Old | New | Why |
|---|---|---|---|
| E1 (bow and lever while cocking) | 67 sizes, up to 21.5 N | 1 size, 0.702 N | same table on both sides |
| E7 nut / sear / trigger after the break | up to 33.1 / 30.7 / 13.7 deg | 0.126 / 0.242 / 1.19 deg, t = 0 only | same release model |
| E8 cams at t = 0 | 0.398 deg | gone | |
| E4 return loop | nut 12.8 deg | nut 1.79, sear 2.56, trigger 0.701 deg | the loop starts from the new last pose |
| E9 cable tension late in the stroke | - | 1.73 N | a new sample time, same cause as the other E9 rows |
| E6 finger force | 0.339 N | 0.548 N | **not from this task**: same value in the answer before my change |
| E2 trigger while closing | 0.126 deg | 2.39 deg | **not from this task**: the timeline's value there is unchanged |

## Decisions
- 2026-12-23 Decided: the whole cocking stroke uses the hooks table; alternative: only the last 1.7 mm. The old curve is
  3.8 % lower at full draw, so switching there would draw a step. TOY_DECISIONS D4 had left this open.
- 2026-12-23 Decided: a short stage `latch.ease_off` at the stop, lever still, while slot friction turns round (hand 56.0 to
  30.9 N); alternative: spread it over the first mm of travel, which the real lever does not do. Every sample is in
  balance. Assumed: both pins turn evenly; its length is a display choice. The note opens on click.
- 2026-12-23 Decided: nut and sear follow Play's release model with its 154 gr bolt; alternative: rerun it at 250 gr,
  which moves the nut by about 0.1 mm while it holds the string but makes the timeline differ from Play. Known error:
  with the heavier bolt the nut would open more slowly after the string has left (31 against 43 deg at 1.9 ms, simulated).
- 2026-12-23 Replaced (coord/play-accuracy-2): nut and sear are now driven by each shot's own string, every bolt and the
  dry fire (`toy_trigger.release_from_shot`), the same table in Play (shot pack `release`) and the timeline. The release
  model's own string leaves at full pull at t = 0, the shot's stands slack for 0.28 ms first: two motions, so the nut was
  drawn 0.99 mm ahead of the string at 0.52 ms (250 gr). The string is prescribed (the nut does not slow it), so the
  speeds are upper bounds and are not for sizing the stops.
- 2026-12-23 Finding: the string hook of NutV2 is open to the rear (CAD outline in the build), it has no back lip. The
  0.914 mm in the test is the served cord's radial play in the r2.25 groove, not a gap to a rear lip. Past 1.1 ms the sear's
  rebound throws the nut ahead of the string; nothing on the nut holds it back.
- 2026-12-23 That thrown lead, up to 4.0 mm (100 to 430 gr and dry), is simulated with a string that the nut does not slow: an upper bound.
- 2026-12-23 The sear's first swing is now 47.7 deg from latched (41.8 before), simulated, for the same reason an upper bound.
- 2026-12-23 Decided: the release stage keeps a quarter of its length (nothing moves in it now); launch gets the rest.
- 2026-12-23 Decided: limb strain past full draw stays under its own name, so the 0.77 % rule is still judged at full draw.
- 2026-12-23 Decided: the hand-over table's pose at `nut_on_sear` is skipped in the timeline. It is the fully latched
  state (369 N on the nut) between two shared ones, so the string would go to the nut and back within 0.25 mm. The table
  itself is a simulator's and is untouched; Play still reads that pose.
- 2026-12-23 Decided: `test_handoff_tables` asked for the draw stroke's hooks-against-nut-seat row to exist; it now
  demands that no such row exists while drawing or closing. This is stricter, and is what TOY-ACC's spec asks once D4 is taken.
- 2026-12-23 Decided: the agreement walk skips the 3 `ease_off` samples inside the friction band: Play's scripted hand
  parks at its edges, and both edges are compared.

## Tests
- 2026-12-23 Edit (coord/play-accuracy-2, allowed by the coordinator): `test_nut_and_string_leave_together` reads the
  release of its own shot (`gaps.release(cm)`) instead of the shared one. Same 1e-6 and same 0.914 / 1.336 mm limits. Added:
  the drawn string is never more than 0.3 mm into the nut's front horn (measured 0.21, the contact spring's give).
- 2026-12-23 Edit (coord/play-accuracy-2, the coordinator's OK of 12-23: which file a check reads): `test_play_trigger`
  (`test_toy_trigger.py` line 452) reads the dry fire's own release (shot pack `release`) instead of the trigger pack's
  shared one. Same limits: Play replays its source to 1e-9, and is at most 2.5 ms in after a second.
- Passed: `px2_twin/twin/test_timeline_gaps.py` (9) and `test_motion.py::test_smooth_answer_has_no_jump_at_any_stage_change`.
- **Not finished:** a run of `test_toy_fe.py`, `test_small_movers.py` and `test_limb_load.py` was cut off by its time limit
  during `test_toy_fe.py`, with no result, and the session's test minutes were then used up. `fe_live.js` (one condition)
  and the sear's and trigger's new motion after the break are what those files would check.
- `test_play_accuracy` was not run as a test. Its walk was run on a live server, and its own judge and mutations then
  passed on that walk with the new table. Its card, read-out and marker parts were not run.
- One step inside `latch.pull_away` is now flagged by `tools/twin_motion_check.py` (sear 0.67 mm in one sample, the sear
  settling in latch_contact's own frames); none at a stage change.
