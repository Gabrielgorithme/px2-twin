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
- The y 0 outline is the largest section everywhere except in one place (audit CAD-02.2 finding 3). On the rear tab it has a rectangular notch, corners B(x, z) (−222.047, 6.917), (−222.195, 5.928), (−226.349, 6.546), (−226.202, 7.535). That notch is `Cut-Extrude3`: a Ø4.2 spot face (`D1@Sketch8`) 1.0 deep (`D1@Cut-Extrude3`), axis in the mid-plane along (0.147, 0, 0.989), floor centre B(−224.272, 6.237), half a disc of 6.927 mm² in each trigger half. It exists for |y| < 2.1 only and its length along the tab is 2·√(2.1² − y²). From |y| 2.1 to 5.25 the tab top is the straight line (−222.047, 6.917) → (−226.202, 7.535), which lies on the y ±5.25 outline. Checked by sampling: the 51 sampled points of the other y-face outlines that fall outside the y 0 outline are all in this notch, the deepest by 1.000 mm. What bears on the spot face was not established.
- Sear `Cut-Extrude1`: a Ø1.6 blind hole (`D1@Sketch2`) 2.5 deep on the mid-plane (y −0.8…0.8), from the mouth centre B(−206.527, 12.534) down the axis (0.699, 0, −0.715) to a flat floor centred at B(−204.779, 10.746). It changes no y-face outline. Material behind the floor: 1.85 mm along the hole axis, 1.17 mm at the nearest point of the floor edge (derived from the floor and the sear outline). A section under 2 mm in the part that holds the nut: for TRIG to judge. What goes in the hole was not established.
- Twin: `latch_polygons` now gives every y-face of the four latch parts with its y band, the trigger spot face under `stack.spot_face` and the sear hole under `stack.blind_hole`. The first issue gave the lobe only (max radius 23.6); a pull computed on it is 1.7 to 1.9 times too high.

## 12. Load strings, read from the sketches
- Primary, per half, at z 25.389: centreline at x −183.6434; straight 3.5236; kink arc R 1.5 about (−182.1434, 3.5236), 85.08°, 2.2273; span 115.8625 to the cam at (−66.8367, 14.9580); cam wrap 43.1967; then 12.2473 + 7.1764 to a fork at (−48.2575, 56.0578) and an end loop of 47.822.
- In the handoff's convention (straight + arc + span + cam wrap) that is **164.810 per half; the 2026-11-29 read of the same sketch gives 166.495** (HANDOFF 3.1: 166.50). Difference −1.685 mm.
- What moved: the kink arc centre, from y 5.352 to y 3.5236. Straight −1.828, span +0.688, cam wrap −0.520. The cam end is unchanged.
- Why, read from the 19 relations of the sketch (second rework): the straight and the span meet at a corner point B(−183.6433, 4.9000). `D3@Sketch2` = 1.5 is the distance from an entity outside the sketch to that corner; the sketch's only point reference is a NutV2 vertex, and NutV2's side faces are at y ±3.4: 3.4 + 1.5 = 4.9. `D4@Sketch2` = 1.5 is the kink radius, tangent to both lines, so the arc centre is at 4.9 − 1.5·tan(85.079°/2) = 3.5236. The string centreline turns one string radius outboard of the nut's side face. The same construction on the 2026-11-29 read puts the corner at y 6.750 = 5.250 + 1.5 (derived; the sear and trigger are 5.25 wide per side; what the reference was that day was not read). So the kink moved because its reference went from about y 5.25 to the NutV2 face at y 3.4, not because the nut turned: this corrects the reading given in the first rework. Which NutV2 vertex is referenced was not identified (the nearest in plan is 1.5254 mm from the corner, so D3 acts along y). The straight carries Horizontal and Fixed relations.
- Secondary, per side: loop R 7.5 about the post B(−188.1868, 27.6769, z 20.0), 244.8°; two 11.8216 legs to a junction at (−175.1242, 32.7136, 20.0); a 102.3977 run to the cam end (−79.589, 69.5503, 21.1689). Every length of the 2026-11-29 read is unchanged (plan deviation 0.0006 mm).
- Secondary in the handoff convention (`Handoff_2026-11-29/code/draw_force/strings.py`, `secondary()`: straight from the post centre to the tangent point on the cam, plus the wrap to the fixed end): construction line 116.3911 from the post centre (−188.1868, 27.6769) to (−79.589, 69.5503) + spline 31.5124 to (−50.278, 63.7701) + spline 13.9621 to (−51.0039, 51.5352) + construction spline 3.1509 to (−53.8337, 50.1962) = **165.0165 per side**. The handoff model run today gives 165.0199 (span 116.4167 + wrap 48.6032; HANDOFF 3.1: 165.02): 0.0034 mm apart. Two of the four segments are construction geometry: this is the model's string line through the post centre, not the drawn cable. The second issue left this value empty and said the convention could not be recovered; it is written in the handoff code (audit CAD-02.2 finding 1).
- Posts: CableKnob-1 axis (−188.1868, +27.6769), CableKnob-2 (−188.1868, −27.7769), z 18.0…22.0. The knob is a revolved part, not a plain R 7.5 post: a cable groove (torus about the knob axis, major R 7.5 `D2@Sketch1`, minor R 1.5 `D1@Sketch1`, centre z 20.0001, floor at R 6.0, face from z 18.526 to 21.475) between two R 7.5 lips 0.25 mm high (z 18.0…18.25 and 21.75…22.0), 0.25 × 45° chamfers, countersunk M6 hole.
- Two things that read as errors, none corrected: (a) the −y cable is a mirror about y 0, so it is drawn 0.100 mm off the groove of CableKnob-2; (b) `Plane2` of the secondary string has broken references to the CableKnob and Tensioner faces.
- Withdrawn (audit CAD-02.2 finding 2): the second issue listed as (c) that half the cable section is inside the knob cylinder. Only the knob's cylinders had been read. The Ø3 cable drawn at R 7.5, z 20.0 is the centre circle of the groove (0.0001 mm apart): as designed.
- The first issue's 460.0…461.3 and 288.0…289.3 mm were body volume and area figures. They are not string lengths and bound nothing.

## 13. Limb section
- `D2@Sketch3@25mm Limb` = 20.0 (flat), `D1@Sketch3` = 2.5 (edge radius): stadium 25.0 × 5.0. Path dimensions D1 300.0, D2 290.0, D3 58.0, D5 50.0, D4 40°. `D1@Fillet1` = 2.0.
- The CAD limb is 25 mm wide. The target build uses 20 mm.

---

# CAD-03 pass 2026-12-01 (edits, saved)

Backup before the first edit: `OneDrive PX2/_backups/PX2_backup_2026-12-01_CAD-03_SW.zip` (157 SolidWorks files, `testzip()` clean). Values: `data/cad_snapshots/2026-12-01_CAD-03_edits.json`. Frame B, Load (saved pose = stowed). Geometry read from the CAD; masses assumed (database densities); nothing measured. Every step was followed by `EditRebuild3`, a mate scan of all subassemblies and a position compare against the session-start snapshot. Only the parts named below moved.

## C3-1. MidPlateV2 rear relief on the wrong side (P2)
- Was: `Cut-MidRearRelief` (start 2.0 off the sketch plane = `D19`, through all) removed the **outer** half behind x −189.5. SliderBody_MidPlateV2-1 had material at y 3.5…5.5 there and a 2 mm gap against SliderBody_MidPlate2 (y 7.5…10.5). The mirror did the same.
- Is: `ReverseDirection` True. Behind x −189.5 the plates sit at |y| 5.5…7.5; inner faces at |y| 5.5 (x ≤ −189.5) and 3.5 (x ≥ −189.5); outer face |y| 7.5 full length. Volume unchanged (14460.603 mm³). The mirror follows (`MirrorStock`, rebuilt and saved).
- Knock-on: A. Slider `Coincident35` (TriggerSpringSupport end face), `Distance3` (TriggerLeft y 5.25 face, 0.25) and `Distance4` (Sear y 5.25 face, 0.25) reference that face; its normal flipped, so they went error 47. Alignment flipped 0 → 1 on all three; trigger and sear did not move.
- Why: CAD_CHANGES 2026-11-29 §3 and trigger handoff P2 (11 mm gap behind −189.5). The trigger zone now has no interference involving the triggers, support or MidPlates (SolidWorks check, Load). The export had 168 mm² (trigger) and 89 mm² (cheeks) of overlap.
- Twin: MidPlate gap 11.0 behind x −189.5, 7.0 ahead.

## C3-2. TriggerSpringSupport raised 0.2306 mm (IF-3)
- Was: gap 0.383 mm between the trigger boss (R 4.0 about the pivot B(−215.887, 6.0)) and the support's lower R2 corner. It stays 0.383 for any trigger angle from −30° to +30°, because the closest trigger feature is the boss circle.
- Is: the support's locating hole, MidPlateV2 `Sketch10` (a Fixed point, d1.6, `Cut-Extrude5`, which `Concentric30` places the support on), moved from z 12.8194 to **13.0500**, x unchanged. The support moved +0.2306 in z, no rotation (T (−213.9848, 5.5, 13.05)). Gap **0.607** over −30…+30°. Sear to support: 3.501 → 3.597.
- Alternatives rejected: `Angle1` (160°) would need about 24° of rotation; a larger lower-left fillet R2.5 would let the d4.2 × 1.0 spring seat break into it.
- Twin: support pose and spring seat +0.2306 z (the spring is not modelled; CAD-12).

## C3-3. HandleStock out of the BOM (fix #10)
- `A. Handles-1/HandleStock-1`: hidden, resolved, `ExcludeFromBOM` = True.
- Not suppressed: HandleLeft/Right/Middle/Swivel take their shape from HandleStock in context (reference status 3). Suppressing the instance turns them out-of-context (status 4), which breaks Gabriel's master-model update. That was tried and reverted.
- Mass (Load): 2069.035 g with every part; **1897.745 g without HandleStock** (−171.290); 1889.322 with all hidden parts left out (that also drops BoltSpring-1 and IgliCoating-5/-6, which are real parts).
- Twin: the physical mass is 1897.745 g (assumed densities). The export's `hidden` flag must not be used as "not physical".

## C3-4. Midarm pair centred (fix #9)
- A. Arm `Distance1` 0.55 → **1.05** (Gabriel 2026-12-01). PlateMidarmV2-2, PlateMidarmV2_M-1 and M3x8-1/-2 moved −0.5 in y. The pair is now y 0…5.5 and −5.5…0, with thin rear-eye zones of |y| ≤ 2.5.
- Fix #9 (midarm vs oblong slider): the neighbour is the **4.3x0 rear-pin slider** (4.3x0 Oblong Slider-2/-3, |y| ≥ 3.2). Its x-z footprint overlaps the midarm's rear-eye zone (|y| ≤ 2.5 after centring) by 18.0 mm² at every pose from stow to the rear stop, so the y gap is the running clearance: **0.7 / 0.7** after centring (was 0.2 / 1.2). Derived, `data/cad_exports/tools/cad03_pose_interference.py` (`eye_neighbours_after`).
- Correction (audit CAD-03.1 finding 3): session 1 wrote here that the eye and the closer bushings (2x1 Oblong Slider Trimmed-1 / Mirror-2, |y| 2.5…7.5) are coplanar with zero axial clearance, and that their overlap went 0.5 → 0.0. They share the plane |y| 2.5 but never overlap the midarm in x-z: in-plane distance 6.02 at stow, 4.80…4.83 from x_r −25 to the rear stop, overlap 0.0 everywhere. There is no contact and no zero-clearance stack. That statement is withdrawn here, in the snapshot and in the report; TRIG and CORE are told (request below).
- Twin: midarm 2 × 2.5 mm thin zone centred on y 0, no centre gap.

## C3-5. Midarm stow interference (not fixed in CAD-03; handed to CAD-15)
- After centring: 26.391 + 17.443 mm³ (MidPlateV2 pair), box x −132.72…−106.99, |y| 3.5…5.5, z 0…1.931. This is the same as CAD-09's centred figures.
- Faces: PlateMidarmV2's crank-end top edge (the flat face of the top-edge line and the R17 fillet face after it) against the bottom face (z 0) of SliderBody_MidPlateV2-1 and of its mirror, at |y| 3.5…5.5. Depth at stow: 2.200 mm for the sketch outline (apex at x −114.79), 1.931 mm in the SolidWorks interference box (Chamfer2 and Fillet7 trim the corner).
- Cause: in PlateMidarmV2 `Sketch1` the crank-end top edge is a line tangent to the R3.5 eye. The sketch holds it vertical, 1.660° off the pin line on the outer side. Its length is `D6` 28.0, and the R17 fillet joins it to the R81.72 top arc. At stow it humps to z 2.200 (x −114.79), with the plates' bottom at z 0.
- No existing dimension clears it. Per +0.5 mm: `D4` (eye Ø7) +0.248, `D6` +0.057, `D8` (R17) +0.003. `D12` turns the whole outline about the pins.
- Designed fix: top-edge line at **4.0° to the pin line** on the material side. D6 is replaced by an angle dimension, the eye construction line is removed and R81.72 is held by its own dimension. Stow apex z −0.59 (outline); volume 9166.42 → 8878.00 mm³; the banana is unchanged (checked segment by segment). Line angle at stow → apex: 4.83° → 1.44, 3° → 0.55, 2° → 0.04, 1° → −0.50, 0° → −1.05.
- Smallest relief that clears by 0.2 mm at the nominal pose: about 3.3° to the pin line (1.55° at stow, interpolated between 2° → +0.04 and 1° → −0.50). That is not enough once pin play counts. STOW-01 (done; simulated, slot end caps as stops, ±0.05 pin play) puts the clash top at ≤ 2.103 (CAD arc) / 2.268 (sim arc) above the MidPlate edge, so the relief must remove **≥ 2.27 + 0.2 = 2.47 mm** (SUP 2026-12-01 14:55; STOW-01's earlier 2.49 is withdrawn). The angle that just does it: apex 2.200 − 2.47 = −0.27, which is **about 3.4° to the pin line** (1.42° at stow, interpolated between 2° → +0.04 and 1° → −0.50). The 4.0° design removes 2.79 mm (2.20 → −0.59), so it keeps **about 0.52 mm** at STOW-01's worst case (0.32 over the 2.47 needed). 4.0° stays the proposal for CAD-15, after the sliver check below.
- Midarm smallest section (SUP 14:55, derived from the mesh and Sketch1; unchanged by CAD-03, which only moved the plates in y): away from the eyes the smallest section is **35.1 mm²** (14.0 × 2.5 mm, thin zone) 4.0 mm from the rear pin. Through the bores, normal to the pin line: rear eye R4.0 (Ø8) on d3.1, 2.5 thick: 17.9 mm² (ligaments 2.50 and 4.65 across, 2.45 at the end); crank eye R3.5 (Ø7) on d3.1, 6.45 thick: 24.9 mm², ligament **1.95 mm**. The 1.95 mm ligament (under the 2.0 mm investigation trigger) is at the 6.45 mm-thick crank eye, not the 2.5 mm rear eye. The CAD-15 relief cuts the crank-end top edge and must not thin the crank eye.
- **Status: not saved.** Session 1 built it twice in memory. Session 3 crashed SolidWorks before its first edit, on a read-only face listing of the part. At 14:46 SolidWorks quit unexpectedly: the SLDEXITAPP crash dialog stayed in front and pid 12584 sat at 100 % of one core behind it. The lane's kill was denied; the operator killed it and restarted SolidWorks at 15:26 (gui-1796134859). Nothing was saved. SUP 2026-12-01 14:15 (a) applies: CAD-03 is submitted without it, and the clash goes to **CAD-15**. The centring alone meets Gabriel's midarm line for this task (Distance1 1.05, #9 y-overlap 0.0).
- **Pre-edit state checked**: PlateMidarmV2 volume **9166.421 mm³** (read in session 3, 14:45). `PlateMidarmV2.SLDPRT` and `PlateMidarmV2_M.SLDPRT` file times are 2026-11-29 22:46:56, the same as in both CAD-03 backup zips. No edit of the midarm part was ever saved.
- **Correction, and notes for CAD-15** (raw reads in `docs/cad/CAD-03_midarm_reads/`). Session 1 wrote that the API does not expose Fillet7's edge list. It does: `ISimpleFilletFeatureData2.AccessSelections(doc, None)`, then `.Edges`.
  - `Chamfer2` (2×45) has **one** edge: the z 0 edge of the top-edge line's face, part (70.4313, −3.6777, 0) → (42.4313, −3.6777, 0). That is the Sketch1 line (−3.6777, −70.4313) → (−3.6777, −42.4313), with part x = −y_sk, part y = x_sk. Tangent propagation carries it round the R17 fillet (a cone face). Tilting the line regenerates that edge, so check Chamfer2 first and re-pick it (`IChamferFeatureData2.Edges`), then Fillet7. That probably explains why session 1 found no face belonging to Chamfer2 after the edit (inference; not re-run).
  - `Fillet7` (R1.5, tangent propagation) has two edges: a line (62.5775, −2.799, 1.1213) → (52.555, −1.6777, 0) and an intersection curve (35.0134, 0.2848, 0) → (32.586, 0.5564, 1.1213). Both lie between a Boss-Extrude1 plane (normal (0.1112, 0.9938, 0), 256.25 mm²) and the two Chamfer2 faces (plane with normal (0, −0.7071, −0.7071), and the cone).
  - In Sketch1 the top-edge line is VERTICAL, PARALLEL to the vertical construction line from the origin, TANGENT to the R3.5 eye and to the R17 fillet, and set by `D6` 28.0 (a point-to-point distance). The construction line through the eye centre carries HORIZONTAL and MIDPOINT (at the eye centre), which pin the eye arc's ends. The R81.72 arc has no dimension: 81.72003 comes out of the chain. The sketch is under-defined (status 2): 33 segments, 60 relations, 13 dimensions.
  - **Check before choosing 4.0° (possible sliver).** The Boss-Extrude1 plane next to Fillet7 contains both ends of Sketch1 line S19 ((8.217, 35.8857)–(5.7492, 13.8283)) and the eye tangent point (−3.6777, −70.4313), all to within 3e-4 mm. It sits at **6.384°** from sketch vertical. The designed top-edge line sits at **5.660°** and pivots about the same eye. The two planes diverge by 0.72° from almost the same point: 0.13 / 0.25 / 0.38 mm apart at 10 / 20 / 30 mm. If that face bounds material against the top-edge face, the 4.0° design leaves a wedge 0…0.4 mm thick, which would explain Chamfer2 (2 mm) and Fillet7 losing their edges in session 1. This is derived from the reads, not seen in SolidWorks. CAD-15 must look at what that face is (which sketch contour and which z band) before tilting the line. A larger tilt that passes the face (≥ 6.4° from vertical, ≥ 4.7° to the pin line) or a change at the face's own source may be cleaner.
  - What happened in session 3: a loop over every face of the body crashed SolidWorks (calls per face: GetFeature, GetSurface, GetArea, GetBox, Plane/Cylinder/ConeParams). Reading the faces next to known edges, as above, returned at once. Do not list all the faces of this part.
- No patch cut, per Gabriel.

## C3-6. Listed, not fixed (Gabriel 2026-12-01: minor faults are list only)
- **0.1213 mm Load/Preload cam offset** (CAD-02 §4). Source per CAD-09 1b, not re-read here: the tip clamp's two R2.5 seats (LimbClamp-2 slot end and LimbClampSpacer) are 20.1213 apart for a 20.0 limb flat. The stack is 0.1213 wider than the limb, so Load (`Parallel2`, 0.1213 gap) and Preload (`Coincident18`) put the cam in different places. Reads as an error in the clamp stack.
- **Right tip clamps 0.0907 mm into Limb-3/-4** (36.3 mm³ each, 0.0422 past the limb end): riser right side mirrored about y −0.05, cam side about y 0.
- **Duplicate retainer**: A. Riser-1/TopCylLimbRetainer-2 (MirrorComponent1 instance, no mate) lies wholly inside BottomCylLimbRetainer-1, 8.53 g (assumed).
- **String sketch references**: `Plane2` of the Load secondary string, broken references to CableKnob/Tensioner; `PinPathsLocal` rear line 1.000 mm longer than the master `PinPaths`.
- **Cable mirror**: the −y cable drawn 0.100 mm off CableKnob-2's groove.
- **HandleMiddle** 21.1 against the 21.0 plate span (0.05 mm off centre).
- **Preload float** (−231.72 mm in x against Load): left as is. Preload has no fixed structural part, so SolidWorks re-solves it on activation as a pure translation (all body plates agree to 3e-11 mm; CAD-01 maps it). Grounding it needs Preload activated and saved, which re-solves the free mechanisms (carriage, lever) and moves them, against the lane rule. There is no rebuild error and no missing mate either way.
- **MirrorA. Cam-3 warning**: after a rebuild it shows in PX2 What's Wrong (code 1, warning), and it is in the saved PX2. It comes from the six broken concentric mates on mirrored hardware inside MirrorA. Cam (error 48, known since CAD-00). The API cannot change the opposite-hand setting of a mirror component (`IMirrorComponentFeatureData` `ModifyDefinition` returns False). The operator may not edit models (gui-1796129992 returned failed), so it is left for Gabriel. It changes no geometry. **UI steps for Gabriel:** in PX2.SLDASM, edit the Mirror Components feature that makes MirrorA. Cam-3 (gui-1796129992 names it MirrorComponent1). At step 2, untick "create opposite hand version" for the fasteners (M4x12, M4 nut, M4 washer) and the 6x25 dowel, then OK. Open MirrorA. Cam and repair `Concentric1`, `2`, `4`, `5`, `6` and `7` if they are still broken. Rebuild (Ctrl+B, not Ctrl+Q) and save. Expected: 0 mate errors in MirrorA. Cam, and no MirrorA. Cam-3 entry in PX2 What's Wrong.
- **PinPathsLocal and RearPin_TravelLimit** (STOW-01, request CAD-1796127984; SUP 14:15 (c), list only). The `PinPathsLocal` rear line ends at x −18.1797, 1.000 mm past the end of the master `PinPaths` (SliderBody_SlotMaster) at −19.1797. A. Slider `RearPin_TravelLimit` allows 0…165.340, which is the PinPathsLocal line length, against the stow value of 164.342 (0.998 more). Which of the two sketches the path mates reference was not read. The hardware cannot get there: both slot end caps stop the carriage at the stow pose within 0.002 mm (STOW-01). This is a model-only fault. Smallest change, for Gabriel: shorten the PinPathsLocal rear line by 1.000 mm (to the master end) and set the limit maximum to 164.342.

## Not done in this pass
- Interference at catch, mid-stroke, full draw and rear stop **in SolidWorks**. Session 1 wrote that the API cannot drive the mechanism; that was too strong. A temporary lever mate in memory, closed without saving, would drive it (asbuilt `full_draw_pose`, route (a)). It was not used: it needs a full assembly interference run per pose, and assembly-context reads around the midarm hung or crashed SolidWorks four times on this PC on 2026-12-01. Done offline instead (rework, below).

## CAD-03 rework (audit CAD-03.1), offline check through the stroke
Tool: `python data/cad_exports/tools/cad03_pose_interference.py --sweep-step 2.0` (manifold3d exact mesh booleans on pack 2026-11-30_v1 with the CAD-03 edits applied; mechanism placed by the as-built linkage; trigger, sear, nut in their saved pose). Values in the snapshot, `pose_interference_midarm`. Derived, nominal.
- Validation at stow: 25.91 + 17.20 mm³ against SolidWorks 26.39 + 17.44 (tessellation). Kinematic placement at the stow pin positions reproduces the saved transforms (25.90 + 17.20).
- Catch (x_r −35.21), mid-stroke (−108), full draw (−180.79): no midarm interference before or after the edits. 2 mm sweep from −19.68 to −183.52: nothing new; the only non-rear-stop entries are the stow clash tail (0.16 + 0.14 mm³ at −19.68).
- Rear stop (−183.52): the known IF-2 midarm/trigger overlap (trigger redesign item, D15 keep-out) moves between layers with the centring. PlateMidarmV2-2 × TriggerLeft 236.2 → **271.7**; PlateMidarmV2_M-1 × TriggerRight 263.2 → 262.4; PlateMidarmV2_M-1 × TriggerLeft 35.5 → **0**; × M3x4-1 7.67 → 7.67 mm³. TRIG is told (request). After the edits it starts between x_r −181.5 (none) and −182.5 (76.2 + 76.0 mm³), i.e. 0.7…1.7 mm past full draw (−180.79), and grows to the rear stop (−183.0: 167.4 + 165.6; −183.4: 246.9 + 239.6).
- Convergence: sweep steps 2.0, 1.0 and 0.5 mm give the same maxima to 0.001 mm³ (the booleans are exact for the meshes; only the step could miss a peak).
- Re-export of the CAD-01 pack. The pack `data/cad_exports/2026-11-30_v1` is stale for SliderBody_MidPlateV2 and its mirror (relief side, hole position), TriggerSpringSupport-1 (+0.2306 z), the midarm pair and M3x8-1/-2 (−0.5 y), and HandleStock-1 (now out of the BOM). The new poses and faces are in `2026-12-01_CAD-03_edits.json`. It was planned after C3-5; with C3-5 handed to CAD-15 and SolidWorks hung, re-export it in CAD-15 after the midarm fix, or before that if a lane needs the meshes. Request CORE-1796130026 says the same.
- Part sanity of the touched parts. MidPlateV2: behind x −189.5 the plate is still 2.0 mm thick (|y| 5.5…7.5, before 3.5…5.5), 6061-T6, so the thickness is unchanged. The moved d1.6 locating hole (z 12.25…13.85 at x −213.98) leaves 3.75 mm to the plate's top edge (z 17.6). Sliced from the CAD-01 mesh in the plate plane; the outline in x-z is unchanged by C3-1. TriggerSpringSupport and the midarm plates moved but kept their geometry.
