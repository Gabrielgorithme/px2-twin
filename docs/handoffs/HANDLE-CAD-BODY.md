# HANDLE-CAD-BODY: the bow body is in his CAD in its folding-handle shape

## Result (session 1, 2026-12-27)
Status: ready.
HandleStock (master of both halves), HandleLeft, HandleRight and HandleMiddle are rebuilt in his CAD: halves end at z -3, HandleMiddle at z 0 with the tongue in its own outline, cheek pockets in, the three cross M4 gone with hole, seat and nut room. HandleMiddle is 7075-T6. 0 rebuild errors in the four parts, 1 body each, nothing suppressed.
- **Against the solve:** inside faces, tongue, screw holes and seats within 0.05 mm; the joint too on 99.3 % or more (0.23 at one edge). Elsewhere 0.2 mm holds on 96.5-98.6 %; the larger patches are listed below, one of them (arm root, 0.3-0.5 mm) a real difference.
- **Volume rule (0.5 %) not met as written:** right +0.78 %, middle -0.52 %. The patches below explain both: without the plugged bore the middle agrees within 0.03 %; on the right they add up to about 110 of the 113 mm3 (estimate).
- **Against the backup:** the only metal outside the old parts is the filled hole and seat of a screw that goes (31 mm3 right, 106 mm3 middle), so no new clash is possible.
- **Assemblies:** nothing moved but one M4x30 that took a hole that stays; in Load the arm sits 0.003 mm off (solver). A. Handles keeps 5 errors, all at the old swivel handle.
- **Weak point:** the arm's R6.1 round fails if the blank's outline or thickness changes by about 0.5 mm (CHANGE_LOG, last table).
- Step 7 done: HandleLinkLong `Right` has 7075-T6 (3.37 -> 9.48 g).

Check first: `docs/cad/HANDLE-CAD-BODY/CHANGE_LOG.md` (old feature by old feature, sketch tables, edit tests), `data/cad_snapshots/2026-12-27_HANDLE-CAD-BODY.json`.

## Numbers
| Quantity | Value | Limit / target | Margin | Label | Source |
|---|---|---|---|---|---|
| HandleLeft volume, CAD / solve | 15 521 / 15 534 mm3 | 0.5 % | -0.08 % | simulated (CAD) | snapshot json; `result_clean/solids` |
| HandleRight | 14 623 / 14 510 mm3 | 0.5 % | **+0.78 %** | simulated (CAD) | same |
| HandleMiddle | 18 234 / 18 330 mm3 | 0.5 % | **-0.52 %** | simulated (CAD) | same |
| New surface within 0.05 / 0.2 mm of the solve | left 86.8 / 98.4 %, right 88.0 / 96.5 %, middle 98.3 / 98.6 % | 0.05 at joint, tongue, seats; 0.2 elsewhere | see patches | simulated (30 000 points) | `compare_all.py` |
| Joint, inside faces, tongue, screw holes and seats | 99.3-100 % within 0.05 mm; worst 0.23 at the right joint's outer edge, (-261.6, -23.0) | 0.05 mm | met but for that edge | simulated (60 000 points) | `compare_zones.py` |
| New surface within 0.001 mm of the backup | left 69 %, right 70 %, middle 79 % | faces that stay | rest = new faces | simulated | same |
| Mass left / right / middle | 169.0 -> 41.9 / 163.5 -> 39.5 / 94.2 -> 51.2 g | - | - | simulated (CAD) | snapshot json |
| Components moved, Preload | 0 over 0.001 mm (M4x30-1 aside) | 0.001 mm | - | simulated (CAD) | `px2_check.py` |
| Components moved, Load | A. Arm 0.0028 mm | 0.001 mm | over by 0.002 | simulated (CAD) | `px2_check.py` |

**The patches over 0.2 mm**
| Where | Size | Why |
|---|---|---|
| Right, (-303, -13, 2) | up to 1.5 mm, 30 mm3 | the solve left the seat of the cross M4 that goes; the CAD has it filled, as the spec asks |
| Halves, round the cheek pocket's outer edge | 0.7 mm, about 60 mm3 on the right | the ball groove round the cheek: not drawn, as in `cheek.py` |
| Right, outer face | 0.1 mm, about 20 mm3 | the CAD's mirror plane is y -0.05, the solve's face stands at -23.5 instead of -23.6 |
| Halves, nose against the lever room (x -256..-244, y about 18.7) | up to 1.75 mm | knife-thin ridges of the solve's mesh |
| Halves, underside at the arm's root (x -250..-244) | 0.3-0.5 mm | the solve's shape differs there; the CAD follows the pocket and nose sketches |
| Middle, (-291, 0, 5) and riser hole at x -285 | 99 mm3 | the solve's fuse plugged the bow piece's bore; the CAD keeps the bore |

**Errors left, all for HANDLE-CAD-ASM:** in A. Handles, `HandleSwivel-1` (its Sketch4 lost a reference), `Coincident152`, `Coincident159`, `Coincident160`, `Concentric30` (the swivel and its M4x30-6). PX2 shows one line for A. Handles; its `A. Slider-1` line on opening was there before. No other error, in Preload or Load.

**Edit tests (on copies, all came back):** passed: Tip_X 10.2 -> 10.7, Floor_X 9.5 -> 9.0, Plate_T 14.9 -> 15.4, Hook_T 5 -> 5.5, Low_Z 13.15 -> 13.4. **Failed:** Body_H 26 -> 27, Flat_T 13 -> 12.5 (R6.1 round). `patch_audit`: 0 patches in the left, right and middle parts; HandleStock has two lines marked "look" (the pocket's second depth and its corner).

## Decisions
- 12-27 Decided: HandleStock stays the master, both halves inherit; why: one place to edit. Its Sketch16 stays, pinned, for the swivel until HANDLE-CAD-ASM.
- 12-27 Decided: the 13 x 15 ellipse is two tangent arcs, R16.6 and R11.75 (0.045 mm off); why: real arcs only.
- 12-27 Decided: the rear flow has the body's own ten levels; `cheek.py`'s FLOW is 0.45-0.8 mm off at |y| 17. The cheek stands 0.5 proud and is taken down flush.
- 12-27 Decided: pocket step corner R1.5 (cutter); the cheek's sharp corner there needs the same.
- 12-27 Decided: the nut pocket's R0.5 and floor stay as they were; the halves stay 6061-T6 in the CAD: the spec names only HandleMiddle.
- 12-27 Decided: re-mate A. Handles and one PX2 mate; why: every face that went had a replacement. Mates are listed in the snapshot json.
- 12-27 Decided: PX2 was checked in Load on the saved file, without saving; switching to Load and back moves cam parts 0.12 mm, on the old file too.

## For the coordinator
`python -m tools.cad_sync accept HandleStock HandleLeft HandleRight HandleMiddle M4x30 --by HANDLE-CAD-BODY` after the next CAD read. Not run here.

SW crash: `FeatureFillet3`, variable fillet on HandleStock, called again and again with different `PointRadiusArray` lengths (42 values on the 6th call): SolidWorks gone. Use a small split-line mark to give the edge a corner point instead.
SW crash: Windows' commit full (45.9 of 47.8 GB, about 24 GB in Explorer's graphics memory, not this task): "critically low on memory", No answered twice, SolidWorks gone. `replay.py` checks the free commit first.
