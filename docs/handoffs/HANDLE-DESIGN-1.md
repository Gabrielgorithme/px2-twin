# HANDLE-DESIGN-1: option 1, a slim all-aluminium folding handle close to today's look, drawn as solids

## Result (session 2, 2026-12-24)
Status: continue.
- The audit was right: the bracket read 499 MPa (u 1.08, simulated, one mesh) at the bow's lower corner. Redrawn: base plate and rib share one flat face, on past the corner to the disc, R5 into the disc's front lobe; R0.6 where the rib stands on the disc (was sharp, 432 MPa and rising).
- **Final shape, solved: only the forward knock:** 300 MPa, u 0.65, converged on two meshes (78420b090552118b); the R5 round 234 MPa, the rib's upper end 213 MPa (simulated; knock 55.4 N m assumed).
- **Not solved on the final shape:** `bracket_down`, `bracket_folded_over`, `bracket_folded`, `bracket_stop`, `bracket_down_contact`. Their rows in `fe.json` are marked `STALE_solve_again`.
- My own mistake on the way: the flat-face cut also took the disc's front lobe off, unseen until a solve read 874 MPa. Fixed; `check.py` now fails if disc is missing.
- On that wrong shape: rearward 278 MPa, folded further 297, folded 263, lower corner 105 at most; real contact on the bow gave 281 against 278 (simulated).
- Final shape, checked (simulated): no 3D overlap locked, opening or swinging every 5 deg; arm sweep 23.9 and 30.1 mm; slip zone 1.2 to 1.9 mm. Pictures and STEP are of the final shape. New parts 396 g against 343 g.
- Grip 28 x 35.5 to 40.3 mm, girth 108 to 118 mm (simulated); today 47.1 mm wide, 148 to 168 mm.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Handle half, neck and bar pin, down and folded, 55.4 N m knock | 192 MPa (not converged, +6 %) | 460 MPa, target u 0.85 | 0.42 | simulated, two meshes | `option1/fe.json` 8ea0f71df933c40c |
| Handle half, folded, on the stop dowel only, 55.4 N m knock | 116 MPa | 460 MPa, target u 0.85 | 0.25 | simulated, two meshes | `option1/fe.json` a6fe841844a93cfb |
| Disc and rib, down, knocked rearward, 55.4 N m knock | 278 MPa, wrong earlier shape | 460 MPa, target u 0.85 | (0.60) | simulated, two meshes, solve again | `option1/fe.json` e9ce63346200500d |
| Disc and rib, down, knocked forward, 55.4 N m knock | 300 MPa | 460 MPa, target u 0.85 | 0.65 | simulated, two meshes | `option1/fe.json` 78420b090552118b |
| Disc and rib, folded, cocking side, 55.4 N m knock | 263 MPa, wrong earlier shape | 460 MPa, target u 0.85 | (0.57) | simulated, one density, solve again | `option1/fe.json` dd6d8270209f6e48 |
| Disc and rib, folded further, on the hook, 55.4 N m knock | 297 MPa, wrong earlier shape | 460 MPa, target u 0.85 | (0.65) | simulated, two meshes, solve again | `option1/fe.json` 2c0676ed59c4fb63 |
| Rib, folded further, on the dowel pad, 55.4 N m knock | not solved on this shape (first shape: 273 at the corner, the audit) | 460 MPa, target u 0.85 | - | - | bacc743536fded79 |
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
- 2026-12-24 Decided: fold 150 deg, as the comfort study says 130 to 165 feels the same.

## Next steps
Stopped at the 180 min ceiling with `bracket_down` (39ee8d3d645fea4c) and `bracket_down_contact` (237153bb6acc6553) waiting in Winder's queue; I stopped them and took out their two requests, so nothing runs.
1. Do not rebuild the shapes: `scratch/h1/bracket.step` and `bracket_on_bow.step` are final, and a rebuild changes the cache keys.
2. In the background, with `PYTHONPATH=C:/PX2work/wt2/w1`: `python docs/handles/fold/option1/fe.py bracket_down bracket_folded_over bracket_stop bracket_folded bracket_down_contact` (5 to 25 min each, by queue; the contact case can be last or left out). `bracket_down_fwd` is cached. Each new row replaces its stale one.
3. Read `places` in each row (lower corner, R5, rib foot, upper end, clamp line). Its lower-corner zone reaches z -17 and so overlaps the R5 round. If u is over 0.85 anywhere, larger round first.
4. Put the numbers in DESIGN.md (strength table, its * note, the bullets under it, "Open") and in the table above; then `check.py quick` is not needed again unless the shape changes.
5. Run `tests/test_line_endings.py`, commit, answer ready.

## Open points for the CAD task
- Real R0.6 fillet at the rib's foot on the disc, and a round where the rib's upper end meets the base plate (drawn sharp).
- `half`: +5.7 % between meshes at u 0.42, left as it is.
- Keeping the lever on its pin (soft threaded pin or shoulder screw) is not drawn. The spring is a shape, not sized.
- The tooth is loaded square to its flank or along the bar; play and edge contact are not solved.
- Printed mock-up for the 28 mm grip and the 0.7 mm scallops.
- The coordinator asks Gabriel with the four options side by side.
