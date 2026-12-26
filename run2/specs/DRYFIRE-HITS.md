# DRYFIRE-HITS: what the loose string hits in a dry fire, and does it reach the shooter

## Why
STRING-SWING (12-25): in a dry fire the string's legs hit the plates and the stowed carriage in every draw (median about 480 N, up to 1830 N), and in 2 draws of 30 the slack string flies back to x -246 and -233 mm at 53 to 59 ms, behind the BoltHoldArm (about x -158), which the model leaves out. No part was checked, and nobody has said what this means for the hand and face.

## Inputs to use, not re-derive
- `docs/handoffs/STRING-SWING.md`, `docs/dryfire/swing/` (`runs.json` deck_push_N, README), its audit notes
- today's CAD export and `data/cad_snapshots/`; rule 28 in `run2/lock/0_rules_and_sources.md`

## Lock lines
Rule 28; DESIGN_LOCK rule 1; text about a shot without a bolt never makes it sound safe.

## Files
- New: `docs/dryfire/hits/`, `docs/handoffs/DRYFIRE-HITS.md`
- Must not change: his CAD, the twin, any limit

## Steps
1. For MidPlateV2, IgliCoating, FrontLock, PlateSliderV3 and the bolt guide: a hand check of the part that takes the hit, at the typical, 9-in-10 and worst value; true contact length of the cord named. Solve only what is above u 0.6 by hand.
2. Put the BoltHoldArm (with its spring) in the string's way as a contact, run the 30 draws again: does the string still pass it, what does the arm take, how far back does the string get, at what speed, at what height.
3. Compare that reach with the places of a hand on today's grip and on the cocking lever, and of the face: closest distance, say plainly if it can touch. A broken cord's ends are not covered by this model: say so.
4. If a part fails or the string reaches the shooter: the simplest fix in geometry (a stop, a taller arm), described, not drawn.

## Done when
One table: part, load, u, verdict ("nothing", "inspect", "replace"), and one plain sentence for the dry-fire safety text.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: standard

## Out of scope; stop and park if
A CAD edit or a changed limit is needed.
