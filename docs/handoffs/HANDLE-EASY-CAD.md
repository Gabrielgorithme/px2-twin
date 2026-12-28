# HANDLE-EASY-CAD: the handle's parts are redrawn for easy milling, on his files

## Result (session 1, 2026-12-28)
Status: continue. The drawing, comparison and fit are done; the owed solves on the drawn halves are not.
- **Saved on his files, 0 rebuild errors:** 17 handle parts, 4 new screw files, `A. Handles` (6, 30, 60, 90, 118.75 deg) and `PX2` (reopened from disk, Load and Preload). Only 19 of the 211 files compared changed. Nothing outside the handle moved more than 0.0027 mm.
- **Against the plan:** pin holes, key slots and the key's carrying faces within 0.06 mm. Not everything meets 0.2 elsewhere: a key spot of 0.58, rounds the planned solid does not have, up to 0.48, and one spot of 0.92 at the right half's top front (list below).
- **Fold, 47 positions, drawn parts:** no overlap over 0.07 mm3. It ran with the halves' R1.0 stop round and before the last 0.1 mm of the room's rear wall; saved is R0.5.
- **Stop edge, 200 N across the grip (assumed hand load):** the peak node at the flat's front corner is NOT converged, so the plan's gate (two meshes within 5 %) is not met: highest read 387 MPa, u 0.84 of yield 460 but 1.14 of fatigue 338. 0.3 mm away the readings are 205 to 216 MPa, u 0.47 of yield, 0.64 of fatigue. Drawn with it on the coordinator's go.
- **PX2 repaired on the way:** the mate of the handle's second screw was off in Load, before this task; on now.
- **Assembly, handle down:** each half sinks 1.16 mm3 into the bow body at the stop, about 0.02 mm deep.
- Auditor first: `compare_bone.py` against the saved halves, then `stop_edge.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Halves, right / left | 40 619 / 33 847 mm3, 114 / 95.1 g | plan 40 591 / 33 835 (meshes) | - | simulated (CAD) | `CHANGE_LOG.md` |
| Halves: pin holes, slot end walls, slot flanks | 0.015, 0.004, 0.057 mm | 0.05 | flanks 0.057 at the slots' rounded rims | simulated, geometry | `compare_bone.py` |
| Halves: stop face, right / left | 0.082 / 0.007 mm | 0.05 | right over | simulated, geometry | same |
| Halves, elsewhere, largest | 0.92 right, 0.48 left | 0.2 | over, see below | simulated, geometry | same |
| Key, bow piece, links: carrying faces | 0.003 to 0.088 mm | 0.05 | over at the key's rod sides 0.056 and the long links' outline | simulated, geometry | `compare.json` |
| Stop edge R0.5, right, two meshes | 387 / 317 MPa peak, 216 / 216 at 0.3 mm | 391 | peak not converged | simulated | `stop_edge.json` |
| Stop edge R0.5, left, two meshes | 313 / 352 peak, 205 / 216 at 0.3 mm | 391 | peak not converged | simulated | same |
| Stop edge R1.0, right two, left one | 293 / 396, 357 peak; 243 / 243, 230 at 0.3 mm | 391 | not better | simulated | same |
| Key to halves / middle wood / body, down | 0.05 / 0.47 / 0.04 mm | > 0 | - | simulated, geometry | read in the assembly |
| Bow piece to short link, folded | 0.008 mm | > 0 | the fold's stop side | simulated, geometry | `fold_cad.json` |
| Deep screw holes: long / short link | u 0.46 one density / 287 MPa, u 0.62 | 0.85 | - | simulated | `link_open.json` |

**Where the drawn halves leave 0.2:** (1) x 20.7 to 21, z 12 to 12.5, right half: 0.92, and 0.35 on both: where the old corner cut met the top edge; not chased. (2) The slots' R1 rounds, 0.42. (3) The room's floor round and rear corners, 0.31 to 0.48. Other parts over 0.2: key 0.58 at the wedge's foot (15.2, 5.1, -3.0), long link 0.24, short link 0.27, both links at the set-screw holes; the key's spot has no cause found.

**200 N:** set in `docs/handles/fold/grip_a/fe.py`, no source behind it. The lock's hand limit is 120 N; `grip_a/sums.py` gives each half 60 N of it. At 60 N the 387 MPa would be about 120 (scaled by hand; the contact is not linear).

**Seen from outside:** the wood's lower edges run straight, the side woods sit on flat fields, the heel is R10 on both sides, and the bow side of the piece behind the bow is narrower. Old against new per part, `sketch_quality`, `edit_test`, `patch_audit`, `flat_mill_check`: `docs/cad/HANDLE-EASY-CAD/CHANGE_LOG.md`.

**flat_mill_check:** its FAIL lines are floor rounds (ball or corner-radius cutter) and second set-ups of the plan (key's groove, bow piece's slot). It also flags sharp corners: key, first bar to rod, and bow piece, ears to plate; the planned solids have both. Body stock, 0.03 mm long. Middle wood, one. None is settled.

## Decisions
- 12-28 Decided: stop edge R0.5, read at 0.3 mm; alternative R1.0; why: R1.0 is 12 % higher there and does not settle either. Coordinator agreed.
- 12-28 Decided: M2.5x4 with M2.5x3 on top in the long links, not x5; holes opened to 3.0 and 3.6 beyond 10.5.
- 12-28 Decided: M6x20 for the bow piece (M6x16 before); price and stock not read.
- 12-28 Decided: `Conc_MidPlateLeft_Low` on in Load; without it the bow turned 0.22 deg.
- 12-28 Decided: first slot's outer round on the low flank and two corners only; SolidWorks refuses the rear wall with it.
- 12-28 Decided: pull thread in the long pins drilled 4.2 x 12 deep, assumed; read it on the bought pin.

## Fable review
Read only, 4 min; it did not open the CAD or rerun anything.
1. Stop edge gate failed, criterion chosen afterwards; fatigue u at the peak missing: right, now in the Result. 216 MPa is the highest stress anywhere past 0.3 mm in the window searched round the stop, so also at 1.2 mm; the left's plateau is 199 against 216, 8.5 % apart. Meshes asked for 0.2 and 0.12 mm at the peak, but the elements actually at the R0.5 right peak are alike (0.153, 0.156 mm). The coordinator's yes came as a message, 12-28.
2. Over 0.2 on key and links not declared: added.
3. Three volumes per half: the CAD's exact volume against meshes of its STEP, exported after the last save. `fold_cad.json` is the state before.
4. Sharp corners: open, step 3.
5. `PX2` is outside the list and moved 0.0027 mm, not 0.001: true, in Load only (0.0000 in Preload). The bow angle is a separate matter: after the change the grip line reads 17.984 deg in PX2 (18.0 designed, 18.233 before).
6. Proofs missing: run since. `edit_test` and `flat_mill_check` are still not run on the body's left and right halves and the cheeks, `patch_audit` not on the side woods.
7. List items without a trace: the log names the main ones only; step 2 checks the list line by line. M2.5x4, not x5: the thread now ends 6.5 from the bore, and an x5 leaves the screw on top about 2 of it.
8. Fold on the state before: step 1. Body middle 588 mm3 over the planned solid: probably the riser holes, blind now, still through in the planned one; not checked.

## Next steps
1. `fold_cad.py neck reserve fold` with the saved halves (15 min), and the 1.16 mm3 at the stop.
2. Go through `CHANGES.md` line by line against the saved parts; add what is missing to the log.
3. Settle the sharp corners `flat_mill_check` flags, and the key's 0.58 mm spot.
4. Solves on the saved halves (STEP: `scratch/easy_cad/HandleBone*.step`): stop edge with two really different element sizes at the peak, `tongue_down` one mesh, 150 N sideways, left half alone, folded lock. Cases in `docs/handles/fold/mill/plan/fe.py`, today on the planned halves.
5. Pictures for Gabriel, asked by the coordinator: whole handle old against new, down and folded; one of the halves. Old parts: `C:/PX2work/sw_jobs/HANDLE-EASY-CAD/ref`.
6. Read price and stock of the 8 x 30 pins, M6x20 and set screws.
7. Bench, first days of use: look at the front corner of the stop face for a mark.
