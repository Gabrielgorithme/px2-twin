# GUIDE-PAD: the carriage's two front plastic pads clear the bolt guide again

## Why
GUIDE-LUG (12-27) read in his CAD that the pads (`2x1 Oblong Slider`, two pieces) run into the underside of BoltGuide: 0.061 mm3 at each pad, 0.12 mm deep at most, from about x -135 back to the guide's rear end at x -172 (frame B). The pad's flange reaches z 20.0; PLATE-CAD lowered the guide's underside 0.5 mm, to z 19.88 at the rear, and ate the 0.41 mm of room CUSHION-ONE-OP had left. The room checks of GUIDE-HOLD, GUIDE-GLUE and PLATE-CAD leave the pads out, so nobody saw it. On the real bow it would drag on the carriage. Nothing of it is machined.

## Inputs to use, not re-derive
- `docs/handoffs/GUIDE-LUG.md`, `docs/handoffs/PLATE-CAD.md`, `docs/established/CUSHION-ONE-OP.md` and `docs/cad/CUSHION-ONE-OP/` (room.json: its method and limits; the pads stay millable in one set-up)

## Lock lines
DESIGN_LOCK "Do it without asking"; `run2/lock/6_solidworks.md`: correct the original sketch or feature, never stack one on top, editable named dimensions. "he sees a shape before it goes in his CAD when the look changes": a pad flange a few tenths lower doesn't change the look.

## Files
- Change: the pad part `2x1 Oblong Slider` only. If that can't work, the underside of BoltGuide with a strength check of the bar and both lugs
- New: `docs/cad/GUIDE-PAD/`, a change record in `data/cad_snapshots/` WITH its line in `classification.json`, handoff with the `cad_sync` accept commands for the coordinator
- Must not change: BoltGuide's front lug and Fillet2 (GUIDE-LUG), the plates, the pads' sliding faces and their fit in the plates, the bolt's path

## Steps
1. Read back the pads and the guide in his CAD, carriage at the saved pose, at the rear stop, latched, at mid-travel and stowed: overlap and least gap of ALL plastic pads and cushions (six shapes) to every part they don't touch by design.
2. Lower the pad's flange where it passes the guide, in its original sketch or dimension, for at least 0.40 mm of room (0.30 at the least), after play of 0.05 to 0.1 mm. Check the flange still holds the pad in its slot: remaining thickness, contact area and pressure against the old one; it is still one set-up with his mills.
3. Backup, edit, save, read back, repeat step 1.
4. Make the room check of the guide and plates include the pads from now on, so this is caught by the run: extend the existing check, no new framework.
5. One small picture old against new, no codes.

## Done when
No overlap anywhere in the carriage's travel, at least 0.30 mm of room, the pad still held, clean rebuild, check extended.

## Size and budget
- Size: 1 agent-hour. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
Lowering the flange weakens how the pad is held and the guide has no room either.
