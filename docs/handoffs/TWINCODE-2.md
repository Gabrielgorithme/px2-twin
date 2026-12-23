# TWINCODE-2: nine places where the twin showed a stale or wrong number or word, fixed

## Result (session 1, 2026-12-23)
Status: ready. The unread twin code and the changes since 12-22 in `web/3d/` and `twin/` were read. Nine findings fixed, six of
them seen failing in a test on the old code (rows 1, 3 to 7). Five more are written down, not fixed.
- Worst: after choosing another bolt, the strip and shot plots kept the old bolt's curves until the dense answer came, and for
  good if it failed. The nut's stress read "unloaded" while its own arrow showed 138-355 N (simulated).
- Default view, colours and layout unchanged (opens on `p2_sized`).
- **Not run after the fixes:** `test_ws2d.py`, `test_line_endings.py`, the browser half of `test_nut_share.py`, and
  `test_toy_2d.py`, `test_toy_loads.py`, `test_toy_fe.py`, which cover files changed here. The session's test cap was reached
  (22 of 20 min; about 10 were a timeout on a cold build).
- Last full run of `test_twincode2.py`: 5 passed, 1 failed on my own wrong baseline. With that corrected, its five Play checks
  passed from a script on my own server, not in the test runner.
- That server ran the old `fe_fields.py`, whose Play packs were baked. These checks do not use the changed rule.
- `fe_fields.py` is in the build cache key: the first Play test on this code bakes the packs again (over 17 min here).
- Auditor first: `_off_the_nut` (`fe_fields.py`) with `offTheNut` (`toy/fe_live.js`), then `onPayload` (`ws/workstation.js`).

## Findings fixed
| # | How to reach it | Before | Now | Test |
|---|---|---|---|---|
| 1 | choose another bolt | old bolt's curves under the new numbers | the new answer's own samples until its dense ones land; a failed request is asked again with the next answer | `test_dense_traces_are_this_answers` |
| 2 | open the page | dense curves of the un-smoothed timeline: up to 0.03 of the strip off the bands, `latch.ease_off` missing | asked with the page's own `smooth` | same test, a later assertion; old state shown by comparing the two server answers |
| 3 | Play: shoot, reset, shoot the same bolt | tension and speed plots empty | drawn again | `test_second_shot_draws_its_curves` |
| 4 | Play: pull the lever or the trigger | "hand off the lever", "finger —" | lever angle, hand and finger force of the live sample | `test_windows_give_plays_own_forces` |
| 5 | Play: string on the hooks | "the string is not on the hooks", "pins unloaded" | says no pressure is calculated in this state | `test_carriage_windows_know_the_string_is_on_the_hooks` |
| 6 | Play, More > forces | listed the timeline's axle, tip, slot and midarm arrows | lists the arrows drawn; the timeline's again after leaving | `test_force_panel_follows_play` |
| 7 | letting the bow down in Play; return from the rear stop | whole string force on the hooks, no nut arrow; nut stress "unloaded" | the two shares; nut stress follows its share | `test_letting_down_draws_both_shares`, `test_nut_share.py` |
| 8 | Play read-out | raw word "carriage" | "string on the hooks" | none: a label |
| 9 | effort colours arriving on a still sample | carriage and cam windows could keep the old fill | effort is in their redraw keys | none: read in the code, not reproduced |

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Bolt speed peak on the strip, test answer with halved speeds | 40.7 before, 20.4 m/s now | 20.4 (the answer's) | - | test data | `test_twincode2.py` |
| Nut u through the hand-over (samples 134-138) | 0 before; 0.106, 0.191, 0.234, 0.258, 0.271 now | latched 0.282 | cycle peak unchanged, 0.459 | simulated, approximate | `fe_fields.py` |
| Mid plate u, same samples | 0 before; 0.053 to 0.135 now | latched 0.141 | cycle peak unchanged, 0.141 | simulated | `fe_fields.py` |
| Nut's share while letting down, first shared frame | 7.03 of 387 N, was not drawn | - | - | simulated | toy pack decock |

These fields scale with the string force on the nut, not its torque. Early in the hand-over the force acts on a shorter arm
(7.5 against 9.1 mm latched), so what follows the torque reads about 20 % high there, falling to about 3 %.

## Written down, not fixed
- `twin/service.py`: a build that failed to warm once stays failed until the server restarts. Rare, and when to try again is a
  choice of server behaviour.
- `ws/ranges.js` asks for the ranges once; if that fails, a click on a number shows nothing until a reload.
- Play's accuracy card has no row for the letting-down table (`part=decock`, friction and springs assumed): new text.
- Play's 2D top view shows a dash for the axle load: Play's sample carries it as an effort load only.
- A strip drag interrupted by the system (`pointercancel`) stays "down" until the next click. Trivial.

Nothing found in: `twin/` `timeline_gaps`, `handover_bow`, `fe_light`, `ring`, `measured`, `string_spec`, and the changes since
12-22 of `build`, `effort_timeline`, `toy_pack`, `toy_shot_pack`; web `shot_play`, `latch`, `trigger*`, `gauge`, `replay`,
`shot_live`, `cushions`, `fe_cand*`, `load_bytes*`, `retry`, `slices`, `hud`, `safety_bolt`, `animate`. Read, not each tested.

## Decisions
- 2026-12-23 Decided: a sample loads the nut when the holder is "carriage" and the nut's force is above 0; alternative a new holder word; why: no change to the timeline's contract.
- 2026-12-23 Decided: Play's windows say no slider pressure is calculated; alternative compute one; why: that is a new feature.
- 2026-12-23 Decided: the nut-share tests are a file of their own; alternative one file; why: they need no Play packs.

## Next steps
None.
