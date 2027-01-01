# PLATE-TRIM-CAD change log, 2027-01-01

**Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2027-01-01_PLATE-TRIM-CAD_run2.zip` (zip test clean, 262 files, each SHA-256 equal to his CAD before the edit).
**Changed file:** `Components/SliderBody_MidPlate2.SLDPRT` only, eced2ae6... -> 48588a54...; the other 261 files are byte-identical, his `StopBlock98A` and `NutV2` among them.

## What changed in the plate
| Sketch | Before | After |
|---|---|---|
| `Sketch5`, now `Sketch_RearOutline` (makes `Boss-Extrude2`) | 4 lines to a corner at B (-320.05, -10) | same front, top and rear lines; low edge at z -2.5, then R37.85 along the handle's low curve, to the rear face at (-313.6, 5.0) |
| `Sketch8`, now `Sketch_M4Holes` (`M4 Clearance Hole1`) | 4 points, all "fixed" | empty hole at (-304.9, -0.2) gone; the three others in the same place (within 0.0001 mm), with dimensions |

Tree: 12 features before, the same 12 after; no cut and no feature added. The old corner stays in the sketch as a point (`OldCorner_X` 33, `Rear_A` 60), so the two straight faces lie exactly where they were.
Named sizes: `LowEdge_X` 2.5, `StepStart_Y` 30, `Step_A` 135, `StepRound_R` 1.5, `LowCurve_R` 37.85, `LowCurve_X` 32.45, `LowCurve_Y` 83.35, `RearTop_L` 70, `Rear_A` 60, `OldCorner_X` 33.
`inventory_diff`: one line, one R2.0 hole fewer (the empty hole), intended. `flat_mill_check` along the thickness: 0 FAIL.

**How:** `edit.py` (functions, run with sw_run_script), worked out on a copy, then once on his file. `gap.py`: outline against the handle's. `neighbours.json`: gaps to every neighbour.
`strength.py` / `.json`: FE. `picture.py`: the card. STEP files here are for checks only, not for machining.
