# HANDLE-DESIGN-5: his picks in one handle, wood on two metal bones, folding on the swing links

## Result (session 4, 2026-12-26)
Status: needs_human. One design, drawn as solids, moves freely, holds the target in both positions. Parked for Gabriel's yes; nothing in the CAD.
- Design page `docs/handles/fold/option5/DESIGN.md`; solids `option5_down.step`, `option5_folded.step`; named sizes `links.py` (`DIM`), `knurl.py` (`K`), listed in `dims.json`; picture `docs/cards/HANDLE-DESIGN-5_handle.png`.
- The whole lock was solved with the 10 mm key: bones u 0.82, key u 0.84 on the first mesh. Too close for a spot that rises on finer meshes, so **cam and key went 1 mm further from pin B, the cam 0.5 mm wider, the key 1 mm longer** (key force 4.19 to 3.92 kN, more contact).
- **Now: bones u 0.76, converged. The contact spot between cam and key: 0.75 on the finest mesh (0.16 mm), not converged; drawn on to mesh size zero 0.82 to 0.83.**
- Cost: the cam's back reaches 112 mm2 into a large hand's zone (was 81), 3 g. Short-of-home band down 3.0 to 6.0 mm (was 2.75).
- Solids, motion, band, loads, picture redone on this shape. Bow piece and pins see the same forces: their solves stand.
- Not simulated: how deep a dent the knock leaves (two solves with yielding did not finish; contact pressure about 820 MPa). Knock of 400 N is assumed.
- Auditor first: `fe.json` (`lock_down`, `lock_down_fine`, `key_part`, `key_part_fine`, `key_spot`), `fe.py` (`grip_case`, `key_case`), `check.py`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Bones at the key's slot, down | 341 / 344 MPa, finest cut-out 351 | 460, target u 0.85 | **u 0.76** | simulated, converged | fe.json |
| Key under the cam, down | 309 / 294 whole; 289 / 309 / 346 MPa cut-out | same | **u 0.75** (0.82 drawn on) | simulated, not converged | fe.json |
| Cam at that spot, down | 256 / 268 whole; 254 / 290 / 342 MPa cut-out | same | u 0.74 (0.83 drawn on) | simulated, not converged | fe.json |
| Before this session's shift: key / bones | 387 / 376 MPa | same | u 0.84 / 0.82 | simulated, one density | fe.json |
| Bow piece folded, pushed back, beside the screw | 254 / 244 MPa | same | u 0.55 | simulated, converged | fe.json |
| Bow piece folded, 35 degrees | 306 / 291 MPa | same | u 0.67 | simulated, converged | fe.json |
| Bow piece, down | 112 MPa | same | u 0.24 | simulated, one density | fe.json |
| Lock folded: bones / key / cam | 147 / 88 / 72 MPa | same | u 0.32 or less | simulated, one density, before the shift (7 % more load) | fe.json |
| Pin A's holes, folded, 35 degrees | 165 MPa | same | u 0.36 | simulated, one density, key 9 mm (same force) | fe.json |
| Cocking, bow piece | 169 MPa | 338 | u 0.50 | hand calc., scaled | DESIGN.md |
| Overlap over the motion, 45 poses, 3D | none above 0.5 mm3 but pins in their holes | 0 | - | geometry | numbers.json |
| Folded handle to the arm's sweep | 17.1 mm | 2 | 15.1 | geometry | numbers.json |
| Large hand folded, to the links | 0.9 mm | none set | - | geometry | dims.json |
| Half-locked band down / folded | 3.0 to 6.0 / 1.0 to 2.25 mm | card 3 to 5.6 | - | simulated, flat | numbers.json |
| Mass with / without wood | 406 / 353 g | goes away 343 | - | simulated (volumes) | numbers.json |
| Play at the grip end, 0.02 mm slack per pin | 0.4 to 0.5 up-down, 0.32 sideways | none set | - | hand calc. | DESIGN.md |
| Thumb force | 25 to 32 N | about 30 | - | hand calc., springs assumed | DESIGN.md |

## Decisions
- 12-25 Decided: short link in the middle, two long links outside; alternative the card's layers; why: no stubs, no screw heads, both sides carry.
- 12-25 Decided: key and rod in one 7075 part, crank and lever in one; why: three parts fewer.
- 12-25 Decided: fold 159 degrees, the card's; why: 130 to 165 feels the same (HANDLE-ERGO) and the links are proven there.
- 12-25 Decided: key corner R0.5; alternative R1.5; why: a narrower half-locked band (horn tip changed 12-26).
- 12-25 Decided: top of the ears lowered 4.5 mm and rounded R3 into the plate; why: 349 MPa (u 0.76) in the sharp corner there.
- 12-25 Decided: his knurl on the wood only, fading at the borders; alternatives sharp borders, passes along the curve, cross passes only; why: DESIGN.md, "The finish".
- 12-25 Decided: Thumb ledge compared, not drawn; why: the grip is the same and the Swing links hold u 0.85 (12-26).
- 12-25 Decided: key slot corners R3 and the bones' top raised 1.6 mm over it; why: 609 MPa in the thin strip, now 358.
- 12-25 Decided: ears widened over the seat block as far as the bones leave room; why: a sharp notch at the end of the ears (416 MPa).
- 12-26 Decided: cam and key 2 mm further from pin B, key 9 x 7.5 mm, slot's outer edge R1, long links' inner edge R0.8; alternative Thumb ledge; why: u 1.38 to 0.85 or less at the same width, and geometry comes first.
- 12-26 Decided: horn tip R0.8 (was R0.6) and the long link's outline from exact lines and arcs; why: the rounded edges could not be made on the old outline. Cost: band 0.25 to 0.5 mm wider.
- 12-26 Decided: top of the ears 1.6 mm lower; why: a 0.4 mm lip beside the middle screw's seat.
- 12-26 Decided: GLB files stay in scratch (`bodies.py` writes them); why: 29 MB in a public repo for nothing the STEP lacks.
- 12-26 Decided: key 10 mm high instead of 9; alternatives flanks falling away with cam edge R1.5 (bones u 0.89, band 0.5 mm wider), cam edge R1.5 alone (key u 0.93), as it was (u 0.87); why: the lowest spot, nothing visible, same band.
- 12-26 Decided: the bow's screws hold their seats in the mean, not rigidly; why: the rigid rim made a stress that isn't there and hid the plate's own.
- 12-26 Decided: the picture shows the handle only, the finish close-up moved to the design page; why: one message per card.
- 12-26 Decided: cam and key 1 mm further from pin B, cam 0.5 mm wider, key 8.5 mm long, first spring moved 2 mm along; alternatives leave it (u 0.84, rising), 1.5 or 2 mm further with the same contact length (less gained per mm behind the hand); why: 20 % less at the key, 9 % less in the bones.
- 12-26 Decided: the yielding solve dropped; why: two runs did not finish (90 min and 18 min), and the elastic stress stays under the target.

## Next steps
1. Gabriel's yes on the card. Then the CAD tasks (none written before it).
2. Before cutting metal: a wooden mock-up for the thumb's reach, the springs and the cam's back behind a large hand.
3. In the CAD: round the bones' front top corner 1 to 2 mm (it points down when folded).

## Open for Gabriel
Are you okay with putting this handle in the CAD, to replace today's grip and folding parts? Picture: `docs/cards/HANDLE-DESIGN-5_handle.png`.
