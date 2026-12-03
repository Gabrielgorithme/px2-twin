# CAD-C change log: rear carriage pin Ø5, slotted plates, slider notch (2026-12-03)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-C_run2.zip` (272 files, testzip None; no
SolidWorks file was newer than the zip at the start). Snapshot: `data/cad_snapshots/2026-12-03_CAD-C_carriage_pin.json`.
Geometry is `from CAD` (nominal, SolidWorks 33.5, read after a clean reopen); volumes are SolidWorks mass properties.
Frame: plate/slot-master sketch x = xs, B x = xs − 235.8867, B z = ys. Decisions: `docs/handoffs/CAD-C.md`.

## Per part

| Part | Change | Feature(s) | Volume mm³ before → after |
|---|---|---|---|
| SliderBody_SlotMaster | rear slot `D1@Slots` 4.2 → 6.2; `D6` 169.76 → 168.76 and `D8` 20 → 19 so both rear-slot caps move 1.0 forward (centres B −183.9697 / −16.7297) and the front-pin slot stays put; `D9` 167.24 kept | Slots (sketch edit) | no body |
| SliderBody_MidPlateV2 / Mirror | follows the master | Cut-Slots | 14452.738 → 13049.473 (−350.8 mm² × 4) |
| SliderBody_OutPlateV2 / Mirror | follows the master; plus the rear-stop relief: R3.1 stadium 0.3 behind the master rear cap (concentric, equal radius, flanks collinear with the master slot, `D1` 0.3), rear extremity B −187.3697 | Cut-Slots; new `Sketch_RearStopRelief` + `Cut-RearStopRelief` (through all) | 8683.631 → 7978.278 (Mirror 8696.590 → 7991.237) |
| IgliCoating | follows the master | Cut-Slots | 1479.476 → 1304.068 |
| FrontSpacer, FrontLock | rebuilt, unchanged | – | 534.231, 1246.540 |
| PlateSliderV3 | Sketch1: rear bore `D2` 3 → 5 (equal relation to the closer-rod bore removed; that bore gets its own `D5` = 3.0); bottom line and the two construction diagonals deleted, bar sides kept (same IDs) and ended at R1.0 blends (`D20`, equal) into an R4.75 arc concentric with the bore (`D19`); top held by `D21` 3.5 (closer-rod centre to bar top) and symmetry of the sides about the centre line; fully defined. Fillet1 keeps only its upper corner edge (its rear-end round is now the sketch arc). STR-16 round: R1.5 on the outer-face (y 10.0) edge chain of the notch (lower arc, forward wall, upper arc) | Sketch1, Fillet1 (edge list), new `Fillet_NotchOuterEdge` | 669.462 → 682.690 |
| PlateSliderV3_M | inherits both | – | 651.221 → 664.449 |
| SliderSpacer | material 6061-T6 (SS) → 7075-T6, Plate (SS); geometry unchanged | material | 347.216 → 347.216 |
| PlateMidarmV2 | Sketch1: rear bore `D3` 3.1 → 5.1 (equal to the crank bore removed; crank bore `D18` 3.1); eye `D2` 8 → 9.5 (R4.75). Tangencies eye–R17, eye–R25, eye–Line18/Line20 and R25–Line18 removed; R25 gets `D19` 25; the R17/R25 centre is held by `D20` 21.0 from the pin (what the old tangency implied); the eye meets the unchanged R17 and R25 edges at their far intersections, so the outline = old outline ∪ R4.75 disc. Line18 and Line20 (no faces) made construction. `D21` 12.924848 (construction arc centre, added by the tool, not round). Sketch2: stray converted R25 piece (Arc 14/492) made construction; then defined by the tool (`D3` 0.155684, `D4` 56.013999, both on construction geometry). New R1.0 fillet on the R25-side eye junction (the R17 side runs into the lobe, no free corner) | Sketch1, Sketch2, new `Fillet_EyeJunction` | 9166.421 → 9174.558 |
| PlateMidarmV2_M | inherits; its own Sketch2 holes are the halves' fastener holes, not pin bores: unchanged | – | 8970.482 → 8978.618 |
| SliderBody_MidPlate2 | relief for the grown boss at the rear stop: circle R5.25 about the rear-stop pin position (xs 52.367, ys 6.0), cut through all | new `Sketch_RearStopBossRelief` + `Cut-RearStopBossRelief` | 8217.966 → 8211.848 |
| 4.3x0 Oblong Slider (rear pin only) | `D1` R2.05 → 3.05, `D3` bore 3 → 5, `D4` flange 6 → 8; slot midpoint–bore coincidences replaced by `D5` (bore to rear arc centre) 1.5 → 0.5 and a horizontal relation: centres 0.5 behind / 2.5 ahead | Sketch1 | 79.266 → 119.926 |
| 2x2 Oblong Slider | same sketch rework (`D5` 1.5 in Default, geometry unchanged); new configuration `RearPin_D5` with R3.05, bore 5, flange 8, `D5` 0.5. A. Slider: 2x2 Oblong Slider-2 and -4 (rear pin) use `RearPin_D5`; -1 and -3 (front pin) stay Default | Sketch1, configuration | Default 79.279 (same); RearPin_D5 117.040 |
| Fasteners\5mm\5x33 Dowel (new file, copy of 3x33 Dowel) | shank Ø5 × 33 (`D4` 2.5), head Ø8 × 1.0 (`D1` 4.0), clip modelled Ø9 × 0.7 (`D5` 4.5, `D6` 0.7), tail 2.5; Alloy Steel | – | 784.105 |
| Fasteners\M5\M5 4mm Thick Spacer (new file, copy of M3 4mm Thick Spacer) | bore 5.1, OD 8.0, 4.0 thick, POM | – | 119.349 |
| A. Slider | 3x33 Dowel-2 → 5x33 Dowel-2 and M3 4mm Thick Spacer-2 → M5 4mm Thick Spacer-2 (ReplaceComponents, mates re-attached); rear 2x2 sliders → `RearPin_D5` | – | – |

No file was renamed or deleted. Every sketch created or edited ends fully defined (status 3). Sketches left
under-defined were so before and were not edited: OutPlateV2 Sketch7, MidPlateV2 Sketch18, PlateSliderV3 Sketch7 (no
dangling relation), PlateMidarmV2 Sketch3/6/11, MidPlate2 Sketch1/7.

## Walls (from CAD, least, mm)

| Where | Value | Note |
|---|---|---|
| Rear slot to plate bottom edge, all four plates and the liner | 2.90 | was 3.90 |
| MidPlateV2 rear end (to the half-depth relief edge xs 46.387) | 2.43 | unchanged |
| Front cap, all plates and liner | ≥ 2.90 | the bottom edge governs |
| PlateSliderV3 / _M boss at the Ø5 bore | 2.25 | R4.75 − 2.5 |
| PlateMidarmV2 / _M eye at the Ø5.1 bore | 2.20 | least free surface from the pin 4.75 mm (360° ray sweep in the eye layer) |
| MidPlate2 relief to the nut pivot bore | 3.55 | 10.3 − 5.25 − 1.5 |

## Assembly checks

- PX2 after a clean reopen: zero rebuild errors in Load and Preload except the pre-existing `MirrorA. Cam-3` warning;
  no mate error in PX2, A. Slider (97 mates) or A. Arm (26). 211 components, worst move against the start of the
  task 2.2e-14 m (tol 1e-7). Pre-existing, not touched: MirrorA. Cam Concentric1–7 (Gabriel's UI repair).
- Interference with the carriage posed rigidly (sliders kept aligned with the slots) at the rear stop (pin B −183.52),
  B −142.3, B −60.3 and the saved front pose: the only contacts on changed parts are the 4.3x0 noses on the MidPlateV2
  slot end at the stop (0.0006 mm³) and the slider noses on the front cap at the front end (≤ 0.009 mm³). The 2x2
  sliders keep 0.3 off the OutPlate slot end. Before the MidPlate2 relief the R4.75 boss hit MidPlate2's 60° front face
  (0.30 mm³ per side).
- Lever (PlateArm / _M, same y layers as the 2x2 flanges and the pin head) swept with the linkage from stow to the rear
  stop: least clearance 10.4 mm (2x2 flange −y), 13.0 (+y), 37.4 (spacer), 41.6 (pin head). Static parts in the
  outboard layers over the whole stroke: none closer than NutV2 to the 4.3x0 flange (Ø8 at |y| 3.2–3.5): 0.83 mm
  over ±60° of nut rotation (1.83 with the old Ø6).
- R4.75 eye against TRIG-FIX's sear and trigger outlines (`docs/cad/CAD-C/keepout_eye475.py`): the eye adds 13.5 /
  15.1 mm² to the midarm sweep in the sear-centre / trigger layers, none of it inside either outline, even with the
  0.3 mm clearance added; sear least clearance 0.375 mm before and after.
- Pre-existing interferences seen, not CAD-C's: liners IgliCoating-1/5/6/7 into MidPlate2 (50 mm³ each), midarm thick
  zone into MidPlateV2 at stow (26.4 / 16.8 mm³ at B x −133…−107), closer-rod sliders into MidPlateV2, M3x20 in its
  tapped hole, Tensioner into MidPlateV2 (4.06 mm³).
