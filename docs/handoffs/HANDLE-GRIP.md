# HANDLE-GRIP: the picked grip, raised 21 mm: strength, fold, mock-up and CAD list

## Result (session 2, 2026-12-27)
Status: @STATUS@
- **Every part passes on its final solid without wood or glue; worst u @WORST@** (target 0.85). 400 N knock at the toe, 150 N sideways, 25 000 cockings. Table: `docs/handles/fold/grip_a/DESIGN.md` part 1.
- **One spot failed first and was fixed inside, unseen:** bones where the side plates' pocket meets the second bar's slot, 448 MPa (u 0.97). R0.75 at the pocket's floor: 237 MPa (u 0.52), same solve.
- **Fold re-checked on the final solids:** 47 positions against his own bow, only pins in their own holes touch. Least gap to the side plates 0.4 mm, at the end stop; tolerances take about 0.25 (hand calc.).
- **The lever lifts to open:** pressing down never opens it, nor the knock. A hand sliding up towards the hinge now pushes it the opening way: first thing to feel on the mock-up, with stiffer springs as the way out.
- **`judge.py`: left 0 failed. Right 1 of 9 failed on the standard run (30.2 degrees sideways against 30);** a longer search on the same shape gives 0 failed (27.3). No margin there.
- Mock-up: `C:/PX2work/scratch/grip/mockup/` (two halves, README, `final/` for the page). CAD list: DESIGN.md part 6. HandleMiddle 7075 is in the order list (P44).
- Nothing in his CAD was touched. `tools/fe` has two optional keys, tested without a solve: `tie(by_area=True)` and `straighten_bad`.
- **Check first:** the bow piece's screw heads were tied by the mean of the nodes (option 6 too), which piled force up where the mesh is fine: 226 to 425 MPa for the same part. By area it is steady.

## Numbers
All simulated values are with the knock and the sideways push `assumed`; files in `docs/handles/fold/grip_a/`.

| Quantity | Value | Limit / target | u or margin | Label | Source |
|---|---|---|---|---|---|
| Tongue, knock down | 333 / 330 MPa | 460 | 0.72 | simulated, two meshes, 1 % | fe.json body_down |
| Bones, knock down, real contact | 237 MPa | 460 | 0.52 | simulated, one density | fe.json tongue_down |
| Bones, knock square to the grip, left / right | 202 / 260 MPa | 460 | 0.44 / 0.57 | simulated, one density | fe.json grip_left, grip_right |
@LOCK@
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

## Next steps
@NEXT@
