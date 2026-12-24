# PLAY-SHOT-AGREE: Play and the timeline show the same string and cable forces after the shot again

## Why
`px2_twin/web/3d/test_toy_accuracy.py::test_play_accuracy` is red on main 815baeec (it was green at d213ad4e). Four values differ between Play and the timeline beyond the check's tolerance, all in the shot, none in the exception table:

| sample | segment | quantity | Play / timeline (order as the check prints it) | difference |
|---|---|---|---|---|
| 236 | launch | `scalar.Ts_N` | 162.62 / 161.52 N | 1.10 N |
| 250 | after_shot | `scalar.v_nock_mps` | 32.285 / 32.445 m/s | 0.160 m/s |
| 262 | ring_down | `scalar.Tp_N` | 130.85 / 128.42 N | 2.43 N |
| 262 | ring_down | `scalar.Ts_N` | 299.87 / 295.65 N | 4.22 N |

Most likely the merge of SHOT-SEAM (12-24, the shot model without its one-step spike at brace, wider stretch table): the replayed shot changed and one of the two sides samples, blends or caches it differently. Not checked: that is step 1.

## Steps
1. Find the commit that turned it red (SHOT-SEAM, 57578388 and db58c847, first) and the reason: which side is off from the solver's own run at those four instants, and why (sampling step near a fast change, a stale pack or cache, another table).
2. Fix the side that is off. The timeline and Play read the same run at the same instant.
3. Only if both sides are right and the rest is interpolation between stored samples of a fast change: show it with the solver's own values, and prefer finer samples there over an exception row.

## Done when
`test_play_accuracy` passes with its tolerances unchanged and no exception added for a real difference; the handoff shows the four values old and new beside the solver's own. `test_toy_shot.py` and `test_twin_honest.py` still pass.

## Size and budget
- Size: 1.5 agent-hours. Test budget: 25 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
The shot model itself, its loads and the cord; any limit or tolerance. Park if the solver's own run turns out to be wrong.
