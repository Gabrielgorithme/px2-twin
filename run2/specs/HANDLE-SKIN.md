# HANDLE-SKIN: the folding handle's visible skin designed the way a car or luxury studio surfaces a body

## Why
Gabriel, 1 January 2027, with the zebra stripes of the newly drawn upper wood (`HandleCheekRight`, the worker's copy): "They need to think and work like sports car or luxury industrial designer. This looks pretty bad right?"
His picture: `C:/PX2work/scratch/surf/gabriel_zebra_HandleCheekRight.png`. He is right. Coordinator's stripe test of both woods, today and new (`C:/PX2work/scratch/surf/a.png`, `zebra.py`; simulated geometry): today's face is broken up by ripples; the new one is calmer but the stripes kink along an upright line above the corner of the low edge, pinch twice under the crease, and the low edge itself waves.
Cause: each surface was made to fit edges that were there already. Wavy edges with a corner in them cannot carry a clean surface, whatever loft is used.

## What he likes and has said no to (holds)
- The shape he chose stays: today's handle with the bow piece flowing in, the junction filled, the strip all round (`docs/cards/HANDLE-REAR-LOOK_final.png`). No new character line, nothing fuller at the rear ("They added too much material at the rear"), the grip in the hand as it is.
- "Final design needs to be slick, continuous, etc." Seen from a distance nothing changes; seen up close and in moving light it becomes right.

## How to work: big to small, and edges last
1. **Look first.** Stripes, curvature combs and a light sweep over every visible curved face of the handle in place on the bow (upper woods, metal strip of `HandleLeft`/`Right`, side and middle woods, grip halves, bow piece's ends). List the faults by part and place, with size in mm and where the eye catches them. Faces that are good stay untouched: say which.
2. **The few lines that make the shape:** the crease, the line under the handle, the seam, the rear edge; side view and top view. Each one curve with as few points as it can have, no corner that isn't meant, no wave: its curvature comb has one sign or one meant change. A crease is a decision: it runs all the way and fades out on purpose, or it isn't there.
3. **One master surface over metal, wood and seam together,** drawn larger than the parts, from those lines and two or three sections, few control points (single span if it can). Left and right are mirrors unless a real part forces a difference.
4. **The parts' edges are cut out of the master,** never the other way round. Seam, strip and split lines lie on it and keep their even width.
5. **Blends last** and as large as the room allows, curvature-continuous where the hand or the light runs over them. His 1.0 soft edges stay where a hand touches.
6. Put it back on the bow and look again, in three lights and from his views, as a person who has to sign it. Redo it until you would.

## Measures (report each, today against new, with the same camera)
- Inside a face and across metal to wood: no kink in the stripes (normals within 0.1 degree, curvature without a jump), no pinch, no turn of the comb that isn't a drawn one.
- Distance to today's surface: map and largest value. Aim under 0.5 mm; where the clean line asks for more, say where and why.
- Room: wood at least as thick as his thinnest today (state it), pockets, screws, pegs and the strip's groove covered, lever, links and the fold free (47 positions, `docs/handles/rear/fold.py`), the strip's seam even. Grip halves' loaded sections not thinner than in `docs/fe/handle_rear/`; if they get thinner, say so, no long solve before his yes.
- Milled in today's set-ups with ball end mills, rounds cut with a smaller cutter than the round.
"Every stripe is clean" is a claim you show, in a picture, also of the worst spot.

## Steps
1. Steps 1 to 6 above outside SolidWorks (build123d/OCP in a scratch folder, as `docs/handles/rear/shapes.py` does). Start from the solids in `docs/handles/rear/step/` and the saved copies' exports named in the HANDLE-REAR-CAD handoff; the upper woods drawn there are not accepted.
2. Check early that SolidWorks can hold it: the same lines and sections as a boundary surface with 2 or 3 splines. Draft lane on copies at the most, when the lane is free; never his files.
3. **One proposal, not a choice of three.** Picture for the coordinator: today and new, his two views, in the bow's colours, and the stripes of both below. He sees it on his phone. Then wait for the answer through the coordinator.
4. After his yes: `docs/handles/skin/CAD.md`, the lines, sections and named sizes for a CAD task, as corrections of his own sketches, and the target solids.

## Files
- Change: `docs/handles/skin/`, `docs/cards/`, `docs/handoffs/`
- Must not change: any CAD file, NutV2, the twin

## Done when
The acceptance lines hold.
