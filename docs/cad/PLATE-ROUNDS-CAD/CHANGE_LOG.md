# PLATE-ROUNDS-CAD change log (2026-12-22)

Authority: Gabriel's standing rule (12-19, 12-21: geometry margin is applied without asking), spec `run2/specs/PLATE-ROUNDS-CAD.md`.
Three files saved, no assembly saved.

| File | Change | Volume mm3, before -> after |
|---|---|---|
| `Components/PlateSliderV3_M` | `Fillet_LaneToHead_R1.2` on the three lane-to-head edges; `Fillet_RecessFloor_R0.3` on the floor of the D4.8 screw recess | 913.031 -> 915.382 |
| `Components/IgliCoating` | sketch `LinerRelief` + `Cut-LinerRelief`: slot R1.1, 1.55 mm between centres, parallel to the pocket's lower-front wall, placed from the pocket's R1.1 centre (0.556, 0.306 mm) | 1196.046 -> 1195.086 |
| `Fasteners/M2.5/M2.5x16` | `Chamfer_BearingEdge_dw4.18`, 0.16 x 45 deg: the drawn head had a sharp D4.5 under-edge, now drawn at the smallest bearing face ISO 4762 allows (dw min 4.18). A bought screw can be wider: see `docs/mfg/MACHINING_NOTES.md` | 114.490 -> 114.313 |

- The liner cut is a separate feature because the pocket sketch belongs to `SliderBody_SlotMaster`, which also cuts MidPlateV2 (must not
  change). The file is used for all four liners, so all four get the slot; only the inner right one needs it.
- 0 rebuild errors, every sketch fully defined, `inventory_diff` clean on all three.
- `flat_mill_check` (z), plate: the R1.2 round reads as 2 new FAILs ("not cuttable by a flat end mill"): expected, a ball end mill cuts it. The
  third FAIL (tooth root R1.0) and the R1.0 WARN were there before. Liner: no finding.
- **Read back** from disk after closing: same dimensions, volumes. Every other CAD file (227 of 230) equals the backup. PX2 opened
  read-only: 0 errors in Load and Preload, no component moved. The screw meets the plate with no overlap; its 7.56 mm3 in the left plate's tap
  hole is the thread drawn as a drill, as before.
- The solved shape and the saved one are the same: all 739 STEP points agree to 1e-13 mm.
- `cad_sync` guard on the three parts against the reference: **PASS** (`guard.json`). A full `cosmetic` run would still stop on
  TRIG-STOP-TRIM's two trigger halves, which wait for CAD-RESYNC-NEXT; it was not run.
- SolidWorks crashed once (04:54) on a scratch copy of the liner while adding an equal-radius relation; the watchdog restarted it. No file of
  his was open for editing. The script uses a parallel relation instead.
- **Not updated:** `OneDrive/PX2/STEP/IgliCoating.step` (12-15) is now older than the part; the spec allowed no other file. The new export is
  `IgliCoating_saved.step` here.
- **Backup:** `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_PLATE-ROUNDS-CAD_run2.zip`, equal to the CAD before the first save (230 files).

| SHA-256 (first 16) | Before | After |
|---|---|---|
| PlateSliderV3_M.SLDPRT | 2ea9d6a4c5b12004 | efde1ad9d2c9bcec |
| IgliCoating.SLDPRT | 0fd5b442e2b461a1 | e3873e6f7767f3e5 |
| M2.5x16.SLDPRT | f9e605f97f1144e4 | be1fa3ac8c756ee1 |
| PX2 / A. Slider / PlateSliderV3 / MirrorSliderBody_MidPlateV2 / NutV2 | 19747efdf4e53dab / bdefac7451b4e8c3 / d0f6faed293fe3a2 / 6011308b6fbed3aa / 9614f194cbad90b3 | same |

Scripts: `sw_edit_plate.py`, `sw_edit_liner.py`, `sw_edit_screw.py` (edits), `sw_sweep.py` (travel), `room_saved.py` (in-plane gaps), `recess_fe.py` (stress).
