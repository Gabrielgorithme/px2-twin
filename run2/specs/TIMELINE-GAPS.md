# TIMELINE-GAPS: the timeline shows forces at the rear stop and releases string and nut together

## Why
Gabriel, 12-22: "do the twin and also what's needed for the twin to be accurate and displaying a functional crossbow". The timeline has no string, cable, limb or hand force over the last 1.7 mm of cocking, the hardest moment, and at release the nut opens 33 deg while the string hangs still.

## Inputs to use, not re-derive
- `docs/reviews/TWIN_FUNCTION_2026-12-22.md` gaps 3 and 7; Play's cocking table (`docs/handoffs/TOY-TAB.md`) and its release and shot on one clock (`TOY-ACC`, E7); TWIN-SMOOTH's handoff (why the string waits: a 14.6 mm jump).

## Lock lines
DESIGN_LOCK rule 1 (a display rule is marked as one, on click), rule 2 (look locked). These correct parts drawn wrong or frozen, as he asked on 12-22, so they are on by default; colours, materials and camera do not change.

## Files
- Change: `px2_twin/twin/` timeline, tests; `docs/handoffs/TIMELINE-GAPS.md`
- Must not change: simulators, Play, the shot's own samples

## Numeric rules
None.

## Steps
1. Rear stop: forces and limb and cam poses from the table Play uses, up to the stop and back. Output: force against carriage position, no gap, no step at the joins above 1 %.
2. Release: nut and string on one clock, no jump. Output: nut angle and string position per sample.
3. Hand force on the return stroke where the lever tables give it; where not modelled, it says so. Output: list.

## Done when
Every force the timeline shows is continuous from rest to rest, and the nut never leaves the string behind.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 20 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- SMALL-MOVERS: same choreography files

## Out of scope; stop and park if
The two models disagree by more than 2 % where they join.
