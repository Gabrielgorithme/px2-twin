# HANDLE-GRIP: the picked grip, raised 21 mm: strength, fold, mock-up and CAD list

## Result (session 5, 2026-12-27)
Status: ready.
- **Every part is under the 0.85 target without wood or glue.** Worst: tongue 362 MPa, u 0.79 (two meshes, 1 %; 0.80 at the full force). 400 N knock at the toe, 150 N sideways (both assumed), 25 000 cockings. Table: `docs/handles/fold/grip_a/DESIGN.md` part 1.
- **The open spot is closed by shape:** the key's second bar pressed in the bones' slot, key 265 MPa u 0.58, bones 261 u 0.57 (two meshes, 5 and 0 %; before 397 and 380, still rising). Its top is now round both ways: R120 along, R30 sideways, 0.05 mm at most beside the bones.
- **Folded lock settled: u 0.52 (key 204 MPa solved, two meshes; x 1.17 by hand for the lock's full force).**
- **Audit's support error fixed:** the short link was clamped on pin A0. Lip now 852 N per half (statics 863), moment 0 (`balance.json`). The old u 0.72 was too low.
- **Two spots fixed inside, unseen:** bones at the pocket's floor, R0.75: 448 to 245 MPa. The second bar's top: see above.
- **Fold re-checked on the final solids:** 47 positions against his own bow, only pins in their own holes touch. Least gap to the side plates 0.4 mm, at the end stop; tolerances take about 0.25 (hand calc.).
- **The lever lifts to open:** pressing down never opens it, nor the knock. A hand sliding up now pushes it the opening way: feel that first on the mock-up.
- **`judge.py`: left 0 failed. Right 1 of 9 failed on the standard run (30.2 degrees sideways against 30);** a longer search on the same shape gives 0 failed (27.3). No margin there.
- Mock-up: `C:/PX2work/scratch/grip/mockup/` (two halves, README, `final/` for the page). CAD list: DESIGN.md part 6. HandleMiddle 7075 is in the order list (P44).
- Nothing in his CAD was touched. `tools/fe`: three opt-in additions, `tie(by_area=True)`, `straighten_bad`, `nodes()`.
- **Check first:** `balance.json`; the round bar (`bodies.py` `barrel`, contact sum in the log); the support of `lock_folded` (hence x 1.17); the by-area tie of the bow piece's screw heads.

## Numbers
All simulated values are with the knock and the sideways push `assumed`; files in `docs/handles/fold/grip_a/`.

| Quantity | Value | Limit / target | u or margin | Label | Source |
|---|---|---|---|---|---|
| Tongue, knock down, real contact | 358 / 360 MPa; 362 with the final key | 460 | 0.79 | simulated, two meshes, 1 %; final key one density | fe.json tongue_down_dome_R120, _fine; tongue_down |
| Key / bones, bar pressed in the slot | key 265 / 253, bones 261 / 261 MPa | 460 | 0.58 / 0.57 | simulated, two meshes, 5 / 0 % apart | fe.json tongue_down, _spot |
| Bones at the pocket's R0.75, same solve | 245 MPa | 460 | 0.53 | simulated, two meshes, 1 % | fe.json tongue_down |
| Force on the lip per half, moment on pin A0 | 852 N, 0 N mm | statics 863, 0 | - | simulated | balance.json |
| Bones, knock square to the grip, left / right | 202 / 260 MPa | 460 | 0.44 / 0.57 | simulated, one density | fe.json grip_left, grip_right |
| Folded lock, key / bones / long link | 204, 175 / 146, 172 / 162, 156 MPa | 460 | 0.44 / 0.37 / 0.35 solved, 0.52 / 0.44 / 0.41 at full force | simulated, two meshes; scaled by hand x 1.17 | fe.json lock_folded, lock_folded_fine |
| Folded, largest pull on the pins, bones | 180 MPa | 460 | 0.39 | simulated, one density | fe.json arm_folded |
| Cocking 25 000 times, worst (bow piece) | 100 MPa | 338 | 0.30 | hand calc., scaled | sums.json |
| Bow piece, worst of four | 226 MPa | 460 | 0.49 | simulated, one density | fe.json bow_folded_back |
| Bow body halves / middle under the M6 | 69 / 45 MPa | 460 | 0.15 / 0.10 | simulated, one density | fe.json half_*, middle_m6 |
| Sideways 150 N, worst (bones) | 221 MPa | 460 | 0.48 | simulated, one density | fe.json side_folded |
| Largest pull on one M6 | 3120 N | 11 600 (8.8 proof) | 0.27 | from the solve | sums.json |
| Grip end moves in the knock, left / option 6 | 0.49 / 0.31 mm | - | - | simulated, pins held rigid | sums.json |
| Least gap to the side plates | 0.4 mm | touch | about 0.15 after tolerances | geometry; tolerances assumed | check.json |
| Folded grip to the arm's sweep, side view | 20 mm | 2 | 18 | geometry | check.json |
| Mass all / without bow body | 511 / 375 g | option 6: 621 / 380 | - | simulated (volumes) | check.json |

## Decisions
- 12-27 Decided: R0.75 on the floor of the bones' plate pocket; alternative a deeper pocket or a thicker bridge; why: one cutter change, unseen, takes the peak from 448 to 245 MPa (at the full force) and costs 0.1 mm of gap.
- 12-27 Decided: R0.5 at the floor of the M6 head bores; heads get their sharp lower edge filed off.
- 12-27 Decided: seat block of the bow piece 8.0 wide instead of 8.4; why: no side play before, and a feather edge.
- 12-27 Decided: pocket corner cut past the plates' sharp corner; right bone's lever-pin hole moved to the pin's new place; why: touched (0.0 mm), and 93 mm3 of pin in solid metal.
- 12-27 Decided: the halves were not solved again with the cleaner front corner; why: what was cut away carried at most 8 MPa, the metal behind it 17.
- 12-27 Decided: `LIFT` switch in the shared drawing scripts (default 0) instead of a copy; option 6 comes out the same with it off (areas, loads).
- 12-27 Decided: `tie(by_area=True)` is an option, not the new default; why: old cache keys and results stay valid.
- 12-27 Decided: the folded lock's free turn is stopped at one node of the butt, as in `arm_folded`, and the key is held by one node; why: the old support bent the key with a turn that isn't there on the bow.
- 12-27 Decided: R0.75 at the foot of the key's first bar; alternative leave the corner sharp; why: unseen, same cutter as the bones' pocket, no new touch in the fold.
- 12-27 Decided: fold not run again after merging main (bolt guide, front pads, cable mount and knobs changed in his CAD); why: over the whole fold the moving handle stays 10.4 mm from the Tensioner's box (outline unchanged by MOUNT-TAKEUP), 56 mm from the knobs, 80 mm or more from guide and pads (geometry, bounding boxes, on the CAD export from before those edits). Shopping list: both sections kept (P44; K17, K23).
- 12-27 Decided: the short link's bore edge is held along the pin (`fe.nodes`, new, opt-in: no old cache key moves); the general guard in the tool is FE-CYL-PLANE's.
- 12-27 Decided: contact solve governs the tongue, not `body_down`; why: it puts the push where the bar really presses, 353 against 333 MPa.
- 12-27 Decided (R60 replaced the same day, last lines): second bar's top domed R60 with R1.5 corners, slot's rear corners R1.5; alternatives a longer bar, a flat top with R1.5 only (bones 389 MPa, still rising); why: one side-view cut, unseen, keeps the wedge's 0.5 mm. Better, not enough: step 1 below. Fold run again: same gaps, no new touch.
- 12-27 Decided: that top now R120 along (highest at 24.0) and R30 sideways (highest at |y| 5.9) instead of R60 along; alternatives a flatter round on the slot's edge (R4: hardly helps, contact sum), R120 alone (308 MPa, still rising); why: takes the push off the start of the slot's R1, same set-ups, unseen. Fold run again: same gaps.
- 12-27 Decided: the final key has the coarse mesh and the fine-spot mesh, not a third with a finer tongue; why: the tongue didn't change and was settled with the R120 key (358 / 360).
