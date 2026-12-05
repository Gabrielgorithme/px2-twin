# CAD-CARW change log: CAR-W's carriage plates drawn in SolidWorks (2026-12-05)

Scope (`run2/specs/CAR-W.md`, CAD-CARW): draw `docs/cad/CAR-W_design.md` sections 1-4 on `PlateSliderV3`, its mirror
`PlateSliderV3_M` and `SliderSpacer`; carriage plates clear MidPlate2 by >= 0.5 mm; travel check; interference table;
front tuck-in grooves. Frame B = PX2 world (Load); frame C = carriage (x forward, z up, origin on the rear pin; on the
upright stroke x_C = x_B - x_pin, z_C = z_B - 6.0). All values `from CAD` (SolidWorks 33.5, nominal) unless labelled.
Snapshot: `data/cad_snapshots/2026-12-05_CAD-CARW_carriage.json`.

Backups: `OneDrive\PX2\_backups\PX2_backup_2026-12-05_CAD-CARW_run2.zip` (19:14, before the first session's first edit)
and `..._CAD-CARW_run2_round2.zip` (20:00, before this session). Scratch: `C:\PX2work\cad_scratch\cad_carw\`.

## Who did what
- **First session (w2, 19:14-19:59):** Sketch1 of `PlateSliderV3` (string window with the R1.8 post, front-top
  extension, MidPlate2 relief), head (`Sketch_CARW_Head`/`Boss_CARW_Head`, 4.2), tooth (`Sketch_CARW_Tooth`/
  `Boss_CARW_Tooth`, 2.0), fillets R1.5 string round / R1.0 tooth root / R1.1 tooth front / R0.3 channel edge breaks,
  `M2.5 Tapped Hole1`, and in `PlateSliderV3_M` the Ø4.8 x 2.6 counterbore with the Ø2.7 hole. It paused for Gabriel.
- **Gabriel, 19:45-20:09 (`run2/specs/CAR-W.md`):** lengthened the tooth to **x_C 8.00** (CAR-W: 4.00, sketch `D1` 8),
  added `Chamfer1` (about 2 x 2 on the tooth front) and `Fillet8` (R0.5 on the lane window edges). Taken as given.
- **This session:** everything below.

## Changes (this session)
| part / file | change | why |
|---|---|---|
| `PlateSliderV3` Boss-Extrude1 | contour selection restored to the backup's: the closer-stub and rear-pin circles filled (bored later by Cut-Extrude3), the **front-pin Ø3 hole open again** | the first session's Sketch1 edit had moved the selection onto the front-pin circle: the Ø3 front-pin hole at C(20.0, 11.0) was gone, and Concentric75/76 broke. Volume -13.43 mm³ = π·1.5²·1.9 |
| `PlateSliderV3` Sketch1 | "Fix" on Line11's end deleted. `sketch_define` added D36 1.2287 / D37 1.6912, the lower channel arc's centre from the upper one (the CAD-11 positions, moved 0). **D10 0.5 -> 0.4**: the lane's short rear edge under the channel (Line11) moves 0.099 forward. Corner C(-2.742, 16.317) -> (-2.643, 16.335); the lip Line13 is 0.40 | MidPlate2's 75° front face was 0.463 from that corner at the rear stop (< 0.5) |
| `PlateSliderV3` Sketch1 | **D19 R4.75 -> R4.70** (rear boss around the Ø4.98 bore) | the boss sat 0.4994 from MidPlate2 at the stop (CAD-C's "0.5 boss relief", 0.6 µm short). Wall to the bore 2.21 (>= 2.0) |
| `PlateSliderV3_M` | rebuilt (Stock + Mirror1 follow the master), saved | follow Gabriel's tooth and the edits above |
| `SliderSpacer` | Boss-Extrude1 now starts 4.2 off its sketch plane with depth 7.8: **\|y\| <= 3.90** (was 16.2 wide). Dangling coincident relation in Sketch4 deleted (cleared the error-51 warning). Ø2.7 hole already at C(6.00, 24.00). 368.97 -> 177.65 mm³ | CAR-W section 2a; the heads now fill \|y\| 3.9-8.1 |
| new `Fasteners\M2.5\M2.5x16.SLDPRT` | ISO 4762 M2.5x16: head Ø4.5 x 2.5, socket s2 x 1.1 deep, shank Ø2.5 x 16, Alloy Steel (copy of the M2x8 pattern, dims changed) | CAR-W D5 |
| `A. Slider` | `M3x20 Countersunk-1` replaced by `M2.5x16-1`: Coincident40 and Concentric39 deleted; **new** Concentric78 (shank in the spacer's Ø2.7), Coincident159 (head on the counterbore floor, \|y\| 7.40), Concentric79 (shank in `_M`'s Ø2.7). Head top at \|y\| 9.90, tip at 8.60 | CAR-W 2a |
| `A. Slider` | re-pointed to current faces: Concentric13/35 (rear bores R2.5), Concentric75/76 (front-pin holes R1.5), Parallel11 (now the head face with the same normal), Coincident41/155 (spacer sides on the heads' inner faces \|y\| 3.90 instead of the lanes' at 8.10) | broken by the face changes. Coincident41/155 on the old faces pulled `_M` 8.4 mm inwards on a first rebuild; that state was discarded unsaved |
| `PX2` | rebuilt and saved (Load active). No edit | flexible A. Slider pose follows the new mates |

Nothing was renamed or deleted. Not saved: A. Arm, A. Handles, A. Cam, A. Strings (dirty only from the rebuild).
No STEP of these parts existed in `OneDrive\PX2\STEP`, so none was exported (as in CAD-GAB2C).

## State at the end (fresh open from disk)
- PX2 Load and Preload: What's Wrong empty, no mate error, `FrameB_X` unsuppressed in both, A. Slider-1 / A. Handles-1 /
  A. Riser-1 status 3 in both (frame grounded, CAD-GND). A. Slider: no mate error, one configuration (the new mates
  hold in Preload too).
- `RearPin_TravelLimit` on disk: nominal 121.171, limits 0.900…165.340 (the stop at pin B -183.52), unchanged.
- Every sketch of the three parts is fully defined (`part_check`). Volumes: PlateSliderV3 959.966 mm³ (2.698 g, 7075-T6),
  PlateSliderV3_M 913.031 (2.566 g), SliderSpacer 177.654 (0.499 g).
- `inventory_diff` lines, all intended: SliderSpacer none; PlateSliderV3 "convex R4.750 faces 1 -> 0" (the R4.70 boss);
  PlateSliderV3_M none.
- `flat_mill_check` (best axis z, tool along the plate thickness), both plates:
  - FAIL: `Fillet_CARW_ToothRoot` R1.0, a floor fillet between the tooth's outer face and the head underside. CAR-W
    specifies it and its strength numbers depend on it; Gabriel (12-05 10:05) handles the making himself.
  - WARN: the pre-existing R1.0 corners of Sketch1 (Arc21/Arc23).
  - SliderSpacer: no FAIL.
- On rebuild, components move that this task did not touch:
  - SearNeedle-1…9: 0.056 mm.
  - EccentricBush-1/-2: turned 8.15° about their own axes, back to their `Angle15`/`16` values.
  - Fasteners: spin about their own axes.
  - All pre-existing solves, recorded here.

## Clearance and interference over the stroke (carriage posed by transform: upright doc pose shifted along x_B)
Poses (rear pin x_B): stowed = the saved pose (-19.18, tilted on the R17 arc). On the upright stroke: catch -39.85 (seat at
the brace string -42.65), mid -111.7, full draw -180.843 (SLIDE-CHK), 0.5 before the stop -183.02, rear stop -183.52.

| pose | plate - MidPlate2 | plates - NutV2 (latched) | plate - BoltGuide | plate - MidPlateV2 (\|y\| 3.9 vs 3.5) | interference (volume > 0, carriage vs anything) |
|---|---|---|---|---|---|
| stowed | far | far | 10.0 | **in contact** | plate-MidPlateV2 46.96 mm³ per side (stow groove not cut), plate-FrontSpacer 46.18 (pocket not cut), plate-IgliCoating-5/7 0.38 (outer strip) |
| catch | far | far | **0.500** | 0.600 | none |
| mid-stroke | far | far | 0.500 | 0.600 | none |
| full draw | 1.738 | 0.587 | 1.253 | 0.600 | none |
| rear stop -0.5 | 0.698 | 0.587 | 2.907 | 0.600 | none |
| rear stop | **0.549** | 0.587 | 3.200 | 0.600 | 4.3x0 noses on MidPlateV2 0.001 mm³ (the stop itself), 2x2 sliders on OutPlateV2 0.0003 |

- At every pose the M2.5 screw overlaps its tapped hole by 7.56 mm³: the thread is modelled as the Ø2.05 tap drill
  (π(1.25² - 1.025²)·4.7). Not a clash.
- **Closer bushings** (`2x1 Oblong Slider Trimmed-1`, mirror). They overlap MidPlateV2 by 7.9 mm³ at every upright pose
  because `Parallel14` holds them at their stow angle. CAD-12 and CAD-02 recorded this as the 5.90 stadium in the 4.2 slot.
  Turned 90° to lie along the slot, they overlap MidPlateV2 by **0** at catch, mid, full draw and the rear stop.
  This is a modelling artefact, not a part clash.
- **Wall at the nut pivot:** MidPlate2 has an R1.5 bore and a concentric R3.5 cut (`Cut-Extrude2`), so the wall is
  **2.00**, unchanged (no MidPlate2 edit). The plate's wall around its Ø4.98 rear bore is **2.21**.

## Nut angles (NutV2 turned top-forward about its pivot (-185.98673, 16.0), 0-60°, at full draw, -179.02, -183.02, -183.52)
- PlateSliderV3 / _M to the nut: >= **0.587** at every angle (CAR-W 0.575).
- SliderSpacer to the nut: >= 0.714. Screw to the nut: >= 2.25.
- None of the parts CAR-W changes reaches the nut.
- The unchanged closer bushings and 3x7.5 dowels overlap the open nut:
  - from 20-30° on at full draw;
  - from 0-10° at the stop (2.4 mm³ for the flange at 0°, up to 12.5 mm³ at 50°).
- This is the closing contact CAD-GAB2 section 3 recorded "by design": the closer pushes the open nut shut near the stop.
  Table: `nut_angles` in the snapshot.

## Travel stop
- No UI drag was done: this session had no desktop-control tool (only the SolidWorks API). The check was done by API:
  - limit mate on disk 0.900…165.340;
  - at 165.340 the rear pin is at B -183.520 (measured);
  - the 4.3x0 noses touch MidPlateV2 there (0.001 mm³), and no iglidur part overlaps a plate (with the bushings at
    their slot angle).
- `IDistanceMateFeatureData` takes a new nominal value but does not drive a flexible pose, so the "can't be dragged
  further" part stays a UI check for the auditor or Gabriel.

## Front tuck-in (not cut, sized for Gabriel's tooth)
- **MidPlateV2 stow groove**, stow sweep of the as-drawn plate (`stow_groove.py`, 0.3 mm clearance, CAD-kinematic R17
  arc to 104.1°):
  - inner band \|y\| 3.5-6.2: **66.1 mm²** (CAR-W 58.2 with the 4.0 tooth, +7.9);
  - outer layer \|y\| 6.2-7.5: 2.07 mm² (CAR-W 2.06), and 5.8 mm² at the 6.2 boundary slice;
  - B bounds x -24.31…+10.04, z 4.61…23.0.
  - Not cut: it crosses the MidPlateV2 bridge, which CAR-W D4 found over 6061's 240 MPa with the smaller groove.
    No bridge fix is on main.
- **FrontSpacer pocket** (CAR-W 34.1 mm², B x 6.40…10.85, z 1.51…17.23, \|y\| 7.6…10.5): not cut either. The
  stowed pose cannot be clean without the groove, and the pocket should be cut from the same sweep. Measured at the
  stowed pose: plate-FrontSpacer 46.18 mm³ per side.
- Both go to a follow-up after the bridge fix (handoff, Decisions D4).
