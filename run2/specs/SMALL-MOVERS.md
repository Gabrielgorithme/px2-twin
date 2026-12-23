# SMALL-MOVERS: the bolt-hold arm, the trigger plunger and the springs move as they do on the bow

## Why
Gabriel, 12-22: "do the twin and also what's needed for the twin to be accurate and displaying a functional crossbow". Today the carriage passes up to 5 mm through the bolt-hold arm, the plunger sinks into its stop bolt, and no spring moves.

## Inputs to use, not re-derive
- `docs/reviews/TWIN_FUNCTION_2026-12-22.md` gaps 2 and 6; `docs/established/BOLT-G.md` (arm lift 5.25 mm, push 3.1 N); the swivel handle's rule as the pattern.

## Lock lines
DESIGN_LOCK rule 1 (a display rule is marked as one, on click), rule 2 (look locked). These correct parts drawn wrong or frozen, as he asked on 12-22, so they are on by default; colours, materials and camera do not change.

## Files
- Change: the part map, `px2_twin/twin/` choreography, `px2_twin/web/3d/` posing in both modes, tests; `docs/handoffs/SMALL-MOVERS.md`
- Must not change: simulators, forces, his CAD

## Numeric rules
None.

## Steps
1. Bolt-hold arm, its set screw and spring leg: lift angle from the carriage position, and from the bolt when loaded. Output: overlap arm to carriage over the stroke, before / after.
2. Plunger stays on its stop bolt; trigger spring shortens to match. Output: gap over the trigger's travel.
3. Sear spring leg turns with the sear. Output: overlap over the swing.
4. Timeline and Play use the same rule; each marked as a display rule. Output: agreement test.

## Done when
No overlap above 0.1 mm between these parts and their neighbours over the whole cycle in both modes.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 20 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- CUSHIONS-BACK: same part map

## Out of scope; stop and park if
A rule needs a force or an angle no simulator gives.
