# HANDLE-DESIGN-5: his picks in one handle, wood on two metal bones, folding on the swing links

## Result (session 1, 2026-12-25)
Status: continue. The design is drawn and its motion is clean, but the lock's contact edges are over the strength target; no card to Gabriel yet. Nothing in the CAD.
- One design in `docs/handles/fold/option5/`: `DESIGN.md` (one page), solids from `bodies.py` (STEP, not committed yet), named sizes in `links.py` / `knurl.py`, picture `docs/cards/HANDLE-DESIGN-5_handle.png`.
- Same grip and wood as option 2. The two bones are the links' handle plates. The card's layers are swapped (short link in the middle, long links outside), so the four one-sided stubs he asked about are gone: two plain dowels held on both sides.
- Against the card: 28.8 mm wide everywhere (33 over screw heads), 8 metal parts and about 16 set-ups (11 / 20), band down 2.75 to 5.75 mm (same engine gives the card 2.25 to 7.75), 347 g without wood (390). Play stays (four pins).
- **Not closed:** grip down, 400 N knock, real contact, one density: slot edge of the bones 551 MPa (u 1.20), cam 635 (u 1.38), key 422 (u 0.92), all where an edge presses because the key bends. Away from the edges u 0.78 or less. Folded the lock is at u 0.36 or less, the bow piece at u 0.78. Open: second meshes, the largest pull on pin A folded, cocking.
- His ball-mill knurl is on the outer woods, two zones a side; drawn as his (sharp border) and fading out over the last 3 mm, which is the one proposed.
- Auditor first: `fe.py` (loads and holds), `check.py` (45 poses), `loads.py`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Bones, slot edge, down (`lock_down`) | 551 MPa | 460, target u 0.85 | **u 1.20, over** | simulated, one density | fe.json |
| Cam of the long link, down | 635 MPa | same | **u 1.38, over** | simulated, one density | fe.json |
| Key, down | 422 MPa | same | **u 0.92, over target** | simulated, one density | fe.json |
| Bones beside the slot, down | 358 MPa | same | u 0.78 | simulated, one density | fe.json |
| Bow piece, down (`bow_down`) | 97 MPa | same | u 0.21 | simulated, one density, slightly older foot | fe.json |
| Lock folded: cam / bones / key (`lock_folded`) | 166 / 130 / 116 MPa | same | u 0.36 or less | simulated, one density | fe.json |
| Bow piece, folded, pushed back (`bow_folded_back`) | 361 MPa | same | u 0.78 | simulated, one density | fe.json |
| Bow piece, folded, 35 degrees (`bow_folded`) | 304 MPa | same | u 0.66 | simulated, one density | fe.json |
| Overlap over the motion, 45 poses, 3D | none above 0.5 mm3 but pins in their holes | 0 | - | geometry | numbers.json |
| Folded handle to the arm's sweep | 17.1 mm | 2 | 15.1 | geometry | numbers.json |
| Bone to bow during the swing | 2.2 mm | 0.5 | - | geometry | dims.json |
| Mass with / without wood | 401 / 347 g | goes away 343, option 2 336 | - | simulated (volumes) | numbers.json |
| Half-locked band down / folded | 2.75 to 5.75 / 1.0 to 3.25 mm | card 3 to 5.6 | - | simulated | DESIGN.md |
| Play at the grip end, 0.02 mm slack per pin | 0.4 to 0.5 up-down, 0.32 sideways | none set | - | hand calc. | DESIGN.md |
| Thumb force | 25 to 32 N | about 30 | - | hand calc., springs assumed | DESIGN.md |
| Pad against a dragged thumb | 5 against 17 N | - | 3x | hand calc., assumed drag | DESIGN.md |

## Decisions
- 12-25 Decided: short link in the middle, two long links outside; alternative the card's layers; why: no stubs, no screw heads, both sides carry.
- 12-25 Decided: key and rod in one 7075 part, crank and lever in one; why: three parts fewer.
- 12-25 Decided: fold 159 degrees, the card's; why: 130 to 165 feels the same (HANDLE-ERGO) and the links are proven there.
- 12-25 Decided: key corner R0.5, horn tip R0.6; alternatives R1.5 and R1.2; why: the half-locked band is 2 mm narrower.
- 12-25 Decided: top of the ears lowered 4.5 mm and rounded R3 into the plate; why: 349 MPa (u 0.76) in the sharp corner there.
- 12-25 Decided: his knurl on the wood only, fading at the borders; alternatives sharp borders, passes along the curve, cross passes only; why: DESIGN.md, "The finish".
- 12-25 Decided: Thumb ledge compared, not drawn; why: the grip is the same. **To be reopened** if the lock's edges can't be brought to 0.85 (spec step 5).
- 12-25 Decided: key slot corners R3 and the bones' top raised 1.6 mm over it; why: 609 MPa in the thin strip, now 358.
- 12-25 Decided: ears widened over the seat block as far as the bones leave room; why: a sharp notch at the end of the ears (416 MPa).

## Next steps
Session 1 lost about 80 min to Winder's queue. A contact solve takes 10 to 17 min there, the linear bow piece 1 to 3 min.
1. Lock edges (`links.py`, `bodies.py`). Try in this order: round R0.6 to 0.8 on the slot's outer edge, the cam's inner edge and the key's step (now a 0.5 mm set-back in `long_link`); cam and key 2 mm further out (`cam_out` 18.5 to 20.5: about 12 % less force); a key 9 to 10 mm high (bends less). Check the half-locked band again (`horn_tip_r`, `key_corner_r` govern it) and the motion (`links.py`, `check.py`).
2. Solve: `fe.py lock_down` after the change, `arm_folded` (never solved right), `bow_down` (only an older foot); `--fine` for `lock_down`, `bow_folded_back`, `bow_folded` (u 0.6 or more). In the cache, folded lock solves with 50 mm of displacement had the link turned the wrong way (fixed): ignore them.
3. Cocking and jammed lever against 338 MPa: scale from `loads.json` (A0 1.20 / 2.00 kN against 3.21).
4. If 0.85 can't be held: draw the same grip with Thumb ledge (spec step 5).
5. `bodies.py` (solids, 3 min), `check.py`, `knurl.py`, `knurl.py draw`, `picture.py --draw`; commit STEP and GLB (now only in `scratch/handle_fold/opt5/out/`, they change); update `DESIGN.md`; then the card for Gabriel: is this the handle to put in the CAD?

The picture `docs/cards/HANDLE-DESIGN-5_handle.png` is ready and will look the same; not shown to him yet.
