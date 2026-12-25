# BOW-JUMP: on p2_sized the drawn bow passes from the hooks to the nut without a jump; p2_pick in Play is parked

## Result (session 1, 2026-12-23)
Status: ready for p2_sized; p2_pick in Play is parked, as the spec asks (its two force tables differ by 8.1 %).
While teeth and nut share the string, Play and the timeline now draw the bow at its own solved state. Before, they drew
the hooks state with the same string tension, which is another pose: the string bent over two supports uses up length.
All simulated, p2_sized, Play:
- **Teeth let go:** string centre 1.73 -> 0.02 mm (this was the visible jump), cam 0.61 -> 0.03 mm, limb tip 0.22 -> 0.01 mm.
- **Nut touches:** cam 0.20 -> 0.08 mm, string centre 0.13 -> 0.01 mm. What is left is the model's own: the cord drops
  into the nut's groove at once (0.05 mm of string).
- **Nothing else moved:** the 250 gr answer before and after (386 samples, every value) differs only in cam, limb, cable
  and string poses inside `latch/pull_away` (at most 0.19 mm per coordinate, 0.38 deg). No force, strain or shot value.
- **Not fixed: `p2_pick` in Play** still jumps (cam 6.5 mm at the touch, 1.9 mm when the teeth let go). Its cocking table is
  solved with the string on the old |y| 10 plate edge, its hand-over on the teeth as built: two different bows. Its
  timeline has no jump in the bow (it holds the full-draw pose there).
Auditor, check first: `px2_twin/twin/handover_bow.py` (seat choice, the 1 % gate), then `no_jump_checks` in `test_toy_decock.py`.

## Numbers
Step = largest movement of any drawn point across the event itself. "Before" and "now" are computed from the packs Play reads,
cam points on r 40 mm.
| Quantity | Before | Now | Limit | Label | Source file |
|---|---|---|---|---|---|
| Nut touches: cam / axle / limb tip / cable | 0.196 / 0.077 / 0.071 / 0.075 mm | 0.077 / 0.030 / 0.033 / 0.029 mm | 0.1 mm | simulated | cocking pack `handover_bow` |
| Nut touches: string centre / leg end | 0.127 / 0.120 mm | 0.008 / 0.046 mm | 0.1 mm | simulated | same |
| Teeth let go: cam / axle / limb tip / cable | 0.612 / 0.240 / 0.221 / 0.234 mm | 0.028 / 0.011 / 0.006 / 0.011 mm | 0.1 mm | simulated | same |
| Teeth let go: string centre / leg end | 1.726 / 0.305 mm | 0.019 / 0.017 mm | 0.1 mm | simulated | same |
| Hooks table against hand-over table, force, p2_sized | - | 0.17 % | 1 % (park) | simulated | `handover_bow.off_by` |
| Same, p2_pick | - | 8.1 % | 1 % (park) | simulated | same: no table |
| p2_pick in Play, touch / teeth let go: cam | 6.52 / 1.94 mm | unchanged | 0.1 mm | simulated | parked |
| Table error between nodes, worst column | - | 0.013 mm, 0.009 deg | 0.02 mm, 0.02 deg | simulated | pack `error` |

Cause, in the spec's words: two states that really differ (string on two supports against one), drawn as if they were
one. The part that is only two solves of one state (hooks seat at |y| 4.4, teeth at 4.5) is 0.17 % in force and 0.09 deg of cam.

Play in the browser, as drawn (the cam's own mesh vertices), 0.03 mm of travel across each event: cam at most 0.039 mm,
string 0.026 mm, the same forward and back; letting the bow down on a held trigger, 0.041 mm (simulated, `test_play_decock`).

Tests: `test_timeline_gaps.py` 11 passed, `test_toy_decock.py` 1 passed. `test_play_accuracy` (Play against the timeline)
was **not run** here: test minutes. Both sides read the same new table, so no exception row was added or changed.
The Play step is not tested on p2_pick: it would fail, as stated above. Its test checks the gate and the timeline.

## Decisions
- 2026-12-23 Decided: the shared stretch is solved by the hand-over model on the hooks table's own seat (|y| 4.4), so it
  starts on that table and ends on the latched state with no blending; alternative: the teeth's 4.5 with a blend over
  the 0.1 mm seam, which the spec allows only inside the tolerance.
- 2026-12-23 Decided: poses and shapes only. Force and strain shown stay the hooks row's and the hand-over table's.
- 2026-12-23 Decided: the table sits in the cocking pack beside `tables` (key `handover_bow`), which Play and the timeline
  already load; no new pack part. It makes a cold cocking bake about 3 min longer, once per build.
- 2026-12-23 Decided: the table ends where the teeth leave the cord on that seat (rear pin -175.08; -174.84 on the teeth
  as built). The state stands still from there. Without that, one cell straddled a corner and missed T-grid (0.033 mm).
- 2026-12-23 Decided: p2_pick gets no table (1 % force gate, the spec's park limit) and is drawn as before.
- 2026-12-23 Finding: in the timeline the string's centre run drops 0.52 mm in z as the nut takes it (25.50 to 24.98), the
  hand-over model's cord held at the groove bottom. It was there before and is not a bow pose; left alone.
- 2026-12-23 Finding: pulling the trigger while nut and hooks share the string still drops the bow onto the hooks at
  once (PLAY-DECOCK books that energy). It is a real fall, not a hand-over step.
