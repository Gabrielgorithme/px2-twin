# DRYFIRE-PARTS-CAD: the stronger Tensioner, knob and screw drawn in his CAD

## Why
DRYFIRE-PARTS proves the shapes; this puts them in Gabriel's CAD so the twin and the order use them.

## Steps
1. **Gabriel said yes on 12-25 13:15** to the slim shape `w13` on its picture (`docs/cards/DRYFIRE-PARTS-SLIM_look.png`). A visible change from that picture: park.
2. Back up the parts. Correct the original sketch or feature instead of stacking features; few, named, editable round dimensions; his own old sketches stay (skill `solidworks-2025-mcp`, rehearse on copies on Winder first).
3. Material, clearances, mates and rebuild checked; the solved STEP and the CAD within 0.02 mm, else solved again.
4. Old against new in one picture and a small table.
5. The shape is DRYFIRE-PARTS-SLIM's, once Gabriel has said yes to its picture (not `s9`: 16.6 mm tall, over his 15 mm stock, Gabriel 12-25): its handoff, named dimensions and STEP files. The two notes below are from `s9`: check them against the slim shape.
6. Before leaving out the Tensioner's empty 1.6 mm hole at B(-205.49, 0) (Sketch14 D1): find out what it was for. The BoltHoldBracket's screws are elsewhere. If it must stay, its edge reads u 0.89 at 5050 N (target 0.85), so the shape needs a change there: park.
7. When the drawn part is solved again from its export: mesh the arm's front edge at the root (-190.9, 22.2, 18.1) at about 0.25 mm in the contact model; so far it has one contact density (363 MPa, u 0.79).

## Done when
Parts saved, assembly rebuilds without errors, compare within 0.02 mm, backup path in the handoff.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
Any shape DRYFIRE-PARTS did not prove; the cam; the Tensioner's mount.

## Added 12-25 (coordinator, found by CAD-RESYNC-LAST)
- Lower right limb clamp: `MirrorLimbClamp1-3` with its spacer, nuts and washers 2-4 sits 0.1 mm toward its cap (axle 7.75 mm from the clamp's origin, 7.85 on the other three), left by DRYFIRE-GAINS. These parts are fixed, not mated: move the group back 0.1 mm, or mate it if that is as quick, and check against the other three corners.
- New rebuild warnings to look at: `A. Slider-1` (code 1), `Mates` (code 47).
- **From DRYFIRE-PARTS-SLIM's audit:** the shape is `w13` (`docs/handoffs/DRYFIRE-PARTS-SLIM.md`, `Tensioner_slim.step`, `CableKnob_slim.step`). When the drawn part is solved, refine the rear corner (-219.5, 12.5, 23) and the middle pocket corner (-202.7, 3.4, 18.9) in the second mesh: both read u 0.75 to 0.78 without a convergence check. Keep the knob groove's middle at z 21, level with the cable's cam end, and put the cable's real slope in that solve: one degree is about 88 N and could take the rear corner past 0.85. Solve the ends of the take-up slot too, not only today's place.
- **Order of work:** draw it on copies, export, compare and solve there first; save in his CAD last, in one go. The twin tasks that merge meanwhile are checked against his saved files, and CAD-RESYNC-MOUNT follows right after the save.
