# HANDLE-GRIP: session log

## Session 1 (2026-12-26): the grip before it was raised

Results in docs/handles/fold/grip_a/fe_first_height.json and check_first_height.json. Handoff as it stood:

### HANDLE-GRIP: paused, the shape will change; scripts ready for the next one

### Result (session 1, 2026-12-26)
Status: continue. Paused by the coordinator at 22:20: the hand sits about 30 mm too low under the folding arm, so the handle or the fold changes. No solve is running or queued.
- **The picked grip's bones pass on their own, without any wood or glue** (400 N on the toe, half per bone): u 0.34 left, 0.32 right, at the bone's top edge where the model holds it. Away from that edge the highest is 103 / 107 MPa, u 0.23.
- **The bone's lower stiffness hardly matters:** the grip end moves 0.39 mm (left) against 0.31 mm for option 6's bone, held the same way.
- **Fold:** 47 positions on the exact meshes; only pins in their own holes touch (0.08 mm3 at most). 5.8 mm to the arm's sweep in the side view (2 needed). This check never looked at the trigger finger.
- **Not solved:** hinge with contact (tongue, lock, arm), sideways push, bow body right half, tongue alone, bow piece. **So there is no complete strength table, and the acceptance is not met.** Hand-scaled from option 6: u about 0.71 (tongue) and 0.57 (bow piece).
- Mock-up: two printable halves exist, but of the shape that is now on hold. Not for printing.
- DESIGN.md (the CAD list) is not written. Nothing in his CAD was touched.
- Shared code changed: `tools/fe` has a new optional case key, `straighten_bad`; cases without it are built as before.

### Numbers (present shape, grip A)
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Left bone, knock square to the grip | 157 MPa | 460, u 0.85 | u 0.34 | simulated, one density, no wood | fe.json grip_left |
| Right bone, same | 147 MPa | same | u 0.32 | simulated, one density, no wood | fe.json grip_right |
| Option 6's left bone, same | 135 MPa | same | u 0.29 | simulated, one density | fe.json grip_today |
| Grip end moves: new left / right / option 6 | 0.39 / 0.37 / 0.31 mm | - | - | simulated, pins held rigid | fe.json |
| Bow body, left half | 25 MPa | 460 | u 0.06 | simulated, one density; load scaled from option 6 | fe.json half_left |
| Tongue, knock down | 1726 N (option 6: 1533) | u 0.85 | about u 0.71 | hand calc., 0.63 scaled by force | loads.py with the toe as end |
| Bow piece, knock folded | 54.0 N m (45.0) | u 0.85 | about u 0.57 | hand calc., 0.48 scaled by moment | same |
| Key / pin A0, knock folded | 1090 / 3670 N (987 / 3118) | - | - | hand calc. | same |
| Large hand folded to links / down, overlap with cam | 1.1 mm / 24 mm2 | - | as option 6 | geometry | check.json |
| Mass without the bow body / with it | 396 / 651 g (option 6: 380 / 621) | - | - | simulated (volumes) | check.json |
| Mock-up halves | 132.5 x 191.3 x 23.6 mm, one closed piece each | 256 bed | fits | geometry | mockup.json |

The knock (400 N) is assumed. It is put on the toe, u 125 v 45, farther out than option 6's point in the middle of the grip's end. That is the careful side, and gives most of the rise in the pin forces.

### Decisions
- 12-26 Decided: the bones are redrawn for the solves in `solid.py`; alternative cad_p.py's STEP; why: it has about 80 faces thinner than 0.01 mm and did not mesh. Volumes: left 31196 against 30980 mm3, right 36492 against 36276.
- 12-26 Decided: every solve leaves the wood out; why: the glue must not be needed, and it saves a second set.
- 12-26 Decided: `straighten_bad` in `tools/fe/mesh.py`; why: gmsh's own optimiser ends the whole process on these solids. Nine quick tests of `tools/fe/test_fe.py` pass, but none covers the new key: it still needs one.
- 12-26 Decided: mock-up split down the middle, two halves, hidden rooms filled so that little hangs in the air; why: fewest pieces.
- 12-26 Decided: on the coordinator's pause, my queued `tongue_down` was withdrawn from Winder's queue before it started.

### Next steps
Held until the coordinator releases it with an updated spec. All in `docs/handles/fold/grip_a/`. Solids go in `scratch/handle_grip/solids/` (ignored by git; copied from `C:/PX2work/scratch/grip/A/result_pick/solids/`).
1. **New shape in:** outline, screws and band are the tables at the top of `grip_a.py`; pocket depths at the top of `grip_p.py`; hinge sizes in `../option6/links.py` (`DIM`). Put the exact meshes in `solids/<part>.stl`, named as in `bodies.PARTS`. A part missing there is taken from `C:/PX2work/scratch/handle_6_solids/`, so **if the hinge changes, put every hinge part there too**.
2. **Solids for the solves:** `solid.py bone left|right` (about 8 min each), `solid.py body left|right`. They are drawn from the same tables, not from the STL: compare the volumes.
3. **Solves:** `fe.py <case> --mesh` first (mesh only; it prints where the toe load lands: put that in `Q.END`), then `fe.py <case>`, `--fine` where u is 0.6 or more (the tongue probably). Hinge cases have 150 000 to 170 000 nodes, sideways about 240 000. Mesh fine but not solved: half_right, body_down, side_down; tongue_down, lock_folded, arm_folded (before the last mesher setting). side_folded, side_down_right and bow_folded_turn were not reached in the last mesh check.
4. `sums.py` (cocking 25 000 times, stiffness) needs all cases; it has never been run.
5. **Whole fold:** `swing.py`, about 5 min -> check.json. Add the trigger finger and the hand's height under the arm: it checks neither.
6. **Mock-up:** `mockup.py` -> `C:/PX2work/scratch/grip/mockup/`. Then the lines on what to feel for.
7. **CAD list:** start from part 6 of `../option6/DESIGN.md`. HandleMiddle carries the tongue and was solved as 7075, but the CAD's BOM (12-07) says 6061-T6: at 276 MPa option 6's 290 MPa tongue would yield. The list must ask for 7075.

Caches: grip_left 8b7a88759595f5d3, grip_right 94b013327387842e, grip_today bde8e377baaf6bb3, half_left f71f0ab10b27a92e.

## Session 3 (2026-12-27)
Folded lock. Mesh fine only at the touching places: key 527 MPa at the sharp foot of its first bar (f970c69f517f5f98), 522 with an R0.75 there (84e3d1d9f96d85e0) and the contact peaks 30 % higher: not the shape. Bone, link and key turned 2.8, 2.3 and 1.0 degrees about B0: free turn stopped only by the key's held face. New support: 89f4f1c700d161d1 (155 000 nodes), 097cb95d40849863 (200 000). Two of my own solves with the old support were stopped on Winder by process number (bcf9cd39573fc366, 4cd6fd83bb0c3f56): no result in the cache.
Solids and final meshes were copied from worktree w4's scratch (same hash, bb1649463c19); only the key was drawn again.

## Session 5 (2026-12-27): the second bar's push
Contact sum of bar and slot (two half-spaces, 856 N, 0.02 to 0.04 mm across the slot's edge, tilt fitted to the solve's middle of the push: 0.0033 sideways, 0.0035 along). Highest von Mises in the metal, MPa, at tilt x 1 / x 1.7 / x 0.45:

| Top of the bar | MPa | where |
|---|---|---|
| R60 along (session 4) | 598 | 0.05 mm deep, at the start of the slot's R1 (y 5.2); FE read 348 / 371 / 397 |
| R120 along | 511 / 566 / 467 | the same line; FE read 260 / 289 / 308 |
| R120, R4 on the slot from y 5.7 | 352 / 385 / 321 | 0.1 mm deep |
| R120, R12 on one side from y 5.8 | 327 / 282 / 431 | moves to the bone's outer edge, y 7.0 |
| **R120 along, R30 sideways, highest at y 5.9** | **260 / 260 / 260** | 0.35 mm deep, middle of the push |

So the meshes of sessions 4 and 5 would never have settled on the old shapes. A fourth mesh of the R120 shape (0.085 mm, 231 000 nodes) was stopped by hand after 26 min on Winder: shape already dropped, queue waiting. The final shape's `tongue_down --fine` was taken out of the queue for the same reason.
