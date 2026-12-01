# CAD-09 Second read of the as-built CAD (2026-12-01)

Read-only. Geometry read from the CAD (nominal design geometry); nothing measured. "Derived" = computed from that geometry, method given. Masses `assumed` (CAD volume × database density). Data: `data/cad_snapshots/2026-12-01_asbuilt_2.json`, built by `data/cad_exports/tools/build_cad09.py` from `data/cad_exports/2026-12-01_CAD-09_raw/` (18/18 self-checks). Values that CAD-02's merged snapshot (`2026-12-01_asbuilt.json`) already gives are cited from it, marked *(CAD-02)*.

Frame B (PX2 Load world). This read's component transforms equal CAD-01's Load transforms to < 1e-3 mm; landmark residuals as CAD-02 (≤ 0.0035 mm).

## 1. Limb root (STR-05.2 f2, CAD-1796080744, CAD-1796083096 as corrected by SUP 02:05 and 03:00, CAD-1796089936)

Frame per limb: **s** along the straight root axis from the twin clamp point (s = 0 is the end of the limb path's 58.0 mm straight, `D3@Sketch1@25mm Limb`, where the R 260.6958 arc starts; + toward the tip), **n** in the bending plane (+n = convex/tension side of the drawn limb), **w** across the width. All four limbs give the same numbers to 1e-4 mm (mirror instances); lower left shown. Section drawing: `docs/cad/CAD-09_figures/limb_root_lower_left_section.png` (w = 0 and w = −1.1).

| Item | Value | Source |
|---|---|---|
| Clamp point (s = 0) | B(−286.4345, 72.7404, 4.2999) lower left; upper left z 42.4999; right side y −72.8404 | sweep path + transform |
| Limb thickness / width | 5.0 / 25.0 (flat 20.0 + 2 × R 2.5) | `D1@Sketch3` 2.5, `D2@Sketch3` 20.0 *(CAD-02)*, confirmed on the profile |
| Straight axis angle | **15.000000°** (±15 on the right) | component transform; limb placed by `Coincident27/28` on the RearLimbHolder flat |
| Limb as drawn | straight 58.0, then arc R 260.6958 over 182.0 (40°), then 50.0: **the CAD limb is curved from s = 0** toward −n. Preload limb: arc R 1042.783 (10°) | `Sketch1@25mm Limb` D3, D4, D5 |
| **Retainer crown radius** | **R 100.0** | `D1@Sketch4@CylLimbRetainerStock` (master; Top/Bottom are derived) |
| Crown apex | s **15.3429**, n −2.150 (on the post surface: post axis n −7.00 + 4.85) | Sketch4 construction Line2 = `D1@Sketch2` 4.85 |
| Crown face | s 10.727…19.959 (two R 100 arcs, 5.754 each, ±5.7508 from the apex) | Sketch4 Arc3/Arc4, `D2@Sketch4` 20° side lines |
| End blends | **R 1.0**, to s 9.773…20.913 | `D1@Fillet2` 1.0 |
| Crown-to-flange edge | R 2.6 | `D1@Fillet1` 2.6 |
| Crown far end (w +9.9) | sharp edge, 0.1 mm inside the limb flat (flat ends at w 10.0) | Boss-Extrude1 end face |
| Post / flange | post Ø9.7 × 22.5 long (axis along w), flange Ø24.7 × 4.0, flange face at w −12.6 (limb edge −12.5) | `D1/D4/D2/D3@Sketch2` 4.85, 22.5, 12.35, 4.0 |
| Retainer axis | (s 15.3429, n −7.000), B(−269.8026, 69.95) lower left | `Concentric26/27` to RiserLeft-1 holes |
| Cushion flat | n +2.000, s 8.435…15.435, w 5.0 wide, Ø6 counterbore open in it; R 5 / R 6 edge fillets carry the rest | LimbCushion `Sketch1` 17 × 15, `Boss-Extrude1` 7.5, `Fillet2` R 5, `Fillet1` R 6 |
| Cushion vs FrontLimbHolder rear edge | **flush** at both ends: cushion s 3.435…20.435 = holder s 3.435…20.435 | cushion pocketed in the holder (`Concentric14`, `Parallel3`, `Coincident19`) |
| FrontLimbHolder | never touches the limb: nearest face 6.0 mm off the tension face (n 8.5) | |
| RearLimbHolder flat | n +2.500 (on the tension face), s −56.30…−43.00, w −9.95…9.05; then a variable blend (`Fillet2` R 4→15) lifting off to n +3.98 at s −31.4; rear end R 1.7 (`Fillet6`); channel edges R 2.5 centred at w −9.95 vs the limb's edge radius at w −10.0 | |
| **What bears where** | compression face (−n): retainer crown s 9.77…20.91 only. Tension face (+n): RearLimbHolder flat s −56.3…−43.0 and the TPU cushion s ≈ 6.7…15.8, opposite the crown | |
| **At s = 0** | nothing touches the limb (rear flat ends at s −43.0, crown blend starts at s 9.77) | |
| **Opening** | **4.15** (apex n −2.15 to cushion n +2.00) | derived |
| **Squeeze vs a straight 5.0 limb** | **0.85** = 0.35 crown + 0.50 cushion | derived |
| What sets it | crown: retainer axis from the RiserLeft holes (`Concentric26/27`) + 4.85; cushion: holder pocket floor n 9.5 − cushion 7.5 (`D1@Boss-Extrude1@LimbCushion`); straight-limb faces ±2.5 from `Coincident27/28` | mates and dimensions |
| Reading | the 0.50 on the TPU is made by a whole dimension pair (9.5 − 7.5): reads as an intended preload. The 0.35 of metal into the straight-limb line is not made by any limb or crown dimension; it is where the RiserLeft holes put the retainer. Design or error: not decidable from the CAD. A straight limb seated on apex and rear flat is tilted 0.34° | |
| As drawn (curved limb) | limb ∩ crown 0.47…1.01 mm deep (0.80 at the apex), 185.0 mm³ (Bottom) / 180.2 (Top); limb ∩ cushion ≤ 0.36 mm, 8.38 mm³; limb ∩ RearLimbHolder 1.42 mm³ (the 0.05 mm channel-edge offset). Preload limb ∩ crown at apex 0.46 mm | body booleans |

**Screw M3x6-2 (fix #17).** Head Ø5.5 × 3.0 sits in the cushion's Ø6.0 × 4.0 counterbore, underside on its floor at n +6.0 (`Coincident26`, `Concentric20` on the seed M3x6-1); shank Ø3 through the cushion's Ø3.1 hole into FrontLimbHolder's Ø2.5 tap-drill hole (n 9.5…12.5 through): **2.5 mm of thread** engaged, tip 0.5 short of the holder's outer face. Head top at n +3.00, 1.00 below the cushion flat.
- to a straight-limb face (n 2.50): **0.50 mm**; to the drawn curved limb: 0.66 mm; to a straight 5.0 limb seated on the crown apex (tension face at n 2.85): **0.15 mm**.
- The head is held by the metal holder and the limb face by the metal crown, so cushion compression or creep does not close the gap; it only lowers the clamp force. The gap closes if the limb moves toward +n at s 9.2…14.7 by 0.15…0.50 mm, e.g. lifting off the crown under draw. That is STR-10's to compute.

**Stray retainer (confirmed).** At the lower left limb, `TopCylLimbRetainer-2` and `BottomCylLimbRetainer-1` occupy the same place: body intersection 3161.08 mm³, the whole part. **The stray one is TopCylLimbRetainer-2**: it is the `MirrorComponent1` (A. Riser Top Plane) instance of TopCylLimbRetainer-1 and has no mate. BottomCylLimbRetainer-1 is mated (`Concentric26`, `Concentric27`, `Coincident35` to RiserLeft-1, `Coincident39` to M3 Washer-1) and is the seed `MirrorComponent2` copies to the lower right. Double-counted mass **8.535 g** (`assumed`, CAD-01): the export's 1889.32 g is 8.53 g high. Fix (not done, read-only): drop TopCylLimbRetainer from MirrorComponent1's seeds.

**20 mm limb.** The CAD defines none. The 22.5 is the retainer **post length**, not a diameter. Crown spans w −10.0…+9.9, flange face at w −12.6. A 20 mm limb against the flange would span w −12.6…+7.4; centred on the 25 mm limb's centre, w −10…+10. Neither placement is drawn.

**LimbClamp** (named in the line) is the tip clamp in A. Cam (x −83.5…−60.3), not at the root. Its 25 mm width is BAL's request CAD-1796091403 (not in this task).

## 2. String seat (TRIG-1796081896, for TRIG-13)

Hook channel *(CAD-02)*: two R 1.5 arcs of PlateSliderV3 `Sketch1`, centres C(−2.6559, 18.6693) and C(−3.0253, 20.7268), 3.0 wide, axis tilted 10.2° back from C +z, cut through the 1.9 mm plate.

| Point (C) | Along the channel from the lower centre | Off the axis | Reading |
|---|---|---|---|
| **Seated string centre** C(**−2.6559, 18.6693**) | 0 | 0 | a Ø3 string pulled with a +x component slides down the channel and bears on the lower R 1.5 arc; its centre is the arc centre (carriage upright or near it) |
| Handoff C(−2.8, 19.5) | 0.843 | 0.005 | on the axis, 0.84 above the bottom: a place the string can be, not where it bears under a forward pull |
| latch_contact rear pin + (−1.921, 18.813) | 0.012 | **0.749** | a Ø3 string centred there overlaps the hook's front wall by 0.75 mm: no hook feature allows it |

Hook width in y where the string bears: **1.9 per hook** (PlateSliderV3-4 y 8.1…10.0, PlateSliderV3_M-2 −10.0…−8.1), `D1@Boss-Extrude1` 1.9.

## 3. Carriage pins (CORE-01.2 f1, f3)

| Instance | Part | Ø × length | Position at stow (B, axis along y) | y | Suppressed (Load) | Bores |
|---|---|---|---|---|---|---|
| A. Slider-1/3x33 Dowel-1 | 3x33 Dowel | Ø3.0 shank, 33.0 head→clip, head Ø5 × 1.0, clip Ø6 × 0.5, tail 2.5, overall 37.0 | **front pin** (1.2853, −4.1127) | −21.5…15.5 | no | 2x2 Slider-1, PlateSliderV3-4 Ø3 in the R 4 boss, 2x1 Slider-4, 2x1 Slider-5, PlateSliderV3_M-2, 2x2 Slider-3, M3 4 mm Spacer-1 |
| A. Slider-1/3x33 Dowel-2 | 3x33 Dowel | same | **rear pin** (−19.1777, 6.0) | −21.5…15.5 | no | 2x2 Slider-2, PlateSliderV3-4 Ø3, 4.3x0 Slider-2, midarm bore R 1.55, 4.3x0 Slider-3, PlateSliderV3_M-2, 2x2 Slider-4, Spacer-2 |
| A. Slider-1/3x7.5 Dowel-1 | 3x7.5 Dowel | Ø3.0 × 7.5 | **closer rod +y** (−7.1105, 7.9264) = C(5.323, 11.0) | 2.5…10.0 | no | PlateSliderV3-4 Ø3 (y 8.1…10.0) + 2x1 Oblong Slider Trimmed-1 Ø3 (y 2.5…7.5) |
| A. Slider-1/3x7.5 Dowel-2 | 3x7.5 Dowel | Ø3.0 × 7.5 | closer rod −y, same x, z | −10.0…−2.5 | no | PlateSliderV3_M-2 + Mirror2x1 Oblong Slider Trimmed-2 |

Sources: `Sketch1@3x33 Dowel` D5 3.0, D2 2.5, D3 1.0, D7 33.0; `D1@Boss-Extrude1@3x7.5 Dowel` 7.5; positions from the Load transforms (saved stowed pose). The crank pin `A. Arm-1/3x27 Dowel-1` is a different pin.

## 4. Drift-detector fields still typed from documents (CORE-01.2 out of scope 1)

| Field | CAD value | Source feature |
|---|---|---|
| Limb width / thickness | 25.0 / 5.0 | `D2@Sketch3` + 2 × `D1@Sketch3` *(CAD-02)* |
| Limb E | 40 GPa, `assumed` | material card "GFRP UD glass-epoxy (bow limb)" *(CAD-02)* |
| Primary half-length (handoff convention) | 164.810 (−1.69 vs 166.50) | Load Sketch2 segments *(CAD-02)* |
| Secondary per side (handoff convention) | 165.0165 (−0.0035 vs 165.02) | *(CAD-02)* |
| String seat | C(−2.6559, 18.6693) seated; channel axis point nearest the handoff C(−2.8049, 19.4991) *(CAD-02)* | PlateSliderV3 Sketch1 R 1.5 arcs |
| Carriage plate thickness | 1.9 | `D1@Boss-Extrude1@PlateSliderV3` |
| Carriage plate y band | 8.1…10.0; **T y 10.0 is the outer face** (sketch plane, part z = 0; the extrusion goes 1.9 toward −y). Mirror −10.0…−8.1 | part faces |
| Slider flat / across flats / bore | 3.0 / 4.1 / 3.0 (Trimmed: flat 1.8) | `D2`, 2 × `D1` 2.05, `D3@Sketch1` of the slider parts |
| Wall clearance | 0.05 per side: straight (4.2 − 4.1)/2, curve inner 17 − 14.9 − 2.05, curve outer 0.0499 | derived from slot and slider dimensions |
| Groove floor z, nut latched | **22.5004** (latched = nut part axes parallel to B, change log §10); saved pose 22.52…22.59 (nut turned 0.749°) | `Cut-Extrude1` R 1.5 floor at part y 6.5004 (`D1@Sketch2` 1.5, `D2@Sketch2` 4.884), pivot z 16.0 |
| Nock tang width | **not readable**: no bolt or nock part in the CAD (change log §10). The CAD has the 3.0 groove only; the as-built preset's 6.0 tang has no CAD counterpart | |
| Rear slot rear end | end-arc centre x −184.9697, all four plates | §5 |
| Pin paths, travel limit | *(CAD-02 `pin_paths.as_drawn`, `rear_pin_travel_limit`)*: PinPaths rear line −183.5197…−19.1797; PinPathsLocal rear line to −18.1797; RearPin_TravelLimit 0…165.340, saved 164.342 | |
| Limbs | 4 parts (Limb-1…4), 2 per side | A. Riser |

## 5. Slots of all four body plates (CORE-01.2 f2)

Identical on **SliderBody_MidPlateV2-1, SliderBody_OutPlateV2-1, MirrorSliderBody_MidPlateV2-2, MirrorSliderBody_OutPlateV2-2** (all cut from `SliderBody_SlotMaster`; mirrors are MirrorStock):

| Item | Value |
|---|---|
| Rear slot | z 6.0, walls z 3.9 / 8.1, width 4.2, end arcs R 2.1 centred x −184.9697 and −17.7297 |
| Front slot | z 17.0, walls 14.9 / 19.1, width 4.2; rear end-arc centre x −164.9697 (OutPlates), −179.6497 (MidPlates, closer-rod extension) |
| Stow curve | walls R 14.9 and R 19.166 about B(−15.2097, 0); end cap R 2.133 at (0.9062, −5.5136) |
| Closer branch (MidPlates only) | end cap R 2.1433 at (−6.3507, 6.6837) |

Noticed: the mirror OutPlate has Ø2.5 holes at the nut, sear and trigger pivots where the +y OutPlate has Ø3.0 (tapped for the pivot pins, presumably; not a slot item).

## 6. One look, reported only

**PlateSliderV3_M-2** (T y −9.065, origin at C(43.3, 7.5)): a derived part (Stock of PlateSliderV3 with in-context sketches, plus `Cut-Extrude1` Ø3 × 7 and `Chamfer1` 1.5). Its origin is not on a face: outer face at part z +0.935 (B y −10.0), inner −0.965 (y −8.1). Hole and seat-arc centres equal PlateSliderV3-4's to 1e-4 mm. **Derived-part origin, not misplaced.** The −y plate can be compared as y −10.0…−8.1.

**Midarm vs body mid plates at stow.** PlateMidarmV2-2 ∩ SliderBody_MidPlateV2-1 **41.87 mm³** at x −134.28…−106.62, y 3.5…6.0, z 0…2.11 (the plate's bottom edge); PlateMidarmV2_M-1 ∩ MirrorSliderBody_MidPlateV2-2 **8.65 mm³** in two pieces, x −130.2…−113.7 and −109.5…−107.6, z 0…1.64. Nothing with the OutPlates. Cause: the midarm's thick zone (y 0.5…6.0 / −5.0…−2.0; MidPlate inner faces at |y| 3.5) still rises 1.6…2.1 mm above the plates' bottom edge at stow. **The +0.5 mm pair offset does not cause it**: centred (−0.5 y) the clash moves sides, +y 26.39 and −y 17.44 mm³ (total 50.52 → 43.83).

## 7. Latch parts (SUP 02:25, 02:40, 03:00)

**Edge treatments** (faces they join, B, saved pose):
- **NutV2.** `Fillet1` R 0.5: the two claw tips (side face ±3.4 × sloped claw face × R 5 top, x −182.9…−182.2, z 28.6…28.9) and the head's rear edge across the full width at x −189.9, z 19.6…20.1 (rear face × sloped top). `Fillet4` R 0.5: torus round the groove mouth, z 22.3…27.6. `Fillet5` R 1.5: groove wall tops at the claws, z 26.7…28.3.
- **Sear.** `Chamfer1` 0.2 × 45°: nose edge across the full width (x −190.22…−190.02, z 16.93…17.10, top flat × front face) and tail bottom edge (x −207.29…−207.10, z 6.31…6.40). `Fillet1`, `Fillet2` R 3.0: top corners of the body.
- **TriggerLeft** (TriggerRight is derived, no own treatments). `Fillet1` **R 0.25**: catch edge (−x face × R 5 top), x −206.94…−206.67, z 7.98…8.24. `Chamfer1` 0.5: short blade edge at x −232.9. `Chamfer3` 0.5: two rear-tab edges. `Chamfer4` 0.5: blade outer edges at |y| 3.25…3.85 along the R 46 / R 45.5 finger front. `Fillet4` R 3.0, `Fillet6` R 2.0: inside corners. **`Fillet7` R 20.0**: blends the |y| 3.75 step face into the blade (x −231.9…−219.8, z −25.1…−6.9). **`VarFillet1`** 0 → 5 → 1 mm (D0 1.0, D01 5.0, D02 1.0, D03 1.0, D04 0, D05 0) along the blade front between |y| 2.75 and 3.75.

**Contacts.** Nut–sear (B(−191.37, 16.93) / (−191.38, 17.02) *(CAD-02)*): **no treatment on either contact edge**; the sear nose chamfer is 1.16 mm ahead, the nut's R 0.5 rear fillet 2.7 mm above. Overlap in y: nut −3.4…3.4 at the shelf (its groove is in the head, z ≥ 22.5), sear −5.25…5.25 → **6.8 mm** *(CAD-02)*; section `CAD-09_figures/nut_sear_section_x.png`. Sear–trigger: closest at sear B(−206.93, ±5.25, 8.16) / trigger (−206.88, 8.15), 0.049 mm (mesh vertices, saved pose): **the trigger's contact edge is its `Fillet1` R 0.25**; the sear side has none there.

**Sear blind hole** *(CAD-02: Ø1.6 × 2.5, floor B(−204.779, 10.746), 1.85 behind the floor, 1.17 least)*: **nothing sits in it** — no A. Slider component reaches it; no spring or plunger in the CAD.

**Trigger spot face** *(CAD-02: Ø4.2 × 1.0, |y| < 2.1)*: nothing modelled bears on it. Facing it is **TriggerSpringSupport-1** (A. Slider, 11.0 wide in y, Ø2.1 pin bore at B(−213.985, 12.819) on the MidPlates' Ø1.6 hole) with a matching **Ø4.2 × 1.0 seat** (`D1@Sketch2` 4.2, `D1@Cut-Extrude3` 1.0) at B(−215.993, 0, 13.951), axis (−0.94, 0, −0.342). Seats 11.32 mm apart in the saved pose, axes 23° and 38° off the joining line (trigger free). Reads as the seats of a trigger return spring that is not in the CAD (`assumed`).

**MirrorA. Cam-3 warning** (audit CAD-02.2): `EditRebuild3` in memory (0.4 s) on PX2 read-only in Load: MirrorA. Cam-3 error 0, warning False; What's Wrong empty. **Not reproduced.** Closed unsaved.

## 8. Strings

**Primary kink reference (read).** `D3@Sketch2@LoadPrimaryString^PX2` (1.5) is attached to a **NutV2-1 vertex**, part (3.273, 12.5554, −3.4) = B(−182.878, 3.4, 28.597) in the saved pose: the **+y claw tip**, where the claw-tip R 0.5 (`Fillet1`) meets the sloped claw face on the y +3.4 side face. D3 puts the corner at y 4.9 (CAD-02).

**2026-11-29 reference at y 5.25: not established.** Today the Sear and the trigger stack are 10.5 wide, but at x −208.8…−190.0, not at the corner x −183.64. The pre-narrowing NutV2 is listed as y ±5.4 in the handoff TRANSLATION_SHEET. The 2026-11-29 files exist only in `PX2_backup_2026-11-29_SW.zip` in the OneDrive root, outside the PX2 folder, so not opened.

**Preload string sketches** (Preload shown in memory, discarded). Per segment in the snapshot (`strings.Preload`), mapped as CAD-02 did for Load plus x + 231.7239.
- Primary `Sketch2`: straight at x_B −38.9833 (`Line10` 107.2384 from y 0, `Line4` 23.0462), kink `Arc7` R 6 (5.0183), `Line3` 6.8788, cam wrap `Arc6` R 33 (51.8363) about B(−68.183, 114.854), then `Arc5` R 10, `Line5`, end loop. **Handoff-convention half: 194.018** (handoff 194.02, −0.002).
- Secondary: the knob side (`Sketch5`: loop R 7.5 about B(−188.1867, 27.6769, 20.0), junction (−176.1867, 31.1156, 20.0)) and the cam side (`Sketch6`: arcs R 8, R 6.0035, lines) **are drawn 231.72 mm apart**: with the B shift the cam side lands at x +135…+180; without it, on the Preload cam. The 3D line joining them (`3DSketch3`, 327.98) and the construction line from the post centre (340.46) are therefore not physical lengths. Cause: the in-context sketch spans the body that floats 231.72 mm in the Preload solve (CAD-01). No handoff-convention length is given for the Preload secondary (handoff 142.36).

## Read-only proof

Part files opened `OpenDoc6(..., 3)` (Silent|ReadOnly) and closed; A. Riser and PX2 opened read-only. PX2 shown in Preload once and rebuilt in memory once, each time closed with `CloseAllDocuments(True)` unsaved and reopened. `PX2.SLDASM` file time 1796018673.264 (2026-11-30 07:04:33) before and after; it is still the newest of the 159 SolidWorks files under PX2. SolidWorks was killed twice on long read calls (logged); nothing was open for writing.
