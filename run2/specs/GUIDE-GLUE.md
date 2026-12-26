# GUIDE-GLUE: does the bolt guide stay in with the features it already has?

## Why
GUIDE-HOLD proposed four M2 screws. Gabriel (12-26, through px2-asker): "We already had milled in locating features for it". Those four lugs stop the guide from sliding; they are open at the top, so it can lift out, and the retaining compound was optional (`docs/cad/BOLT-G_design.md`). Before he is asked again: can the existing lugs, pockets and side faces hold it with glue, with no new machining?

## Inputs to use, not re-derive
- `docs/handoffs/GUIDE-HOLD.md`, `docs/dryfire/guide_hold/`, `docs/dryfire/hits/` (branch run2/GUIDE-HOLD until merged), `docs/cad/BOLT-G_design.md`, today's CAD export

## Lock lines
Rule 28; "geometry first"; bought parts are stock; his own words above.

## Files
- New: `docs/dryfire/guide_glue/`, `docs/handoffs/GUIDE-GLUE.md`, one picture
- Must not change: his CAD, the twin

## Steps
1. Real contact faces and gaps between guide and plates (lugs, pockets, long sides) from the CAD; which can be glued, and that no glue reaches the carriage or the string.
2. Lift and shear on the bond over the 30 dry fires at 9 in 10 and worst; sourced strengths of a stock retaining compound or epoxy on aluminium, lowered for gap, impact, ageing. Aim: stays in at the worst value.
3. If the bond alone is short: the smallest change to the existing lugs or pockets that locks it down with his cutters, before any screw. The guide's own bending with each way.
4. How it comes off again (heat), said plainly. One picture and one question in his template, comparing "what you have, glued" and "four screws".

## Done when
One recommendation with its numbers; park for Gabriel.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: standard

## Out of scope; stop and park if
A CAD edit.
