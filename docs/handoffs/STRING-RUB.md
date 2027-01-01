# STRING-RUB: none of the ten is a real rub; the one drawing fault the 3D view showed is fixed

## Result (session 2, 2027-01-01)
Status: ready. All numbers: simulated poses of `p2_sized` on the CAD mesh `px2_2027-01-01`. No CAD, force or shot changed.
- **The ten** (raw answer, listed again exactly at 121 samples): 5 are the cable lying in its cam groove, as meant; 4 are the string at the slider teeth in an answer the 3D view never plays; 1 is the cable in the cam after the shot, a drawing fault.
- **Cable after the shot, fixed (timeline and Play):** its end was kept from rest while the cam turned 3 deg further, 1.08 mm deep. It now leaves its disc where the cam is: 0.02 mm, the same touch as at rest. Only that end moves, 1.18 mm at most; every other field of all 382 samples is identical. In Play its force arrow had moved with it (up to 1.15 mm, caught at merge); it is back on the sim's own point, as in the timeline.
- **Slider teeth, 1.86 mm:** the raw answer runs the string straight past the nut. In the view it lies on the tooth, 1.336 mm off, which is the served string's own radius.
- **The tool** now asks for the answer the view plays (`--raw` for the other) and prints why a contact is wanted. Its tolerance is unchanged.
- **Two contacts the old list missed, both on the page's answer:**
  - **String through the nut's jaw as it opens, 1.70 mm: a drawing fault, not fixed.** See "Left open".
  - **String 1.29 mm into the bolt guide while ringing after the shot: a real touch, already judged.** STRING-FRONT: it happens in every shot, the guide stands it (u 0.44, its pocket in the plates 0.69), no shape change.
- Auditor first: `docs/string_rub/causes.png`, then `cable_end_past_brace` (`cycle_adapters.py`), its twin `cableEndPastBrace` (`toy/shot_live.js`), and `WANTED` in `string_clearance.py`.

## The ten
Depth in mm of the cord as drawn (string 1.895, cable 2.243). The tool gives left and right cams one line, the two plates a line each.

| # | Where, when | Depth | Cause | Kind |
|---|---|---|---|---|
| 1, 2 | String, left / right slider tooth, x -181, y 5, z 24.8, as the nut takes over | 1.86 | raw line straight past the nut, tooth ignored; gone in the view's answer | drawing (raw only) |
| 3, 4 | String, left / right tooth, x -149, y 4.5, z 24.8, latch closing | 0.50 | raw line at the latch sim's string point, 0.7 mm too far forward and 0.7 too low in the notch; gone in the view's answer | drawing (raw only) |
| 5 | Cable, both cams, x -78, y 136, after the shot | 1.08 | end kept from rest while the cam turns on | drawing, fixed |
| 6-10 | Cable, both cams: rest, carriage coming forward, draw, latch closing, pull-away | 0.020-0.024 | on its groove floor; the mesh's flats across the R1.5 round stand 0.0285 proud | wanted |

## Numbers
| Quantity | Value | Limit / target | Label | Source file |
|---|---|---|---|---|
| Cable's end off its disc (R10.621) past brace, timeline | 0.000 mm | 0 | simulated | `docs/string_rub/results.json` |
| Same in Play, 19 samples past brace, 250 gr | 0.000 mm | 0 | simulated, read from the page | `docs/string_rub/play_cable.py` |
| Cable in the cam after the shot, old / new | 1.077 / 0.014 mm | 0.03 | simulated | `results.json` |
| String to slider teeth in the view's answer, drawn bare | 0.38 mm clear | > 0 | simulated | `results.json` |
| String in the nut, trigger pull / release / launch | 0.17 clear / 1.70 / 1.16 mm deep | - | simulated | `results.json` |

- The earlier report said 1.57 mm for the plates; I read 1.86 at 61, 121 and 241 samples and did not find where 1.57 came from. Same places, same cause.
- KNOB-B-CAD's 4.0 mm3 of cable in the cams in his CAD is not a rub either: STR-MODEL-CAD traced such overlaps to cords drawn for a cam pose about 0.1 mm off. Read from that handoff, not measured again.

## Left open
The string in the nut: at the trigger break the drawing passes from the string bent round the nut's two jaws to the shot sim's line, a V from the bolt's nock straight to the cam. The nut has not turned yet, so the V cuts the jaws until it has opened about 30 deg, 1.35 ms after the break. The sample just before, same nut angle and string position, clears it. Not small: keeping the string round the jaws until they let go moves a visible jump of the legs into the launch, in the timeline and in Play.

## Tests
Passed: `test_cycle_contract.py` 34 (1 skipped), `test_twin_ring.py` 11, `test_toy_shot.py` 2 (`pure`, `test_play_shot`), `test_string_clearance.py` 8, two of them new. Session 2, after the arrow fix: `test_toy_loads.py` 7 (not slow, the merge failure `test_play_arrows_and_the_bolt_sliding_in` among them), `test_toy_shot.py` 2 (`pure`, `test_play_shot`), `play_cable.py` again 10.621 mm past brace. A first `test_play_shot` run was cut off at 400 s while Play baked its data. Not run: the rest of `test_toy_shot.py` and the other browser tests.

## Decisions
- 2027-01-01 Decided: cable end recomputed past brace, in the raw answer too; alternative leave it held (STRING-PATH-REAL, 12-22); why: this spec asks for it, and it is one tangent.
- 2027-01-01 Decided: the cable keeps its "held" mark and the force arrow the sim's own point; why: another mark would change its look, and no force may change. Play does the same since session 2 (`live.cablePull`, `toy/arrows.js`).
- 2027-01-01 Decided: the raw answer's string line stays, the tool stops asking for it; why: nobody sees it, its values come from elsewhere.
- 2027-01-01 Decided: wanted contacts stay on the list with their reason, at most 0.03 mm deep and the cord's centre outside; why: a real fault at the same place still shows.

## Next steps
None for this task.
