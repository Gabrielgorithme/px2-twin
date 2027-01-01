# STRING-JAW: the drawn string goes round the nut's jaws until they let it go

## Result (session 1, 2027-01-01)
Status: ready. All numbers: simulated poses of `p2_sized` on the CAD mesh `px2_2027-01-01`, string drawn bare (1.895 mm). Drawing only: no CAD, force, bolt position or time changed.
- **Cause:** from the break the shot sim's string is a straight V from the nock to the cam. It was drawn as such while the nut was still closed.
- **Now:** the string is drawn round the jaws, no further forward there than the nut's horn allows at that opening. Once the release model lets it go (1.36 ms, 250 gr) it eases onto the sim's V over 3 mm of string travel. Same rule in the timeline and in Play.
- **String in the nut:** was 1.70 mm deep (timeline) and 1.16 mm (Play). Now it never touches: 0.06 mm clear at the closest, 1.0 ms after the break.
- **No clash is left at release.** The one unexplained contact `string_clearance.py` still lists is the known 1.29 mm on the bolt guide in the ring-down (STRING-FRONT, already judged).
- **Legs:** the largest step between two launch samples is unchanged, 13.7 mm. Inside the changed stretch it is 1.75 mm.
- **Everything else identical**, field by field, for 190, 250, 400 gr and the dry fire: only the two string shapes of 17 to 19 samples (release, and launch to 1.75 ms at 250 gr) differ.
- Auditor first: `jaw_half` / `jaw_weight` (`cycle_smooth.py`), `_sm_jaws` (`cycle_adapters.py`), their twins `jawHalf` / `jawWeight` (`toy/shot_live.js`) and `jawsOf` (`toy/shot_play.js`).

## Numbers
Negative depth = clear. "Play" is read from the page every 0.025 ms up to 1.5 ms, with the nut posed by the same release model.

| Quantity | Old | New | Limit | Label |
|---|---|---|---|---|
| String in the nut, timeline, 250 gr, and between its samples | 1.70 mm | -0.06 mm | 0.03 | simulated |
| Same in Play, 250 / 400 gr / dry fire | 1.16 / 1.14 / 1.15 mm | -0.06 / -0.07 / -0.08 mm | 0.03 | simulated |
| Largest leg step, launch, 190 / 250 / 400 gr / dry | 14.7 / 13.7 / 13.6 / 18.1 mm | the same | not larger | simulated |
| Largest leg step in the changed samples, same four | - | 1.74 / 1.75 / 1.81 / 1.98 mm | the row above | simulated |
| Fastest leg in Play up to 3 ms, 250 gr (whole launch: 40.7 both) | 11.7 mm/ms | 17.9 mm/ms | 40.7 | simulated |
| Play against the timeline's rule, same instant | - | < 0.001 mm | 0.05 | simulated |

- Without the horn's limit the string would be 0.05 mm in the jaw at 1.0 ms: the shot sim does not feel the nut and runs up to 0.22 mm ahead of it (250 gr). So at the jaws the string is drawn up to 0.22 mm behind the nock. That is the gap between two separate models, not a clash.
- The tension arrows keep the sim's own direction, so the drawn leg is slightly off the arrow until the string is let go.

## Found on the way
Play took the nock's kink from the second point of the timeline's first shot sample, which now lies on the jaw. My first version therefore drew a 2.81 mm kink in Play after the release. Fixed: `shotConstants` reads it from the first sample on the sim's own line. `test_play_shot` now compares Play's string with the timeline's, point by point.

## Tests
Passed: `test_string_clearance.py` 9 (1 new), `test_timeline_gaps.py` 13 (2 new: the string against the CAD nut, bolt and dry fire), `test_cycle_contract.py` 34 (1 skipped), `test_twin_ring.py` 11, `test_toy_shot.py` 3 (the two file checks, `test_play_shot`), `test_toy_loads.py` the arrow test, `test_motion.py` 4 (not slow). Not run: `test_line_endings.py` (the orchestrator's), the other browser tests.

## Decisions
- 2027-01-01 Decided: let go at the release model's own `string_clear_ms`; alternative a fixed 30 deg of nut turn; why: it follows each bolt, and the nut's rebound cannot pull the string back.
- 2027-01-01 Decided: ease over 3 mm of travel (assumed, display only); alternative a switch in one sample; why: no visible jump in Play's slow motion.
- 2027-01-01 Decided: only in the answer the 3D view plays; the raw answer keeps the sim's V; why: nobody sees it, and it is the sim's own line.

## Next steps
None for this task.
