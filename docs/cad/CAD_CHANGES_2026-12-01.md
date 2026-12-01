# PX2 CAD pass 2026-12-01 (CAD-02, read-only)

No SolidWorks file was changed or saved. This pass reads the CAD for the twin: `data/cad_snapshots/2026-12-01_asbuilt.json`, built by `data/cad_exports/tools/build_cad02.py` from the raw reads in `data/cad_exports/2026-12-01_CAD-02_raw/`. Geometry read from the CAD, nothing measured. Frame B, mm, deg. Landmark residual 0.0035 mm (Load world = B); Preload world: x_B = x_P + 231.7239.

Each entry: what the CAD has, what it means, what the twin must do. "Reads as" is the CAD lane's judgement; no CAD change was made for any of them. CAD changes are decided after this report and TRIG-05 (SUP note on CAD-02).

## 1. Nut pivot: z 16.0 is right, the simulator's 17.0 is not
- CAD: NutV2 Ø3 bore, its M3x35 screw and the Ø3 holes of all five plates are coaxial at B(−185.9867, 16.0) = N(0, −1.0).
- Simulator (`Handoff_2026-11-29/data/latch_config_*_nut_frame.json`): nut pivot N(0, 0) = B z 17.0.
- The simulator's nut polygon lies on the CAD nut at its CAD position (mean 0.25 mm, max 0.61 mm in N). With the CAD outline moved up 1 mm to put its bore at N(0,0) the fit gets worse (0.52 / 1.53). So the outline was taken in the right place and the pivot point was set to the frame origin, not to the bore.
- Twin: pivot the nut at B(−185.99, 16.00). Latch results computed about N(0,0) are suspect by up to 1 mm of pivot.

## 2. Midarm pair offset +0.5 mm in y
- CAD: PlateMidarmV2-2 y 0.5…3.0 at the rear pin (faces 0.5, 3.0, 6.0, 6.95); PlateMidarmV2_M-1 −2.0…0.5. The plates touch at y 0.5.
- Made by: A. Arm `Coincident3` (the two plates face to face) and A. Arm `Distance1` = 0.55 mm (PlateMidarmV2-2 face y 6.95 to PlateArm-1 face y 7.5). The lever plates are symmetric. Nothing ties the pair to the centre plane.
- Reads as: face to face, no gap, is as designed. The +0.5 mm offset reads as an error: `Distance1` = 1.05 would centre the pair. The offset also makes the stow interference with the body mid plates lopsided (41.9 mm³ on +y, 8.5 mm³ on −y, 2026-11-30 envelope).
- Twin: models 2 × 2.5 mm with a 1 mm centre gap. That matches the +y plate only.

## 3. A. Handles 0.05 mm off centre
- CAD: HandleMiddle `D1@Boss-Extrude1` = 21.1 mm (mid-plane). The body rear plates span 21.0 (±10.5). PX2 `Coincident5` puts HandleLeft's inner face on SliderBody_MidPlate2-1 at y +10.5, so the whole handle group sits 0.05 mm toward −y.
- Reads as: a one-sided mate on a 0.1 mm wider spacer. Not design intent, and not significant at 0.05 mm.

## 4. Cams and Load string 0.12 mm lower in Load than in Preload
- Load: PX2 `Parallel2` holds the 25mm Limb-2 face (z 14.3003) parallel to the LimbClamp-2 face (z 14.1790), 0.1213 mm apart with no contact. Cam-tip z is set by `Concentric19` (limb hole on LimbClampSpacer-1).
- Preload: `Coincident18` puts the clamp face on the limb face; `Parallel2` and `Concentric19` are suppressed.
- Result: LeftCam origin z 23.279 (Load) and 23.400 (Preload). Primary string z 23.889–26.889 (Load) and 24.000–27.000 (Preload).
- Reads as: an error. In Load the clamp floats 0.12 mm off the limb face it clamps. Preload is the consistent one (string centre 25.5).

## 5. Closer bushing cannot ride the straight slot in its modelled orientation
- A. Slider `Parallel14` keeps 2x1 Oblong Slider Trimmed-1 square to the body. Its stadium is 5.9 mm tall in z (end arcs Ø4.1, centres 1.8 apart, vertical).
- At full draw the closer rod is at B(−175.47, 17.0), in the 4.2 mm straight slot. In that orientation the bushing does not fit the slot.
- Either the bushing turns in service, which would make `Parallel14` a modelling shortcut, or the closer geometry is wrong. Filed to TRIG and SUP; not decided here.

## 6. Nut stops do not exist in the CAD
- Nothing limits NutV2's rotation.
- SliderBody_MidPlate2 has an empty Ø3 hole at B(−184.7863, 19.8156), 3.97 mm from the nut pivot. It may be a former stop pin.
- The twin's 46° / −15° stops stay `assumed`.

## 7. Nut and sear in the saved pose
- Closest approach: 0.095 mm. Nut side: the vertex B(−191.37, 16.93), where a line meets the R5.4652 arc about the pivot (radius 5.465). Sear side: radius 4.593 from the sear pivot.
- Both parts are free in the CAD, so this is not a solved latched contact. It sits on a nut corner, though, which is the trigger-v1 failure pattern. Passed to TRIG.

## 8. Full-draw pose
- `full_draw_pose` in the snapshot: α 133.6°. Rear pin x −180.7944 (handoff −180.8). Crank pin (−289.47, −56.57). Front pin (−160.79, 17.0). Closer rod (−175.47, 17.0).
- Transforms are given for lever, midarm, carriage, front/rear sliders and closer bushings.
- This is a kinematic placement from CAD geometry, not a SolidWorks solve. The Load mates do not drive the lever to an angle, and doing that needs a temporary mate.

## 9. Mate states by configuration (PX2 level)
- Load suppressed: Concentric4, 5, 8, 10; Parallel1, 3, 4; Coincident11, 18.
- Preload suppressed: Concentric19, 20, 21, 24; Coincident13, 17; Parallel2, 3; Angle1; InPlace1–3.
- `Concentric24` (PlateMidarmV2_M-1 on the rear-pin dowel) is active in Load. It is the midarm–carriage joint there.

## 10. Materials as assigned (not corrected)
- NutV2, Sear, TriggerLeft/Right, PlateArm, ArmSpacer, PlateSliderV3, LeftCam: 6061-T6 (SS).
- PlateMidarmV2/_M: 7075-T6 (SN).
- 25mm Limb: "GFRP UD glass-epoxy (bow limb)", card E 40 GPa, 900 MPa, 1900 kg/m³. The card text says "typical", so these are `assumed`.
