# HANDLE-DESIGN-1: option 1, a slim all-aluminium folding handle close to today's look, drawn as solids

## Result (session 4, 2026-12-24)
Status: ready.
- **The rib's upper end on the base plate has a real R3 round**, all along both sides and over the top, ball end mill, same set-ups as the rib. It was sharp: 214 MPa on my mesh, 392 then 508 (u 1.10) on the auditor's. Now 155 MPa, 246 with real contact on the bow (u 0.53, one mesh).
- **All six bracket solves are on this one final shape** (simulated, 55.4 N m knock assumed, 460 MPa, target u 0.85): rearward 281 MPa u 0.61, forward 300 MPa u 0.65, folded 263 MPa u 0.57, folded further 316 MPa u 0.69 (three meshes, still creeping up 5 % each time at a kink of the drawn flats; the limit is 391), dowel pad 149 MPa u 0.32, rearward with contact 281 MPa u 0.61. Two meshes or more where u is 0.6 or more, except the contact case. Worst u 0.69.
- **Clamp line:** the rigid hold reads up to 268 MPa where it ends; with contact 121, so it comes from the hold.
- **Every inside corner of the bracket listed from the solid by script.** One more found and fixed: a 0.2 mm notch between the rib's foot and the boss's foot, 162 MPa and rising. Still square: screw-head seats and the step beside the riser, 145 MPa at most.
- The shield's outer R2 edge now fades to R0.3 along the taper, to leave room for the R3.
- Checked again (simulated): clearances unchanged, no new overlap; 394 g against 343 g. STEP, pictures and motion redone, the round shows from behind. Lock, slip zone and other parts unchanged.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Handle half, neck and bar pin, down and folded, 55.4 N m knock | 192 MPa (not converged, +6 %) | 460 MPa, target u 0.85 | 0.42 | simulated, two meshes | `option1/fe.json` 8ea0f71df933c40c |
| Handle half, folded, on the stop dowel only, 55.4 N m knock | 116 MPa | 460 MPa, target u 0.85 | 0.25 | simulated, two meshes | `option1/fe.json` a6fe841844a93cfb |
| Disc and rib, down, knocked rearward, 55.4 N m knock | 281 MPa | 460 MPa, target u 0.85 | 0.61 | simulated, two meshes | `option1/fe.json` 4232105a23306829 |
| Same, rearward, with real contact on the bow | 281 MPa; rib's round 246, clamp line 121 | 460 MPa, target u 0.85 | 0.61 | simulated, one density | `option1/fe.json` 364040086d220e2c |
| Disc and rib, down, knocked forward, 55.4 N m knock | 300 MPa | 460 MPa, target u 0.85 | 0.65 | simulated, two meshes | `option1/fe.json` ee1f0419abaddb81 |
| Disc and rib, folded, cocking side, 55.4 N m knock | 263 MPa | 460 MPa, target u 0.85 | 0.57 | simulated, one density | `option1/fe.json` 3049cd08a8171a6c |
| Disc and rib, folded further, on the hook, 55.4 N m knock | 316 MPa (still +5 % on the last refinement) | 460 MPa, target u 0.85 | 0.69 | simulated, three meshes | `option1/fe.json` 17ef8edceb496095 |
| Rib, folded further, on the dowel pad, 55.4 N m knock | 149 MPa | 460 MPa, target u 0.85 | 0.32 | simulated, one density | `option1/fe.json` 6ce4a2a7031b7366 |
| Thumb lever, 7075, 105 N on the pad, hook stuck | 198 MPa | 460 MPa, target u 0.85 | 0.43 | simulated, two meshes | `option1/fe.json` e31e06e3a9da076a |
| Tooth on the notch, mean pressure | 125 MPa knock, 53 cocking | - | - | hand calc. | DESIGN.md |
| Bar cheek, 55.4 N m knock | 316 MPa | 460 MPa, target u 0.85 | 0.69 | simulated, two meshes | `option1/fe.json` 8df9437a3a851896 |
| Tooth plate, 55.4 N m knock | 237 MPa | 460 MPa, target u 0.85 | 0.52 | simulated, two meshes | `option1/fe.json` dd57316809a07028 |
| Tooth dowel 4 mm, bending in the knock | 1160 MPa | 1500 (assumed) | 0.77 | hand calc. | this file |
| Spare depth of the tooth | 2.18 mm | Hook 3: 1.9 | - | simulated | `check.json` |
| Thinnest wall of the halves | 1.5 mm, behind the blind pins | - | - | simulated | `check.json` |
| Hand sliding to the hinge, 105 N, on the lever | 1.1 N m, shuts | must not open | - | hand calc. | `check.json` |

Tooth dowel: 3650 N, half on each 3 mm cheek (6.5 mm from the middle), taken by the 10 mm tooth: 1825 x 4 = 7300 N mm over 6.28 mm3.

## Decisions
- 2026-12-24 Decided: aluminium halves right through; alternative wood on plates; why: no thin wood over the lock, and the slim width needs the room.
- 2026-12-24 Decided: Hook 3 with the tooth as its own plate; alternative one milled bar; why: no 2 mm cutter 9 mm deep, and a bad fit scraps one small plate.
- 2026-12-24 Decided: locking radius stays 15 mm; 17 mm would cut forces about 12 % but leave 97.5 mm for a 96 mm hand.
- 2026-12-24 Decided: round boss with an R1 foot round the folding pin, notch foot R2.5, tooth dowel moved to the line of force; why: first solves gave u 1.01 and 0.94 in the disc and 1.13 in the tooth plate.
- 2026-12-24 Decided: the hook's V holds both ways and a 6 mm dowel is the backup folded stop; the handle has no shoulder at the bow's lower corner (the bracket did have the weak spot there, see below). One dowel through both halves lands on one 14 mm pad, so left and right touch together.
- 2026-12-24 Decided: the pictures show the cheeks slimmed by an R26 round (47 to about 30 mm); a proposal, the handle works without it.
- 2026-12-24 Decided: rib widened behind the horn of the folded notch, then R0.6 round its foot on the disc; it clears the bar's cheeks in the 3D check, so their edges stay as they are.
- 2026-12-24 Decided: rib front flush with the base plate, straight on below z -10; alternatives a round in the ledge, the concept's R4 relief; why: no inside corner left, one flat to mill, the space was free.
- 2026-12-24 Decided: R5 between the rib's front and the disc's front lobe; why: without it 470 MPa and rising in the forward knock.
- 2026-12-24 Decided: bracket held only on its real contact face from z 5 up, nothing counted on below; one case repeated with contact.
- 2026-12-24 Decided: R1.5 between the rib's rear edge and the disc's rim; why: sharp corner, stress rising with every finer mesh.
- 2026-12-24 Decided: R3 round along the rib's whole foot on the base plate, not only its upper end; alternatives R1.1 or the upper end alone; why: the sides were sharp too, R3 clears the screw heads and one ball end mill cuts it all.
- 2026-12-24 Decided: the shield's edge round fades from R2 to R0.3 along its taper; why: R2 and R3 do not both fit on the narrowing ledge.
- 2026-12-24 Decided: the rib's R0.6 foot runs on into the boss's R1 foot; why: it ended in a 0.2 mm notch.
- 2026-12-24 Decided: thumb lever and pad one 7075 part, bare like the rest; alternative a bought steel lever; why: his "no custom steel parts", and it saves a joint.
- 2026-12-24 Decided: dowels at stock lengths (8 x 28 flush with both sides, 6 x 24, 4 x 16, 4 x 12, 3 x 20, 3 x 16); why: nothing to shorten.
- 2026-12-24 Decided: fold 150 deg, as the comfort study says 130 to 165 feels the same.

## Next steps
None for this task: the coordinator shows the four options side by side. A CAD task follows only after Gabriel's choice.

## Open points for the CAD task
- Real R0.6 fillet at the rib's foot on the disc (drawn as four flats), running into the boss's R1. The R3 round on the base plate is drawn as a true round: copy it.
- `half`: +5.7 % between meshes at u 0.42, left as it is.
- Keeping the lever on its pin (soft threaded pin or shoulder screw) is not drawn. The spring is a shape, not sized.
- The tooth is loaded square to its flank or along the bar; play and edge contact are not solved.
- Printed mock-up for the 28 mm grip and the 0.7 mm scallops.
- The coordinator asks Gabriel with the four options side by side.
