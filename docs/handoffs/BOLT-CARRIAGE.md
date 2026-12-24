# BOLT-CARRIAGE: the bolt goes on only when the carriage is out of its way; the hanging-bow order is parked for Gabriel

## Result (session 1, 2026-12-24)
Status: needs_human, only for the hanging-bow order. The twin fix doesn't depend on the answer.

**It is really so in the bow, not a drawing fault.** The carriage's middle spacer swings up from below into the shaft: first
contact at 10.5° of lever with the 250 gr bolt (home is 7.0°), and it stays in the shaft or the nock all the way back (CAD
geometry, nominal). The design never needed otherwise: cocking is done with no bolt on.

**Twin.** The old rule compared the carriage with the string at brace, not with the bolt, and let the bolt on from about 28°. One
rule now, `px2_twin/core/bolt_carriage.py`: the drawn carriage's outline (cut from the CAD export) against the bolt's underside.
- Timeline: the bolt appears once the lever is at 10.4° or less.
- Play: "Load bolt" works from there on, and with a bolt on the lever stops there with one line: "The bolt is in the
  carriage's way. Unload it before you pull the lever back."

**Hanging bow.** `docs/bolt/carriage/HANG.md`: three orders with positions and what can go wrong. Recommended: leave the bolt on, point at
the backstop, let it go as a normal shot. Today's order stays right with no bolt on. The bench sheet got only the "Under review" line.

**Tests.** `test_bolt_carriage.py` 3 passed, `tests/test_line_endings.py` 4 passed: 0.0 mm overlap at every drawn pose with a bolt (the
old rule: 2.5 mm). **No verdict yet:** `test_toy_shot.py`, whose expectations I changed, was stopped at 320 s. See Next steps.

Auditor first: `bolt_underside` and `clearance_mm`; `setOf` in `toy/lever.js` (the lever's rear limit); the three changed expectations below.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Lever where bolt and carriage meet, the twin's rule (any bolt) | 10.4° | stow stop 7.0° | 3.4° | CAD geometry, nominal | `docs/bolt/carriage/stroke.json` |
| First contact, 250 gr / 154 and 190 as drawn / 400 gr | 10.5 / 11.5 / 12.0° | | | same | same |
| First contact, a 225 mm 190 gr bolt (longest possible) | 10.5° | | | same, length assumed | same |
| Deepest in the shaft; straight stroke | 2.5 mm; 1.07 mm | 0 | | same | same |
| In the nock | 0.32 mm, 115° to the rear stop | 0 | | same | same |
| Carriage under the bolt at the stop / at 9.0° | 4.89 / 2.01 mm | > 0 | | same | `bolt_carriage.py` |
| Play's table against the rule | 0.0014 mm | 0.02 mm | | computed | pack `bolt_rail` |
| String's farthest forward, 250 gr shot / dry fire | x -27 / +114 mm | body front +14 | | simulated | shot packs, EA 222.5 |

The 1.51 mm at 9.0° in PLAY-SHOT-START takes the bolt's lowest point over its whole length; the bolt's axis falls 0.55 mm from front
to back, so the gap where the carriage really is, is 2.01 mm. `CLEAR_DEG` 9.0° is unchanged.

## Tests changed, old against new
| Test (`test_toy_shot.py`) | Old | New | Why |
|---|---|---|---|
| pack `bolt_rail` | string clearance and 2.5 mm radius | the new rule at the same samples | the old rule was the fault |
| "Load bolt" along the returning lever | allowed from 2.5 mm off the string | allowed from 0 mm under the bolt | same |
| blocked shot at 20° | a bolt loads at 20° | it does not; the shot is still refused | the spec's rule |

New: `px2_twin/web/3d/test_bolt_carriage.py` measures the overlap on the CAD sections from the matrices the page draws, not from the rule.

## Decisions
- 2026-12-24 Decided: one rule for every bolt, as if the bolt had no front end; alternative one angle per bolt; why the bolt slides in from the front, and the shorter ones differ by 1.6° at most.
- 2026-12-24 Decided: with a bolt on, the lever stops in Play; alternative let the carriage push the bolt up, which is likely in the real bow; why nothing models that, and the spec asks for the stop.
- 2026-12-24 Decided: between two timeline samples the bolt shows only from the first one that has it; why half a step earlier it was drawn in the carriage.
- 2026-12-24 Decided: the rule sits in `px2_twin/core`; why the timeline lives there. It re-keys the builds once.

## Open for Gabriel
Are you okay for changing the bench sheet's "The bow hangs" order, when a bolt is on, to "leave the bolt on, keep it pointed at the backstop,
and make it go as a normal shot", so that no hand goes in front of a loaded bow? Picture: `docs/cards/BOLT-CARRIAGE_hang.png`.

## Next steps
1. Run `px2_twin/web/3d/test_toy_shot.py` on a quiet PC. It must pass before the merge, and it is not in the task's targeted list.
2. Not run either, for lack of test minutes: `test_toy_lever.py` (`lever.js` changed), `test_motion.py`, `test_small_movers.py`,
   `tests/test_cycle_contract.py`, `tests/test_twin_consistency.py`.
3. On Gabriel's answer: write the chosen order in the bench sheet section 6 and take the "Under review" line out.

What the evidence does not cover:
- The page check was first empty: its bolt outline stopped 120 mm from the nock. It now uses the whole 250 gr bolt, and a control
  (the bolt with the carriage 20 samples earlier) must overlap by more than 2 mm.
- The outline comes from the mesh export `px2_2026-12-22`. The carriage parts are older than it by file date; no SolidWorks read-back.
- Nothing about the hanging bow has been tried; only the positions and the string's reach are computed.
