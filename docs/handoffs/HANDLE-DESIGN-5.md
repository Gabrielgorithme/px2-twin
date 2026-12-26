# HANDLE-DESIGN-5: his picks in one handle, wood on two metal bones, folding on the swing links

## Result (session 2, 2026-12-26)
Status: continue. One design, drawn as solids, moves freely, and is at or under u 0.85 in every solve; one number, the key's, is not converged. No card to Gabriel yet; nothing in the CAD.
- Design page `docs/handles/fold/option5/DESIGN.md`; solids `option5_down.step`, `option5_folded.step`; named sizes `links.py` (`DIM`), `knurl.py` (`K`), listed in `dims.json`; picture `docs/cards/HANDLE-DESIGN-5_handle.png`.
- Session 1's open point is closed: the lock's edges stood at u 1.38 (400 N knock, assumed). Lock 2 mm further out, key 9 mm high, contact edges rounded: now bones u 0.72 (converged), cam 0.61, **key 0.85 on the coarser mesh and 0.75 on the finer: 12 % apart, not converged** (simulated). A third, finer mesh hit its 50 min limit just before the end.
- Bow piece folded u 0.69 after a thin lip beside the middle screw was removed (it stood at 451 MPa). That number is **not converged**: it sits on the rim of a rigidly held screw seat.
- 28.8 mm wide everywhere, 8 metal parts, about 18 set-ups, 403 g (350 without wood; what goes away 343). Play stays, four pins.
- Against the card it is not better in one thing: pulled 2.75 to 6.0 mm short of home (grip down) the lock can hold at first and then let go (card 3 to 5.6).
- Thumb ledge is compared, not drawn: the Swing links are at or under the target.
- Auditor first: `fe.py` (holds, loads; pin B is a mean tie in the lock solves), `check.py` (45 poses), `band.py`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Key, down, coarser / finer mesh | 393 / 346 MPa | 460, target u 0.85 | **u 0.85 / 0.75** | simulated, not converged | fe.json |
| Bones at the slot, down | 330 / 332 MPa | same | u 0.72 | simulated, converged | fe.json |
| Cam of the long links, down | 260 / 280 MPa | same | u 0.61 | simulated, 7 % apart | fe.json |
| Bow piece folded, pushed back | 247 / 316 MPa | same | u 0.69 | simulated, not converged | fe.json |
| Bow piece folded, 35 degrees | 306 / 291 MPa | same | u 0.67 | simulated, converged | fe.json |
| Bow piece, down | 100 MPa | same | u 0.22 | simulated, one density, foot 1.6 mm higher | fe.json |
| Lock folded: cam / bones / key | 166 / 130 / 116 MPa | same | u 0.36 or less | simulated, one density, session 1's shape (11 % more load) | fe.json |
| Pin A's holes, folded, 35 degrees | 165 MPa | same | u 0.36 | simulated, one density | fe.json |
| Cocking, bow piece | 169 MPa | 338 | u 0.50 | hand calc., scaled | DESIGN.md |
| Overlap over the motion, 45 poses, 3D | none above 0.5 mm3 but pins in their holes | 0 | - | geometry | numbers.json |
| Folded handle to the arm's sweep | 17.1 mm | 2 | 15.1 | geometry | numbers.json |
| Half-locked band down / folded | 2.75 to 6.0 / 1.0 to 2.25 mm | card 3 to 5.6 | - | simulated, flat | numbers.json |
| Mass with / without wood | 403 / 350 g | goes away 343 | - | simulated (volumes) | numbers.json |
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

## Next steps
1. `PYTHONPATH=. python docs/handles/fold/option5/fe.py lock_down --fine` (cached inputs; needs about 55 min on Winder, the time limit is now 90). Its declared time in `main()` (`short_lane(280, 4)`) is far too short for the lock solves: 13 min real, 55 for this one. Correct it, which puts them in the long lane. Compare with key `d5eae1cbb82b4e0f` (346 / 332 / 280 MPa).
2. If the key ends above u 0.85: its peak is at the tip's corner (y 10.4), where the cam's round begins. Round the key's tip edge there or make the key 10 mm high; the bones have room (u 0.72). Nothing visible changes.
3. While that runs: `fe.py bow_down lock_folded` on the last shape (4 and 13 min), to replace the two rows solved on older shapes.
4. Update the rows in `DESIGN.md`, remove its first line, then park with the card. Picture `docs/cards/HANDLE-DESIGN-5_handle.png` is current: is this the handle to put in the CAD? A wooden mock-up first for the thumb's reach, the springs and the cam's back behind a large hand (85 mm2 into its zone, down).
