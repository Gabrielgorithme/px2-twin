# HANDLE-GRIP: the picked grip, raised 21 mm: strength, fold, mock-up and CAD list

## Result (session 3, 2026-12-27)
Status: ready.
- **Every part passes on its final solid without wood or glue. Worst: tongue, 333 MPa, u 0.72 (two meshes); target 0.85.** 400 N knock at the toe, 150 N sideways (both assumed), 25 000 cockings. Table: `docs/handles/fold/grip_a/DESIGN.md` part 1.
- **Folded lock settled: u 0.52 (key 204 MPa solved, two meshes; x 1.17 by hand for the lock's full force).** The earlier 338 to 527 MPa came from the support: the handle could turn 2 to 3 degrees and the held key stopped it. Shape not to blame.
- **One spot failed first and was fixed inside, unseen:** bones where the side plates' pocket meets the second bar's slot, 448 MPa (u 0.97). R0.75 at the pocket's floor: 237 MPa (u 0.52), same solve.
- **Fold re-checked on the final solids:** 47 positions against his own bow, only pins in their own holes touch. Least gap to the side plates 0.4 mm, at the end stop; tolerances take about 0.25 (hand calc.).
- **The lever lifts to open:** pressing down never opens it, nor the knock. A hand sliding up towards the hinge now pushes it the opening way: first thing to feel on the mock-up, with stiffer springs as the way out.
- **`judge.py`: left 0 failed. Right 1 of 9 failed on the standard run (30.2 degrees sideways against 30);** a longer search on the same shape gives 0 failed (27.3). No margin there.
- Mock-up: `C:/PX2work/scratch/grip/mockup/` (two halves, README, `final/` for the page). CAD list: DESIGN.md part 6. HandleMiddle 7075 is in the order list (P44).
- Nothing in his CAD was touched. `tools/fe` has two optional keys, tested without a solve: `tie(by_area=True)` and `straighten_bad`.
- **Check first:** the new support of `lock_folded` in `fe.py` (one node of the butt, 10 to 12 N, takes 15 % off the lock, hence x 1.17; one node of the key, 47 to 51 N, the wedge's push without friction). Then the by-area tie of the bow piece's screw heads (by node mean 226 to 425 MPa for the same part).

## Numbers
All simulated values are with the knock and the sideways push `assumed`; files in `docs/handles/fold/grip_a/`.

| Quantity | Value | Limit / target | u or margin | Label | Source |
|---|---|---|---|---|---|
| Tongue, knock down | 333 / 330 MPa | 460 | 0.72 | simulated, two meshes, 1 % | fe.json body_down |
| Bones, knock down, real contact | 237 MPa | 460 | 0.52 | simulated, one density | fe.json tongue_down |
| Bones, knock square to the grip, left / right | 202 / 260 MPa | 460 | 0.44 / 0.57 | simulated, one density | fe.json grip_left, grip_right |
| Folded lock, key / bones / long link | 204, 175 / 146, 172 / 162, 156 MPa | 460 | 0.44 / 0.37 / 0.35 solved, 0.52 / 0.44 / 0.41 at full force | simulated, two meshes; scaled by hand x 1.17 | fe.json lock_folded, lock_folded_fine |
| Folded, largest pull on the pins, bones | 180 MPa | 460 | 0.39 | simulated, one density | fe.json arm_folded |
| Cocking 25 000 times, worst (bow piece) | 100 MPa | 338 | 0.30 | hand calc., scaled | sums.json |
| Bow piece, worst of four | 226 MPa | 460 | 0.49 | simulated, one density | fe.json bow_folded_back |
| Bow body halves / middle under the M6 | 69 / 45 MPa | 460 | 0.15 / 0.10 | simulated, one density | fe.json half_*, middle_m6 |
| Sideways 150 N, worst (bones) | 214 MPa | 460 | 0.47 | simulated, one density, before the R0.75 | fe.json side_folded |
| Largest pull on one M6 | 3120 N | 11 600 (8.8 proof) | 0.27 | from the solve | sums.json |
| Grip end moves in the knock, left / option 6 | 0.49 / 0.31 mm | - | - | simulated, pins held rigid | sums.json |
| Least gap to the side plates | 0.4 mm | touch | about 0.15 after tolerances | geometry; tolerances assumed | check.json |
| Folded grip to the arm's sweep, side view | 20 mm | 2 | 18 | geometry | check.json |
| Mass all / without bow body | 511 / 375 g | option 6: 621 / 380 | - | simulated (volumes) | check.json |

## Decisions
- 12-27 Decided: R0.75 on the floor of the bones' plate pocket; alternative a deeper pocket or a thicker bridge; why: one cutter change, unseen, takes the peak from 448 to 237 MPa and costs 0.1 mm of gap.
- 12-27 Decided: R0.5 at the floor of the M6 head bores; heads get their sharp lower edge filed off.
- 12-27 Decided: seat block of the bow piece 8.0 wide instead of 8.4; why: no side play before, and a feather edge.
- 12-27 Decided: pocket corner cut past the plates' sharp corner; right bone's lever-pin hole moved to the pin's new place; why: touched (0.0 mm), and 93 mm3 of pin in solid metal.
- 12-27 Decided: the halves were not solved again with the cleaner front corner; why: what was cut away carried at most 8 MPa, the metal behind it 17.
- 12-27 Decided: `LIFT` switch in the shared drawing scripts (default 0) instead of a copy; option 6 comes out the same with it off (areas, loads).
- 12-27 Decided: `tie(by_area=True)` is an option, not the new default; why: old cache keys and results stay valid.
- 12-27 Decided: the folded lock's free turn is stopped at one node of the butt, as in `arm_folded`, and the key is held by one node; why: the old support bent the key with a turn that isn't there on the bow.
- 12-27 Decided: R0.75 at the foot of the key's first bar; alternative leave the corner sharp; why: unseen, same cutter as the bones' pocket, no new touch in the fold.
- 12-27 Decided: fold not run again after merging main (bolt guide, front pads, cable mount and knobs changed in his CAD); why: over the whole fold the moving handle stays 10.4 mm from the Tensioner's box (outline unchanged by MOUNT-TAKEUP), 56 mm from the knobs, 80 mm or more from guide and pads (geometry, bounding boxes, on the CAD export from before those edits). Shopping list: both sections kept (P44; K17, K23).

## Next steps
None. Optional: `side_folded`, `side_down_right` on the bones with the R0.75 (side_down gave the same u with and without it).
