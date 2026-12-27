# Both grip halves from one plate: two clampings, plan 1

HandleBoneRight, HandleBoneLeft, their four walnut pieces and the middle wood. Picture: `setups.png`. **Nothing is in the CAD, nothing is cut.** Heights and sides as in the parts: |y| is the distance from the bow's middle, inside face 4.2, plate face 9.2. Cutters: 4 mm or smaller.

| | Today's plan | This plan |
|---|---|---|
| Clampings for both halves and all their woods | 9 (6 for the bones, 1 fixture plate, 2 wood boards) | **2** |
| His hands (clamping, zeroing, gluing, cutter changes) | 7.2 h | **2.3 h** |
| Machine running | 4.8 h | 4.7 h |
| At the machine | 12.0 h (13.3 h with the slot it can't reach) | **7.0 h** |
| 7075, 20 mm | two pieces 110 x 150 | one piece 240 x 120, 13 % less |
| Fixture to make | a plate with screw holes | none |

Hours: volumes and surfaces simulated from the CAD, his own feeds, 60 % of the time cutting; minutes per clamping assumed, the same in both columns (`hours.py`, `hours.json`). CAM work is in neither.

## 1. What the shape needs
| Feature | From where | Cutter, depth |
|---|---|---|
| Inside face, hollows, pin holes, key slots with their R1 edges, crank window, screw holes, web round | inside | flat 4, flat 3 (slot's rear R1.5, 4.2 holes), ball 2; 9 mm at most |
| Outside with walnut, butt round, fields, lever pocket, head seats, room of the side plates (R0.75 floor) | outside | flat 4, flat 4 with corner 0.5 in small steps, ball 4, flat 3 (R1.5 corners); 14.6 mm, edges 19.6 |
| Knurl, line along the metal | outside, walnut glued in | ball 2 |
| **Room of the side plates under the top edge, x 6 to 20** | **neither** | see below |

**Today's plan can't make the last one.** The pocket for the frame's side plates (|y| 7 to 11) runs under metal that stays outside it: 82 mm3 on the right half, 50 on the left, covered from both sides (simulated, `reach.json`). It would take each half on its edge and a T-cutter; his 6 mm one doesn't reach 2.6 mm in.

What costs time is his hands: 6 set-ups, a fixture plate and two wood boards. The curved outside is only half an hour of ball mill for both.

## 2. The five ideas
1. **Both halves in one plate, all insides up, then turned over once.** They nest in 224 x 108 mm.
2. **The walnut is glued in on the machine.** Third set-up gone, and metal and walnut are finished by the same cutter in the same zero, so there is no step to feel.
3. **The wood blanks lie beside the plate in the first clamping.** Two boards gone.
4. **Tape and superglue under the flat inside faces, as on his cards.** No fixture plate, no tabs on a face that shows. A 0.5 mm skin round the neck, left in the first clamping, holds it to the scrap until the very last cut.
5. **The room under the top edge is opened from the inside** (part 5): the only shape change.

## 3. The operations
**Clamping 1, inside faces up.** Plate 240 x 120 x 20 on tape and superglue. Beside it a walnut board 18 thick (142 x 74) and one 10 thick (66 x 150 or so), same tape. Needs about 260 x 215 of the bed (300 x 300 assumed).

| # | What | Cutter |
|---|---|---|
| 1 | Walnut first, while the bed is clean. Four outer blanks, glue side up: 3 mm step, then the outline. Net along the metal with 0.1 for glue, 0.5 over at the grip's outer edges, corners R2.1. Middle wood: skim to 8.3, all holes and outline, 0.3 over at front, back and butt | flat 4; flat 3 or 2 in the spring room's R1.1 corners |
| 2 | Skim the whole plate 0.4: this is the inside face of both halves and what the plate stands on next | flat 4, corner 0.5 |
| 3 | Hollows; room under the top edge (|y| 4.2 to 11) with the corner room of the side plates (to 13); groove round each part, 5 wide: 10 deep round the grip, only 4.5 round the neck | flat 4 |
| 4 | **In one go, all that must be true to each other:** pin holes A and B, lever pin, key slots, crank window, neck outline and stop edge, screw holes; through-holes to 5.3 deep only | flat 4, flat 3 |
| 5 | R1 at the slot edges, R1.5 at the web | ball 2 |
| 6 | Two 6 mm dowel holes, 8 deep, in the scrap, at the spacing of two pin holes his bed already has | flat 4 |

Before taking it off: try the 8 mm pins and the 6 mm pin in their holes, the key's bars in the slots. Tap M5 in the right half by hand once the plate is off. Measure the plate's thickness beside both dowel holes.

**Clamping 2, turned over.** Plate on the two dowels, tape and superglue again (about TAPE cm2 under each half).

| # | What | Cutter |
|---|---|---|
| 1 | Zero: X and Y from the dowels, Z from the measured thickness | probe |
| 2 | Rough the outside, 0.3 left. At the plate face the holes from below open | flat 4 |
| 3 | **Probe pin holes A and B of both halves.** They tell how well the plate turned over. Correct the zero before anything is finished | probe |
| 4 | Finish plate face, walnut fields, side plates' room, lever pocket, head seats, outer slot edge | flat 4, corner 0.5, flat 3, ball 4 |
| 5 | Degrease, mask the groove, glue the four blanks in, weights on, leave overnight. The plate doesn't move | - |
| 6 | Rough the walnut; finish metal and walnut together, 0.25 between passes; butt round | flat 4, ball 4 |
| 7 | Outer edges down to the inside face, 0.3 steps, a flat cutter, never below the plate's underside | flat 4 |
| 8 | Line along the metal, knurl | ball 2 |
| 9 | Skin round the neck, last | flat 4 |

Measure before taking it off: neck 5.0 thick, plate-pocket floor 2.8, lever pocket's depth, a head seat. Then warm it or use acetone at the edges, away from the walnut, and lift. By hand after: M5 taps, edges 0.3, glue the middle wood between the halves on pins and spacers, its front, back and butt sanded flush (as in today's plan).

## 4. Reach, checked on the solid
Cutter shapes run over the height maps of both halves as they lie in the plate, scrap and bed included (`reach.py`, `reach.json`; simulated, 0.2 mm grid; more than 0.1 mm left counts as not reached).

| Clamping | Not reached | Out of the nut, with 2 mm to spare |
|---|---|---|
| 1, insides up | 0 mm2 | 12 (groove 10 deep) |
| 2, bare metal | 0 mm2 (1.9 without the 3 mm cutter: that is why it is there) | 17 for all real cutting; 22 for step 7 and 9 |
| 2, walnut in | 0 mm2 | the same |

The nut is taken as 19 mm across (assumed) and never comes under the scrap's top. By MILL-REACH's provisional table 17 mm is comfortable, and 22 mm is fine with light cuts, 0.2 wide and 2 deep: that is all steps 7 and 9 do. The knurl's floor is not judged: the CAD draws it with flat grooves.

**Where a turn-over error lands.** Pins, slots, stop edge, windows and inside room are cut in one go: 0. An error of 0.05 goes into the outside against the pins: outer shape, lever pocket (0.3 free), head seats, thickness: none of it carries the lock. Step 3 measures it first. Walnut against metal: 0.

## 5. The shape change
**New cut "Cut_PlateRoomIn", both halves, unseen:** sketch on the inside face: lower line collinear with `PlateEdge` (Sketch_PlatePocket), `Rear_X` 4.0, `Front_X` 19 (runs into Cut_PlateCorner), rear corner `Corner_R` 1.5, open at the top; depth 6.8 (|y| 4.2 to 11). It takes away the 2.8 mm thin wall between the side plates' room and the middle wood, which is at most 2.6 mm high there. The lip outside stays as drawn, and nothing is added, so no gap in the fold gets smaller. With it nothing is covered any more: 0 mm3.
Alternatives: lowering the lip (shows), a T-cutter on edge (2 more clampings).

STRENGTH

Optional, no set-up gained, left as drawn: corners of the deeper fields R1.6 to 2.1 (a 4 mm cutter does them alone).

## 6. Why not one clamping
All from the outside would leave the right half's blind screw holes, the hollows, the slots' pressed R1 edges and the room under the lip to do by hand or not at all, and the walnut blanks need a clamping anyway.

## 7. Risky moments
| Moment | Guard |
|---|---|
| Tape lets go when the groove breaks through | HOLD |
| Plate bends when the skim and pockets free its stress | T651 plate if he can get it; both sides roughed before anything is finished; thickness measured |
| Error in turning over | dowels, then step 3 before finishing |
| Glue runs under the part or into the groove | mask, blanks 0.5 over at the most, wax on the scrap |
| Bed's pin holes don't fall in the scrap | room for the hole centres in `pins.json`; otherwise two through holes in the scrap, found with the probe: same number of clampings |

Not tried by anyone: tape and superglue under a 20 mm plate. A 60 x 60 offcut on tape, cut 10 deep at his usual 0.2 wide, shows it in ten minutes.
