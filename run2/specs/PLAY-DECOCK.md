# PLAY-DECOCK: de-cocking: take the string back on the carriage, open the sear, ease it forward

## Why
Gabriel, 12-22: "do the twin and also what's needed for the twin to be accurate and displaying a functional crossbow". De-cocking is a normal use of the bow and the twin cannot do it in either mode.

## Inputs to use, not re-derive
- `docs/reviews/TWIN_FUNCTION_2026-12-22.md` gap 4; the latch simulator's reopening curve; the lever's return tables; `run2/lock/3_trigger.md` (de-cock only with the cocking aid; greased sear; a slow release on dry steel can hang).

## Lock lines
DESIGN_LOCK rule 1 (a display rule is marked as one, on click), rule 2 (look locked). These correct parts drawn wrong or frozen, as he asked on 12-22, so they are on by default; colours, materials and camera do not change.

## Files
- Change: `px2_twin/sims/` one new state and its tables, `px2_twin/web/3d/toy/`, tests; `docs/handoffs/PLAY-DECOCK.md`
- Must not change: existing simulator results, the shot path

## Numeric rules
None.

## Steps
1. The new state: sear pulled while the hooks hold the string, nut opening as the carriage goes forward. Output: string load shared by hooks and nut, nut angle, hand force against carriage position, simulated.
2. Friction 0.05 to 0.30: where a slow release hangs. Output: the limit, shown honestly.
3. In Play: the sequence with lever and trigger, both ways. Output: ends at rest with energy accounted for within 1 %.

## Done when
A cocked bow in Play can be brought to rest without a shot, with the hand force shown.

## Size and budget
- Size: 4 agent-hours.
- Test budget: 25 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- SAFE-REAL: where the safety stops today's trigger
- TIMELINE-GAPS: the release model shared by both modes
- PLAY-EDGES: same Play files

## Out of scope; stop and park if
The nut and hooks cannot share the string by geometry: that is a finding about the real bow, report it.
