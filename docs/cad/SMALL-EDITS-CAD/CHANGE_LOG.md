# SMALL-EDITS-CAD change log, 2026-12-28

Backup, made before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-28_SMALL-EDITS-CAD_run2.zip`.
Rehearsed on a copy (`C:/PX2work/sw_jobs/SMALL-EDITS-CAD/copy`), then run on his files by `batch.py` + `run_edit.py`: open, edit, read back, 0 errors, save, close, next.
One line per script, with every dimension and mate before and after: `real_runs.jsonl`. Hashes: `data/cad_snapshots/2026-12-28_SMALL-EDITS-CAD.json`.

23 existing files changed, 2 new, the other 218 keep their SHA-256. `PX2.SLDASM` was not saved: it has no change of its own.

## In the order they were saved

| Change | Script | Files | Volume mm3, old -> new | What changed |
|---|---|---|---|---|
| LEVER-RING | `midarm_edit.py` | PlateMidarmV2, _M | 7775.0 -> 7774.4; 7575.7 -> 7572.3 | screw hole moved away from the trigger pocket; R0.5 round on the crank hole |
| | `arms_edit.py` | PlateArm, PlateArm_ M | 15420.0 -> 15459.1; 15199.7 -> 15265.0 | ring R3.5 x 0.95 at the crank, blind bore with a 1.5 punch hole, leftover recess gone (Cut-Extrude4 with its Sketch8) |
| | `pin_edit.py` | 3x27 Dowel (name kept) | 190.9 -> 169.6 | 24 long |
| | `asm_edit.py` | A. Arm | | pin in the middle (mate CrankPin_Middle instead of Coincident18), three concentric mates back on the new bores |
| | `outplate_edit.py` | SliderBody_OutPlateV2, mirror | 7867.5 -> 7881.6 | leftover circle out of Sketch7 |
| LEVER-MAGNET | `plate_edit.py` | SliderBody_MidPlateV2, mirror | 12641.7 -> 12631.1 | pocket for the strip, 2.1 high, in Sketch_LugPockets |
| | `bar_edit.py` | ArmSpacer | 1096.8 -> 1114.9 | magnet pocket 2.8 -> 2.2 deep |
| | `new_parts.py` | MagnetStrip, Magnet 6x2 N52 | new | |
| | `asm_edit.py` | A. Slider, A. Arm | | strip and upper magnet on plane mates; lower magnet in the bar |
| SMALL-PARTS | `trigger_pin_edit.py` | TriggerLeft, TriggerRight | 3395.0 -> 3394.8; 3284.3 -> 3284.1 | release block's pin holes 1.0 -> 1.1 |
| | `bush_edit.py` | EccentricBush | 102.2 -> 108.0 | one slot 1.2 x 0.8 |
| | `arm_edit.py` | BoltHoldArm | 636.6 -> 624.7 | no screw hole, tail 5 -> 3 |
| | `bracket_edit.py` | BoltHoldBracket | 1222.9 -> 1307.4 | tongue 6 x 6 with an M3 hole |
| | `sear_edit.py` | Sear | 959.2 -> 963.2 | two pads 0.3 at the roller, pocket R3.8 -> 4.05 |
| | `asm_edit.py` | A. Slider, A. Handles | | two M2 washers, M2x4 set screw and 2x10 pin out; M3x8 stop screw in |
| FRONT-SAFE | `cushion_edit.py` | LimbCushion | 1486.9 -> 1580.1 | screw hole closed, printed stud |
| | `asm_edit.py` | A. Riser | | four M3x8 out, cushions centred by the stud (Concentric14 is now Concentric_Stud_Holder) |
| | `cam_dot_edit.py` | LeftCam, mirror | 6899.5 -> 6892.6 | dot 4.0 x 0.6 on the string side |
| | `stud_redraw.py` | LimbCushion, A. Riser | same | stud's sketch drawn again with its sizes on lines; mate given back; nothing moved |

Left out on purpose: `cap_edit.py`, `cap_clamp_edit.py` (wait for CAP-SCREWS); the M3x6 for the bracket's countersunk screws (proposed, never scripted).

## What the scripts got wrong, found on the copy and corrected before his files
- `arms_edit.py`: a converted copy of the crank circle can't become construction, it is deleted; his unused Sketch5 keeps its circle on two dimensions of its own.
- `pin_edit.py`: the trimming outline was too short for the new end. `LEVER-RING/asm_edit.py`: the pin could turn end for end, now checked after each mate.
- `trigger_pin_edit.py`: the hole's size sits in two configurations. `arm_edit.py`: deleting a cut leaves its sketch behind.
- `sear_edit.py`: 12 and 9 round edges today, not 13 and 10; the pocket's outline is converted edge by edge.
- `SMALL-PARTS/asm_edit.py`: two mates of the outgoing parts are in error on opening. `FRONT-SAFE/asm_edit.py`: a cushion's centring mate hung on the screw hole.

## SolidWorks
- The process that ran the rehearsal hung closing PX2 (read-only, a sub-assembly's configuration changed in memory, triangles read, closed without saving). No dialog. No file touched, hashes checked. The coordinator restarted it.
