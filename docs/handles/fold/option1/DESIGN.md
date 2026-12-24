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

**In this design:** the head, the neck and the grip are one outline. The hinge sits inside the head, the hook inside the neck, the thumb lever flush in the left side. The bow's bracket is a shield under today's three screws that narrows into the rib, with one soft round where they meet. No wood: the two halves are aluminium right through.

## Size in the hand (simulated)
| | Today | Option 1 | Hands want (sourced) |
|---|---|---|---|
| Width | 47.1 mm | **28 mm** | 25 to 40 |
| Depth | | 35.5 to 40.3 mm | |
| Girth | 148 to 168 mm | **108 to 118 mm** | 95 to 117, up to 125 |
| Length for the hand | 97.7 mm | 99 mm | 96 (95th percentile) |
| New parts against those that go | 343 g | 394 g (+51 g) | |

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
| Disc and rib, down, knocked rearward | hub 15 mm | 9.7 mm disc, 14 mm boss | 281 | 0.61 | 0.35 | 0.36 |
| Disc and rib, down, knocked forward | hub 15 mm | same | 300 | 0.65 | 0.38 | 0.39 |
| Disc and rib, folded, cocking side | hub 15 mm | same | 263, one mesh | 0.57 | 0.33 | 0.34 |
| Disc and rib, folded further, on the hook | hub 15 mm | same | 316 (not converged, +5 %) | 0.69 | 0.40 | 0.41 |
| Rib, folded further, on the dowel pad | base 9 to 12 mm | pad 14 mm wide | 149, one mesh | 0.32 | 0.19 | 0.19 |
| Bar cheek | bar 14.4 mm | 2 x 3 mm | 316 | 0.69 | 0.40 | 0.41 |
| Tooth plate | tooth 14.4 mm | 10 mm | 237 | 0.52 | 0.30 | 0.31 |

Thumb lever, 7075, a hard 105 N push (assumed) on its pad while the hook is stuck: 198 MPa, u 0.43, two meshes.

- **Where the rib stands on the base plate** there is now one R3 round, down both sides and over its upper end, cut with a ball end mill in the two set-ups that cut the rib. It was drawn sharp: 214 MPa on a coarse mesh, 392 then 508 (u 1.10) on the auditor's finer ones. Now 155 MPa at most with the plate held rigidly and 246 (u 0.53) with real contact, where the plate can bend across the middle screw hole.
- **The hold:** rearward knock solved again on this shape, held under the screw heads and pressed on the bow with one-way contact (one mesh): 281 MPa at the notch against 281 with the rigid hold. The rigid hold gives up to 268 MPa along the line where it ends (z 5); with contact that line reads 121, so it is left out of the table.
- **Rib's rear edge on the disc's rim:** once a sharp corner, 485 MPa and rising when folded further. It has an R1.5 round. The peak left there reads 288, 302 and 316 MPa with elements of 0.20, 0.15 and 0.08 mm: it creeps up at a kink between the flats by which the R0.6 round is drawn. A real round has no kink; 316 is used, 0.85 would be 391.
- **Every other inside corner of the bracket** was listed by script from the solid. A 0.2 mm notch was found where the rib's foot meets the boss's foot (162 MPa and rising with finer meshes); the two rounds now run into each other: 154 MPa at most. Left square on purpose: the seats of the three screw heads and the step beside the riser, 145 MPa at most.
- **At the bow's lower corner** the rib used to stand 1 mm off the bow and left a near-sharp step: 499 MPa, u 1.08, rearward knock (one mesh, found by the audit). Now base plate and rib share one flat face that runs on past the bow's corner to the disc, with R5 into the disc's front lobe. Worst reading there: 248 MPa, u 0.54, forward knock.
- **Where the rib stands on the disc** there is now a round of R0.6 (drawn as four flats). Before it, 432 MPa and rising.

Hand sums (loads assumed): tooth dowel 4 mm hardened, 1160 MPa bending in the knock, u about 0.8 against 1500 assumed; folding pin 8 mm 305 MPa; bar pin 6 mm 370 MPa; three M6 3560 N each, u 0.31 (concept). Base plate 12 mm across the screws, 9 where the rib starts, as the concept asks.

- **The weak spot the catalogue shared** (the bow's lower corner): the first drawing had it too, in the bracket; see above. The handle itself has no shoulder at that corner. Its neck is two solid sides of 5.9 mm, and one 6 mm dowel through both halves lands on one 14 mm wide pad, so left and right touch together.
- **Room:** no overlap in 3D, locked, opening or swinging every 5° (simulated). Handle to bow 0.2 mm when down, 1.4 mm or more from 5° on. Arm sweep to the folded handle 30.1 mm, to the bracket 23.9 mm. Folded hand to bow 25.3 mm.

## Making it (3-axis)
| Part | Stock | Set-ups |
|---|---|---|
| Two halves | 7075, 15 mm | 2 each: inside, then outside with a ball end mill |
| Bracket | 7075 block | 3: left side, right side, screw face. The disc's notches need a 4 mm cutter reaching past the shield, about 28 mm |
| Two bar cheeks (3 mm), tooth plate (10 mm), thumb lever with its pad (6 mm) | 7075 plate | 1 each |
| Dowels, screws, spring | bought, steel | none |

**Custom steel parts: none** (Gabriel 12-24: "no custom steel parts"). Steel is only bought and used as sold. No pin has to be shortened: hardened dowels 8 x 28 (folding pin), 6 x 24 (two: bar pin, stop), 4 x 16 (two: tooth, toe), 4 x 12 (lever), 3 x 20 and 3 x 16 (tail). Screws three M6x20, three M4x18. The spring must be picked from stock; its room can follow the one he finds.

**7075 rubbing on 7075** (bare, no anodizing) tears when dry. Three places slide: the tooth on the disc's notches (mean pressure 125 MPa in the knock, 53 in cocking, hand calc.), the bar's cheeks on the disc and the halves, the thumb lever in its recess. They need:
- molybdenum grease on the tooth, the notches and the disc's rim at assembly, and again when it looks dry or feels rough;
- smooth flanks: a light finishing cut, then fine paper along the slide, edges broken 0.2 mm.

Never run it dry: friction may then pass 0.3 (assumed), and the slip zone above is only computed up to 0.3. If the tooth wears, it sinks deeper (2.2 mm to spare), and only the small tooth plate is remade. The pins turn steel in aluminium, with a drop of the same grease.

## Good, bad, open
- **Good:** looks like one part of the bow in both positions; thin in the hand; no thin wood and no wood to fit.
- **Bad:** 51 g heavier than today; the lock needs grease; bare aluminium is cold; the bracket is the hard part to mill.
- **Open:** how the lever stays on its pin (a soft pin with a thread, or a shoulder screw; not drawn). The spring is a shape, not yet a sized spring. Comfort of the 28 mm grip and of the scallops needs a printed mock-up in the hand.
