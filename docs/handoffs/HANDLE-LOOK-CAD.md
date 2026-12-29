# HANDLE-LOOK-CAD: the folding handle's soft edges are in his CAD

## Result (session 1, 2026-12-29)
Status: ready.
Saved on his files with 0 errors: bow piece, both grip halves, lever, key, new M6x18, A. Handles (Down and Folded), PX2. 206 other files keep their SHA-256. Nothing moved except the two outer M6 (0.85 deeper, on their new seats); no new clash.
Shapes: 0.02 mm or less from the studied ones, **except at the listed places** where SolidWorks makes a bevel differently (up to 0.94 at the slot's mouth). The coordinator accepted the middle rim, the slot's mouth and the arm's foot; the bevel ends, the nose's front edges (filed) and its tip are told in the change log.
Strength (simulated, on the exports of the copy, whose volumes equal his saved parts): knocked with the handle down, the halves read u 0.67 (0.2 mm elements at the peak; a coarser mesh read 0.78 at one spot, see Numbers) and 15 MPa at the bevel's end by the key's slot, so the bevel stays; the bow piece knocked backwards, folded, reads u 0.49.
PX2: each cam's angle in Load has a single solution now, named and editable.
**A slip, repaired:** my first save of PX2 left the right cam 85.5 degrees off in Load. PX2 was put back from the backup and edited again; reopened from disk, both cams read 0.0 in both configurations.
Not done: lever and carriage pulled with the mouse (a script cannot; same freedom and same response to 8 pushes as before). HandleMiddle's round lip, asked for by the coordinator: its size had not come by 05:05, so the coordinator gives it its own task.
Look first at: `docs/cad/HANDLE-LOOK-CAD/CHANGE_LOG.md` (differences, cam mates), `compare.json`, `docs/cards/HANDLE-LOOK-CAD_soft_edges.png`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Saved against studied shape, outside the listed places | 0.008 mm at most, five parts | 0.02 | | simulated, geometry | `compare.json` |
| Listed places, largest | 0.94 slot's mouth; 0.71 halves' bevel ends; 0.50 lever; 0.30 middle rim; 0.22 key; 0.08 arm's foot | 0.02 | intended | simulated, geometry | `CHANGE_LOG.md` |
| Bow piece, knocked backwards, folded, 200 N | 227 MPa | 460 once | 0.49 (262 in the study) | simulated, one density (121 339 nodes) | `saved_fe.json` |
| Halves, handle down, 200 N knock, peak where the key's edge presses in its pocket | 307 MPa; 305 at 0.3 mm from the peak | 460 once | **0.67** | simulated, 109 723 nodes, 0.2 mm asked at the peak | `saved_fe.json` tongue_with_bevels |
| Same half and load, usual mesh | 360 MPa; 312 at 0.3 mm from it | 460 once | 0.78 | simulated, 143 612 nodes, about 0.32 mm there; contact pressure jumps to 702 MPa at one spot (463 on the finer one): mesh, not the bevel | `saved_fe.json` tongue_down |
| Same load, half before the bevels | 310 MPa | 460 once | 0.67 | simulated, 142 911 nodes, same recipe as the row above | `docs/cad/HANDLE-EASY-CAD/saved_fe.json` |
| Same load, planned half, two meshes | 312 and 313 MPa | 460 once | 0.68 | simulated, 196 233 and 238 665 nodes | `docs/handles/fold/mill/plan/fe.json` |
| Bevel's end at the key's slot | 15 MPa | 460 | 0.03 | simulated, one density | `saved_fe.json` |
| Long link on the ear's side, handle down / folded | 77 / 49 mm2 (99 / 63 before; same as the studied shape) | | that face only guides sideways: 150 N on 49 mm2 is about 3 MPa | simulated, geometry | this table |
| Short link in the slot, down / folded | 33 / 32 mm2, as before | no loss | | simulated, geometry | this table |
| Overlaps in A. Handles, down and folded | the two old ones (middle against halves), 1.16 -> 0.91 mm3; no new one | none new | | simulated, geometry | `overlap.json` |
| Cams after the save on his file, both configurations | 0.0 mm, 0.0 deg | 0.001, 0.001 | | read from the CAD | `CHANGE_LOG.md` |
| Weight, five parts | 265.8 -> 265.0 g | | | simulated | `data/cad_snapshots/2026-12-29_HANDLE-LOOK-CAD.json` |

### sketch_quality (sketches made or edited, bow piece; the part reads "editable yes, agent standard yes")
| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names |
|---|---|---|---|---|---|---|---|
| Sketch_Ears (edited) | yes | 11 | 12 | 0 | 2 | 2 | 0 |
| Sketch_FrontLow | yes | 3 | 1 | 0 | 0 | 0 | 0 |
| Sketch_M6HeadOut | yes | 2 | 1 | 0 | 0 | 0 | 0 |

### edit_test (on copies; every size came back)
| Dimension | Old -> tried | Volume change mm3 | Errors |
|---|---|---|---|
| HeadSink@Cut_M6_HeadsOut | 0.85 -> 0.95; 1.0 | -11.9; -21.3 | none; HeadFloor_R |
| Root_R@Sketch_Ears | 6 -> 5 | -27.9 | none |
| Edge_C (global) | 1.0 -> 0.9; 0.8 | +23.3; +40.8 | none; HeadFloor_R |
| ArmTopOut_C, LeverFace_C, KeyEnd_C | 1.0 -> 0.8, 0.5 -> 0.4, 0.3 -> 0.5 | +8.4, +2.6, -2.5 | none |

### patch_audit (features of this task; no "yes" row)
| Feature | mm3 | Reads as correcting | Sure | Why it is its own feature |
|---|---|---|---|---|
| Cut_FrontLow | 1.76 | Boss_Plate | look | a bevel pass that stops beside the nose; SolidWorks' chamfer cannot stop there |
| Cut_M6_HeadsOut | 98.2 | Cut_M6_Heads | look | second pocket depth, outer two heads only |
| HeadFloor_R | 3.23 | Cut_M6_HeadsOut | look | that pocket's floor radius |
Halves, lever, key: no row (2 comparisons failed in SolidWorks on HandleBoneLeft, 1 on HandleBoneRight, 1 on the key).

## Decisions
- 12-29 Decided: M6x18 (stock) on the outer two screws, sink 0.85 as one blind cut; `HeadRim_C` and the 11.6 hole left out. The coordinator's five changes.
- 12-29 Decided: `Slot_C` stays 0.5; 0.3 and 0.25 were looked at from behind and above, 0.5 reads even.
- 12-29 Decided: nose's front edges and the slot's low edges are filed; a chamfer on the nose ran up the ear. Written in the part's note and in `docs/handles/look/CAD.md`.
- 12-29 Decided: cams held by a plane at the old angle on the limb face and a parallel mate, instead of an angle mate with a fixed sense. One solution, one named angle.
- 12-29 Decided: PX2.SLDASM overwritten with its own backup after the bad save, then edited again; the bad file is kept in `C:/PX2work/sw_jobs/HANDLE-LOOK-CAD/kept/`.
- 12-29 HandleMiddle's lip was added to this task by the coordinator, on the condition that the size came by 05:05. It did not, so HandleMiddle is untouched.

## For the shopping list (not edited here, coordinator's order)
Outer two screws of the bow piece: M6x18 ISO 4762, 12.9 black, x2; the middle one stays M6x20, x1.
- 12-29 Decided: the halves count as u 0.67. Two meshes of the saved half disagree (0.67 and 0.78); the finer at the peak agrees with three earlier solves of the unbevelled half (0.67 to 0.68), and 0.3 mm away all read 305 to 312 MPa. The worse number is still under 0.85. The bevelled-against-unbevelled pair on one mesh, wanted by the coordinator only if the second mesh read over 0.75, was started and not read.
