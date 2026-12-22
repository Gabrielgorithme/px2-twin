# TOY-ACC-PER-QUANTITY: each allowed Play-timeline difference has its own quantity, segment and sign; E10 gone

## Result (session 1, 2026-12-22)
Status: ready.
Decided: the closer cushion's angle now comes from a tangent that is continuous along the closer-rod path, the same in
`px2_twin/core/cycle_smooth.py` (`_path_tangent`, VERSION 1.3.1) and `px2_twin/web/3d/toy/cushions.js`: at a vertex the
bisector of its two segments, in between a linear blend. The tie behind E10 is gone: samples 24 and 168 (same pose)
gave -2.150 and -2.231 deg, now both -2.191 deg. Largest change on the timeline 0.110 deg (sample 185, stow/tilt),
0 mm (simulated; park limit 0.3 deg / 0.1 mm). Rear and front cushions unchanged.
The exception table in `docs/handoffs/TOY-ACC.md` is now 8 causes and 42 rows, one exact quantity each, with a size per
segment (90 in all), re-measured by the walk, rounded up to 3 figures, none larger than before. The hand force went
from 21.5 N (the string's size) to -0.469/+2.65 N in draw/draw and +3.07 N in latch/close.
The walk test now mutates its own result: 5 N on the hand force and 0.3 deg on each cushion, both signs, in every
segment where the quantity is compared, must each fail.
Auditor, first: `judge()`, `_exceptions()`, `MUTATIONS` in `px2_twin/web/3d/test_toy_accuracy.py`; `_path_tangent`
against `pathTangent`.

## Numbers
| Quantity | Value | Limit / target | Label | Source |
|---|---|---|---|---|
| closer cushion, old law to new, largest on the timeline | 0.110 deg, 0 mm | 0.3 deg, 0.1 mm (park) | simulated | both laws on the page's 250 gr timeline |
| closer cushion at samples 24 / 168 | -2.191 / -2.191 deg (was -2.150 / -2.231) | equal | simulated | same |
| hand force, Play minus timeline, draw/draw | -0.469 to +2.65 N | T-state 0.1 N, listed E1 | simulated | walk |
| hand force, latch/close | up to +3.07 N | T-state 0.1 N, listed E1 | simulated | walk |
| mutation in Play's code, hand force + 5 N (`live_sample.js`) | 80 samples fail, e.g. sample 92 latch/close 90.75 against 82.99 N | must fail | simulated | one walk, code reverted |
| mutation in Play's code, closer cushion + 0.3 deg (`cushions.js`) | 108 samples fail, e.g. sample 0 return/rest -59.67 against -59.97 deg | must fail | simulated | same walk |
| same mutations in the test, both signs, each segment | all fail; tightest: hand - 5 N in latch/close, difference 2.24 N (sample 92) | must fail | simulated | `test_play_accuracy` (1 passed, 687 s) |

## Decisions
- 2026-12-22 Decided: tangent = blend of the two vertex bisectors along each segment; alternative: the bisector only at
  the vertex itself (still a step just beside it, so rounding would still choose); why: continuous everywhere.
- 2026-12-22 Decided: sizes are signed (Play minus timeline); alternative: unsigned sizes. Why: in latch/close Play's
  hand force is always 2.24 to 3.06 N above the timeline, so an error of -5 N gave a difference of 1.94 to 2.76 N, which an
  unsigned 3.07 N hid. The signed size catches it. This only tightens the check.
- 2026-12-22 Decided: causes E1-E9 keep their numbers; a quantity or segment with no difference beyond T-state is not listed any more
  (the trigger in E4, draw_mm in draw/draw, the strings in E9's ring-down).
- 2026-12-22 Decided: `tests/test_twin_motion_check.py` gets a vertex test of the Python law (it fails on the old law).

## Next steps
None. Known gap, unchanged by this task: the timeline carries no hand force in latch/pull_away or stow, so Play's is not
compared there.
