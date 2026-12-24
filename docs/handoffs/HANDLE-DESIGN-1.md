# HANDLE-DESIGN-1: option 1, a slim all-aluminium folding handle close to today's look, drawn as solids

## Result (session 3, 2026-12-24)
Status: ready.
- **All bracket cases now solved on the final shape** (simulated, 55.4 N m knock assumed, 460 MPa): forward 302 MPa u 0.66, folded further 315 u 0.68 (+7 % between meshes, not converged to 5 %), rearward 279 u 0.61, folded 264 u 0.57, dowel pad 183 u 0.40. All under the 0.85 target. The bow's lower corner, u 1.08 in the first drawing, reads 234 MPa at most (u 0.51).
- **No custom steel (Gabriel 12-24, through the coordinator):** the thumb lever and its pad were the only steel parts to mill. They are now one 7075 part, 198 MPa u 0.43 under a hard 105 N push. Bar cheeks and tooth plate were already 7075, and solved as 7075. All dowels redrawn at stock lengths, none to shorten.
- 7075 slides on 7075 at the tooth, the bar and the lever: it needs molybdenum grease and smooth flanks, never dry (DESIGN.md).
- Shape checked again with these parts (simulated): no collision locked, opening or swinging every 5 deg; the 0.5 to 1 mm3 listed at the folding pin is mesh facets in its own hole. Arm sweep 23.9 and 30.1 mm; slip zone 1.2 to 1.9 mm. Pictures, motion and STEP redone. New parts 394 g against 343 g.
- Grip 28 x 35.5 to 40.3 mm, girth 108 to 118 mm (simulated); today 47.1 mm wide, 148 to 168 mm.
- **Found on the way:** a finer mesh showed a sharp inside corner where the rib's rear edge stands on the disc's rim (307, 391, 485 MPa, rising; the coarser pair had read 290). R1.5 round added. The pictures were made just before it; it is a 0.2 mm2 fillet inside the lock.
- Real contact on the bow instead of a rigid hold: only on an earlier shape, 281 against 278 MPa. The final-shape run (3200 s) was withdrawn; the shape has changed since.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Handle half, neck and bar pin, down and folded, 55.4 N m knock | 192 MPa (not converged, +6 %) | 460 MPa, target u 0.85 | 0.42 | simulated, two meshes | `option1/fe.json` 8ea0f71df933c40c |
| Handle half, folded, on the stop dowel only, 55.4 N m knock | 116 MPa | 460 MPa, target u 0.85 | 0.25 | simulated, two meshes | `option1/fe.json` a6fe841844a93cfb |
| Disc and rib, down, knocked rearward, 55.4 N m knock | 279 MPa | 460 MPa, target u 0.85 | 0.61 | simulated, two meshes | `option1/fe.json` 39ee8d3d645fea4c |
| Disc and rib, down, knocked forward, 55.4 N m knock | 302 MPa | 460 MPa, target u 0.85 | 0.66 | simulated, two meshes | `option1/fe.json` b03b88368f2872c5 |
| Disc and rib, folded, cocking side, 55.4 N m knock | 264 MPa | 460 MPa, target u 0.85 | 0.57 | simulated, one density | `option1/fe.json` bf555f93f2942676 |
| Disc and rib, folded further, on the hook, 55.4 N m knock | 315 MPa (not converged, +7 %) | 460 MPa, target u 0.85 | 0.68 | simulated, two meshes | `option1/fe.json` 2f872cbca71cc380 |
| Rib, folded further, on the dowel pad, 55.4 N m knock | 183 MPa | 460 MPa, target u 0.85 | 0.40 | simulated, one density | `option1/fe.json` 99ee0fd6026c0452 |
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
- 2026-12-24 Decided: thumb lever and pad one 7075 part, bare like the rest; alternative a bought steel lever; why: his "no custom steel parts", and it saves a joint.
- 2026-12-24 Decided: dowels at stock lengths (8 x 28 flush with both sides, 6 x 24, 4 x 16, 4 x 12, 3 x 20, 3 x 16); why: nothing to shorten.
- 2026-12-24 Decided: fold 150 deg, as the comfort study says 130 to 165 feels the same.

## Next steps
None for this task: the coordinator shows the four options side by side. A CAD task follows only after Gabriel's choice.

## Open points for the CAD task
- Real R0.6 fillet at the rib's foot on the disc, and a round where the rib's upper end meets the base plate (drawn sharp).
- `half`: +5.7 % between meshes at u 0.42, left as it is.
- Keeping the lever on its pin (soft threaded pin or shoulder screw) is not drawn. The spring is a shape, not sized.
- The tooth is loaded square to its flank or along the bar; play and edge contact are not solved.
- Printed mock-up for the 28 mm grip and the 0.7 mm scallops.
- The coordinator asks Gabriel with the four options side by side.
