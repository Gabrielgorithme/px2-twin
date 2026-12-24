# Option 1: the folding handle that stays closest to today

Down it is a slim aluminium pistol grip under the cheeks. Press the pad with the thumb, swing it 150° up and back, and the same grip is the handle you hold while cocking. Nothing here is measured. `simulated` = drawn solids against CAD export `px2_2026-12-22`, or a finite-element solve; `assumed` and `hand calc.` are named.

| | Down | Folded |
|---|---|---|
| New | ![](pictures/rear34_down.png) | ![](pictures/rear34_folded.png) |
| Today | ![](../pictures/today/today_rear34.png) | (same handle: TopHandle's loop) |
| Side | ![](pictures/side_down.png) | ![](pictures/side_folded.png) |
| With the hand | ![](pictures/hand_down.png) | ![](pictures/hand_folded.png) |
| Lock | ![](pictures/latch_down.png) | ![](pictures/latch_folded.png) |

Motion: `pictures/motion.gif`. The lock at work, left half cut away, hook in red: `pictures/lock.gif`. Today from the side: `../pictures/today/today_side.png`.

## The bow's language, in five lines
1. **Curves:** long, almost straight runs joined by large arcs. Side views are flat, the roundness is on the edges.
2. **Edges:** a thin even round on every plate, a big soft one only where the hand goes.
3. **Openings:** triangular windows with round corners in the arms. None on parts the hand holds.
4. **Meeting:** plates lie flat on each other, black screws sunk or in straight rows. Bright aluminium, black limbs and screws.
5. **The loop:** shallow finger scallops at an even pitch.

**In this design:** the head, the neck and the grip are one outline. The hinge sits inside the head, the hook inside the neck, the thumb lever flush in the left side. The bow's bracket is a shield under today's three screws that narrows into the rib. No wood: the two halves are aluminium right through.

## Size in the hand (simulated)
| | Today | Option 1 | Hands want (sourced) |
|---|---|---|---|
| Width | 47.1 mm | **28 mm** | 25 to 40 |
| Depth | | 35.5 to 40.3 mm | |
| Girth | 148 to 168 mm | **108 to 118 mm** | 95 to 117, up to 125 |
| Length for the hand | 97.7 mm | 99 mm | 96 (95th percentile) |
| New parts against those that go | 343 g | 396 g (+53 g) | |

- **Cheeks:** in the pictures their lower edge is slimmed by one R26 round from z -5 down, 47 mm wide to about 30, so the bow flows into the thin grip. They hold the plate stack with four M4x30 bolts. Behind the round 20.7 mm of half width is left at z -16.8, the bolt heads reach 18.4. This is a proposal, not needed for the handle; without it there is a 9.5 mm step on each side.
- **Scallops:** 0.7 mm deep, pitch 20. Folded, the palm lies on them. The cost is small bumps in the palm; leaving them out loses nothing but the look.
- **Hand stop, folded:** the front flares 8.4 mm next to the hinge. The hand stops there, 14.6 mm before the thumb pad.

## The lock (Hook 3 of the catalogue, redrawn)
A hook with a V tooth drops into a V notch in the disc on the bow, one notch down, one folded. Changes:
- **Easier to cut:** the tooth is its own flat plate between two flat 3 mm cheeks. Hook 3 needed a 2 mm cutter 9 mm deep. If the fit is wrong, one small plate is scrapped, not the handle.
- **Less sensitive:** spare depth 2.2 mm (Hook 3: 1.9). 0.1 mm of width moves the tooth 0.95 mm, so it may be 0.23 mm too narrow and still wedge. Play at the grip's end 0.2 to 0.4 mm with pins 0.01 to 0.02 mm loose.
- **Stronger:** disc 9.7 mm instead of 8, notch foot R2.5 instead of R2, edges only broken 0.2 mm.
- **Not larger:** the hook still holds 15 mm from the hinge. 17 mm would cut the forces by about 12 % but push the web of the hand 2 mm down and leave 97.5 mm for a 96 mm hand.
- **Bar and web of the hand:** the bar stays inside the neck, 5 mm above its underside. Nothing square reaches the hand.
- **Slip zone (simulated, friction 0.08 to 0.3, both positions):** a tooth stopped **1.2 to 1.9 mm short of home** holds, then lets go from about 0.6 N m. Under 1.2 mm it holds, over 1.9 mm it falls out or the spring pulls it in. Hook 3 had 1.2 to 2.1. It cannot be removed, so there is a red mark under the lever that only home covers.
- **Release:** 3.6 mm of thumb travel, away from the hinge. A hand sliding towards the hinge with 105 N pushes the lever shut (1.1 N m, hand calc.). The same rub the other way opens it.

## Strength
Metal parts: 7075, one 400 N knock at the grip's end (55.4 N m, assumed) against 460 MPa; cocking 23.6 N m against 338 MPa fatigue. Simulated, two meshes unless marked. Target u ≤ 0.85.

| Part, and the case | Concept | Here | Knock MPa | u knock | u cocking | u jammed lever, 33.1 N m |
|---|---|---|---|---|---|---|
| Handle half, neck and bar pin, down and folded | side plates 10 mm in all | 2 x 5.9 mm at the neck | 192 (not converged, +6 %) | 0.42 | 0.24 | 0.25 |
| Handle half, folded, on the stop dowel only | stop 10 mm | 6 mm dowel in both halves | 116 | 0.25 | 0.15 | 0.15 |
| Disc and rib, down, knocked rearward | hub 15 mm | 9.7 mm disc, 14 mm boss | 278, earlier shape* | 0.60* | 0.35* | 0.36* |
| Disc and rib, down, knocked forward | hub 15 mm | same | 300 | 0.65 | 0.38 | 0.39 |
| Disc and rib, folded, cocking side | hub 15 mm | same | 263, earlier shape*, one mesh | 0.57* | 0.33* | 0.34* |
| Disc and rib, folded further, on the hook | hub 15 mm | same, R0.6 where the rib stands on the disc | 297, earlier shape* | 0.65* | 0.38* | 0.39* |
| Rib, folded further, on the dowel pad | base 9 to 12 mm | pad 14 mm wide | not solved on this shape | - | - | - |
| Bar cheek | bar 14.4 mm | 2 x 3 mm | 316 | 0.69 | 0.40 | 0.41 |
| Tooth plate | tooth 14.4 mm | 10 mm | 237 | 0.52 | 0.30 | 0.31 |

\* Solved on a bracket whose disc had lost its front lobe by a drawing mistake, since corrected. To be solved again; so is the dowel pad.

- **Not settled: four of the five bracket cases on the final shape** (above). The forward knock is solved on it: 300 MPa, converged.
- **At the bow's lower corner** the rib used to stand 1 mm off the bow and left a near-sharp step: 499 MPa, u 1.08, rearward knock (one mesh, found by the audit). Now base plate and rib share one flat face that runs on past the bow's corner to the disc, with R5 into the disc's front lobe. In the forward knock that round reads 234 MPa.
- **Where the rib stands on the disc** there is now a round of R0.6 (drawn as four flats). Before it, 432 MPa and rising.
- **Still drawn sharp:** the rib's upper end on the base plate, 213 MPa in the forward knock on this mesh.
- **Left out of the table:** the line at z 5 where the solve stops holding the plate, 263 MPa in the forward knock. It comes from the rigid hold.

Hand sums (loads assumed): tooth dowel 4 mm hardened, 1160 MPa bending in the knock, u about 0.8 against 1500 assumed; folding pin 8 mm 305 MPa; bar pin 6 mm 370 MPa; three M6 3560 N each, u 0.31 (concept). Base plate 12 mm across the screws, 9 where the rib starts, as the concept asks.

- **The weak spot the catalogue shared** (the bow's lower corner): the first drawing had it too, in the bracket; see above. The handle itself has no shoulder at that corner. Its neck is two solid sides of 5.9 mm, and one 6 mm dowel through both halves lands on one 14 mm wide pad, so left and right touch together.
- **Room:** no overlap in 3D, locked, opening or swinging every 5° (simulated). Handle to bow 0.2 mm when down, 1.4 mm or more from 5° on. Arm sweep to the folded handle 30.1 mm, to the bracket 23.9 mm. Folded hand to bow 25.3 mm.

## Making it (3-axis)
| Part | Stock | Set-ups |
|---|---|---|
| Two halves | 7075, 15 mm | 2 each: inside, then outside with a ball end mill |
| Bracket | 7075 block | 3: left side, right side, screw face. The disc's notches need a 4 mm cutter reaching past the shield, about 28 mm |
| Two bar cheeks, tooth plate, thumb lever | 7075 and steel plate | 1 each |
| Pins 3, 4, 6, 8 mm, screws, spring | bought | |

## Good, bad, open
- **Good:** looks like one part of the bow in both positions; thin in the hand; no thin wood and no wood to fit.
- **Bad:** 53 g heavier than today; bare aluminium is cold; the bracket is the hard part to mill.
- **Open:** the four bracket solves (above); how the lever stays on its pin (a soft pin with a thread, or a shoulder screw; not drawn). The spring is a shape, not yet a sized spring. Comfort of the 28 mm grip and of the scallops needs a printed mock-up in the hand.
