# Soft edges on the folding handle: what to draw

**Drawn in his CAD on 29 December (HANDLE-LOOK-CAD), with changes: read `docs/cad/HANDLE-LOOK-CAD/CHANGE_LOG.md`, which wins over this page.** Outer two screws M6x18 (stock), no `HeadRim_C`, no 11.6 hole, `Slot_C` only at the mouth seen from the rear. Shapes: `HandleBowPiece_look.step`, `HandleBoneLeft_look.step`, `HandleBoneRight_look.step`, `HandleLever_look.step`, `HandleKey_look.step`. Same part axes as the saved files (bow piece: x out of the bow face, y sideways, z up along the face, from the middle M6). Lengths in mm. The STEPs are targets to compare with, not bodies to import.

## 1. Bow piece (block that bolts the handle to the bow)
Correct the first two in the features that made them. The rest are chamfer passes, so a chamfer feature each is right.

| Where in the tree | Name | Size | How |
|---|---|---|---|
| `Sketch_Ears` | `Root_R` | 6.0 | The arm's top leaves the plate in a round, not a corner: arc from the plate's rear top edge (x 10, z 7.1), tangent to the slope; the slope stays tangent to EarB (R7.5). Adds 1.1 at most |
| `Cut_M6_Heads` | `HeadSeatOut_X` | 9.15 | Outer two circles move to their own sketch on a plane at 9.15 (middle stays on `HeadSeat_X` 10). Hole 11.6 wide above x 10 on the open side, tangent to the arm |
| after `Boss_Ears` | `Corner_C` | 2.5 x 45 | Four corners of the plate |
| | `Edge_C` | 1.0 x 45 | Plate's rear edge all round, outside edges of both ears, foot of the ears; as his riser and tensioner |
| | `Front_C` | 0.5 x 45 | Plate's edges against the bow: both ends, corners, low side. **Not the top one**, see 3 |
| `Fillet_NoseFoot` | `LowFoot_R` | 1.0 | Also where the ears stand under the plate |
| after `Boss_Nose` | `Nose_C` | 0.3 x 45 | Nose, all round |
| after `Cut_Slot` | `Slot_C` | 0.5 x 45 | Slot's edges on the ears |
| after `Cut_M6_Heads` | `MidRim_C` | 0.6 x 45 | Rim of the middle screw's opening |
| | `HeadRim_C`, `HeadFloor_R` | 0.3, 0.5 | Outer two head seats |
| after `Cut_Pins` | `Pin_C` | 0.3 x 45 | Pin holes |

Unchanged: plate 10 thick and 40.6 wide, bow face angle, pin places, seat of the short link, slot, `Fillet_EarFoot` R3.

**Set-ups: still three** (rear, one side, other side), with his 4 mm 45 degree mill added to each. From the sides it also cuts the front edges at the plate's ends, so the block that holds the part there must stay 2 mm inside the plate's edge. The slot's low inside edges (14 mm2 in all, `reach.json`) are the one place no straight cut reaches: file them when taking the burr off.
In the CAD the bevel is drawn there too (`Slot_C`, about 8 mm a side): **no mill reaches it, it is filed.** The nose's two upright front edges (0.3) are filed too, and stay square in the CAD.

**Screws (superseded 29 December: the outer two are M6x18, nothing to rub down):** the outer two M6x20 now reach 10.85 into holes with 11 of thread. Before tightening, turn them in by hand: the head must touch the plate. If one stops short, rub 0.5 off its tip.

## 2. The other parts
| Part | Name | Size | Where | Set-up |
|---|---|---|---|---|
| Halves (grip's metal), both | `ArmTopOut_C` | 1.0 x 45 | Hinge arm, top edge, outside (y 9.2), 44 long, up to the key's slot | the one that cuts that face |
| | `ArmTopIn_C` | 0.5 x 45 | Same edge, inside (y 4.2), 83 long | the other face's |
| Lever (moves the key) | `LeverFace_C` | 0.5 x 45 | Outline of the outside face | outline's |
| | `LeverLip_C` | 0.5 x 45 | Thumb pad's edge | outline's |
| Key (locks the handle) | `KeyEnd_C` | 0.3 x 45 | Rear edge of the bars' end faces | sides' |
| Hook on the bow body (key hangs on it) | `Hook_C` | 0.3 | Two side edges, not the top the key rides on. No STEP: the kernel refused it. Leave it if it takes a tool change | same |

## 3. Edges that stay sharp, and why
Break them with a file only (0.1 to 0.2). List with places: `edges.json`.

| Edge | Why |
|---|---|
| Halves and middle wood: the long outline | Three layers flush with each other: a bevel would open a groove in the grip, and the grip's shape is not to change |
| Halves: borders of the wood beds; cheeks (wooden side covers): outline | Wood and metal meet flush there |
| Halves: key slots, stop face and its R0.5 | They carry the lock and the stop |
| Key: long flanks and hook's crown | They carry the lock |
| Links: holes of the set screws | Small threaded holes. The links' own edges are already round |
| Pin holes in halves and lever | 0.3 at most: pins bear up to the face |
| Bow body, middle: outline | His own part, bolted between two others |
| Bow piece: plate's top edge against the bow | It lies in the seam under the bow's lip, and the plate tips on it in a knock backwards: with a 0.5 bevel the solve reads 393 MPa on that line against at most 262 without (simulated), and more with smaller elements |
| Bow piece: holes under the screw heads | Hidden by the heads |

## 4. Each outside edge of the bow piece, and what it touches
| Edge | Touches or guides | Now |
|---|---|---|
| Plate, rear edge | nothing | 1.0 |
| Plate, front edge | outline on the bow | 0.5; top one square (tips there in a knock) |
| Plate, corners | nothing; the lower two stand past the bow's face | 2.5 |
| Arm's root by the middle screw | nothing | R6 |
| Ears, outside | long links pass 0.3 beside the flat face | 1.0 |
| Slot, inside | short link, guided by the walls | 0.5 at the mouth only |
| Nose, seat | short link's flat presses here, folded | 0.3 round the seat |
| Middle opening | hex key passes | 0.6 |
| Pin holes | pins turn | 0.3 |

## 5. Run again
`bow_look.py`, `others.py`, `edges.py`, `reach.py`, `fold.py`, `picture.py` in this folder; `docs/fe/handle_look/solve.py`. They read copies of the saved parts in `scratch/look` and `scratch/easy_cad` (exports of HANDLE-EASY-CAD, whose saved hashes still match his files on 29 December).
