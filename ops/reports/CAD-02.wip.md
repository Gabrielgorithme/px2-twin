# CAD-02 wip (session 1, 2026-12-01)

## Done
- Backup `OneDrive\PX2\_backups\PX2_backup_2026-12-01_CAD-02_SW.zip`: 157 files, testzip None, sha256 0c6b1d17…543e. No SW file newer than it (nothing saved).
- SolidWorks hung once (10 min, 100 % CPU, on a script calling the `cylinders()` helper over 16 components incl. suppressed/strings); killed and restarted, event logged. Own face loops with `GetBodies3(0)` are fast (<1 s per part).
- PX2 opened read-only in Load; Load pose identical to CAD-00 (202 comps, max 5e-6). Preload switch done once, then CloseAllDocuments(True) + reopen.
- Raw reads committed in `data/cad_exports/2026-12-01_CAD-02_raw/`:
  - `raw_slider_arm.json`: transform, y-axis cylinders (B), box for all 59 A. Slider/A. Arm comps.
  - `raw_side_faces.json`: planar |n_y|=1 faces with closed loops of true lines/arcs in B (x,z) for nut, sear, triggers, PlateSliderV3 (+_M), PlateArm, ArmSpacer, midarm pair, sliders, BoltGuide, TriggerSpringSupport, MidPlateV2-1, MidPlate2-1. Arc `pm` computed from span (ICurve.Evaluate2 param did not match edge params).
  - `raw_mates_load.json` (PX2 + 5 subassemblies, Load), `raw_preload.json` (PX2 mate suppression in Preload, all transforms, whats_wrong), `raw_preload_bodies.json`, `raw_string_bodies.json`, `raw_dims.json`.
- Acceptance 8 (provenance strings) DONE, commit 1912be1; pytest 46 passed.

## Findings so far (numbers)
- Linkage: D6@Sketch1@PlateArm 86.4, D14@Sketch1@PlateMidarmV2 125.4. Pins (B, stow): lever pivot (−229.8867, 6.0), crank pin (−144.1332, −4.5493), rear pin (−19.1777, 6.0), front pin (1.2853, −4.1127), closer rod (−7.1105, 7.9264).
- Slot end centres (Ø4.2): rear −184.9697 / −17.7297 at z 6; front rear end −179.6497 (Mid) / −164.9697 (Out) at z 17; front curve end cap Ø4.266 at (0.9062, −5.5136); closer branch cap Ø4.287 at (−6.3507, 6.6837).
- Nut pivot: NutV2 Ø3 bore, M3x35-23-1 and all 4 plates' holes at (−185.9867, 16.0). Simulator nut polygon (handoff latch_config_new_carriage_nut_frame.json) vs CAD outline in N: mean 0.25 / max 0.61 mm at the true placement, 0.50 / 1.53 if shifted 1 mm. So the outline is placed right; the sim pivot N(0,0) is 1 mm above the bore. Use z 16.0.
- Materials (assigned): NutV2, Sear, TriggerLeft/Right, PlateArm, ArmSpacer, PlateSliderV3, LeftCam 6061-T6 (SS); PlateMidarmV2/_M 7075-T6 (SN); 25mm Limb "GFRP UD glass-epoxy (bow limb)" in PX2 Materials.sldmat (E: read it from that file).
- y extents: 2x2 Oblong Slider outer end |y| 14.5 (inner 10.5); 4.3x0 slider inner end |y| 3.2 (outer 7.5); PlateSliderV3 y 8.1..10.0 (t 1.9), _M −10.0..−8.1.
- Midarm offset: A. Arm `Coincident3` puts the two plates face to face at y 0.5; `Distance1` = 0.55 mm from PlateMidarmV2-2 outer face (y 6.95) to PlateArm-1 face (y 7.5) sets the pair. Lever plates symmetric (±4.282..±16.9). Distance1 = 1.05 would centre the pair. Plate per part: Boss-Extrude1 5.5 + Boss-Extrude2 0.95.
- Handles offset: HandleMiddle `D1@Boss-Extrude1` = 21.1 (body rear plates span 21.0); PX2 `Coincident5` mates HandleLeft inner face to MidPlate2-1 at y +10.5 only, so A. Handles centre sits at y −0.05.
- Cam z: Load `Parallel2` (Limb-2 face z 14.3003 ∥ LimbClamp-2 face z 14.179, gap 0.1213) with z fixed by `Concentric19`; Preload `Coincident18` (face contact). LeftCam origin z 23.279 Load / 23.3999 Preload. Load primary string z 23.889..26.889; Preload 24.0..27.0.
- PX2 mates Preload: on = Concentric1,4,5,8,10,15,18, Coincident3,4,5,11,18, Parallel1,4; suppressed = Concentric19,20,21,24, Coincident13,17, Parallel2,3, Angle1, InPlace1-3. Load: Concentric4,5,8,10, Parallel1,3,4, Coincident11,18 suppressed. Concentric24 (midarm_M ↔ rear-pin dowel) is ON in Load.
- Strings (Load): primary vol 3260.64 mm³ → L 461.28 (vol/πr²) / 460.00 (area/2πr); secondary each 2045.18 → 289.33 / 288.01. Sketch segments could not be cast (ISketchLine "Member not found").
- Lever: ArmSpacer Ø3.1 screw holes at (−8.7014, −6.7568) and (−14.9031, −6.7999); PlateArm max x −1.23 (box).

## Next
1. Write `data/cad_exports/tools/build_cad02.py` → `data/cad_snapshots/2026-12-01_asbuilt.json` from the raw files (each value with source).
2. Full-draw pose offline: α 133.6 exact, solve rear pin x by closure (expect ≈ −180.8), rigid transforms per group (lever rotation about P, midarm by its 2 pins, carriage by rear+front pin → tilt 0, sliders aligned with x). Write as third transform set; say it is a kinematic placement from CAD geometry, not a SW solve.
3. String seat C from PlateSliderV3 hook arcs (transform by carriage pose into C frame); nut/sear contact radius; trigger finger pad radius; nut stops (no stop feature in CAD: unread with reason; empty Ø3 hole in MidPlate2 at (−184.7863, 19.8156)).
4. docs/cad/CAD_CHANGES_2026-12-01.md (no CAD change; findings), report, requests to CORE (KNOWN_SNAPSHOTS needs the new file), STR (cam z cause), TRIG (nut pivot).
