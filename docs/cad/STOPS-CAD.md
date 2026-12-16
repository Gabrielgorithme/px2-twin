# STOPS-CAD: CAD change log (2026-12-15)

TRIG-STOPS' nut stop (design F) and the sear stop of TRIG-STOPS2 §7 (design S with the tooth on all three sear plates
and the eccentric sleeve), applied in Gabriel's SolidWorks. Spec: run2/specs/STOPS-CAD.md. Record:
data/cad_snapshots/2026-12-15_STOPS-CAD.json. Twin re-read: audit_out/stops_cad/2026-12-15_stopscad.json.

**Backup** (before the first save): `OneDrive\PX2\_backups\PX2_backup_2026-12-15_STOPS-CAD_run2.zip`, 220 files,
testzip OK, every zipped file's SHA-256 equal to the live file; zip SHA-256 c25195ed…84f5.

Frames: frame B = PX2. Plate sketches: sx = −z_B, sy = x_B + 235.8867 (MidPlate2 Sketch10, MidPlateV2 Sketch19),
sy = −(x_B + 235.8867) in OutPlateV2 Sketch7. Sear sketch (u, v): x_B = −195.4327 + v, z_B = 9.5901 − u.

| File | Edit | Volume mm³ before → after | Checks |
|---|---|---|---|
| SliderBody_MidPlate2 | Sketch10: the Ø2 sear-stop and nut-stop arcs deleted; new Ø3 sear-stop hole at B(−202.5, 14.18) and nut-stop hole at B(−192.0, 22.4), each dimensioned from pin D; pin D Ø2 → Ø3. New `Sketch_NutStopBoss` (Ø6 on B(−192.0, 22.4), Top Plane) + `Boss-NutStopBoss` blind 3.0, rolled in before Sketch10; `Fillet-NutStopBoss` R1.1 on the two concave junctions | 8111.991 → 8110.321 | inventory_diff: holes Ø2→Ø3, + boss faces; "concave R1.000 4 → 1" = of the four Ø2 holes (sear stop, nut stop, pins C and D) three became Ø3, pin C stays; flat_mill z: 0 FAIL |
| SliderBody_MidPlateV2 | Sketch19 the same; boss blind 4.0 before Sketch19; fillet R1.1 | 12688.921 → 12686.899 | same diff line; flat_mill z: 1 FAIL, pre-existing (Cut-Slots / Cut-StowGroove) |
| SliderBody_OutPlateV2 | Sketch7 the same (Arc5/Arc6 deleted, Arc10/Arc11 Ø3, pin D Arc8 Ø3); boss blind 2.0 before Sketch7; fillet R1.1 | 7855.870 → 7854.757 | flat_mill z: 1 FAIL, pre-existing (Boss-Extrude2 / Cut-Extrude3); WARNs on the detent grooves, pre-existing |
| MirrorSliderBody_MidPlateV2, MirrorSliderBody_OutPlateV2 | rebuilt, follow their parents | 35.650 g / 21.208 g | — |
| IgliCoating | NutPinHoleSketch Arc2 Ø2 → Ø3, moved onto the new nut stop (D5 6.4, D6 6.0133). It cuts nothing: the liners start at part Y 53.4 | 1196.046 → 1196.046 | — |
| Sear | Sketch1: Line26 deleted, Arc21's start moved, the centre-plate tooth added as 13 lines and arcs (docs/stops_cad/tooth_geom.json `centre`), sketch_define, radii rounded. CheekSketch: cheek tooth revision 2 (nose r0.5 at (−9.77, 0.3253), 50° flank, R0.75 into head Arc2), Line2 and D22 deleted, sketch_define. New `Sketch_LobeStep` (Top Plane: R4.951351 about the pivot, tangent R3.45 about the sleeve centre (−4.9099, −6.8173), three lines) + `Cut-LobeStep` (start offset 1.75 = y +3.5, through all toward −y) | 708.667 → 791.939 (5.528 → 6.177 g, 1.7225 42CrMo4) | 3 bodies, rebuild clean; Sketch3 is the pre-existing suppressed sketch. inventory_diff face counts move because the body order changed (body0 is now the centre plate). flat_mill z: 0 FAIL; WARN R0.75 (cheek junction: his 0.75 end mill) and R1.05 (pre-existing) |
| SearSpring | Sketch2 D2 4.92 → 5.5: leg S1's tip 7.0 from the coil axis | → 90.610 | — |
| StopDowel3x24 (new) | copy of StopPin2x24, Ø3 × 24, Alloy Steel, ISO 8734 3 m6 × 24 hardened | 168.854 | — |
| NutStopSleeve (new) | OD 6.5, ID 3.0, L 10.6, "Rubber" for TPU 95A | 276.814 | — |
| SearStopSleeve (new) | OD 6.5, bore 2.9 with its centre 0.40 off the OD's, L 8.35, chamfer 0.3, mark notch, "Rubber" | 220.747 | — |
| SearSpringSpacerA / B (new) | OD 5.0, ID 3.1, L 5.675 / 0.525, "PET" for PETG | 68.595 / 6.346 | — |
| A. Slider | StopPin2x24-1/-2/-4 → StopDowel3x24-1 (sear stop), -2 (nut stop), -4 (pin D), concentric to the Ø3 holes; StopPin2x24-3 (pin C) kept. SearSpring Distance56 12.5 → 9.925 (spring +2.575 in y). Sleeves and spacers mated (Distance83, Coincident164/166, angle mate 52° on the sear sleeve's mark) | — | 0 errors; only the intended components moved |
| PX2 | rebuilt in Load and Preload, saved | — | What's Wrong empty in both |

**STEP** (after the last save): one `.step` per changed or new part in `OneDrive\PX2\STEP` (13 files), plus
`PX2_2026-12-15.STEP` by cad_sync.

**Interference** (body copies rotated about +y through the pivot, intersect volumes; trigger latch parts excluded as
CAD-D4 designed contact):
- sear sweep +3.2 … −49°: sleeve at +1.9° (0.0007 mm³, the close stop) and first at −34.0° (none at −33.8°: spec
  −33.9 ± 0.5); bare dowel at −49° (0.39 mm³, through the sleeve); leg S1 on the rib (preload, 0.09-0.92 mm³: the
  solid spring is not deflected). No contact with the nut sleeve or the Tensioner at any angle.
- nut sweep −1 … 57°: nothing until the sleeve at 42.85° (0.0002 mm³; spec 42.85 ± 0.8); bare dowel at 56.5°.
- poses: cocked 0/0 (only the nose dowel on the nut's catch, 1e-5 mm³); fired sear −34 / nut 42.0, 42.85, 43.7: none;
  release sear −34 / nut 20: none.
- bosses vs everything outside A. Slider, Load and Preload: none. Pre-existing and unrelated: Tensioner-1 overlaps the
  MidPlateV2 pair by 4.06 mm³ each at x −226…−220.
