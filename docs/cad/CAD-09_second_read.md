# CAD-09 Second read of the as-built CAD (2026-12-01)

Read-only. Geometry read from the CAD (nominal design geometry); nothing measured. "Derived" = computed from that geometry, method given. Masses `assumed` (CAD volume × database density). Data: `data/cad_snapshots/2026-12-01_asbuilt_2.json`, built by `data/cad_exports/tools/build_cad09.py` from `data/cad_exports/2026-12-01_CAD-09_raw/` (34/34 self-checks). Values that CAD-02's merged snapshot (`2026-12-01_asbuilt.json`) already gives are cited from it, marked *(CAD-02)*.

**Rework 1 (audit CAD-09.1, 2026-12-01).** Changed against the first submission: the screw answer (§1, the head seats on TPU), the string seat (§2, two seats and a friction limit; the hook has one wall), the latch face names and the description of the two contacts (§7, outward normals), the tip clamp (§1b, new read of three part files), and the builder, which now takes the drift fields from the raw reads instead of typed values. No number read from the CAD in the first submission changed.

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

**Screw M3x6-2 (fix #17).** Head Ø5.5 × 3.0 in the cushion's Ø6.0 × 4.0 counterbore; shank Ø3 through the cushion's Ø3.1 hole into FrontLimbHolder's Ø2.5 tap-drill hole, which is through (n 9.5…12.5). Head top at n +3.00, 1.00 below the cushion flat.

| What seats the screw | Value | Source |
|---|---|---|
| Head | on **TPU, not metal**: underside on the cushion's counterbore floor at n +6.0, **3.5 mm of TPU 95A** between head and the holder's pocket floor (n 6.0…9.5) | `Coincident26`, `Concentric20` (seed M3x6-1); `D1@Cut-Extrude1@LimbCushion` 4.0, `D1@Boss-Extrude1` 7.5 |
| Thread | **2.5 mm** of M3 in FrontLimbHolder (n 9.5…12.0), tip 0.5 short of the outer face; nothing bottoms the screw | `D2@Sketch4@FrontLimbHolder` 2.5, `D2@Sketch1@M3x6` 6.0 |
| Head position | n +3.00 is the drawn position, head just on uncompressed TPU. Tightening compresses the TPU and draws the head away from the limb; the CAD has no torque and no stop | |
| Gap head → limb | **0.50** (limb on the straight line n 2.50); 0.66 to the drawn curved limb; **0.15** (straight 5.0 limb seated on the crown apex, tension face n 2.85) | derived |

**Can it reach the limb: yes, the CAD geometry does not prevent it.** Two paths, neither of them a CAD fact (`assumed` mechanisms, for STR-10 and fix #17):
1. **Back-out.** The limb squeezes the cushion by 0.50 (limb on the straight line) to 0.85 mm (straight limb on the crown) of its 7.5 mm, 7 to 11 %. That pushes the cushion toward the holder, and TPU creeps: the seat under the head unloads, the screw holds no preload, and a screw without preload can turn out, toward the limb. The gap is 0.50 / 0.15 mm = **1.0 / 0.3 turn** of M3 (pitch 0.5 `assumed`, ISO coarse; the thread is not modelled).
2. **Limb lift-off.** The limb's tension face moves toward +n at s 9.2…14.7 by more than 0.15…0.50 mm, e.g. lifting off the crown under draw. STR-10 computes that motion.

The first submission said the head was held by the metal holder and that compression or creep could not close the gap. That was wrong (audit finding 1) and is withdrawn.

**Stray retainer (confirmed).** At the lower left limb, `TopCylLimbRetainer-2` and `BottomCylLimbRetainer-1` occupy the same place: body intersection 3161.08 mm³, the whole part. **The stray one is TopCylLimbRetainer-2**: it is the `MirrorComponent1` (A. Riser Top Plane) instance of TopCylLimbRetainer-1 and has no mate. BottomCylLimbRetainer-1 is mated (`Concentric26`, `Concentric27`, `Coincident35` to RiserLeft-1, `Coincident39` to M3 Washer-1) and is the seed `MirrorComponent2` copies to the lower right. Double-counted mass **8.535 g** (`assumed`, CAD-01): the export's 1889.32 g is 8.53 g high. Fix (not done, read-only): drop TopCylLimbRetainer from MirrorComponent1's seeds.

**20 mm limb.** The CAD defines none. The 22.5 is the retainer **post length**, not a diameter. Crown spans w −10.0…+9.9, flange face at w −12.6. A 20 mm limb against the flange would span w −12.6…+7.4; centred on the 25 mm limb's centre, w −10…+10. Neither placement is drawn.

**Also at the root.** The limb's own `Fillet1` R 2.0 is on the butt end's tension-side edge (s −58.0…−55.8), facing RearLimbHolder's R 1.7; it is 56 mm behind the clamp point. Left and right clamp points are not mirror images about y = 0: y +72.7404 and −72.8404, midpoint y −0.05 (which plane the riser mirror uses in PX2 coordinates was not read). The s, n, w numbers are the same on all four limbs.

## 1b. LimbClamp: the tip clamp (acceptance line 2 names it; audit finding 6)

LimbClamp is not a root part. It is the clamp at the limb **tip**, in A. Cam (B x −83.5…−60.3). Read in the rework session from `LimbClamp.SLDPRT`, `ExtLimbClamp.SLDPRT`, `LimbClampSpacer.SLDPRT` (each opened alone, read-only); upper left and lower left limbs placed with the CAD-01 Load transforms. The right-hand mirror parts (MirrorLimbClamp…) were not read. Snapshot key `limb_tip_clamp`. Frame: **a** along the limb's straight tip (50.0, `D5@Sketch1@25mm Limb`), 0 at the limb's end face, negative toward the root; **m** across the thickness (+m = tension face); **w** across the width.

| Item | Value | Source |
|---|---|---|
| What it is | U-shaped 6061-T6 block; its slot takes the last 20 mm of the limb. ExtLimbClamp, screwed on its tension side, completes the split Ø6.05 bore of the cam axle | `D1@Boss-Extrude1@LimbClamp` 20.0, `D1@Sketch2` 6.05 |
| **Faces that bear on the limb** | both slot walls, flat on flat: one on the tension face, one on the compression face, each a −20.0…0 (flush with the limb's end) × the limb's 20 mm flat, 400 mm² per face (397.6 lower left) | part faces |
| Gap / squeeze | **0**: slot 5.0 = limb 5.0, no clearance and no squeeze | `D2@Sketch1@LimbClamp` 5.0 |
| Across the width | the limb lies between two R 2.5 seats: the closed end of the slot and LimbClampSpacer. Upper left: touches the spacer, 0.1213 clear of the slot end. **Lower left: the slot end of LimbClamp-2 overlaps the limb's edge radius by 0.1213** (limb edge top z_B 16.8002, seat top 16.6790), spacer 0.2426 clear. A. Cam sits 0.1213 low in z against the limb pair | face axes; mesh z extents agree; the same 0.1213 as PX2 `Parallel2` (CAD-02 change log) |
| Edges next to the limb | where the limb leaves the clamp (a = −20.0) both slot walls end on the plain end face: **two sharp 6061 edges**, one per limb face. No fillet or chamfer face lies within 0.3 mm of them. The part's `Fillet1` R 3.0 is at the axle boss, `Fillet2` R 4.0 at the legs' free corners, `Chamfer1/2` 0.5 on outer edges | self-check `tip_clamp_exit_edges_carry_no_fillet_or_chamfer` |
| Slot walls | **2.0 mm** thick (6061), on the 2.0 mm line of the audit standard's part-sanity table | `D3@Sketch1@LimbClamp` 2.0 |
| Clamp screws | two Ø4.1 holes through both walls and the spacer, 12.0 apart, beside the limb's edge, not through the limb | `D3@Sketch3` 4.1, `D2@Sketch3` 12.0 |
| Cam axle bore | Ø6.05, axis along w at a −10.0, m +7.75: bore surface 2.225 from the limb's tension face | `D1@Sketch2` 6.05 |
| 25 vs 20 mm (BAL, CAD-1796091403) | the slot is closed by the spacer, not by a pocket: seat axes 20.1213 apart. A 20 mm limb would need a spacer 5 mm deeper. Reported, not decided | derived |

## 2. String seat (TRIG-1796081896, for TRIG-13)

**The hook** (PlateSliderV3 `Sketch1`, cut through the 1.9 mm plate; arc centres in C *(CAD-02)*). It is **one straight wall on the front (+x) side of the string with an R 1.5 quarter arc at each end, open to the rear**. There is no rear wall: it is not a 3.0 wide channel; 3.0 is the string diameter the two arcs fit.

| Feature | Value |
|---|---|
| Lower arc `Arc13` | R 1.5, centre C(−2.6559, 18.6693), spans −79.8°…10.2° from C +x: below and in front of the string |
| Wall `Line14` | 2.0905 long, from C(−1.1795, 18.9344) to C(−1.5489, 20.9919), **tilted 10.18°** from C z, leaning rearward at the top |
| Upper arc `Arc14` | R 1.5, centre C(−3.0253, 20.7268), spans 10.2°…100.2°: in front of and above the string; then the lip `Arc11` R 0.8203 |
| Rear side | nothing within 3.0 mm behind the wall. Below, the lower arc is continued 0.5 rearward by a tangent flat (`Line13`), then the tip face (`Line11`, 0.8) |

**Two seats, by friction** (pull along C +x, carriage upright at full draw: `assumed` load direction). The pull presses the string on the wall; it slides down the wall only if string-to-hook friction is below tan 10.18° = **0.180**. The North Star range goes to 0.30, so both are possible, and the CAD does not decide between them (`assumed` choice):

| Seat | String centre (C) | z_B at full draw | Condition |
|---|---|---|---|
| Low friction | **C(−2.6559, 18.6693)** = lower arc centre | 24.6693 | μ < 0.180: slides down, bears on the lower arc |
| No sliding | **C(−2.7851, 19.3888)**, 0.731 up the wall | 25.3888 = the Load string plane *(CAD-02)* | μ > 0.180: stays on the wall at the string-plane height |

The two differ by **0.72 mm in z** at the handover to the nut.

| Point (C) | Along the wall from the lower centre | Off the axis, toward the wall | To the low-friction seat | To the no-sliding seat |
|---|---|---|---|---|
| Handoff C(−2.8, 19.5) | 0.843 | 0.005 | 0.843 | **0.112** |
| latch_contact rear pin + (−1.921, 18.813) | 0.012 | **0.749** | 0.749 | 1.038 |

The handoff point is where the string sits when it does not slide, to 0.11 mm. latch_contact's point puts a Ø3 string 0.75 mm into the front wall: not a seat at any friction. The first submission gave the lower arc centre as the seat for "any +x pull" in a "3.0 wide channel"; that holds only below μ 0.180 and is withdrawn (audit finding 2).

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
| String seat | two seats (§2): C(−2.6559, 18.6693) for μ < 0.180, C(−2.7851, 19.3888) for μ > 0.180; which applies is `assumed`. Wall axis point nearest the handoff C(−2.8049, 19.4991) *(CAD-02)* | PlateSliderV3 Sketch1 `Arc13`, `Arc14`, `Line14` |
| Carriage plate thickness | 1.9 | `D1@Boss-Extrude1@PlateSliderV3` |
| Carriage plate y band | 8.1…10.0; **T y 10.0 is the outer face** (sketch plane, part z = 0; the extrusion goes 1.9 toward −y). Mirror −10.0…−8.1 | part faces |
| Slider flat / across flats / bore | 3.0 / 4.1 / 3.0 (Trimmed: flat 1.8) | `D2`, 2 × `D1` 2.05, `D3@Sketch1` of the slider parts |
| Wall clearance | 0.05 per side: straight (4.2 − 4.1)/2, curve inner 17 − 14.9 − 2.05, curve outer 0.04995 | derived from slot faces and slider dimensions |
| Groove floor z, nut latched | **22.5004** (latched = nut part axes parallel to B, change log §10); saved pose 22.52…22.59 (nut turned 0.749°) | `Cut-Extrude1` R 1.5 floor at part y 6.5004 (`D1@Sketch2` 1.5, `D2@Sketch2` 4.884), pivot z 16.0 |
| Nock tang width | **not readable**: no bolt or nock part in the CAD (change log §10). The CAD has the 3.0 groove only; the as-built preset's 6.0 tang has no CAD counterpart | |
| Rear slot rear end | end-arc centre x −184.9697, all four plates | §5 |
| Pin paths, travel limit | *(CAD-02 `pin_paths.as_drawn`, `rear_pin_travel_limit`)*: PinPaths rear line −183.5197…−19.1797; PinPathsLocal rear line to −18.1797; RearPin_TravelLimit 0…165.340, saved 164.342 | |
| Limbs | 4 parts (Limb-1…4), 2 per side | A. Riser |

Every value in this table that is not marked *(CAD-02)* is computed by the builder from the raw part reads (`part2_*.json` dimensions and faces, `latch_NutV2.json`), not typed: self-checks `pin_dimensions_from_raw_sketch`, `slider_stadium_same_on_the_three_plain_sliders`, `carriage_plate_band_from_faces`, `carriage_holes_equal_CAD02_pins_at_stow`, `wall_clearance_0.05_per_side`, `groove_floor_z_latched_from_raw_face`, `limb_root_literals_equal_raw_dims`. The closer rod's C(5.3225, 11.0) is now computed from the pin axes and compared with CAD-02 (`closer_rod_C_computed_vs_CAD02`).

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

**Edge treatments** (faces they join, B, saved pose). Normals are **outward** normals: direction from the CAD face, sign from the CAD-01 mesh of the same part (the raw `PlaneParams` normal has no defined side; the first submission used it unsigned and misnamed three faces, audit finding 3).
- **NutV2.** `Fillet1` R 0.5: the two claw tips (side face ±3.4 × sloped claw face, outward (−0.94, 0, 0.33) × R 5 top; x −182.9…−182.2, z 28.6…28.9) and the head's rear edge across the full width at x −189.9, z 19.6…20.1, between the head's rear face (outward −x) and the **sloped top of the head (outward (−0.42, 0, 0.91): faces up and to the rear)**. `Fillet4` R 0.5: torus round the groove mouth, z 22.3…27.6. `Fillet5` R 1.5: groove wall tops at the claws, z 26.7…28.3.
- **Sear.** `Chamfer1` 0.2 × 45°, two edges across the full width: the **lower front edge of the nose** (x −190.22…−190.02, z 16.93…17.10), between the **underside flat of the nose (outward (−0.10, 0, −0.995): faces down, the sear's material is above it; x −191.135…−190.222)** and the **nose's end face (outward +x**, x −190.02, z 17.10…17.91); and the tail's lower front edge (x −207.29…−207.10, z 6.31…6.40), between the tail underside (outward (−0.36, 0, −0.94)) and the tail's front step (outward +x). `Fillet1`, `Fillet2` R 3.0: top corners of the body. The two side faces are y −5.25 (outward −y) and y +5.25 (outward +y).
- **TriggerLeft** (TriggerRight is derived and carries the mirrored R 0.25 at the catch). `Fillet1` **R 0.25**: catch edge (catch face, outward −x × R 5 top), x −206.94…−206.67, z 7.98…8.24. `Chamfer1` 0.5: short blade edge at x −232.9. `Chamfer3` 0.5: two rear-tab edges. `Chamfer4` 0.5: blade outer edges at |y| 3.25…3.85 along the R 46 / R 45.5 finger front. `Fillet4` R 3.0, `Fillet6` R 2.0: inside corners. **`Fillet7` R 20.0**: blends the |y| 3.75 step face into the blade (x −231.9…−219.8, z −25.1…−6.9). **`VarFillet1`** 0 → 5 → 1 mm (D0 1.0, D01 5.0, D02 1.0, D03 1.0, D04 0, D05 0) along the blade front between |y| 2.75 and 3.75.

**The two contacts, by the surfaces they sit on** (saved pose; nut, sear and triggers are free in the CAD, so this is not a solved latched pose):

| Contact | Side | Surface | On an edge? | Treatment |
|---|---|---|---|---|
| Nut–sear, B(−191.372, 16.930) / (−191.382, 17.024) *(CAD-02)*, gap 0.095 | nut | the **corner** between the lobe flat (outward up, x −191.372…−189.872) and the R 5.4652 body about the pivot; the point is the rear end of the flat | yes, across y −3.4…3.4 | **none**: a plain corner (nearest treated face 3.06 mm away) |
| | sear | the **concave R 1.25** of the nose's notch, axis B(−191.261, 15.780) (`Sketch1` arc; `D2`, `D8`, `D14@Sketch1` are all 1.25, which one drives it was not read); **0.25 mm past the rear end of the nose's underside flat, which is 0.92 mm long** | no | not on an edge; `Chamfer1` is 1.16 mm ahead |
| Sear–trigger, B(−206.929, 8.161) / (−206.883, 8.146), 0.049 (mesh vertices) | sear | the **concave R 1.25** of the tail's notch, axis B(−205.813, 7.597) | no | not on an edge; tail chamfer 1.8 mm lower |
| | trigger | the catch edge = **`Fillet1` R 0.25** | yes | R 0.25 (`D1@Fillet1@TriggerLeft`) |

So in the saved pose the nut bears with an untreated corner on the sear's notch radius, just past a 0.92 mm flat: not flat on flat. This is the pattern of North Star case law "trigger v1"; TRIG-13 should look at it first (request filed). Overlap in y at nut–sear: nut −3.4…3.4 at the lobe (its groove is in the head, z ≥ 22.5), sear −5.25…5.25 → **6.8 mm** *(CAD-02)*; section `CAD-09_figures/nut_sear_section_x.png` (left panel: sear above z 17.0, nut below 16.93). Sear–trigger runs across the full 10.5 mm.

**Sear `Sketch3`** is the last feature of the part and no feature uses it (D1 3.0, D2 2.5, D3 1.5: a stadium 5.0 wide, centres 1.5 apart). Possibly an unfinished pocket; purpose not readable.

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

Rework session (2026-12-01, after audit #1): SolidWorks lock taken and released; three part files (`LimbClamp`, `ExtLimbClamp`, `LimbClampSpacer`) opened one per call with `OpenDoc6(..., 3)`, closed, file times identical before and after (recorded in `part3_*.json`); no assembly opened, no rebuild. After it: `find Assemblies Components Fasteners Bearings -type f -newer Assemblies/PX2.SLDASM` prints nothing and no `~$` lock file exists under PX2 (the first submission's report said the two kills had left some; none exist now).

First session:

Part files opened `OpenDoc6(..., 3)` (Silent|ReadOnly) and closed; A. Riser and PX2 opened read-only. PX2 shown in Preload once and rebuilt in memory once, each time closed with `CloseAllDocuments(True)` unsaved and reopened. `PX2.SLDASM` file time 1796018673.264 (2026-11-30 07:04:33) before and after; it is still the newest of the 159 SolidWorks files under PX2. SolidWorks was killed twice on long read calls (logged); nothing was open for writing.
