# LEVER-LAND: does the body stand the cocking lever landing on it?

## Why
After cocking, the lever's normal kick (1.0 to 1.7 J, simulated) lands it on the body. TOY-STOP checked the lever, nobody checked the plates. A rough look (`C:/PX2work/scratch/ahead/LEVER-MAGNET/AHEAD.md`, "Still open") gives 300 to 570 MPa of 460 at the bottom of the middle plates' front curved slot: one density, front held rigid, no damping, load shared by thickness. It happens at every cocking, so fatigue counts too.

## Inputs to use, not re-derive
- That page and its scripts (`run.py`, `ahead_geo.py`, `impact.py`); `docs/handoffs/TOY-STOP.md` (lever model, energies); `docs/handoffs/PLATE-CAD.md`; `run2/lock/7_order_and_later.md` (full-draw release is accepted as damage: not this task)

## Files
- Change: `tools/fe/`, `docs/fe/lever_land/`, edit script if a shape is needed, handoff
- Must not change: any CAD file, NutV2, the carriage's and cam's paths in the slots

## Steps
1. Where exactly does the lever touch today's plates (current export), and which plates carry it? The energy at touch from the newest lever model; say what drives it and how sure it is.
2. Solve the landing with all four plates, the front block and the pins they share. One case first at one density to see whether it matters; a second density where u is 0.6 or more. Yield and 25 000 cycles.
3. Over 0.85: geometry first. A larger slot end or more metal under it, a contact spot moved to where the plates are stiff, a thin soft pad at the touch (its thickness changes the folded lever's place and the magnets' 0.5 mm gap: check both). Easy for his 3-axis mill, no added set-up, no sharp inside corner.
4. Old against new, one picture, no codes. Edit script for the pick.

## Done when
The plates' margin at the landing is known at two densities or below u 0.6, and if it is short a shape that brings it to 0.85 or less is ready with its script: SMALL-EDITS-CAD draws it.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder (its queue is long: batch).

## Out of scope; stop and park if
No simple shape brings it under yield.

## From LEVER-MAGNET's audit (12-27)
- Solve the landing on MidPlateV2 **with the strip pockets of LEVER-MAGNET in the plate** (its latest version on `run2/LEVER-MAGNET`). In the front-held bound the slot's edge above the pocket reads 345 MPa per 1000 N (328 today), the slot's bottom end about 795; at the estimated 1.7 to 2.2 kN per plate both pass 460 if all the force goes there. No landing passes yet, today's plates included.
- If you add a pad or move where the lever touches, run `docs/cad/LEVER-MAGNET/room.py` again: worst case the bar's metal is 0.15 mm from the body's magnet, and the squash at the kick takes 0.05 to 0.11 of it.

## From LEVER-RING's audit (12-27)
The same kick is over yield at the lever's own crank pin holes, today's shape and the new one (elastic 782 MPa in the arm, 877 in the mid arm, of 460, at 2708 N, an upper bound; a local dent, 0.8 to 1.6 % plastic strain, 331 MPa one mm away). The ring and edge rounds don't cure it. So judge a softer touch (pad, or a contact spot that gives) for both: the peak force it leaves, at the plates and at the crank pin. First check that LEVER-RING's 2708 N and your 1.7 to 2.2 kN per plate are the same event and say which is right.
