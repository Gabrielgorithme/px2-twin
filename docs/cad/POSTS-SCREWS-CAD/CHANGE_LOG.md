# POSTS-SCREWS-CAD change log, 2026-12-29

Backup, made before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-28_OTHER-EDGES-CAD_run2_round2.zip` (tested; its 209 CAD files equal his before the edit).
Rehearsed on a copy (`C:/PX2work/cad_scratch/posts_screws/PX2`), then run on his files by `batch.py` + `run_edit.py`: open, edit, read back, 0 errors, save, close, next.
Every size, mate and place before and after: `real_runs.jsonl`. Hashes: `data/cad_snapshots/2026-12-29_POSTS-SCREWS-CAD.json`. STEPs of the saved parts: `step/`.
26 files changed, 2 new, 185 keep their SHA-256, `NutV2` and the cams among them. No file deleted, renamed or moved.

## In the order they were saved
| Change | Script | Files | Volume mm3, old -> new | What is different |
|---|---|---|---|---|
| Pin holes in the posts | `posts_edit.py` holes | CylLimbRetainerStock; Top and Bottom follow | 5187.4 -> 5055.4 | two 5.03 holes, 15.0 apart, one sketch |
| Pin holes in the riser | `riser_edit.py` holes | RiserStock; Left and Right follow | 34015.7 -> 33860.0 | two 5H7 per post |
| Pin | `pin_part.py` | new `5x13.5 Dowel` | 264.0 | |
| Posts on pins | `riser_asm_edit.py` mates, hardware | A. Riser | 58 -> 49 parts | 4 pins in; 6 M3x16, 3 nuts, 3 washers and the spare post out |
| Riser under the post | `riser_edit.py` shape, front | RiserStock, Left, Right | -> 34400.6 | M3 holes out, big hole 10 -> 6, flat side for the post, front M4 hole 6.0 deep, two edges 0.6 |
| Front limb holder | `holder_edit.py` | FrontLimbHolder, LimbCushion, A. Riser | 2340.0 -> 2816.0; 1580.1 -> 2128.9 | 4 -> 6 mm plate, 7075, R0.5; cushion 2.3 taller; four M4x10 |
| Cushion's base edge | `holder_edit.py` cushion_edge | LimbCushion, A. Riser | -> 2127.6 | R0.6 on one edge, else it stands on the holder's new round (found on the copy) |
| Post's shape | `posts_edit.py` shape | the post stock, Top, Bottom | -> 7243.7; Top 6341.7, Bottom 6771.3 | step and M3 holes out, thicker back, round foot, flat edge |
| Lower front pin | `front_pin_edit.py` | SliderBody_SlotMaster, its 6 parts, A. Slider | +1.9 to +6.8 each | hole 3.1 -> 3.0, a 3 x 24 pin instead of M3 x 25 and nut |
| Short screw | `screws_part.py` | new `M3x6 Countersunk` | 47.1 | copy of his M3x8 Countersunk, one length changed |
| Bracket | `bracket_edit.py` | BoltHoldBracket, Tensioner, A. Handles | 1307.4 -> 1453.1; 28507.9 -> 28532.9 | ear along the whole side, two countersunk screws instead of three, hinge hole 2.5 |
| Spring | `spring_edit.py` | BoltHoldSpring | 32.51 -> 32.43 | its leg starts 0.3 further out, clear of the thicker screw (0.15) |
| Hinge | `hinge_edit.py` | BoltHoldArm, A. Handles | 624.7 -> 612.9 | hole 2.0 -> 3.0, M3x10 instead of M2x10 |
| Middle arm | `midarm_edit.py`, `neck_edge.py` | PlateMidarmV2, _M, A. Arm | 7570.5 -> 7923.6; 7368.4 -> 7837.2 | front screw and its recess out, neck 0.5 thicker, R0.25 on the edge at (-38.8, 7.9, 0) |
| Opening in place | `settle.py`, `cam_pose.py` | A. Slider, PX2 | | rebuilt and saved |

## Trees, old -> new (all other features stay)
| Part | Gone | New |
|---|---|---|
| CylLimbRetainerStock | Fillet1, Sketch3, Cut-Extrude1, Cut-Extrude2, CirPattern1 | FootRound (CrownEndBreak made again before the pin holes), Sketch_PinHoles, Cut-PinHoles, Sketch_FlatEdge, Cut-FlatEdge, FlatEdgeCorners, PinHoleFloor, PinHoleMouth |
| RiserStock | Sketch8, Cut-Extrude3 (the M3 holes) | Sketch_PocketFlat, Boss-PocketFlat, Sketch_PostPins, Cut-PostPins, Chamfer_PostPins, Chamfer_HolderEdges |
| FrontLimbHolder / LimbCushion | - | Fillet_InnerCorners / Fillet_BaseEdge |
| BoltHoldBracket | Chamfer-CSK, Fillet-BaseCorners | Corner_Rear, Ear_Step, Sketch_Csk, Cut-Csk |
| PlateMidarmV2 | - | NeckEdgeBreak |
| Tensioner, BoltHoldArm, PlateMidarmV2_M | - | - (sizes and sketches only) |

**Why the riser's flat is a new feature** (`Boss-PocketFlat`, own fully defined sketch, decided by the coordinator): the wall belongs to his `Sketch2`, a 30-segment outline that is not fully defined and that the web hangs on.

## What the scripts got wrong, found on the copy and corrected before his files
- Riser: shrinking the big hole in `Sketch2` turned the whole front outline by 2 mm (614 mm3 lost). It is now done in `Sketch5`, where the hole is cut.
- Post: the foot round had to come before the pin holes in the tree.
- Bracket: the live screws were -4 and -5, not -2 and -3 (two dead copies, now out). The countersinks are a real cone cut: the old edge chamfer left 0.63 mm3 at each hole where the head runs into the bend.
- Middle arm: the neck adds 321.6 mm3, not 290 as the study wrote. The outline is the study's (both arcs at its centres); 49.42 mm2 between old and new edge x 6.45 = 319.

## PX2's cams, and its second save
In Load, each cam hangs on an angle mate with two solutions, 85.5 degrees apart. The first save kept them; a second save, after `neck_edge.py`, left the left cam at the wrong one.
Repaired: his PX2.SLDASM from the backup, opened on the edited parts, saved once. Four changes of configuration before the save and four after: no cam moves. Save PX2 as rarely as possible, and check the cams after it.

## Whole bow (`px2_check.py`, `px2_compare.txt`; simulated, read from his files)
- 0 errors in Preload and Load, 231 -> 220 and 233 -> 222 parts, right side present. Only the front holders (2.0) and cushions (2.3) moved.
- No new clash. What is new is screws in their own threads. Two old touches (bracket's screws on the inner plates, 0.19 and 0.22 mm3) are gone.
- `A. Slider-1` still says "needs a rebuild" when PX2 is first opened, as before this task.
- The clash check ran before `neck_edge.py`, which only takes 0.19 mm3 off each middle arm half, and before the last PX2 save; places and errors were read again after both.
- Folded lever, middle arm to the outer arm plate: **1.02 mm** (1.53 before, limit 0.4), over 255 poses. No overlap over the lever's whole swing (`swing.json`).
- New holder at rest: 5.62 to the limb, 6.00 to the posts, 13.0 to the M5. Cushion: 4.15 to the post, 3.4 to the riser. At full draw the limb goes at most 0.23 further into the cushion (FEWER-SCREWS: 0.87 -> 1.10), so the same parts stay clear; the clash check in Load finds none.

## Drawing lines
- **Middle arm, both halves:** edge at (-38.8, 7.9, 0) broken 0.2 to 0.3 (drawn R0.25).
- **Bracket:** bend first, then drill and countersink the two holes in line; ear hole 2.5, tapped M3.
- **Front limb holder:** 7075-T6, 6 mm plate, middle 4.5, arms 2.7, inside corners R0.5. **Don't cut before one printed cushion has been pressed.**
- **Cushion:** the base edge's R0.6 may be a 0.6 bevel, whichever prints better.
- **Riser:** front M4 holes 6.0 deep, full thread to 5.5 at least; two long edges under the holder broken 0.6; pin holes 5H7 and M5 holes 6H7 with 0.3 x 45.
- **Post:** pin holes 5.03 (5.02 to 5.035), 4.6 deep (+0 / -0.05), flat floor with R0.5, mouth 0.3 x 45.

## Sketch quality, edit tests, patches: `TABLES.md`
- All my new sketches are fully defined, "editable yes, agent standard yes". The "no" rows are his own sketches, where only sizes changed or a line was replaced.
- Every edit test rebuilt with 0 errors and came back. The tool says "not ok" on six: `Pin_Apart` and `Pin_S` move holes, so the volume can't change; the riser's and middle arm's rows name his `Sketch2`, `Sketch4`, `Sketch3`, `Sketch11`, under-defined before this task too.
- `patch_audit` "yes" rows of mine: `Cut-PostPins` and `Chamfer_PostPins`. They are real operations, two reamed holes through the pocket's floor and their mouths. The others are older.
