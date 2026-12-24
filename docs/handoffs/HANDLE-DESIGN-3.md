# HANDLE-DESIGN-3: the boldest option, a redrawn rear end with a slim full-metal-spine grip and a hidden thumb lock

## Result (session 1, reworked after the audit, 2026-12-24)
Status: ready.
One finished option as real solids in `docs/handles/fold/option3/`: `DESIGN.md` (one page), `model/*.step`, `pictures/` (the eight shared stills, `motion.gif`, plus `lock_motion.gif`, `cut_down.png`, `cut_folded.png`). No CAD, no twin, no shared file touched.
- Grip 28.1 mm wide and 111 mm around at 50 mm down, against 47.1 and 151 today (geometry).
- Lock: Thumb ledge, with its arm moved between the two halves. Pull and turn was dropped: two hands, many parts, most play.
- Fits: no overlap over 0.5 mm³ in 58 poses against 71 bow parts; arm's sweep to the folded handle 28.6 mm (geometry).
- Strength (simulated, 400 N knock assumed): handle halves u 0.51 at worst (233 MPa, +0.4 % between meshes), cover u 0.40 with its back held, and u 0.86 at one sharp spot if the cover is held only by loose screws (worst case, not converged; 285 MPa, u 0.62, 1 mm away). A blend there is the one strength item left for the CAD.
- Half-locked zone 2.5 to 3.7 mm short at the grip's end (simulated, catalogue's engine).
- The catalogue's weak spot, the neck at the bow's lower corner, is at 210 MPa at worst (u 0.46, +2.0 % between meshes). The audit found it past yield (469 MPa, rising): the wheel's pocket had a sharp floor there. It now has an R3 floor round, and the wheel's edge went from R0.8 to R2 to clear it by 0.2 mm (geometry).
Auditor first: the cover held only by its screws (`cover_plate`), then the spring's margin in the half-locked zone, then the thumb's reach when folded.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Half, folded, knocked further | 229 MPa, window under the wood | 460 yield | u 0.50 | simulated, +2.9 % between meshes, before the floor round; 215 after it, one density | `fe_check.json` half_tail, half_tail_corner |
| Half, folded, pulled open | 219 MPa, same window | 460 | u 0.48 | simulated, one density | half_unfold_corner's field |
| Half, lowered, knocked rearward | 233 MPa, same window | 460 | u 0.51 | simulated, +0.4 % between meshes | half_rear, key b381d03a5928ab4e |
| Cover, back face held, down / folded | 186 / 182 MPa at the notch | 460 | u 0.40 / 0.40 | simulated, not converged (+16 / +18 %), before the R3 foot, wheel edge R0.8 | cover_down, cover_folded |
| Cover held only by its three screw seats and its top edge (worst case, screws loose) | 394 MPa at the end of the R3 foot; 285 at 1 mm, 229 at 1.5 mm from it | 460 | u 0.86 / 0.62 / 0.50; 497 MPa without the foot | simulated, not converged (+28 %): sharp corner; wheel edge R0.8 | cover_plate, key 33b0c8d01793e91d |
| Neck at the bow's lower corner: lowered / folded, knocked further / folded, pulled open | 210 / 132 / 136 MPa | 460 | u 0.46 / 0.29 / 0.30 | simulated, +2.0 / +1.6 / +0.9 % between meshes | the three `_corner` rows |
| One half carrying everything alone, folded / lowered | 458 / 467 MPa | 460 | u 1.00 / 1.02 | scaled x 2 | from the rows above |
| Lock bar, bending | 281 MPa | 370 | u 0.76 | hand calc. | below |
| Grip width / depth / girth, 50 mm down | 28.1 / 39.2 / 111 mm | 25-40 / - / 100-125 | inside | geometry | `checks.json` |
| Room for the hand along the grip | 102.5 mm | 96 | +6.5 mm | geometry | `checks.json` |
| Folded handle / cover to the arm's sweep | 28.6 / 20.2 mm | 2 | - | geometry | `checks.json` |
| Folded handle to the bow, side view | 1.6 mm | 0 | - | geometry | `checks.json` |
| Thinnest skin: halves / cover / wood | 1.3 / 1.5 / 3.5 mm | wood 3 | - | geometry | `checks.json` |
| Neck wall / cover at the screws | 6.6 / 12 mm | concept 6.5 / 12 | - | geometry | `build.py` |
| Play the wedge takes up at the lock | 0.23 mm | - | - | geometry | `checks.json` |
| Release force | 30-32 N | - | - | hand calc., greased | DESIGN.md |
| 105 N of hand toward the hinge | pushes it shut with 36 N | must not open | - | geometry | `checks.json` |
| Spring brings the bar home against weight | 0.34 against 0.31 N m (friction 0.15) | > 1 | x 1.1 | simulated | `checks.json` |
| Added / removed mass | 340 / 343 g | - | - | geometry | `model/numbers.json` |

Lock bar: 2972 N shared by the two walls (1486 N each, from 55.4 N m at 18.6 mm), 6 x 6 key steel, taken as a beam from wall to wall with the load spread over the hub. Cocking is 23.6 N m with the bow's weight: x 0.43; jammed lever 35.2: x 0.64.

## Decisions
- 2026-12-24 Decided: Thumb ledge as the lock; alternatives Pull and turn, Squeeze bar; why: one hand, few parts, and a sliding hand shuts it. Squeeze bar opens under a palm at about 50 N.
- 2026-12-24 Decided: the arm goes in the middle plane, between two halves; alternative the card's side arm with a cover plate; why: clean sides, central pull, two parts fewer.
- 2026-12-24 Decided: cheeks above z -24 stay as they are; why: the M4x30 cross bolts and the riser's screws sit there. The taper is in the flare.
- 2026-12-24 Decided: fold angle stays 150 degrees (130 to 165 feels the same).
- 2026-12-24 Decided: R3 foot where the wheel's ridge meets the cover, beside the middle screw; why: that corner peaked at 497 MPa (u 1.08) with the cover held only by its screws.
- 2026-12-24 Decided: a shallow oval without finger grooves; why: palm and fingers swap sides when folded.
- 2026-12-24 Noted: the slip-zone run used the bar before its outer edges were broken. The break shortens the wedge's contact from 4.0 to 3.1 mm: 81 MPa of pressure in the knock (hand calc., 2972 N on 3.1 x 11.8 mm) against the concept's 250 MPa guideline. The corner that decides the slip zone is the inner one, unchanged.
- 2026-12-24 Decided (rework): R3 floor round in the wheel's pocket, wheel edge R2; alternative thicker neck walls; why: it takes the sharp corner away with his 6 mm ball end mill and nothing changes outside. Overlaps, clearances, lock and pictures were redone on this shape. Not re-solved: the cover with its R2 wheel edge (u 0.40 held, edge change only; the bar's flank stops at 20.1 mm radius, where the round takes 0.33 mm per side).

## Next steps
None before Gabriel's choice. If this option is picked: first blend the end of the R3 foot into the ridge (it ends square at 30.5 mm from the folding pin) and solve the cover again, back held and screws only, to 5 % between meshes, with the wheel's R2 edge; then a wooden mock-up for the thumb's reach, then draw the springs, the arm's screw and two dowels between the halves.
