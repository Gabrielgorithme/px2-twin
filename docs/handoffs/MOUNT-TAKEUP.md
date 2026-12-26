# MOUNT-TAKEUP: the cable mount holds a dry fire wherever its take-up is used

## Result (session 3, 2026-12-26)
Status: continue. **Nothing saved in his CAD: Gabriel has not answered on the plain hole** (the coordinator asked again 12-25 about 23:00 and writes when he does; don't ask him again, don't park).
- **Proposal: a plain Ø10.1 hole at today's knob place instead of the slot; a larger knob takes up a longer cable** (groove floor Ø15.0 to 17.4 = 0 to 2.8 mm, 2.7 needed, computed). Nothing can slide. The straight slot (1031 MPa) and the stop piece (436 at best) failed; his "Sure they can add it" of 12-25 covers only the stop piece.
- **The whole arm holds 5050 N with both knob sizes, at the top of the clamp range:** largest knob: pocket 371 MPa on two densities, u 0.81; rear corner 336, u 0.73. Today's knob: 357 and 356 on one density; about 389, u 0.85, expected at the pocket on the finer mesh (scaled), 367 at the cable's real pull.
- **The two open edges:** knob's bore 225 MPa (the 488 was a coarse mesh); hole's top edge 235, u 0.51, element means within 4 % on three meshes.
- **The CAD edit is rehearsed end to end on a copy of his whole CAD**, saved there with 0 rebuild errors: knob, screw, washer, nut move 0.009 mm, the 255 other parts at most 0.0008. The saved part equals the solved one (0.000 mm).
- **The string sheet is written for the hole as a draft:** eye closed at 22, knob table, 10 N·m, new cords every 500 shots, once a year and after a dry fire.
- Still owed: today's knob's two cut-outs; `edge_small_fine` to read in.

Check first: `docs/dryfire/parts/README.md` section 10; `docs/cad/MOUNT-TAKEUP/CHANGE_LOG.md`.

## Numbers
5050 N of cable, 7075-T6, target 391 MPa (u 0.85), yield 460, elastic. Whole arm: friction 0.2, clamp 12.7 to 13.7 kN.
| Quantity | Value | Limit | u | Label | Source |
|---|---|---|---|---|---|
| Pocket, largest knob: whole / cut-out 0.25 / 0.12 | 341 / 362 / 371 MPa | 391 | 0.81 | simulated, two densities 2.6 % apart | `takeup.json` hole_big, sub |
| Rear corner, largest knob, same | 336 / 336 / 336 MPa | 391 | 0.73 | simulated, two densities | same |
| Pocket / rear corner, today's knob | 357 / 356 MPa | 391 | 0.78 / 0.77 | simulated, one density | hole_small |
| Pocket, today's knob, finer mesh expected (30 N down / real pull) | 389 / 367 MPa | 391 | 0.85 / 0.80 | scaled by 1.09 and 0.945 | README 10, 9 |
| Hole's wall and edges, both knobs | 216 / 212 MPa | 391 | 0.47 | simulated, one density | hole_big, hole_small |
| Hole's top edge, 6.6 kN / friction 0.10, today's knob | 235 (one node 361) | 391 | 0.51 | simulated, element means on three meshes 217 to 225 | edge_small, tip_hole_lo_c, _lo_fine_c |
| Knob: bore / anywhere, same case | 225 / 242 MPa | 391 | 0.49 / 0.53 | simulated | edge_small |
| Knob anywhere, whole arm, largest / today's | 175 / 280 MPa | 391 | 0.61 | simulated, one density | hole_big, hole_small |
| Knob's bore, largest knob, 6.8 kN / 0.10 | 358 MPa | 391 | 0.78 | simulated, coarse, arm's end alone; 175 on the whole arm | tip_hole_big_lo_c |
| Screw core | 772 / 767 MPa | 1080 | 0.71 | simulated, one density | hole_big, hole_small |
| Straight slot, rear end held: face under the foot (dropped) | 1031 MPa | 391 | 2.2 | simulated, one density | rear_holds |
| Stop piece as high as the arm: same face (dropped) | 436 MPa | 391 | 0.95 | simulated, one density, arm's end alone | tip_flush_lo |
| Take-up, floor Ø15.0 / 15.8 / 16.6 / 17.4 | 0 / 0.89 / 1.82 / 2.79 mm | 2.7 needed | - | computed, cord radii assumed | `docs/strings/knob_size.json` |
| Pull per leg of the eye, smallest / largest knob | 0.548 / 0.590 | 0.591 (old Ø12 knob) | - | computed | same |
| Room round the largest knob and eye, whole cycle | 13.1 mm (today's 13.9) | - | - | simulated, 1 sample in 6 | `docs/cad/MOUNT-TAKEUP/room_knob.json` |
| Places on the copy: knob group / the rest | 0.0094 / 0.0008 mm | 0.01 / 0.001 | - | measured on a copy | `places_rehearsal.json` |
| Tensioner mass | 74.7 -> 81.6 g | - | - | measured on a copy | CHANGE_LOG |

## Decisions
- 2026-12-25 Decided: straight slot alone dropped; why: it needs friction in a normal shot and marks the arm in a dry fire.
- 2026-12-25 Decided: loose piece dropped; why: 0.05 low it leaves 620 MPa under the foot; at exactly the arm's height still 436, u 0.95.
- 2026-12-25 Decided (proposal): hole at today's knob place, not centred on the middle size; why: every size with its own cable gives the same path, and the shortest good cable suits the smallest knob.
- 2026-12-25 Decided (proposal): he measures the bedded cables, then mills one pair of knobs to them, steps of 0.4 on the diameter, rounded to the long side; a second pair when they grow.
- 2026-12-25 Decided (proposal): knob eye closed at 22, serving 76 long; why: the legs open no more than on the old Ø12 knob.
- 2026-12-26 Decided (proposal): the knob sizes are configurations of his CableKnob (Default = Ø15.0, `Floor_15.4` to `Floor_17.4`); why: he opens the size his cable needs, and no assembly changes.
- 2026-12-26 Decided: the hole's top edge is judged on the stress along the edge (235 MPa), not on single mid-side nodes (276, 361, 414); why: the node 0.15 mm beside reads 235 and the element means agree within 4 % on three meshes.
- 2026-12-26 Decided: root's front edge gets one density with the hole; why: u 0.53.

## Next steps
`PYTHONPATH=.` from the worktree; Python as in CLAUDE.md. Both PCs restart 12-26 at 08:30: nothing open or solving, all committed, by 08:05.
1. `python -m docs.dryfire.parts.takeup readin edge_small_fine` (key b210908dee45d42c, on Winder since 01:09, its script stopped; don't `solve` it). Expect about 235 along the hole's top edge.
2. `python -m docs.dryfire.parts.takeup sub hole_small`: four small linear cut-outs, pocket and rear corner. If the pocket passes 391 by a hair, quote it with the real pull (README 9). `solve edge_big` (the largest knob's bore on a finer mesh) if Winder is free.
3. **On his yes:** send COORDINATOR the numbers and wait for its go. Then `apply.py` in SolidWorks with `ROOT = C:/Users/gabri/OneDrive/PX2`, `OUT` a scratch folder, nothing open, one stage per call: `before` (read-only), `parts`, `assemblies` (about 4 min each; close with `close_own(discard=True)` after). It checks every file against the backup `PX2_backup_2026-12-25_MOUNT-TAKEUP_run2.zip`: if his CAD has changed since, make a fresh backup and rehearse again. `HERE` names w4.
4. After the save: `places.json` in the branch, STEP against `Tensioner_hole.step` with `compare_rest.py`, a snapshot, `docs/cad/CLOSER-IN-SIM/latch_places.py --stamp`, `px2_twin.cad_stale.merge_problems` empty, the `cad_sync` accepts for the coordinator, "Not saved" out of the change log.
5. Take "Proposed" out of `BUILD_STRINGS.md`. `docs/procurement/SHOPPING_LIST.md` (lines 237, 295, 454) still has the old M6 knob screw at 5.4 to 6.0 N·m.
6. **On his no:** the slot needs another stop; start from README 9.

## Open for Gabriel
Asked by the coordinator: are you okay for changing the slot to a plain hole, with a larger knob when the cable is long, so that the knob cannot slide and the mount survives a dry fire? Picture `docs/cards/MOUNT-TAKEUP_knobs.png`.
