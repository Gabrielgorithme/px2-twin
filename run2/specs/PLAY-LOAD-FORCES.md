# PLAY-LOAD-FORCES: in Play the bolt slides in under the arm, and the main forces are drawn

## Why
Gabriel, 12-22: "do the twin and also what's needed for the twin to be accurate and displaying a functional crossbow". In Play the bolt pops into place and only the hand and finger arrows exist.

## Inputs to use, not re-derive
- `docs/reviews/TWIN_FUNCTION_2026-12-22.md` gap 8; the timeline's arrows (style and scale); `px2_twin/web/3d/toy/live_sample.js`.

## Lock lines
DESIGN_LOCK rule 1 (a display rule is marked as one, on click), rule 2 (look locked). These correct parts drawn wrong or frozen, as he asked on 12-22, so they are on by default; colours, materials and camera do not change. Play's extra arrows follow the timeline's existing arrow switch.

## Files
- Change: `px2_twin/web/3d/toy/`, Play's tables if a contact point is missing, tests; `docs/handoffs/PLAY-LOAD-FORCES.md`
- Must not change: simulators, the timeline, the first lever pull's smoothness

## Numeric rules
None.

## Steps
1. Load bolt: about half a second along the guide, under the lifted arm, ending nocked. Output: overlap over the slide.
2. Arrows: string on hooks and nut, nut-sear, sear-trigger, cables. Output: each against the timeline at the same state, within 1 %.
3. Frame time while pulling the lever, before / after. Output: median and worst, no worse than noise.

## Done when
Loading reads as a real action and the forces match the timeline.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 25 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- SMALL-MOVERS: the bolt-hold arm lifts first
- PLAY-EDGES: same Play files

## Out of scope; stop and park if
The first lever pull gets slower.
