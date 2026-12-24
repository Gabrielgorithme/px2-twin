# BOLT-CARRIAGE: the bolt goes on only when the carriage is out of its way; the hanging-bow order is decided

## Result (session 2, 2026-12-24)
Status: ready.

**It is really so in the bow, not a drawing fault.** The carriage's middle spacer swings up from below into the shaft: first
contact at 10.5° of lever with the 250 gr bolt (home is 7.0°), and it stays in the shaft or the nock all the way back (CAD
geometry, nominal). Cocking is done with no bolt on.

**Twin.** One rule, `px2_twin/core/bolt_carriage.py`: the drawn carriage's outline (cut from the CAD export) against the bolt's underside.
- Timeline: the bolt appears once the lever is at 10.4° or less (before: about 28°).
- Play: "Load bolt" works from there on, and with a bolt on the lever stops there and one line says why.

**Hanging bow with a bolt on: order A, approved by Gabriel 12-24 (the coordinator's recommendation).** Leave the bolt on and make it go as a
normal shot at the backstop. Written in `docs/trigger_hw/bench_sheet.md` section 6, marked not tried yet; the "Under review" line is out.
With no bolt on, the old order stays. `docs/bolt/carriage/HANG.md` now says a dry fire can break the bow (DRYFIRE-SETTLE, 5050 N, simulated).

**Tests.** `test_toy_shot.py` (no verdict last session) 5 passed. **`tests/test_twin_consistency.py`: 7 failed, 10 passed, and it comes from
`main`, not from here** (see Tests). Its pins need the coordinator; I changed none.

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

## Tests
| File | Result, session 2 |
|---|---|
| `px2_twin/web/3d/test_toy_shot.py` / `test_toy_lever.py` | 5 / 3 passed |
| `px2_twin/web/3d/test_motion.py` / `test_small_movers.py` | 6 / 3 passed |
| `tests/test_cycle_contract.py` | 34 passed, 1 skipped |
| `tests/test_twin_consistency.py` | **7 failed**, 10 passed |
| `tests/test_line_endings.py`; `test_bolt_carriage.py` (session 1) | 4; 3 passed |

The 7 failures compare the shot's loads and stresses with AS-SIZE's table: string pull at 154 gr 656 N against the pinned 679 N (simulated, 3 % lower).
Why it isn't this branch: DRYFIRE-SIGN (bd2c9541, in this branch's base) corrected the shot model; its rerun `docs/ballistics/after_shot_pick.json`
holds the same 656.4923530589227 N the test got; the merge suite on 671d45e4 (DRYFIRE-SIGN) doesn't list this file as passed; this branch touches no sim.
Not done: running the test on the base commit itself.

## Decisions
- 2026-12-24 Decided: one rule for every bolt, as if the bolt had no front end; alternative one angle per bolt; why the bolt slides in from the front, and the shorter ones differ by 1.6° at most.
- 2026-12-24 Decided: with a bolt on, the lever stops in Play; alternative let the carriage push the bolt up, which is likely in the real bow; why nothing models that, and the spec asks for the stop.
- 2026-12-24 Decided: between two timeline samples the bolt shows only from the first one that has it; why half a step earlier it was drawn in the carriage.
- 2026-12-24 Decided: the rule sits in `px2_twin/core`; why the timeline lives there. It re-keys the builds once.
- 2026-12-24 Decided (Gabriel, on the coordinator's recommendation): bolt on and hanging, order A; alternatives B (bolt out forwards), C (lever first); why: no hand goes in front of a loaded bow, and a release is a normal shot.
- 2026-12-24 Decided: the pins of `test_twin_consistency.py` stay as they are; why: they follow DRYFIRE-SIGN's change, and pins are the coordinator's.

## Next steps
None for this task. For the coordinator: `test_twin_consistency.py`'s AS-SIZE pins against DRYFIRE-SIGN's corrected loads.

What the evidence does not cover:
- The outline comes from the mesh export `px2_2026-12-22`. The carriage parts are older than it by file date; no SolidWorks read-back.
- Nothing about the hanging bow has been tried; only the positions and the string's reach are computed. If the bolt has slid forward, the
  sheet says stop: there is no tried way out of that case.
