# HANDLE-GRIP: the picked grip, raised 21 mm: strength, fold, mock-up and CAD list

## Result (session 4, after the audit, 2026-12-27)
Status: continue (one spot, see Next steps).
- **One spot misses the 0.85 target: the key where its second bar presses in the bones' slot, 397 MPa, u 0.86, still rising with the mesh (last two 7 % apart); bones there 380, u 0.83. Under yield (460) on all three meshes.** Everything else passes without wood or glue; tongue 353 MPa, u 0.77 (two meshes, 1 %). 400 N knock at the toe, 150 N sideways (both assumed), 25 000 cockings. Table: `docs/handles/fold/grip_a/DESIGN.md` part 1.
- **Folded lock settled: u 0.52 (key 204 MPa solved, two meshes; x 1.17 by hand for the lock's full force).**
- **Audit's support error fixed:** the short link was clamped on pin A0. Lip now 864 N per half (statics 863), moment 0 (`balance.json`). The old u 0.72 was too low.
- **Two spots fixed inside, unseen:** bones at the pocket's floor, R0.75: 448 to 245 MPa. New: the key's second bar pressed on its end, key 437 (u 0.95), bones 409 MPa; top domed R60, corners R1.5: 397 and 380, not enough yet.
- **Fold re-checked on the final solids:** 47 positions against his own bow, only pins in their own holes touch. Least gap to the side plates 0.4 mm, at the end stop; tolerances take about 0.25 (hand calc.).
- **The lever lifts to open:** pressing down never opens it, nor the knock. A hand sliding up now pushes it the opening way: feel that first on the mock-up.
- **`judge.py`: left 0 failed. Right 1 of 9 failed on the standard run (30.2 degrees sideways against 30);** a longer search on the same shape gives 0 failed (27.3). No margin there.
- Mock-up: `C:/PX2work/scratch/grip/mockup/` (two halves, README, `final/` for the page). CAD list: DESIGN.md part 6. HandleMiddle 7075 is in the order list (P44).
- Nothing in his CAD was touched. `tools/fe`: three opt-in additions, `tie(by_area=True)`, `straighten_bad`, `nodes()`.
- **Check first:** `balance.json`; the domed bar (`bodies.py` key); the support of `lock_folded` (hence x 1.17); the by-area tie of the bow piece's screw heads.

## Numbers
All simulated values are with the knock and the sideways push `assumed`; files in `docs/handles/fold/grip_a/`.

| Quantity | Value | Limit / target | u or margin | Label | Source |
|---|---|---|---|---|---|
| Tongue, knock down, real contact | 353 / 351 MPa | 460 | 0.77 | simulated, two meshes, 1 % | fe.json tongue_down, _fine |
| Key / bones, bar pressed in the slot | key 348 / 371 / 397, bones 327 / 352 / 380 MPa | 460 | 0.86 / 0.83 | simulated, three meshes, last two 7 / 8 % apart, not settled | fe.json tongue_down, _fine, _spot |
| Bones at the pocket's R0.75, same solve | 245 MPa | 460 | 0.53 | simulated, two meshes, 1 % | fe.json tongue_down |
| Force on the lip per half, moment on pin A0 | 864 N, 0 N mm | statics 863, 0 | - | simulated | balance.json |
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
- 12-27 Decided: second bar's top domed R60 with R1.5 corners, slot's rear corners R1.5; alternatives a longer bar, a flat top with R1.5 only (bones 389 MPa, still rising); why: one side-view cut, unseen, keeps the wedge's 0.5 mm. Better, not enough: step 1 below. Fold run again: same gaps, no new touch.

## Next steps
1. **Take the last push off the slot's inner edge.** The peak is at |y| 5.2, u 22.7 to 23.5 from pin B, 0.2 to 0.3 mm under the surface: the key bends and leans on the start of the R1 round (`slot_edge_r`, bones, |y| 4.2 to 5.2). Proposal: on the pressed side (t 13.2) of the second bar's slot, a longer, flatter round (about R4, 0.3 mm deep, |y| 4.2 to 5.7) in place of the R1; or the same dome sideways on the bar (R60 over |y| 4.05 to 7.0). Not tried. Cut it in `up.py` `bone()` for both bones (or `bodies.py` `key()`) and in `final.py`.
2. Solve `fe.py tongue_down`, `--fine`, `tongue_down_spot` (Winder, about 17 to 29 min each, side by side; move the 0.125 mm ball in `tongue_spot` to the new peak). Settled = last two within 5 %, u 0.85 or less. Today's shape: 352ecde435d18b2b, c9f356d311a34e62, 75149a04a697bf54.
3. `final.py`, `swing.py`, `balance.py`, then this file, `DESIGN.md` parts 1, 2, 5. Solids and meshes: `scratch/handle_grip/` in worktree w5 (before the corner change: `before_corner/`).
4. Optional: `side_folded`, `side_down_right` on the bones with the R0.75 (side_down gave the same u with and without it).
