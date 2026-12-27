# The two grip halves: better parts, turned over once

Starting idea: how would he hold the piece? Nothing is in the CAD, nothing is built. Picture: `bones_2.png`. "Drawn" = HandleBoneRight / HandleBoneLeft and their woods as saved on 12-27; every cutter check runs on their exported solids (volumes within 0.1 % of the part files, `dexel.py`). Frame: the bone's own (x to the front, z up the grip, |y| from the middle of the bow).

## 1. The idea
**The inside face carries the mechanism, the outside carries the look, and the piece is turned over once.**
- Inside up: pins, both key slots, crank window, stop edge, screw holes. All that sets play and lock is cut without moving the piece, from one flat face.
- Outside up, lying on that flat face: beds for the walnut, room for the side plates, thumb lever. **The walnut is glued in while the piece stays clamped**, then band, wood, joint line and knurl are milled as one skin. Flush because one cutter made it; as drawn, toe and heel stand 0.24 to 0.34 proud for hand work.
- This needs no extra feature: the three clamp screws hold the piece (right half: from below into its own threads; left half: its own screws, whose heads end about 1 mm under the skin).

Two sides is the least possible: the right half has blind threads and a blind pin hole inside, and its band outside.

## 2. Old against new, per half
| | Drawn | New |
|---|---|---|
| Times clamped | 3 | **2** |
| Tilts | 0 | 0 |
| Faces no cutter reaches | **20 mm2 right, 12 mm2 left** | **0** |
| Thinnest cutter, longest thin part | 1.5 mm ball, **15 mm long** (left; 14.7 right) | 3 mm, **5 mm deep**, only in the key slots, from inside |
| Special cutter | R0.75 corner | none: 4 mm with R1.0 corners |
| Least gap to the side plates | 0.40 | 0.44 |
| Web between the first key slot and the plates' pocket: at its foot / 0.2 under the face, where the slot's R1 edge eats into it | 0.85 / 0.4 | **1.1 / 0.6** (grid, about 0.1) |
| Screw ends before the hole's floor | 0.4 | 1.4 |

Cutters stand out of the collet 21.7 mm at most (nut radius 9.5 assumed), inside MILL-REACH's final table: 6 deep, 0.2 wide at 20 to 25 out. **No tool to buy for this:** its long 4 mm with R1 corners does the pocket in one go; without it, a 4 mm flat and then a 4 mm ball for the round. Simulated, `reach.json`, 0.2 mm grid.

**Second opinion: the run's own cut checker** on the same solids (`hard.py`, `hard.json`; "3 mm or less" = area a 4 mm cutter can't make):

HARDTABLE

What it still lists on the new shape is the pocket's run-out, exactly as wide as its cutter, and the second key slot's R1.5 rear corners. It judges in-between states never: whether the order in 7 works move by move was not replayed.

## 3. Changes, as CAD dimensions
Same on both halves unless said. All hidden.

| # | Feature | Drawn | New | Why |
|---|---|---|---|---|
| 1 | `Cut_PlateCorner`, `Rear_X` | 19 | **3.5**, corner R2.1; between 3.5 and 19 it runs along `PlateEdge` | the band hangs over the plates' pocket: metal, 4 mm of air, metal. No cutter gets in. This cut already goes through all layers from the inside for the plates' front corner; longer, it opens the pocket too. One feature, two jobs |
| 2 | `Cut_PlatePocket`: `Pocket_Y` / `PlateEdge_D` | 7.0 / 2.2 | **6.9 / 2.1** (the woods keep 2.2, so the gap seen outside stays) | makes room for the bigger round in 3 |
| 3 | `Fillet_PocketFloor`, `Floor_R` | 0.75 | **1.0** | one stock cutter does floor, wall and round; more round where the bone was once at 448 MPa |
| 4 | The pocket's run-out for the plates' sharp corner (`Corner`, `Hump`, `Lip`) | R1.5, towards the key slot | **R2.0, centre 1.35 straight up the grip from the plate's corner, (-29.6, -9.3)** | the old one left a sliver beside the first key slot, cut from opposite sides |
| 5 | Woods' deeper beds: `Corner_R`; front bed `Top_Z` / `Low_Z` | 1.6; 27.6 / 103 | **2.1; 29.5 / 100** | the front bed's ends are 3.9 and 3.7 wide: a 4 mm cutter doesn't enter. New ends 4.5 |
| 6 | Woods, same values; tongue 0.15 smaller all round | 1.6, no air | 2.1, 0.15 | the wood then finds its place on the band's edge and the glue face, not in hidden corners |
| 7 | Right half, `Tap_L` | 7 | **8**, flat floor | the M5x20 ends at |y| 10.8, the hole at 11.2, and a tap leaves its last turns short: the screw can stop on metal before it clamps. 1.8 mm of skin stays (2.8) |
| 8 | Left half, `Screw_D` | 5.0 | **5.3** | the two 8 mm pins place the halves; tight screws fight them and the fold binds. Head 8.5 still covers it |
| 9 | `Cut_Hollows`, toe: rear side | - | **1.0 forward** | wall to the rear bed 0.82, then 1.7 |
| 10 | Pin bores A, B: note | none | **8.02 to 8.03: ream both walls, then ease until the pin itself turns** | the pins turn in the bones; the 8 mm H7 reamer (8.000 to 8.015) alone on an 8 m6 dowel (8.006 to 8.015) grips it |
| 11 | Middle wood: note | glued to both | **glued to the right half only** | glued to both, key and springs can never come out |

## 4. Every feature: its job, does it stay
| Feature | Job | Verdict |
|---|---|---|
| Pins, key slots, stop edge | hinge and lock | stay; now in one clamping with each other |
| Slot corners R2.0, rear R1.5 of the second | room for the bars' corners; R3 would touch a bar | stay: 3 mm cutter, only 5 deep |
| R1 on the slots' edges | the bar leans here (highest stress in the half) | stays: worth its fine steps. A chamfer would bring the edge back |
| Rounds over the web, 2.5 / 1.5 | the hand touches both edges, no wood behind them | stay |
| Plate pocket | the side plates pass at the end of the fold | stays, simpler (2, 3, 4) |
| Deeper beds for the wood | hold and place it; walnut for metal saves about 9 g per half (hand sum) | stay, 4 mm cutter |
| Hollows | weight only, 12 g per half (hand sum) | stay: plain pockets, that side is up anyway |
| Three screws and spacers | set the 8.4 gap; now also the clamping | stay, three jobs |
| Lever pin's blind hole, right | second end of the pin, unseen | stays, from inside |
| Lever pocket, crank window | thumb lever | stay, 4 mm cutter |
| Tower of band behind the lever, left | look only | stays, **the one fragile spot**: 13 mm tall, 24 mm2, standing on 12 mm2. Glue the walnut first, then cut the lever pocket: the wood backs it |
| Front wood's thin lower tip | look | stays; the wood goes in oversize, the tip is only made once it is glued |

**Considered, not taken.** All lightening from outside through the beds, no hollows: the 2 mm floor joins the band to both edges, so the half would get softer. Flat beds without the deeper middle: about 9 g more and no hold but glue. Spacers as part of a half: no flat inside face any more. Slot corners R3: the bar touches.

**Only he can decide (look), not in the plan:** the tower in walnut instead of metal: a 6 x 6 mm spot changes from metal to wood and the fragile piece is gone. Heel round 11 on the right, 10 on the left: only because SolidWorks refused 11; 10 on both would be symmetric.

## 5. Strength
Same loads, contacts and limits as grip_a (400 N at the toe and 150 N sideways, assumed; 460 MPa; target 0.85). CalculiX, simulated, on grip_a's solids with changes 1 to 4 (`solids.py`, `fe.py`, `fe.json`).

FETABLE

Changes 5 to 11 are not in the solves: 5, 6 and 9 leave metal where there was none, 7 and 8 touch the screws' own places. The metal that change 1 takes away carried 67 MPa at most in grip_a's eight solves, and what stays within 1.5 mm of it 100 (`notch.json`).

## 6. Fold and gaps
grip_a's own test with the changed halves, 47 positions, exact meshes (simulated, `fold.json`): no new overlap; least gap to the side plates 0.44 (0.40); handle pushed 0.25 and 0.45 mm out of place in every direction: nothing touches.

## 7. How it is held, and the risky moments
1. **Inside up**, stock 20 mm. Face it flat, then everything of that side, and the outline 10 deep so that the second side never cuts to the bottom.
2. **Outside up on a flat plate**: 8 mm pins in bores A and B place it. Left half: cut the three head seats first while the stock's rim is clamped, then put its own screws in. Beds, side plates' pocket. Glue the walnut, press it from above, let it cure on the machine. Then lever pocket, skin, joint line, knurl.
3. **Woods:** underside, tongue and the edge against the band from one side; all the rest oversize.

Risky: the bed's floor is 2 mm thick, so the plate under it must be flat and clean. The neck is only 5 mm: a washer and screw through bore A hold it down once B places it. Check before unclamping: pin in the bores, key bar in its slots, 5.0 over the plate face.

## Still open
- Glue on 7075 and its cure time: not looked into. The strength never counts on it.
- His collet nut's radius: 9.5 assumed. It only decides the 21.7 mm above.
