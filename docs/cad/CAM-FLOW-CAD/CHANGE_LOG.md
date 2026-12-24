# CAM-FLOW-CAD: the smooth cams (shape t5) in his CAD since 2026-12-24

Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-24_CAM-FLOW-CAD_run2.zip`. Against it 6 of 122 parts and assemblies differ: `LeftCam`, `MirrorLeftCam`,
`SliderBody_MidPlate2`, `SliderBody_OutPlateV2`, `SliderBody_MidPlateV2`, `PX2.SLDASM`. Hashes and read-back: `data/cad_snapshots/2026-12-24_CAM-FLOW-CAD.json`.

## LeftCam (`edit.py`, rehearsed on a copy, replayed once), 19 features
| Feature | Sketch | What it draws |
|---|---|---|
| Boss_StringPlate | Sketch_StringPlate (his Sketch1) | string side in one outline: rim, neck, waist R100, cable post R8 |
| Boss_HubArm | Sketch_HubArm (his Sketch2) | hub and arm, R4 where they meet |
| Boss_CablePost, Boss_StringPost, Cut_PostHole | his own sketches | the two posts and the hole |
| Cut_Windows, Fillet_Windows_R1 | Sketch_Windows (his Sketch15) | four windows, the one by the dead end redrawn |
| Boss_NeckPlate | Sketch_NeckPlate | plate between hub and cable post |
| Boss_PostFoot, Cut_PostFoot | Sketch_PostFoot, Sketch_PostFootCurve | string post's foot, R8 dish with R1.5 |
| Fillet_WaistHub_R3, Fillet_Feet_R05, Fillet_HubFoot_R15 | | rounds |
| Cut_CableGroove, Cut_PostGroove, Cut_StringGroove | Path_*, Sketch_*_Cutter | his D6 cutter, 3.0 thick, R1.5 edge, swept as a solid along its centre path |

All patch features of 12-13 to 12-23 are gone. The solid sweep refuses a cutter with its shank, so the shank is left out and checked by `check.py` instead (0.15 mm of air at least).

## MirrorLeftCam
Rebuilt and saved; it follows LeftCam. 150 faces against 150, largest area difference 0.06 mm2.

## PX2.SLDASM (`px2_mates.py`)
Four angle mates held the straight flat of the string rim. The redrawn cam has that flat in the same place, but as a new face, so the first rebuild broke them (error 48).
They point at it again. In Load the new face put both cams on the wrong side of the limb, 85.5 deg off, **with no error shown**: `Angle1` is now 317.249 (was 42.751) and
`AngleRightCam` 42.751 (was 317.249), the same angle counted the other way round. Both cams then stand where they stood (2e-6), also after switching configurations.
Preload values unchanged. The right cam assembly settled up to 0.07 mm and 0.08 deg in its existing free play. Saving PX2 also stored the 0.1 mm the cam assemblies already moved on any
rebuild before this task.

## Slider plates (`plates.py`), same solids
- `Sketch_NutStopBoss` deleted in MidPlate2 and OutPlateV2: no feature used it, and A. Slider and PX2 show no mate error without it.
- The nut-stop bump is not driven from SlotMaster: MidPlate2 has no link to it, and in the other two it comes in after the sketch that draws the bump. The names say it instead:
  `Sketch1_NutStop_also_OutPlateV2_MidPlateV2`, `Sketch1_NutStop_also_MidPlate2_MidPlateV2`, `Sketch_NutStop_also_MidPlate2_OutPlateV2`, with NutStop_X, NutStop_Y in all three.

## Machining
`flat_mill_check` marks five rounds "not cuttable by a flat end mill": R0.5 and R1.5 feet (end mill corner radius or ball mill) and the R1.5 of the three grooves (his groove cutter's own edge).
