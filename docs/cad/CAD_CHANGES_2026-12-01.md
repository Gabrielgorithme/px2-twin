# PX2 CAD pass 2026-12-01 (CAD-02, read-only)

No SolidWorks file was changed or saved. This pass reads the CAD for the twin: `data/cad_snapshots/2026-12-01_asbuilt.json`, built by `data/cad_exports/tools/build_cad02.py` from the raw reads in `data/cad_exports/2026-12-01_CAD-02_raw/`. Geometry read from the CAD, nothing measured. Frame B, mm, deg. Landmark residual 0.0035 mm (Load world = B); Preload world: x_B = x_P + 231.7239.

Each entry: what the CAD has, what it means, what the twin must do. "Reads as" is the CAD lane's judgement; no CAD change was made for any of them. CAD changes are decided after this report and TRIG-05 (SUP note on CAD-02).

## 1. Nut pivot: z 16.0 is right; the simulator's nut is a different nut
- CAD: NutV2 Ø3 bore, its M3x35 screw and the Ø3 holes of all five plates are coaxial at B(−185.9867, 16.0) = N(0, −1.0).
- Simulator (`Handoff_2026-11-29/data/latch_config_new_carriage_nut_frame.json`, copied to the raw folder): nut pivot N(0, 0) = B z 17.0.
- The simulator's nut polygon is **not** the NutV2 outline. Its lower flank is an exact arc R 6.750 about N(−1.249, −0.028); NutV2 has R 5.4652 about its bore N(−0.003, −1.000). Outline distance: mean 0.25 mm, max 0.61 mm.
- What agrees: the sear shelf. In the simulator the pivot lies on the shelf line (0.002 mm off). In the CAD the bore is 1.000 mm below the shelf line. Both shelves are at z ≈ 17.
- Twin: pivot the nut at B(−185.99, 16.00) **and** replace the nut polygon by `latch_polygons.parts.NutV2-1`. A latch result on the old polygon is not a result for NutV2.
- Correction: the first issue of this entry said the simulator outline was in the right place and only the pivot was wrong. Audit CAD-02.1 finding 5 showed that does not hold.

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
- This is a kinematic placement from CAD geometry, not a SolidWorks solve.
- A drag in memory was tried on 2026-12-01 (`IDragOperator`, read-only document): it does not move the mechanism. With a part of A. Arm or A. Slider in the operator, `Drag` returns True and no transform changes. With the A. Arm component itself, 12.7 mm of requested translation moved the carriage 0.0026 mm. Closed without saving.
- What a solve needs: a temporary lever mate added in memory and never saved, or the operator dragging the lever in the SolidWorks window. Filed to SUP (SUP-1796087111).
- Travel limit read: `RearPin_TravelLimit` allows 0…165.340 mm from the rear end of the path; the saved pose is at 164.342. `PinPathsLocal` draws the rear path 1.000 mm longer at the front than the master sketch (to x −18.1797).

## 9. Mate states by configuration (PX2 level)
- Load suppressed: Concentric4, 5, 8, 10; Parallel1, 3, 4; Coincident11, 18.
- Preload suppressed: Concentric19, 20, 21, 24; Coincident13, 17; Parallel2, 3; Angle1; InPlace1–3.
- `Concentric24` (PlateMidarmV2_M-1 on the rear-pin dowel) is active in Load. It is the midarm–carriage joint there.

## 10. Materials as assigned (not corrected)
- NutV2, Sear, TriggerLeft/Right, PlateArm, ArmSpacer, PlateSliderV3, LeftCam: 6061-T6 (SS).
- PlateMidarmV2/_M: 7075-T6 (SN).
- 25mm Limb: "GFRP UD glass-epoxy (bow limb)", card E 40 GPa, 900 MPa, 1900 kg/m³. The card text says "typical", so these are `assumed`.

## 11. Trigger halves are stepped: the outer face is not the part
- TriggerLeft: `D1@Boss-Extrude1` = 5.25 from the mid-plane, `D1@Cut-Extrude5` = 1.5. The upper lobe is 5.25 thick; the finger blade stops at |y| 3.75. TriggerRight is the mirrored body with two Ø5.8 counterbores; two M3 screws join the halves.
- Face y ±5.25 (upper lobe): lowest z −17.67, farthest point 23.89 from the pivot, 340.6 mm².
- Face y 0 (whole part): lowest z −42.93, farthest point 49.03, outline 670.0 mm².
- Flat at |y| 3.75: 119.1 mm², far smaller than blade outline minus lobe (317.4 mm²): the blade edges are rounded by `VarFillet1` (0 to 5 mm), `Fillet7` R20 and 0.5 mm chamfers.
- Finger edge: the R 26 arc (`D2@Sketch1`) about B(−190.99, −23.42), from (−204.26, −1.06) to (−211.27, −39.68), 12.54 to 45.92 mm from the pivot. No feature marks a finger pad.
- Twin: `latch_polygons` now gives every y-face of the four latch parts with its y band. The first issue gave the lobe only (max radius 23.6); a pull computed on it is 1.7 to 1.9 times too high.

## 12. Load strings, read from the sketches
- Primary, per half, at z 25.389: centreline at x −183.6434; straight 3.5236; kink arc R 1.5 about (−182.1434, 3.5236), 85.08°, 2.2273; span 115.8625 to the cam at (−66.8367, 14.9580); cam wrap 43.1967; then 12.2473 + 7.1764 to a fork at (−48.2575, 56.0578) and an end loop of 47.822.
- In the handoff's convention (straight + arc + span + cam wrap) that is **164.810 per half; the 2026-11-29 read of the same sketch gives 166.495** (HANDOFF 3.1: 166.50). Difference −1.685 mm.
- What moved: the kink arc centre, from y 5.352 to y 3.5236. Straight −1.828, span +0.688, cam wrap −0.520. The cam end is unchanged.
- Why: not established. No dimension of the sketch carries either value (D1 12.0, D3 1.5, D4 1.5). The sketch is in context, with references to LeftCam edges, the PX2 Right Plane and a NutV2 vertex; the nut is free to turn in the CAD.
- Secondary, per side: loop R 7.5 about the post B(−188.1868, 27.6769, z 20.0), 244.8°; two 11.8216 legs to a junction at (−175.1242, 32.7136, 20.0); a 102.3977 run to the cam end (−79.589, 69.5503, 21.1689). Every length of the 2026-11-29 read is unchanged (plan deviation 0.0006 mm). The 165.02 convention of the handoff cannot be recovered from the number.
- Posts: CableKnob-1 axis (−188.1868, +27.6769), CableKnob-2 (−188.1868, −27.7769), R 7.5, z 18.0…22.0.
- Three things that read as errors, none corrected: (a) the −y cable is a mirror about y 0, so it misses CableKnob-2 by 0.100 mm; (b) `Plane2` of the secondary string has broken references to the CableKnob and Tensioner faces; (c) the cable centreline radius equals the knob radius, so as drawn half the cable section is inside the knob cylinder (no groove was read).
- The first issue's 460.0…461.3 and 288.0…289.3 mm were body volume and area figures. They are not string lengths and bound nothing.

## 13. Limb section
- `D2@Sketch3@25mm Limb` = 20.0 (flat), `D1@Sketch3` = 2.5 (edge radius): stadium 25.0 × 5.0. Path dimensions D1 300.0, D2 290.0, D3 58.0, D5 50.0, D4 40°. `D1@Fillet1` = 2.0.
- The CAD limb is 25 mm wide. The target build uses 20 mm.
