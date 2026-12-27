# MOUNT-TAKEUP: the cable mount holds a dry fire wherever its take-up is used

## Result (session 5, 2026-12-26)
Status: ready. **The plain hole is in his CAD** (Gabriel 12-26: "Yes, round hole, put it in the CAD").
- **Saved: Tensioner, CableKnob, A. Handles.** 0 rebuild errors, read back from disk. Backup equal to his CAD in all 235 files before the edit; only these three differ after it. **PX2.SLDASM was not saved**, on purpose (see Decisions).
- **What it is:** a Ø10.1 hole at the old knob place instead of the slot, so the knob cannot slide; a longer cable takes a larger knob. Seven sizes, groove floor Ø15.0 to 17.4, are configurations of CableKnob and take up 0 to 2.8 mm (2.7 needed, computed).
- **At 5050 N no yield with the smallest and the largest knob; worst spot u 0.85 (0.847)**, the pocket with today's knob, 390 of 460 MPa, two densities 2.5 % apart (simulated). Largest knob 0.81. The saved part equals the solved one, 0.000 mm.
- **The string sheet matches the CAD:** knob to cam eye read again on the saved CAD, 165.22 to 165.25 mm; aim 178.6 to 180.6 unchanged. Slot limits are replaced by the knob table.
- **The order list has the new screw:** shoulder screw Ø10 x 12, M8, 12.9, 10 N·m (RS France, 38.11 EUR for 10, from a search result), in place of the old M6.
- **Not proven:** the cable itself may break in a dry fire (sheet, section 6); cord radii and the 10 N·m clamp are assumed.

Check first: `docs/cad/MOUNT-TAKEUP/CHANGE_LOG.md` (with the `sketch_quality`, `edit_test` and `patch_audit` tables), `places.json`, `control.json`; `docs/dryfire/parts/README.md` section 10. Picture: `docs/cad/MOUNT-TAKEUP/old_new.png`.

## Numbers
5050 N of cable, 7075-T6, target 391 MPa (u 0.85), yield 460, elastic. Whole arm: friction 0.2, clamp 12.7 to 13.7 kN.
| Quantity | Value | Limit | u | Label | Source |
|---|---|---|---|---|---|
| Pocket, largest knob: whole / cut-out 0.25 / 0.12 | 341 / 362 / 371 MPa | 391 | 0.81 | simulated, two densities 2.6 % apart | `takeup.json` hole_big, sub |
| Rear corner, largest knob, same | 336 / 336 / 336 MPa | 391 | 0.73 | simulated, two densities | same |
| Pocket, today's knob: whole / cut-out 0.25 / 0.12 | 357 / 380 / 390 MPa | 391 | 0.85 | simulated, two densities 2.5 % apart | hole_small, sub |
| Rear corner, today's knob, same | 356 / 357 / 357 MPa | 391 | 0.78 | simulated, two densities | same |
| Pocket, today's knob, at the cable's real pull | 368 MPa | 391 | 0.80 | scaled by 0.945 | README 10, 9 |
| Hole's wall and edges, both knobs | 216 / 212 MPa | 391 | 0.47 | simulated, one density | hole_big, hole_small |
| Hole's top edge, 6.6 kN / friction 0.10, today's knob | 235 (single nodes to 361) | 391 | 0.51 | simulated, element means on four meshes 217 to 225 | edge_small, edge_small_fine, tip_hole_lo_c, _lo_fine_c |
| Knob: bore / anywhere, same case | 225 / 242 MPa | 391 | 0.49 / 0.53 | simulated | edge_small |
| Knob anywhere, whole arm, largest / today's | 175 / 280 MPa | 391 | 0.61 | simulated, one density | hole_big, hole_small |
| Knob's bore, largest knob, 6.9 kN / 0.10 | 241 MPa (358 on the coarse mesh) | 391 | 0.52 | simulated, one density, arm's end alone; 175 on the whole arm | edge_big |
| Screw core | 772 / 767 MPa | 1080 | 0.71 | simulated, one density | hole_big, hole_small |
| Straight slot, rear end held: face under the foot (dropped) | 1031 MPa | 391 | 2.2 | simulated, one density | rear_holds |
| Stop piece as high as the arm: same face (dropped) | 436 MPa | 391 | 0.95 | simulated, one density, arm's end alone | tip_flush_lo |
| Take-up, floor Ø15.0 / 15.8 / 16.6 / 17.4 | 0 / 0.89 / 1.82 / 2.79 mm | 2.7 needed | - | computed, cord radii assumed | `docs/strings/knob_size.json` |
| Pull per leg of the eye, smallest / largest knob | 0.548 / 0.590 | 0.591 (old Ø12 knob) | - | computed | same |
| Room round the largest knob and eye, whole cycle | 13.1 mm (today's 13.9) | - | - | simulated, 1 sample in 6 | `docs/cad/MOUNT-TAKEUP/room_knob.json` |
| Places after the save: knob group / the rest / needles' distance to their axis | 0.0094 / 0.00001 / 0.00001 mm | 0.01 / 0.001 / 0.001 | - | measured in CAD | `docs/cad/MOUNT-TAKEUP/places.json` |
| Knob centre to cam eye, saved CAD | 165.22 to 165.25 mm | sheet within 0.1 | - | measured in CAD, cord radii assumed | `docs/strings/cable_length.json` |
| Tensioner mass | 74.7 -> 81.6 g | - | - | measured in CAD | CHANGE_LOG |

## Decisions
- 2026-12-25 Decided: straight slot alone dropped; why: it needs friction in a normal shot and marks the arm in a dry fire.
- 2026-12-25 Decided: loose piece dropped; why: 0.05 low it leaves 620 MPa under the foot; at exactly the arm's height still 436, u 0.95.
- 2026-12-25 Decided: hole at today's knob place, not centred on the middle size; why: every size with its own cable gives the same path, and the shortest good cable suits the smallest knob.
- 2026-12-25 Decided: he measures the bedded cables, then mills one pair of knobs to them, steps of 0.4 on the diameter, rounded to the long side; a second pair when they grow.
- 2026-12-25 Decided: knob eye closed at 22, serving 76 long; why: the legs open no more than on the old Ø12 knob.
- 2026-12-26 Decided: the knob sizes are configurations of his CableKnob (Default = Ø15.0, `Floor_15.4` to `Floor_17.4`); why: he opens the size his cable needs, and no assembly changes.
- 2026-12-26 Decided: the hole's top edge is judged on the stress along the edge (235 MPa), not on single mid-side nodes (276, 281, 361, 414); why: the node 0.15 mm beside reads 235 and the element means agree within 4 % on four meshes.
- 2026-12-26 Decided: root's front edge gets one density with the hole; why: u 0.53.
- 2026-12-26 Decided: PX2.SLDASM is not saved; alternative: save it as first planned; why: the knob's mates are in A. Handles, so PX2 follows by itself, and each opening leaves the sear roller's free needles somewhere else (1.6 mm apart on an unedited copy), which a save would write into his file.
- 2026-12-26 Decided: the 0.001 mm limit on untouched parts stays for all but those nine needles, which are judged on their distance to the roller's axis and listed; why: the limit stopped the rehearsal on them (0.058 mm), and the unedited control moves them more.
- 2026-12-26 Decided: new knob screws after any dry fire is kept (Gabriel 12-22, said of the M6 that bent), though the new one reads u 0.71.

## Next steps
None for this task. For the coordinator:
1. `python -m tools.cad_sync cosmetic --task MOUNT-TAKEUP`, then `accept Tensioner CableKnob --by MOUNT-TAKEUP` with its record. Not run here: the resync reads all the pending edits (CAD-RESYNC-MOUNT).
2. **Rebuild his Excel order list (`docs/procurement/make_xlsx.py`) after both this branch and HOLDER-THREAD are merged.** Not run here: HOLDER-THREAD wrote it at 17:12 from its own branch, and mine would have dropped its change. A test build to scratch passes.
3. No French offer that states 300 HV was found for the M8 washer 24 x 2 (K23).
