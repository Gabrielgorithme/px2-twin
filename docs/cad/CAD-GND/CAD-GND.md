# CAD-GND: ground PX2's frame at frame B in both configurations (2026-12-04)

Backup before any change: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-GND.zip` (184 SolidWorks files, `testzip()` None).
The previous backup listed 301 entries only because it also held `~$` lock files.
Only `Assemblies\PX2.SLDASM` was saved. No other SolidWorks file under OneDrive\PX2 is newer than the backup (checked).
Units: mm. Frame B = PX2 world in Load (CAD-00): the slider body plates' origin is at x_B −235.886735 and the NutV2 pivot is at (−185.98673, 16.0).

## 1. Cause

- **Nothing in PX2 was fixed except the string parts.** The frame was held only by:
  - `Coincident3`: A. Slider-1's origin point coincident with PX2's origin point. It is a point-to-point coincident, so it locks translation only, not rotation.
  - `Coincident4`: an A. Arm-1 plane on PX2's y = 0 plane.
- **The frame could still slide along x.** A. Slider is flexible in PX2. Inside it, the slider body plates (SliderBody_*, NutV2, trigger, BoltGuide) are located on A. Slider's planes in y and z only, not in x. Nothing in PX2 stopped the whole frame from sliding along x, and the frame could also turn about y.
- **Gabriel's drag moved the frame, not the strings.** The strings are fixed parts, so they stayed put while the frame and mechanism moved around them. When I started, the in-memory Load frame was 33.298 mm off B and the lever was re-posed. A copy of that dragged state is in `PX2_inmemory_before_reload.SLDASM`. It was discarded with `CloseAllDocuments(True)`: the saved file (18:41) had Load world = B exactly.
- **The Preload shift was not a design offset.** It was simply where this free x slide had settled in Preload. On disk, the Preload frame sat at x −467.610594 = B − 231.723860. CAD-STR read −231.72384.
- **The 1.7 µrad tilt is not a symptom.** A. Riser and A. Handles are tilted 1.737 µrad about y in Load relative to the body. That is solver tolerance inside the mate stack: about 0.5 µm at the riser end. It exists in the saved file and is kept.

## 2. What changed (PX2.SLDASM only)

| Config | Change |
|---|---|
| both | **New mate `FrameB_X`** (Distance, 235.88673450928 mm): `A. Slider-1/SliderBody_MidPlate2-1` Right Plane (its normal is world x) to PX2 `Front Plane` (normal world x, through the origin). It locks the frame's x slide and its rotation about y. With Coincident3 and Coincident4, the frame is fully defined: A. Slider-1, A. Handles-1 and A. Riser-1 read status 3 in both configs. SolidWorks added it suppressed in Preload, so it was unsuppressed there with `SetSuppression2(unsuppress, this configuration)`. |
| Preload | The whole frame and mechanism were moved by +231.723860 mm in x, a pure translation, onto the Load placement. That covers every top-level component except A. Slider-1, whose origin is already at the world origin, plus every child of A. Slider-1. Then `EditRebuild3` was run. |
| Preload | `PreloadPrimaryString_ext-1`, `PreloadCableP_ext-1` and `PreloadCableM_ext-1` stay **fixed**. Each is now at translation (+231.72386, 0, 0) instead of identity, so its pose relative to the frame is unchanged. Their geometry still carries CAD-STR's −231.72384 shift, and this placement cancels it. |
| Load | Nothing moved. The Load string parts stay fixed at identity: they were built in B. |
| – | No fix on A. Riser-1 in the end. I tried it first (section 5, decision 1). It was removed. |

Mates not touched: the slider path mates, `RearPin_TravelLimit`, the per-configuration limb mates (Coincident17/18, Concentric10/19, Parallel2, Angle1, AnglePreloadCam) and the handle and riser mates.

## 3. Relative-pose check (`relative_pose_check.json`)

- **Method.** The before snapshots are `before_disk_Load.json` and `before_disk_Preload.json`: the saved file, reopened. The after snapshots are `after_Load.json` and `after_Preload.json`: reopened from disk after the last save, each with `EditRebuild3`. Each pose was taken relative to `A. Slider-1/SliderBody_MidPlate2-1`, 232 resolved components per configuration.
- **Load:** the worst relative change is 7.7e-9 m (M3x6-1). The frame's world position is unchanged (−235.886735, 10.5, 0).
- **Preload:** the worst relative change is 3.8e-8 m (carriage pin parts). The frame moved from x −467.610594 to −235.886735. The Preload strings' pose relative to the frame is unchanged.
- **Frame, Load against Preload, after the change:** |ΔT| 3.3e-14 m, |ΔR| 1.4e-13. The frame is at the same place in both configurations.
- **NutV2 pivot:** (−185.98673, 0, 16.0) in both configurations. The lever (PlateArm-1) is at the same world pose in both.
- **Only A. Slider-1 changed relative to the frame,** and only in Preload. That is the subassembly origin, pinned at world identity; it is not a physical part.
- **The MirrorM4x12 screws in MirrorA. Cam-3 get new instance numbers on each rebuild.** This was already known from CAD-STR. Matched by pose, they agree to 1.3e-12.
- **Rebuild:**
  - Both configurations: zero errors. What's Wrong shows only the `MirrorA. Cam-3` warning, which was already there.
  - No mate errors in either configuration.
  - Constraint status: Load MirrorA. Cam-3 reads 4, as before (the known Coincident20/Distance4 warnings). A. Cam-1 reads 2 in Preload, as before.

## 4. Drag test

- **UI drag: not done.** The computer-use drag of the lever was aborted by a user interrupt before the first action. I did not retry, because someone was probably at the PC. **Gabriel should drag the lever once himself** (Load: grab the lever end that sticks out behind the grip in the side view).
- **API drag: no effect.** `IDragOperator.Drag` / `DragAsUI` and `SetTransformAndSolve3` on the lever moved nothing: the solver puts a nested part of a flexible subassembly back. The test proves nothing either way.
- **API push test, which does discriminate.** `SetTransformAndSolve3` on A. Riser-1, A. Handles-1 and A. Arm-1, asking for x +1 mm or a 1° turn about y:
  - Before the fix (Preload, FrameB_X still suppressed): the whole frame moved with the push, slider body, riser, handles and cam together, by 0.3 mm / 1.7e-4 rad.
  - After the fix: the frame moved ≤ 1.5e-14 in Load and ≤ 3.5e-18 in Preload.
  - Preload A. Cam-1 is under-defined, as before: a push on the handles turned the cam by 3e-3. The cam is part of the mechanism, not the frame.
  - Every push state was discarded with `CloseAllDocuments(True)` and a reopen. Nothing from it was saved.

## 5. Decisions

1. **Ground the frame with a mate on the slider body, not by fixing A. Riser-1.**
   - Fixing A. Riser-1 was tried first. It added 6 constraints to a chain that already had a point ground (Coincident3) and a plane ground (Coincident4), and the 1.7 µrad riser tilt then conflicted with them:
     - Load: `Coincident3` over-defined.
     - Preload: `Concentric1` and `Concentric5` over-defined.
     - Adding `FrameB_X` on top: six more over-defined mates plus an ill-defined distance, because the wrong planes were picked first; that mate was deleted at once.
   - The fix was removed. One distance mate on the body removes exactly the two missing degrees of freedom (x slide, y rotation) and gives no warning.
   - Why the body: the slider body is the part that defines frame B (`frames.SLOTMASTER_X_OFFSET`, the nut and lever pivots). The structural base is therefore still what is grounded.
2. **The target is frame B (Load world = B), as the brief asked.** The brief said "Load doesn't move". That holds for the saved file. The in-memory Load had been dragged 33.3 mm, and it was not used as the reference: it was Gabriel's unsaved drag.
3. **The strings stay fixed in world, not mated to the frame.** Once the frame is grounded at world = B, a fixed string is rigidly fixed to the frame. Mating six rigid cords to a nested plate would need three mates each, with odd offsets, for no change in behaviour. They cannot follow the mechanism anyway: they are rigid bodies.
4. **The Preload string parts were placed with a translation, not rebuilt.** That keeps the "no geometry change" rule; the parts' coordinates are left as built.
5. **The distance value is the exact read value, 235.88673450928 mm, not the twin's rounded 235.887.** That is a 0.27 µm difference, chosen so that nothing moves.
6. **Only PX2 was saved, in Load.** The many subassembly and part documents that read "modified" after configuration switches were not saved, for the same reason as CAD-STR decision 8.

## 6. Twin / drift follow-up (no twin code edited)

The drift reader is not affected. It reads frozen snapshots in `data/cad_snapshots`, which are already in B, and no code reads the live Preload world. Changes for a follow-up task:

1. `C:\PX2work\main\docs\cad\CAD-STR\string_geometry.py` line 28 (`PRELOAD_DX = -231.72384`) and `docs\cad\CAD-STR\HOWTO.md` line 15.
   - New rule: PX2's Preload world = B since CAD-GND.
   - On the next string rebuild:
     - Set `PRELOAD_DX = 0.0`.
     - Rebuild the Preload parts.
     - Place them at identity in PX2: today they are fixed at x +231.72386 to cancel the baked shift.
   - Until then, leave both as they are: they cancel exactly.
2. `C:\PX2work\main\px2_twin\core\frames.py` lines 4 and 15 (`P_TO_B_X_OFFSET = 5.24`).
   - That offset is for Run 1's old Preload world. It is used for old reads: `cad_import.py:200`, `test_viewer3d.py:72-79`, `tests/test_validation.py:30`.
   - Add a note: "since CAD-GND (2026-12-04) PX2 Preload world = B (offset 0); 5.24 applies only to pre-CAD-A2 reads".
   - Do not change the value: tests pin it, and old snapshots use it.
3. Docs that say "Preload world = B − 231.72" are history: `docs/cad/CAD-A2.md:13`, `CAD-A3.md:7`, `CAD-STR.md` §1 and `handoffs/CAD-STR.md` decision 5. Any future CAD read in Preload must not subtract the shift any more. A one-line note in the CAD lane's README or DESIGN_LOCK §6 would prevent double correction.
4. Optional snapshot: `before_*/after_*` JSONs here could be copied to `data/cad_snapshots/2026-12-04_CAD-GND_*.json`. That needs a `classification.json` entry, "not read yet".

## Files (C:\PX2work\cad_scratch\cad_gnd)

| File | What it is |
|---|---|
| `before_Load.json`, `before_Preload.json` | the dragged in-memory state as found |
| `before_disk_Load.json`, `before_disk_Preload.json` | the saved file, reopened: the reference |
| `step*_*.json` | intermediate snapshots |
| `after_Load.json`, `after_Preload.json` | final state |
| `relative_pose_check.json` | the check results |
| `relcmp.py`, `final_check.py` | the comparison tools |
| `PX2_inmemory_before_reload.SLDASM` | copy of the dragged state; it references the OneDrive parts |
