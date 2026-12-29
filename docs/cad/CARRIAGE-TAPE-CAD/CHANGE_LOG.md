# CARRIAGE-TAPE-CAD change log: thicker carriage plates, tape on the two outer plates (2026-12-29)

Six files changed, one added. Record with SHA-256 before and after: `data/cad_snapshots/2026-12-29_CARRIAGE-TAPE-CAD.json`.

| File | Dimension or feature | Old | New | Volume, mm3 |
|---|---|---|---|---|
| `PlateSliderV3` | `Lane_T@Boss-Extrude1` | 1.90 | **2.25** | 959.569 -> 1066.37 |
| | `LaneToMiddle@Plane2` (carries the inner face only) | 8.10 | **7.85** | |
| `PlateSliderV3_M` (mirror, follows the left plate) | `LaneToHead_R`, feature now `Fillet_LaneToHead_R1.0` | 1.2 | **1.0** | 915.382 (12-22 log, not re-read) -> 1021.164 |
| `SliderSpacer` | `Spacer_W@Boss-Extrude1` | 7.80 | **8.00** | 177.654 -> 182.209 |
| `IgliCoating` (file name kept, others point to it) | `Tape_T`, `Tape_T_Front` | 0.50 | **0.30** | 1195.18 -> 675.92 |
| | slots | the plate's own | **0.5 wider all round** (`TapeSlots`: `Slot_Room_Rear`, `Slot_Room_Front`) | |
| | material | iglidur W300 | PTFE glass-cloth tape (2000 kg/m3, assumed) | |
| `A. Slider` | `Distance2` (tape's place) | 0.5 | 0.4 | |
| | inner two sheets, `IgliCoating-5`, `-7` | in | out, with their 6 mates (152 -> 146) | |
| `PX2` | `IgliCoating-6` | hidden | shown, both configurations | |
| new `Materials/PX2 Tape.sldmat` | his `PX2 Materials.sldmat` is untouched | - | - | |

- **Gone from `IgliCoating`:** `Cut-MidPocket`, `Cut-SlotsMidOnly`, `Cut-LinerRelief`, `Cut-Slots`, `Fillet1`, `Fillet3`. The first three were only for the inner plates; the loose front chip went with them (2 bodies -> 1). His already suppressed `Cut-NutPinHole` and `IgliCoating-2/-3/-4` stay as they were.
- **Method:** worked out on a full copy, then the same scripts on his files: `plates.py`, `tape.py`, `slider_asm.py`, `px2_save.py`. Saved one by one.
- **Checks after the save:** `part_check` clean on the 4 parts. `A. Slider` had 2 warnings before, none now. PX2: 0 errors in Load and Preload, closed and reopened; both cams 0.0 mm and 0.0 deg from before; only the carriage group and the tape moved. The other 208 CAD files have the same SHA-256, `NutV2` among them.
- **Backup:** `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-29_CARRIAGE-TAPE-CAD_run2.zip`. 212 files match the before hashes; the two files of `Materials/` are not in it (neither was changed).
- **Not run:** `flat_mill_check`. The plates' only changes are one face depth and one floor round.

## The spacer's screw stays as it is (M2.5 x 16, 12.9, 0.57 N·m oiled)
From `docs/carriage_friction/TWIST_CHECK.md` (simulated there, for a 2.40 lane; not re-solved here). The top edge of the spacer's face lifts a little: harmless. At 1.3 times the load it lifts 5 µm, the screw gains 34 N (3 %) and the room inside is unchanged at 0.11. An M3 head doesn't fit the band.

## Can he edit it
`sketch_quality`, the only sketch made here:

| Sketch | Editable | Agent standard | Defined |
|---|---|---|---|
| `TapeSlots` (IgliCoating) | yes | yes | fully |

His older sketches in that file (`Sketch1`, `LinerRear`, `NutPinHoleSketch`) don't meet the standard; not touched.

`edit_test`: changed, rebuilt, put back, on the copy. 0 new errors each time, and the volume came back.

| Dimension | Value -> tried | Volume -> at the tried value, mm3 |
|---|---|---|
| `Lane_T` | 2.25 -> 2.20 | 1066.37 -> 1051.11 |
| `LaneToHead_R` | 1.0 -> 0.9 | 1021.16 -> 1020.89 |
| `Spacer_W` | 8.00 -> 7.90 | 182.21 -> 179.93 |
| `Slot_Room_Rear` | 0.5 -> 0.6 | 675.92 -> 665.63 |
| `Slot_Room_Front` | 0.5 -> 0.4 | 675.92 -> 687.33 |
| `Tape_T` | 0.30 -> 0.25 | 675.92 -> 582.73 |

`patch_audit`: no row is from this task. `SliderSpacer` and `PlateSliderV3_M`: none. `PlateSliderV3`: `Cut-Extrude3` "yes", the CAR-W features and `Chamfer1` "look", all older. `IgliCoating`: `Boss-FrontOutline`, `Cut-Extrude1`, `Fillet2` "yes", all older.

## Files here
`gaps.py`/`gaps_copy.json` (gaps in 40 poses), `cord.py`/`cord.json` (string to post), `lever_room.py`/`lever_room.json`, `fe_final.py`/`fe_final.json` (solves), `places_load.json`, `record.py`, `picture.py`. `cord.py` and `lever_room.py` need `scratch/fe_final_R.step` and `_L.step`, which `fe_final.to_b` makes again from the STEP files here.
