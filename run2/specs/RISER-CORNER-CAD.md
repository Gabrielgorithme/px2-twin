# RISER-CORNER-CAD: a rounder window corner on both riser halves

## Why
POST-SWING (12-30, 30 dry fires, simulated): the riser's window corner by the body reads u 0.92 in nine dry fires of ten, 1.05 in the highest, about 1.09 when the riser rings on its own spring (0.99 to 1.13, weight and damping assumed). One dry fire without yield is Gabriel's limit. R3 -> R6 at that corner: u 0.68, ringing 0.80 to 0.83, +0.4 g a half, same cut. Done without asking under his 12-21 rule (strength by shape, not harder to machine); he sees old against new after.

## Inputs to use, not re-derive
- `docs/handoffs/POST-SWING.md`, `docs/dryfire/swing/posts/` (its loads, meshes and R5 / R6 / R7 trials), `docs/cards/POST-SWING_corner.png`
- `run2/lock/6_solidworks.md`, the solidworks-2025-mcp skill

## Steps
1. Rehearse on copies (`C:/PX2work/sw_jobs/RISER-CORNER-CAD/`): the corner's existing sketch round or fillet corrected at its source, named dimension, no feature stacked on top; its 1 mm edge rounds and the round clearance over the handle's nose follow. His visible chamfers and rounds stay. The other window corners stay.
2. Clearances: every part near the corner in Load and Preload, shot and cocking, and the folding handle in both positions; at least what they are now or 0.5 mm.
3. Solve the rehearsed shape once with POST-SWING's loads (its two meshes at the corner): u at most 0.85 at nine in ten, and with ringing.
4. Only with the independent check of POST-SWING passed (coordinator says so): backup, the same edit on his files, one by one, read back, 0 errors in both configurations, cams in place.
5. Old against new: one picture for him, the feature tree before and after in the change log.

## Files
- RiserTop / RiserBottom parts as named in the CAD record; `docs/cad/RISER-CORNER-CAD/`, change log, handoff

## Done when
Both halves carry the R6 corner, solved on the saved shape, nothing else moved.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A clearance gets smaller than step 2 allows, or the corner can't be corrected at its source.
