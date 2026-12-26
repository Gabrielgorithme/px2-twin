# HANDLE-DESIGN-5: his picks in one handle, wood on two metal bones, folding on the swing links

## Result (session 3, 2026-12-26)
Status: continue. One design, drawn as solids, moves freely. One solve is missing: the whole lock, grip down, with the key as it is now. No card to Gabriel yet; nothing in the CAD.
- Design page `docs/handles/fold/option5/DESIGN.md`; solids `option5_down.step`, `option5_folded.step`; named sizes `links.py` (`DIM`), `knurl.py` (`K`), listed in `dims.json`; picture `docs/cards/HANDLE-DESIGN-5_handle.png` (finish close-up: `finish.png`).
- **The 9 mm key was worse than session 2 said:** on finer meshes the small spot where the cam presses on it goes on rising, to u 0.87 (key 396, cam 402 MPa), over the target. The bones are converged at u 0.72.
- **Now the key is 10 mm high** (same width, look and short-of-home band): spot u 0.82, cam 0.77, bones 0.73, from a cut-out that borrows the 9 mm key's movements. This needs its own whole solve before it counts.
- Tried and dropped: key flanks falling away at the tip with a rounder cam edge. The cut-out liked it (u 0.63); the whole lock did not (bones 411 MPa, u 0.89). **Lesson: a cut-out is only good for the shape its movements came from.**
- Bow piece folded, pushed back: u 0.55 converged beside the middle screw once the screws hold in the mean; the old u 0.69 was the rigid seat's rim (now 177 / 266 MPa, u 0.58, not converged).
- Solids, motion and band redone on the 10 mm key: no overlap, band unchanged.
- Auditor first: `fe.py` (`key_case`, screws, side holds), `check.py`, `band.py`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Key 10 mm, spot under the cam, down | 377 MPa | 460, target u 0.85 | **u 0.82** | simulated on a cut-out, not converged | fe.json |
| Cam at that spot / bones at the slot | 353 / 336 MPa | same | u 0.77 / 0.73 | same | fe.json |
| Key 9 mm (before): key / cam, finest mesh | 396 / 402 MPa | same | u 0.86 / 0.87 | simulated, still rising | fe.json |
| Bow piece folded, pushed back, beside the screw | 254 / 244 MPa | same | u 0.55 | simulated, converged | fe.json |
| Bow piece folded, 35 degrees | 306 / 291 MPa | same | u 0.67 | simulated, converged | fe.json |
| Bow piece, down | 112 MPa | same | u 0.24 | simulated, one density | fe.json |
| Lock folded: cam / bones / key | 166 / 130 / 116 MPa | same | u 0.36 or less | simulated, one density, session 1's shape (11 % more load) | fe.json |
| Pin A's holes, folded, 35 degrees | 165 MPa | same | u 0.36 | simulated, one density, key 9 mm | fe.json |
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
- 12-26 Decided: key 10 mm high instead of 9; alternatives flanks falling away with cam edge R1.5 (bones u 0.89, band 0.5 mm wider), cam edge R1.5 alone (key u 0.93), as it was (u 0.87); why: the lowest spot, nothing visible, same band.
- 12-26 Decided: the bow's screws hold their seats in the mean, not rigidly; why: the rigid rim made a stress that isn't there and hid the plate's own.
- 12-26 Decided: the picture shows the handle only, the finish close-up moved to the design page; why: one message per card.

## Next steps
Run as `PYTHONPATH=. python docs/handles/fold/option5/fe.py ...`; `fe.py record <label> <key> <lock|key|bow>` puts a finished solve into fe.json by its key.
1. `lock_down` with the 10 mm key: sent to Winder at 03:52 on 12-26, key `39564cc5cd768067` (about 5 min once it starts). See whether `C:/PX2work/fe_cache/39564cc5cd768067/result.json` is there; if so `record "lock_down" 39564cc5cd768067 lock`. If only the .inp is there, run `fe.py lock_down` again. (`ed3b1883eff74f72`, also in the queue then, is the dropped shape: ignore.)
2. Put its key into `WHOLE` in fe.py, then `key_part`, `key_part --fine` (4 min each) and `key_spot_yield`, a very fine mesh with yielding: does the knock leave a dent, and how deep? The contact pressure (about 1000 MPa) is over 1.6 x 460, so a mark of a few hundredths at most is expected (assumed).
3. If the bones or the key's body pass u 0.85, or the spot yields over more than a dent: cam and key 1 mm further from pin B (`key_tip`, `cam_in`, `cam_out`), 6 % less force. Then `bodies.py`, `check.py`, `band.py`, `links.py`, `loads.py`.
4. Update the rows in `DESIGN.md`, remove its first line, then park with `docs/cards/HANDLE-DESIGN-5_handle.png`: is this the handle to put in the CAD? A wooden mock-up first for the thumb's reach, the springs and the cam's back behind a large hand (81 mm2 into its zone, down).
