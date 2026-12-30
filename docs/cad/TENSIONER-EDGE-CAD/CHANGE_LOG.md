# TENSIONER-EDGE-CAD change log: the Tensioner's hidden low rear edge, one smooth broken edge (2026-12-30)

Backup before the edit, made fresh: `OneDrive/PX2/_backups/PX2_backup_2026-12-30_TENSIONER-EDGE-CAD_run2.zip` (264 files, tested, each equal to the CAD before the edit; it includes the riser edit of the same morning).
Rehearsed twice on fresh copies with equal results, then the same script, `edit.py`, once on the real file (`tools/cad_rehearse.py replay`: equal to the rehearsal). The rehearsals ran on the main PC, not on Winder.
One file changed, `Components/Tensioner.SLDPRT`. The 259 others compared keep their SHA-256; the 242 in the five part folders are in `hashes_before.txt`. No assembly saved.

| Where | Dimension | Old | New |
|---|---|---|---|
| `Sketch_CornerRib` | `Block_Z` | 10.55 | 9.55 |
| | `Slope_A` | 116.5 deg | 135 deg |
| | `Rib_R` | 4.0 | 5.5 |
| | `Rib_Y` | 6.65 | 6.0 |
| `Sketch_RibDirection` | `Climb_A` | 19.5 deg | 28 deg |
| `Boss_CornerRib` | `Rib_L` | 14.0 | 10.5 |
| `Fillet_RibValley`, new | `Valley_R` | - | 3.0 |
| `Chamfer_LowRear`, new | `LowEdge_W` x `LowEdge_A` | - | 1.3 x 45 deg |

Volume 28532.888 -> 28526.920 mm3, mass 80.18 -> 80.16 g. Lengths in mm.

- **The rib** starts further in under the middle, falls steeper to the arm and climbs steeper forward. It no longer leaves the 0.2 mm ledge at the corner's wall. Corrected in its own sketches.
- **The two new features** are separate machining passes, not patches: the hollow round a ball end mill leaves, and the edge break. With the ledge or the sharp hollow there, SolidWorks refuses the break.
- **Both hands** follow through `Mirror1`: solid against its own mirror image, 0.0024 mm3 left over (one seam point a side).

## What the eye sees
From above: identical, every edge above the lower 4.5 mm band unchanged (129 of 129), same outer box. `Chamfer_Slot` identical; `Chamfer1` has the same area, its hidden end by the corner sits 0.02 mm further on. From low and at an angle the foot of the corner's wall looks slightly different. Picture: `docs/cards/TENSIONER-EDGE-CAD_done.png`.

## Machining (read from the shape, no toolpath made)
In the existing set-up from below, none added: hollow with the 3 mm ball, edge with the 4 mm 45 degree chamfer mill. The rib's front end leaves one new sharp inside corner a side in the CAD, 1.15 mm tall, at part (34.27, -7.17, +-13.95): the cutter leaves a small round there. It is the only new line in `flat_mill_check` (9 -> 11 FAIL; the 9 were there before).

## Can he edit it
`sketch_quality`, both sketches: editable yes, agent standard yes, no odd value without a reason. `patch_audit`: no row for the rib or the two new features (5 older rows are not this task's). `inventory_diff`: clean. `edit_test` on a copy, each changed and put back, shape came back each time, 0 errors:

| Dimension | Value -> tried | Volume change, mm3 |
|---|---|---|
| `Valley_R` | 3.0 -> 2.8 | -0.03 |
| `LowEdge_W` | 1.3 -> 1.1 | +4.33 |
| `Slope_A` | 135 -> 134 | -2.40 |
| `Rib_L` | 10.5 -> 10.3 | -0.08 |

`Rib_L` x sin(`Climb_A`) must stay under 5, or the rib comes out of the plate's top.

## Checks on his saved file (opened read-only)
- Dimensions, volume and mass as above, 0 errors, no under-defined sketch, the same solid as the rehearsed one (volume, area, every corner point).
- `PX2` in Load and Preload, handle down and folded: 0 errors, the same parts resolved (220 and 218), the Tensioner where it was, every file from the CAD folder. Not saved.
- Gaps equal to the rehearsal's (`gaps_saved.json`).

## Undo
Put `Components/Tensioner.SLDPRT` back from the backup zip. Or delete `Chamfer_LowRear` and `Fillet_RibValley`, then set the six dimensions back to the old column.

## Files here
`edit.py` (the edit, byte for byte as run), `readback.json`, `gaps.py`/`gaps_saved.json`, `ring.py` (dry fire), `shotcount.py` (normal shot), `joint.py` (contact), `fe.json` (their results), `Tensioner_drawn.step`, `record.py`, `hashes_before.txt`. The three solve scripts are as run except the paths, now relative; they were not run again from here.
