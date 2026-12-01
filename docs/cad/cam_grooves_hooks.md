# Cam grooves, hook bearing edge, right-hand tip clamps (CAD-11, read-only)

2026-12-01, MSI. Source: part documents opened read-only one at a time (LeftCam, MirrorLeftCam, PlateSliderV3, PlateSliderV3_M, NutV2, SliderSpacer, LimbClamp, MirrorLimbClamp, ExtLimbClamp, MirrorExtLimbClamp, LimbClampSpacer, MirrorLimbClampSpacer, 25mm Limb), closed unsaved. PX2.SLDASM not opened. Placement from the CAD-01 SolidWorks transforms (Load). All values are CAD geometry (sketch entities, feature dimensions, analytic faces); derived numbers are computed from them by `data/cad_exports/tools/build_cad11.py` (29/29 self-checks). Nothing is measured; no mesh is used. CAD-09's snapshot (`2026-12-01_asbuilt_2.json`) was merged after these reads; where it gives the same quantity it is cited and compared in section 5.

Data: `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`. Raw reads: `data/cad_exports/2026-12-01_CAD-11_raw/`.

## 1. Cam tracks (cam frame = LeftCam part x-y, the frame of the twin's snapshot)

![cam tracks](cam_grooves_hooks_cam.png)

The groove section is the same on both tracks. It is 3.0 wide (D2@Sketch4 / D2@Sketch3) and 1.5 deep (D1), measured from the outline inward. Both bottom corners carry Fillet4 R1.49, so the bottom is almost a semicircle centred 0.007 mm inside the outline. A Ø3 cord therefore sits with its centre on the outline, which is the pitch curve. The lips have no edge break (90°).

### Primary (CompCurve2 → Cut-Sweep2)

The twin's R6 corner from 180° to 61.9° is not what the part has. Going outward from the fixed point (0.439, −32.507):

| # | Entity | Geometry | Length | Groove |
|---|---|---|---|---|
| 1 | R33 arc | centre (0.4394, 0.4932), 270° → 180° | 51.836 | yes, bottom R31.5 |
| 2 | flat | x −32.5606, y 0.4932 → 7.3720 (direction +y from R33 to R6) | 6.879 | yes, bottom plane x −31.064 |
| 3 | R6 arc | centre (−26.5606, 7.3720), 180° → **132.079°** | 5.018 | yes, bottom R4.503 |
| 4 | straight, tangent | (−30.5815, 11.8253) → (−13.4761, 27.2698), direction (0.7422, 0.6702) | **23.046** | yes |
| 5 | R8 hub arc | centre (−8.1149, 21.3320), 132.079° → −21.794° | 21.485 | yes, bottom R6.503 |
| end | groove cap | (−0.6867, 18.3618) | | flat end cap where the hub meets the flank line |

- **Guided length** from the fixed point to the groove end: **108.264 mm**. The twin's track is 71.083 mm. The CAD agrees with the twin over the first **63.733 mm** (up to 132.079°).
- **Twin's R6 from 132.079° to 61.9°.** The part has this arc as an outline of Sketch9 only, and it lies inside Boss-Extrude7. No body edge and no groove follow it. The auditor's mesh read is confirmed: 131.82° against 132.079°, a 23.03 mm flat against 23.046, and a "corner R 6.51", which is the R8 hub's groove bottom, 6.503.
- **The other end.** Past the fixed point the groove continues: R10 → line 9.386 → R4 (Fillet2) → R7.5 axle hub, sweep ending at (0.5638, 7.4788), 85.689°. Fillet4 rounds that end (z-axis cylinder r 1.49, axis on the R7.5 pitch at 74.20°), so a seated cord reaches 74.20° only; the depth falls to 0 at the cap. This is the anchor side, beyond the fixed point: no consequence for the wrapped track (audit CAD-11.1 F1). The R8 hub end (−21.794°) has no such round: the cap meets the full-depth floor.
- **The flat that begins at 180°** is grooved over its whole 6.879 mm. So is the R33 arc. At the rear stop on the hooks the string leaves the R6 at 179.94° (STR-09, request SUP-1796099306) and then lies in a groove on the flat and on R33. No groove ends inside that range.

### Cable (CompCurve1 → Cut-Sweep1)

- **R28** (centre (−3.8771, −0.4287)) ends at **56.528°**; the twin has 56.5.
- **What follows R28.** An **R5 corner**, centre (8.8080, 18.7569). It is internally tangent: the centre is 23.000 from the R28 centre, on the same ray. Cut-Sweep1 runs on it 56.53° → 166.12° about its own centre (9.564 mm) and ends at (3.9540, 19.9565), where the flank line to the axle begins. The groove has **full depth (1.5, bottom R3.50) only from 56.53° to 148.80°** (8.052 mm). Fillet4 rounds the floor/end-cap corner with a z-axis cylinder r 1.49 whose axis lies on the R5 pitch at 148.80° (= 166.12° − 17.32°; asin(1.49/4.9935) = 17.36°). From there the floor rises along the round: depth below the outline 1.41 at 155.7°, 1.18 at 160.9°, 0.84 at 164.4°, 0.33 at the cap at 166.12°, solid beyond (key `cam.cable_track.end_rounds`).
- **Can a cable bear on R5?** Yes, seated, from 56.53° to **148.80°**, with the cord centreline on R5.0. Between 148.80° and 166.12° a Ø3 cord centred on the pitch is partly in solid: it is not seated there and would ride up the end round. Key `cam.cable_track.R5_corner.a_to_deg` is now 148.798 (the sweep end is `sweep_end_deg` 166.119). The first version of this document said "grooved to the same depth" to 166.12°; that was wrong (audit CAD-11.1 F1).
- **Guided length** from the cable fixed point (5.534, −14.684) to the last seated cord position (148.80° on R5): **69.073 mm** (`length_fixed_point_to_last_seated_cord_mm`); to the sweep end 70.584 mm. The twin's R8 + R28 is 61.003 mm. In every STR-02.2 solve the cable leaves R28 at −6.8° to 48.7°, so it never reaches R5 today. The other cable end, on the R7.5 axle hub past the fixed point, has the same kind of round (seated to 126.34°, sweep end 114.85°).

### Both sides

MirrorLeftCam is a MirrorStock of LeftCam. All 303 analytic faces match after z → −z, and the volumes are 7099.237 / 7099.230 mm³. The −y cam has the same tracks, with a difference of 0.

Two other full-circle grooves exist and are not string tracks of the twin:
- Cut-Revolve1, round the R6.45 hub at (16.351, −7.859), primary layer;
- Cut-Revolve2, round the R8 hub, cable layer.

## 2. Carriage hooks

![hook section](cam_grooves_hooks_hook.png)

### What the string touches

- **The seat notch.** Each plate (PlateSliderV3-4 at y 8.1…10.0; PlateSliderV3_M-2 at y −10.0…−8.1, 1.9 thick) has a rear-facing seat notch drawn in Sketch1.
  - The notch is two R1.5 quarter arcs (D14) joined by a straight, under an R0.82 upper lip.
  - The straight leans back 10.18° from z_C.
  - At the height of the notch bottom the plate exists only for x_C ≥ −1.156.
- **Where the cord seats** depends on cord-to-plate friction (CAD-09 `string_seat.friction_limit`, cited; same Sketch1 arcs). Pulled toward the cams, the cord bears on the forward straight, which leans 10.18°:
  - below μ 0.1795 = tan 10.18° it slides down into the lower R1.5 arc, cord centre **C(−2.656, 18.669)**;
  - above it, it stays on the straight at the string-plane height, **C(−2.785, 19.389)**, 0.731 up the notch axis.
  - Which one applies is `assumed`: the CAD holds no friction value.
- **Where the cord leaves each plate.** At the outer face, **|y| = 10.000**, round the edge between the notch surface and that face.
- **Edge break: none (sharp, 90°).** All PlateSliderV3 fillets have their axes along the plate normal, so they round profile corners only:
  - Fillet1 R3.5 ×3, Fillet3 R1, Fillet4 R0.5, Fillet5 R3.
  - There is no chamfer.
  - PlateSliderV3_M is a derived Stock of V3. Its only addition is a Ø3 hole with a 1.5 × 45° countersink for M3x20 Countersunk-1.
- **+y against −y.** No difference in the hook: same profile, and face levels symmetric to 1e-4 mm.

| Point | C | Off the notch axis | Note |
|---|---|---|---|
| notch bottom (seat for μ < 0.1795) | (−2.656, 18.669) | 0 | CAD |
| no-sliding seat (μ > 0.1795, CAD-09) | (−2.785, 19.389) | 0 | 0.731 up the notch |
| handoff seat | (−2.8, 19.5) | 0.005 | 0.843 up the notch, 0.112 from the no-sliding seat |
| latch_contact seat | (−1.914, 18.760) | **0.746** | a Ø3 cord drawn there overlaps the plate by 0.746 mm, at either seat. CAD-09 takes the point from another twin key, (−1.921, 18.813), and gets 0.749 |

**Bearing edge in frame B**, at the height of the seated cord:
- Load saved pose (stowed): (−4.322, ±10.0, 17.798).
- Full draw, using the CAD-02 offline placement (not a SolidWorks solve): (−181.974, ±10.0, 24.934) at the notch-bottom seat, (−182.103, ±10.0, 25.654) at the no-sliding seat. The edge y (±10.000) and its sharpness are the same for both seats.
- With the carriage upright, the seated cord centre is at z_B 24.67, which is 0.72 below the CAD Load string (25.389).

### Kink construction (audit STR-09.2 O2)

One rule for both holders: a centreline arc of radius 1.5 + edge break, centred on the edge's centre of curvature.

| Holder | Edge | Arc centre \|y\| | Arc R |
|---|---|---|---|
| hooks | sharp edge at 10.000 | **10.000** | 1.5 |
| nut, same rule | concave R2.25 face (centre B(−184.105, 25.083)), edges at ±3.4 broken by Fillet4 R0.5 | **2.900** | 2.0 |
| nut, CAD string sketch (today's twin) | corner at 3.4 + 1.5, R1.5, 85.08° turn | 3.5236 | 1.5 |

### Between the plates (y −8.1 … 8.1)

| Part | Where (C) | Touches the cord? |
|---|---|---|
| SliderSpacer-1 (16.2 long, y ±8.1, gap 0 to both plates; clamped by M3x20 Countersunk-1 into V3's M3 tapped hole) | full outline (straight sides and R3 arcs) x 2.18…9.28, z 21.40…26.91 (top flush with the plate top 26.91) | no, least gap **5.605** (notch-bottom seat, to the R3 corner at C(3.198, 22.696)), **5.327** (no-sliding seat) |
| 3x7.5 Dowel-1/-2 (closer-rod stubs, y ±10 → ±2.5) | (5.32, 11.0) | no, 7.7 below |
| 3x33 Dowel-2 (rear pin) | (0, 0) | no |
| anything at \|y\| 5.352 | none | 5.352 was the 2026-11-29 string-sketch kink at a 5.25 nut face (CAD-02) |

### What backs the plates against a load along y toward y 0 (audit STR-09.2 O3)

- **SliderSpacer.** It is a compression strut over the full gap (gap 0). Its nearest point is 4.84 forward of, and its lower edge (R3 arc) **2.73** above, the notch bottom. The first version said 2.89 and gaps 5.85 / 5.49: it took the straight-side ends only and did not subtract the cord radius at the R3 corners (audit CAD-11.1 F2). STR-12 quoted the 2.89; the correction went to STR by request.
- **Body MidPlateV2.** Outer faces at y ±7.5 (CAD_CHANGES_2026-11-29 step 1, cited, not re-read), 0.6 inside the plate inner faces. Body top at z_B 23.0, which is z_C 17.0 with the carriage upright.
- **Free height of each plate above the body top:**
  - 1.669 to the notch bottom;
  - 2.389 to the no-sliding seat;
  - 2.500 to the handoff seat;
  - plate top at z_C 26.91.
- **Rear pin.** 3x33 dowel through both plates at C(0, 0). The 4.3x0 slider inner end is at y ±3.2.
- **Both sides are the same.** Which of these parts carries the side load is not computed here.

## 3. Nock

No bolt is modelled. None of the 211 components is a bolt or nock. BoltSpring is hidden, and BoltGuide is a body part. **The nock width where the string bears, and its y position, have to be asked of Gabriel.**

## 4. Right-hand tip clamps (request CAD-1796104425)

- **The parts.** MirrorLimbClamp, MirrorExtLimbClamp and MirrorLimbClampSpacer are MirrorStock copies of the left parts, with identical volumes. The slot is 5.0 wide (LimbClamp Sketch1 D2) and 20 long.
- **Mirror planes,** derived from the SolidWorks transforms of each original/mirror instance pair: LimbClamp and LeftCam about **y 0.0000**; limbs 1/3 and 2/4 about **y −0.0500**. The mirror features themselves were not opened.

| Clamp | Limb | Slot walls m | Interference | Clearance | Clamp end past limb end |
|---|---|---|---|---|---|
| LimbClamp-1 | Limb-1 | −2.5000 / +2.5000 | 0 | 0 | 0 |
| LimbClamp-2 | Limb-2 | −2.5000 / +2.5000 | 0 | 0 | 0 |
| MirrorLimbClamp-1 | Limb-3 | −2.5907 / +2.4093 | **0.0907** | 0.0907 | **0.0422** |
| MirrorLimbClamp-2 | Limb-4 | −2.5907 / +2.4093 | **0.0907** | 0.0907 | **0.0422** |

- The auditor's mesh figures are confirmed to 1e-4: −2.5906 / +2.4094 and 0.0423.
- Over the 20 × 20 flat the interference is 36.3 mm³ per limb.
- `limb_tip_clamp` "gap 0, no squeeze" holds for the left limbs only.

## 5. Cross-check with CAD-09 (`2026-12-01_asbuilt_2.json`)

CAD-09 merged at 12:21, after this task's part reads (10:13 to 11:00). The two reads are independent: different scripts on the same part documents. Where CAD-09 gives the same quantity it is cited and compared below, under key `cross_check_CAD_09`. Nothing was re-read in SolidWorks for this. Five builder checks cover it (`CAD09_*`).

| Quantity | CAD-11 | CAD-09 | Difference |
|---|---|---|---|
| Hook lower / upper R1.5 arc centres, C | (−2.6559, 18.6693) / (−3.0253, 20.7268) | same (`string_seat.hook_C`) | 0 |
| Notch straight lean | 10.178° | 10.178° | 0 |
| Plate y bands | 8.1…10.0, −10.0…−8.1 | same (`carriage_plate`) | 0 |
| Handoff seat, distance up the notch axis | 0.8431 | 0.8431 | 0 |
| latch_contact overlap with the front wall | 0.7463 at (−1.914, 18.760) | 0.7487 at (−1.921, 18.813) | 0.0024; two twin sources for the point, 0.05 apart |
| Left tip clamps: walls on limb faces, 20 long, flush with the limb end | yes | yes (`limb_tip_clamp`, left limbs only) | 0 |
| Primary track R33 / flat / R6 / straight, lengths | 51.8363 / 6.8788 / 5.0183 / 23.0462 | CAD Preload string sketch Arc6 / Line3 / Arc7 / Line4, same lengths (`strings.Preload`) | 0; R33-to-R6 centre distance 27.8625 in both |
| Nut kink reference | tangent-line corner at face 3.4 + 1.5 (D3) | D3 1.5 from the NutV2 claw vertex at y 3.4 | same |

What CAD-09 adds, adopted here: **the friction-dependent seat** (μ limit 0.1795 and the no-sliding seat). This task's first text said a forward pull always seats the cord at the notch bottom. That holds only below μ 0.1795.

What the comparison adds: **the CAD's own Preload primary string runs on the straight.** It wraps R6 for only 5.018 mm, to 132.08°, then lies along the 23.046 straight. The CAD string model and the cam groove agree with each other, and both disagree with the twin's R6 to 61.9°.
