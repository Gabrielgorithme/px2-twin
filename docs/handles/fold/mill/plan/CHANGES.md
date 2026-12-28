# The handle's final parts: the list for the CAD

For HANDLE-EASY-CAD. One set of numbers: where the earlier designs differ, this list wins. "Solid" is what to compare the drawn part with. Names in `code` are the CAD's own. Nothing here is drawn yet. u is along the key's slide from pin B, |y| the distance from the bow's middle (inside face 4.2, plate face 9.2), x and z the half's own axes.

## The rules for all parts
- **One pin rule. Holds: H7. Turns: 8.02 to 8.03.** 8 mm dowels (m6) are held in the **links** (8H7, reamed) and turn in the **bow piece and the grip halves** (8.02 to 8.03, milled round with the real dowel as gauge). Lever pin 6 and crank pin 4 are held too: 6H7 and 4H7 in the lever's or half's part that holds them, 0.02 to 0.03 more where they turn. Every pin is kept in by a shape (a screw in a notch, a blind hole, a neighbour), never by glue.
- **The key can go 1 mm farther than its drawn locked place, handle down and folded.** Drawn, it is 0.12 mm (its front corner meets the slot's corner), then the crank pin hits at 0.4. It takes five small changes, all or none: both key slots, the crank window (left half), the tongue's neck, the crank slot in the key, the middle wood. Numbers after each: `reserve.json`.
- **The folded end is fitted in one place only: the short link's flat.** The bow piece's seat and the long links' notch are cut to size.

> **Before drawing the grip halves, HANDLE-EASY-CAD reads two solves** (handoff HANDLE-MILL-PLAN, Next steps): the second mesh of each half's stop edge with its R0.5. Go on if all are at 391 MPa or less (u 0.85) and each half's two meshes agree within 5 %. If not, stop and bring it back. Every other part can be drawn now.

## 1. Grip halves (both, unless said). Solid: `scratch/mill_plan/up_bone_<side>.brep` from `plan/bones.py`; exact mesh `plan/halves.py`
| Feature | Drawn | Final | Why |
|---|---|---|---|
| Side plates' room, opened to the inside face: `Cut_PlateCorner`, `Rear_X` | 19 | **4.8**, rear corner R2.1, from the inside face to **|y| 11**; between 4.8 and 19 its lower line is `PlateEdge` | drawn, 82 and 50 mm3 lie under metal from both sides: can't be cut |
| Room's floor, `Pocket_Y` / `PlateEdge_D` / `Floor_R` | 7.0 / 2.2 / 0.75 | **6.9 / 2.1 / 1.0** (the woods keep 2.2) | an ordinary corner round, 0.6 of air to the side plates |
| Room's run-out for the plates' corner (`Corner`, `Hump`, `Lip`) | R1.5 towards the key slot | **R2.0, centre 1.55 straight up the grip from the plates' corner, (-29.6, -9.1)** | the web between it and the first key slot: 0.44 to 0.84 drawn, now 0.82. With the plates 0.45 away on the other side there is no more to give. Nothing presses on it |
| First key slot, `Slot1Rear_U` / `Slot1_L` | 8.7 / 12.6 | **7.8 / 13.5** | the key's 1 mm. 3.8 of metal left to pin B's bore |
| Second key slot, `Slot2Rear_U` / `Slot2_L` | 19.5 / 17.6 | **19.0 / 18.1** | the same. Slot rounds unchanged |
| First slot's outer R1 edge (`Fillet_SlotEdges`) | all round | **not along the upper front corner beside the web**: low flank, its corners and the rear only | the key presses on the low flank only; all round, the edge would thin the web |
| Left: crank window | pin's way from 0.6 past home | **from 1.5 past home** (`reserve.window()`): its front end about 0.7 longer | the key's 1 mm: the pin met it after 0.9 |
| `Cut_BackDeep`, `Cut_FrontDeep`, `Fillet_DeepCorners` | 3 mm deeper middles | **gone**: both fields flat at |y| 9.2 | one level, 5 mm under the wood instead of 2 |
| Hollows, `Hollow_T`, `Sketch_Hollows` | 5.8, three | **5.0, the upper one gone** | no thin walls to the field and the screw seat |
| Heel, `Heel_R` | 11 right, 10 left | **10 both** | they meet there |
| Face that stops the handle under the bow body (z -21): its outer edge, |y| 6.9, from x -318 forward and round the front end to -291.3 | sharp | **R0.5** (`fe.broken()`; not in the brep above) | a sharp edge pressed on a flat: its stress has no end, it grows with every finer mesh. Right half, 200 N across the grip: 350 MPa and still rising sharp, 317 (u 0.69) with the round; left half 352 (u 0.77) with it (simulated, one density each, not yet shown to be settled). Cut with the pocket, same clamping, 3 mm ball |
| Pin bores A, B | 8 | **8.02 to 8.03** | the pins turn here |
| Right: tap holes, `Tap_L` | 7.0 | **7.8**, flat floor, **bottoming tap** | the M5x20 bottomed before it clamped. Now 5.6 in the thread, 2.2 to spare |
| Left: head seats | |y| 9.2 | **10.2** | same |
| Left: `Screw_D` | 5.0 | **5.3** | the pins place the halves, not three screws |
| Left: foot of the stub behind the lever pocket | sharp | **R0.5** | what the floor cutter leaves |

Falls away from the earlier plans: opening to x 5.8 or 3.5, the deeper beds with R2.1 corners and the beds' new ends, the toe hollow's moved wall.

## 2. Woods
| Part | Final |
|---|---|
| Four side woods | undersides flat (`Cut_BackLedge`, `Cut_FrontLedge`, `Fillet_BackCorners`, `Fillet_FrontCorners` go), `Cut_PlateRoom` stays. Glued in while the half is still clamped, then skinned with it |
| Middle wood | **8.2 thick, glued to the right half only**, windows gone, rear spring's room 6.9 deep from the glued side, holes for the spacers 10.05; **1.5 of air in front of the key's eye** (u 40 to 43, t -4 to -2.3), 0.5 round the rest of it: drawn, the key's reserve ends in the wood after 0.3 |
| Cheeks | 0.1 short of the rear face; inner edge at the step R2.2 |

## 3. Key. Solid: `easy_mill/key.step`, sizes `KEY` in `easy.py`
As HANDLE-EASY-MILL: one outline from side to side, straight groove 8.4 wide from above, crown R60, low front edge R2.4, inside corners R2.2 to 2.5, wedge tip R1.0. A fresh tree is easier than edits. **One change to it:** the crank pin's slot 0.4 longer upwards (top centre at 0.4 over the slide line instead of 0.0, `reserve.eye()`); 1.35 of metal stays over it, only the springs push there.

## 4. Piece behind the bow. Solid: `easy_mill/bow_piece.step`, sizes `BOW`
As HANDLE-EASY-MILL: **bow face at 23.227 degrees** (drawn 23.00: the whole handle sat 0.23 degrees off), square slot, seat as a wall on the nose, 8.1 to 12.6 below pin A0, plate 3 narrower each side, pin holes 8.02 to 8.03, seat to size with no stock.

## 5. Bow body
| Part | Feature | Drawn | Final | Why |
|---|---|---|---|---|
| Middle | `In_R`, hollow corner under the hook | 1.2 | **2.1** | the handle's highest stress |
| Middle | the tongue's neck | u 11.5 to 19.5 | **u 11.0 to 19.0**: both faces 0.5 towards pin B, tip and top of the lip stay. **The back never stands behind the body's sloping rear face** (as today, `reserve.trimmed()`): so 7.5 to 8 thick in its top 4 mm; untrimmed it stands 8.7 mm3 inside the bow piece, so `Hook_T` 5.0 -> **5.5** | the key's 1 mm: its hook meets the neck after 0.5 as drawn |
| Middle | four riser holes | through | **12 deep, 10 of thread** | two cut into a cross hole |
| Halves, middle | M6 | 20 / 23 | **13 deep, 11 of thread** | in the halves it broke into the riser's hole |
| Halves | cheek pocket, `Step_R` | 1.5 | **2.1** | ordinary cutter, the cheek really fits |
| Right half | nut pocket, `Nut_W` / `Nut_R` | 7.0 / 0.5 | **7.2 / 1.1** | same |

Ridges, groove and the riser's clamping stay as they are: RISER-FLAT found them needed, and the threads carry the riser's twist too.

## 6. Links and lever
| Part | Feature | Drawn | Final |
|---|---|---|---|
| Long links | set-screw holes | at the crown and square to the arm | **both parallel, 40 degrees off the arm** (HANDLE-MILL-REST had 30), bow end beside the crown, handle end slanting into the arm. At the bow end a start spot 3.2 wide, down to 2.8 from the pin's bore, with a 45 degree edge |
| Long links | `Root_R` of the notches | 2.0 | **2.2** |
| Short link | set-screw holes | at both crowns | **both parallel, 30 degrees off the link's line**, leaving away from the seat |
| Short link | flat that stops the fold | to size | **0.2 of stock**, fitted at assembly until the key has 1 mm of travel left |
| Both | set-screw holes at the pin's bore | M3 to the bore | **no thread in the last 1.0 mm before the bore** (2.5 drill hole stays plain there), and a set screw with a 2 mm dog point that reaches through. Tapping: a pin in the bore, tap until it touches; its lead leaves about that length unfinished. A plain 3.2 start can't be made: the bore's wall is only reached through the thread. *Solved so: short link 332 MPa, u 0.72; long link 379 MPa, u 0.82 (simulated, two meshes each)* |
| Both | bores | 8 | **8H7** |
| Lever | `Neck_R` | 2.0 | **2.2** |

## 7. Bought
Pins B and B0: **8 x 30 with M5 thread at one end** instead of 8 x 28 (8 x 32 if their chamfer is longer than 1.6). **Notches for the 2 mm points: 2.6 long, 0.5 deep, same middle (11.9 from the bow's middle on the long pins)**, was 3.6 for a flat 3 mm end: the pin can still shift only 0.3, and the notch ends 0.2 before the pin's chamfer. Set screws, M3 with **dog point** (DIN 915, point 2.0 across, 1.5 long; stock) against the pins: two M3x5 and four M3x4; flat ones on top in the slanting holes: three M3x3. The hex key gets at every one of them with the handle down (`keyreach.json`).

| Hole | Against the pin, dog point | On top, flat |
|---|---|---|
| Long links, handle end (about 10.3 from the pin's notch out), each | M3x5 | M3x3 |
| Long links, bow end (4.0 deep), each | M3x4 | - |
| Short link, bow end (7.6 deep) | M3x4 | M3x3 |
| Short link, handle end (3.5 deep) | M3x4, ends flush | - |
 The rest as listed today.

## Hard features that stay
| Where | What | Why it stays |
|---|---|---|
| Halves | R1 round on the slots' edges, 1 mm ball in fine steps | the key leans there; a chamfer puts the edge back |
| Halves | curved outside, metal and walnut in one skin | the look |
| Left half | thin stub of band behind the lever: 13 tall on 12 mm2 | the look. Walnut in first, then the lever's pocket: the wood backs it |
| Bow piece | slot 8.4 wide, 30 deep | the short link runs in it. A long 4 mm cutter |
| Key | groove as a third set-up | his T-cutter's shank rubs on the bar |
| Body | three parts, top edge cut with all three bolted | the riser needs one plane |

## Set-ups and cutters
See `PLAN.md` for the count per part and `cut.json` for the replay of both halves.
