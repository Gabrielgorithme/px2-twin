# BOW-FINER-CHECKS: a second mesh on three spots, and does the lever's snap-back wear its hinge

## Why
Earlier audits passed these parts on one mesh, or left a dent unjudged. Winder is free while the CAD is being edited, so this runs beside it.

## Checks
- Knob screw (dry fire u 0.71), cable knob (0.65), rear limb holder (0.65 in the shot): one finer mesh of each governing spot, to confirm they stay under 0.85 (CAD-RESYNC-MOUNT).
- Lever let go at the click, crank and pivot holes (elastic u about 2 at 2708 N, an upper bound; about 1670 N with the body free, LEVER-LAND): the finer solve `pivot_cases.py closed:kick:0.3:0.2`, then its elastic-plastic case for arm and middle plate at both forces: how large is the lasting dent, does the hinge get loose after one slip? (BODY-PINS)
  Repeated snap-backs belong to that check: the hole must not open up shot after shot. Both hinge holes, the arm's and the middle plate's.

## Inputs to use, not re-derive
- the handoffs named above (CAD-RESYNC-MOUNT, BODY-PINS, LEVER-LAND), `docs/handoffs/BOW-EDITS-CAD.md`, `docs/handoffs/POSTS-SCREWS-CAD.md`: check first that the part still has the shape that was solved; if it changed, use the newer export and say so
- `docs/fe/CALCULIX.md`; plastic material data as earlier elastic-plastic solves here used it

## Files
- `docs/fe/BOW-FINER-CHECKS/`, `data/fe_fields/manifest.d/BOW-FINER-CHECKS.json` if a field is kept. No CAD, no twin rows (`px2_twin/effort/`): CAD-RESYNC-BOW writes those

## Steps
1. The three finer meshes. Two meshes within 5 % or a third; each spot against 0.85.
2. The hinge: elastic-plastic, one snap-back at both forces, then load it three to five times more: does the dent stop growing? Hole growth in mm in both the arm and the middle plate, and what that adds in play at the hand and at the closer. A part that opens up shot after shot gets the simplest cure (bushing, pin, thicker boss, no friction on the lever: his rule), as a proposal, not drawn.

## Done when
Each spot has two meshes, the hinge has a yes or no on growing play with its number, all labelled simulated.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: quick

## Out of scope; stop and park if
A spot is over 0.85, or the hinge keeps opening: finish the numbers, then say so in the handoff.
