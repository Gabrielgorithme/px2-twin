# A. Riser: the mirrored right-hand parts are drawn again (2026-12-27)

## Cause
HOLDER-CAD's `right_holder()` (docs/cad/HOLDER-CAD/asm_edit.py, saved 26 December 09:57) took two parts out of `MirrorComponent2` with `AccessSelections` and `ModifyDefinition`, and never called `ReleaseSelectionAccess()`. SolidWorks hides mirrored instances while their selections are open; without the release they stay undrawn, also after save and reopen. Visible, IsHidden, boxes, places and errors all looked right. Reproduced on the 17 December file; with the release the parts stay drawn.

## What did not cure today's file
Rebuilds, hide/show, SetVisibility, ShowComponent, display states and modes, configuration switches, suppressing the instances or mirrors, a restart, modify + release on one mirror or both, with 22 or 20 seeds.

## Fix
Rebuilt from the last version that draws (17 December 23:02, f8f758b033) by repeating HOLDER-CAD's and HOLDER-PINHOLE's assembly edits, in this order:
1. `MirrorComponent2` without RearLimbHolder-1 and M4x8-5 (22 to 20 seeds), then the release.
2. `LocalLPattern2`: 2 instances at 23 mm (was 3 at 11.5 mm).
3. `10x12 Dowel-1`, `10x12 Dowel-2` and `RearLimbHolder-3` added at their places of today, with the same 7 mates: `HolderDowel1/2_InHole`, `HolderDowel1/2_OutOfFace` (0.5 mm), `RightHolder_OnRiser`, `RightHolder_Hole1`, `RightHolder_Hole2`, on in Load and Preload.
Saved with Load active. Scripts: `rebuild.py` (edits), `mchk.py` and `px2chk.py` (checks), `h.py` (helpers). The mates were switched on in Load by a separate call after `rebuild.py`.

## Files
| File | Before | After |
|---|---|---|
| Assemblies/A. Riser.SLDASM | 4a0a234190f0e16d | 2c5d76e7eddb3c54 |
| Assemblies/PX2.SLDASM | cfdfa246a8953342 | unchanged, not saved |

Backup of both: `_backups/PX2_backup_2026-12-27_RISER-MIRROR-FIX.zip`, read back and equal to the originals. No part file was saved.

## Checks
| Check | Result |
|---|---|
| A. Riser, Load and Preload, against the file of this morning | 62 parts, none moved (limit 0.001 mm); same 86 features, parts, configurations, properties, equations, mass |
| Mates | 53, same names, types, parts, distances and on/off; 0 errors |
| Drawn, saved copy reopened, Load and Preload | both sides; 48 parts visible in the view, 31 before. The final save (7 mates also on in Load), reopened: Load looked at again, both sides; Preload seen in PX2 |
| PX2, Load and Preload, handle Down and Folded | 292 parts, 31 mates, 0 errors. Load: nothing moved. Preload: the right cam group (28 parts) by at most 0.0008 mm |
| PX2 drawn in a window | Preload with the handle Down and Folded, and Load (looked at again by the coordinator after the crash, 117 parts drawn): both sides |
| Links of other parts into A. Riser (in-context references) | counted, their state not compared; 0 rebuild errors |

## Crashes
Six, 23:02 to 23:49, in the skill's `references/crashes.md`. Windows logged no module. The last one left `~$` lock files in the OneDrive PX2 folders.
