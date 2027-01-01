# STRING-JAW: the drawn string leaves the nut when the jaws let it go

## Why
STRING-RUB found one drawing fault it did not fix: from the trigger break until 1.35 ms after it, the string is drawn as a straight V through the nut's jaws (1.70 mm deep at release, 1.16 mm in launch).
He sees it in slow motion, and it would hide a real clash of string and nut at the same moment.

## Inputs to use, not re-derive
- `docs/handoffs/STRING-RUB.md` ("Left open"), `docs/string_rub/`, `px2_twin/core/cycle_adapters.py`, `cycle_smooth.py`, Play's `px2_twin/web/3d/toy/shot_live.js`.

## Steps
1. Keep the drawn string round the jaws until they open (about 30 deg of nut turn), then let it go over to the shot sim's line, in the timeline and in Play. Position of the bolt, forces and timing stay the sim's.
2. No visible jump of the legs: the largest step between two samples is not above today's largest in the launch. If that cannot be had simply, stop, leave the drawing as it is and write why: no new physics.
3. Once the jaws are clear, run `string_clearance.py`: a clash that is left at release is a finding, reported with place, depth and moment.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 1 agent-hour. Test budget: 15 min. Memory class: medium. needs_sw: none. Audit tier hint: full.

## Depends on
- STRING-RUB merged: its tool and cable end.

## Out of scope; stop and park if
The nut (frozen), the shot sim, any CAD; a change of look anywhere else in the cycle.
