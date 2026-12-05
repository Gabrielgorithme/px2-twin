# CAD-GAB2 change log: Gabriel's 12-04 review fixes, session 1 (2026-12-05)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-GAB2_run2_round2.zip` (made at 23:52 on
12-04; no SolidWorks or material file under OneDrive\PX2 was newer than 20:52 when this session started, so it holds the
state this session edited). Snapshot: `data/cad_snapshots/2026-12-05_CAD-GAB2_review_fixes.json`. Scratch reads:
`C:\PX2work\cad_scratch\cad_gab2\` (`pos0.json` start poses, `session_reads.json`, `rearstop_pose.json`).
Geometry is `from CAD` (nominal, SolidWorks 33.5). Frame B; plate/slot-master sketch x = xs, B x = xs − 235.8867.

This task did items 2, 3, 5, 7, 9 and 11 (item 2: sliders and travel limit; the stop itself is the iglidur cushion by
design). Items 1, 6, 10 and the cam part of 8 moved to CAD-GAB2B; item 4, the string part of 8 and the PlateSliderV3 /
MidPlate2 rub moved to CAD-GAB2C (coordinator 12-05 01:10, `run2/specs/CAD-GAB2BC.md`).

## Per item

| # | Item | Part / sketch / feature | Before → after | Status |
|---|---|---|---|---|
| 9 | LimbClampSpacer black PLA | `Materials\PX2 Materials.sldmat`: new class "3D-printing plastics (PX2)", material **PLA black (3D printed)** (1240 kg/m³, E 3.5 GPa, ν 0.36, 50 MPa, black satin plastic shader; typical FDM values, `assumed`). LimbClampSpacer Default: material | 6061-T6 (SS) 1.696 g → PLA 0.779 g (628.235 mm³). MirrorLimbClampSpacer follows (0.779 g) | done |
| 11 | iglidur W300 on sliders and IgliCoating | already **iglidur W300 (PX2 Materials)** on 2x2 (Default and RearPin_D5), 4.3x0, 2x1, 2x1 Trimmed, Mirror2x1 Trimmed and IgliCoating; DB density 1240 kg/m³ = igus 1.24 g/cm³ | no change needed | done (found done) |
| 7 | FrontSpacer flush | `SliderBody_SlotMaster` sketch `FrontBlock` (the master that drives FrontSpacer, FrontLock and a cut in IgliCoating): `D2` R 4.8 → 5.0, `D3` R 2.8 → 3.0, `D7` 7.8 → 8.0 (top), `D8` 11.6 → 11.8 (front), `D9` 22.792254 → 23.032121 (lower slope end) | The block outline is now the plate's `FrontOutline` on the front (xs 249.887, B +14.0), the top (ys 23.0) and the lower slope; it was a 0.2 offset of it. FrontSpacer 534.231 → 558.220 mm³, FrontLock 1246.540 → 1302.514 mm³, IgliCoating 1287.744 unchanged. Sketch fully defined, `sketch_audit` empty on the master, FrontSpacer and FrontLock. `inventory_diff`: convex R4.8 / R2.8 faces became R5.0 / R3.0 (intended). `flat_mill_check` best axis z: 0 FAIL. No interference with the plates, SliderSpacer or screws | done |
| 2 | Carriage over-travel | see section 2 below | sliders turned back, travel limit re-made; a PlateSliderV3 / MidPlate2 clash found at the stop (→ CAD-GAB2C) | done |
| 3 | Top rear pin split | the closer rod: `3x7.5 Dowel-1` / `-2` | unchanged, by design (section 3) | answered |
| 5 | Upper sear dowel | A. Slider: new `3x10 Dowel-1` (Fasteners\3mm\3x10 Dowel, Ø3 × 10, TRIG-03's nose dowel), Concentric (rotation locked) to the Sear-1 nose hole B(−192.134, 15.191), `Coincident158` Top Plane ↔ "Sear mid plane" | dowel |y| ≤ 5.0 in the 1.75 cheeks (|y| 3.5…5.25). No interference with Sear, NutV2 (the catch line contact, by design), TriggerLeft/Right, the MidPlateV2 pair, SearRoller. A. Slider zero errors | done |
| 6 | M4x14 on the limb clamps | new file `Fasteners\M4\M4x14.SLDPRT` (copy of M4x12, `D2@Sketch1` 12 → 14, Alloy Steel, clean) | made, **not placed**: the swap regenerates MirrorA. Cam (items 1 and 10) | → CAD-GAB2B |
| 1, 10 | MirrorA. Cam | – | not touched | → CAD-GAB2B |
| 4 | Midarm pocket | – | not touched | → CAD-GAB2C |
| 8 | Strings and dowels into subassemblies | – | not touched (the 3x10 tip dowels and the six string parts are still at the PX2 top level) | → CAD-GAB2B (dowels) / CAD-GAB2C (strings) |
| – | PX2 `Concentric5` (Preload) | PlateMidarmV2_M-1 eye ↔ PlateSliderV3_M-2 Ø5 bore | broken (48) at the start of the task: Gabriel's PlateSliderV3_M edit (new Mirror1 / Body-Delete) renumbered the bore. Re-pointed to the same Ø5 bore, alignment flipped; error 0; nothing moved in Preload | done (needed for zero rebuild errors) |

## 2. Rear stop

**What the design's stop is.** CAD-C (audited): the rear stop is the 4.3x0 slider noses (W300, the "iglidur cushion" of
DESIGN_LOCK §4) on the MidPlateV2 slot ends, rear pin at B −183.52, the twin's `rear_stop_x_B`. The local path line
(OutPlateV2 `PinPathsLocal` Line4) runs xs 52.367 (B −183.52) → 217.707 (1.0 past the stow end 216.707).

**What was wrong.**
- The four rear-pin sliders (4.3x0 -2/-3, 2x2 -2/-4) were turned end for end in PX2's flexible solve: arc centres at pin
  −2.5 / +0.5 instead of −0.5 / +2.5. A. Slider's own document still had CAD-C's orientation. The long end (5.55) was at
  the rear, so the noses hit the slot ends 2.0 mm early.
- `RearPin_TravelLimit` measured an **unsigned** distance from the rear end of Line4, 0…165.34. Past the rear stop the
  distance grows again, so a drag could take the pin 165 mm behind the stop.

**Fixes.**
- Sliders turned 180° about the pin in PX2 (Load and Preload): arcs at pin −0.5 / +2.5 again.
- `RearPin_TravelLimit` re-created in A. Slider (old mate deleted, new one renamed): `2x2 Oblong Slider-2` Point1 to the
  **front** end of Line4 (xs 217.707), limit **0.900 … 165.340** (165.340 = pin at B −183.52; stow sits at 1.000 and stays
  held by the front path's end, as before). With 1.000 as the lower bound the near-toggle lever moved 0.11 mm, so 0.900.

**Clearances with the carriage posed rigidly at the twin's rear stop** (rear pin B −183.52, front pin B −163.52 on z 17;
interference and `IMeasure` minimum distance, `rearstop_pose.json`):

| Pair | Value |
|---|---|
| 4.3x0 nose ↔ MidPlateV2 slot end | contact, 0.0003 mm³: the designed stop |
| 2x2 nose ↔ OutPlateV2 slot end | 0.30 |
| 4.3x0 flange ↔ NutV2, nut latched | 1.887 |
| 5x33 dowel ↔ NutV2, nut latched | 2.547 |
| **PlateSliderV3 / _M ↔ SliderBody_MidPlate2** | **interference 2.73 mm³ per side**: the bar edge and its R1.0 blend into the boss against MidPlate2's 60° face / R3.5 recess beside the nut pivot boss (B x −184.97…−182.54, z 11.0…15.4). First contact at rear pin B −183.048, **0.472 before the slider stop** |

Nut swing at the rear stop (minimum distance, mm, to 4.3x0 / 5x33 dowel; angle from latched, + = nut top backwards):
−60° 2.43 / 3.02, −20° 1.91 / 2.61, 0° 1.89 / 2.55, +10° 1.24 / 2.14, +20° 0.49 / 1.31, ≥ +30° contact. The 4.3x0 flange
is closer to the nut than the dowel whenever the nut is turned top-backwards at the stop.

Not explained by Gabriel's edits: his two R1.5 fillets on PlateSliderV3 (`Fillet6`, `Fillet7`) sit at B x −173…−174 at
the stop, away from the overlap, and MidPlate2 is identical to its CAD-GND backup copy. CAD-C (12-03) saw no such
contact, so a part or pose changed between CAD-C and 12-04 (not traced this session).

## 3. Closer rod ("top rear pin split in two")

Two `3x7.5 Dowel`s (y 2.5…10.0 and −10.0…−2.5), each held in its PlateSliderV3 plate and its trimmed iglidur closer bushing
(|y| 2.5…7.5) that rides the MidPlates' closer branch. A Ø3 rod across the gap (|y| < 2.5), swept along the straight
stroke (rear stop to 158 mm forward, 2 mm steps, 9 rays on the rod section, ray test on every static A. Slider part) meets
**only NutV2, and only when the nut is open 40…60° (top forward), over the last 4.5 mm before the rear stop** (rod B x
−178.2…−173.7). The gap is the open nut's swing zone where the bushings close it: **by design**, kept.

## Assembly state

- PX2 saved once (00:20, Load active) after the slider turn and Concentric5. A. Slider saved twice (limit mate, then the
  nose dowel). Parts saved: SliderBody_SlotMaster, FrontSpacer, FrontLock, IgliCoating (material re-applied, geometry
  unchanged), LimbClampSpacer, MirrorLimbClampSpacer, new M4x14.
- **Rebuild, reopened from disk:** Load and Preload: no mate error; What's Wrong = the `MirrorA. Cam-3` warning only
  (item 10, pre-existing). At the start Preload also had `Concentric5` broken.
- **Positions** (every resolved component, tol 1e-7 m, start = the file as found): Load: only the four rear sliders (by
  design) and the new nose dowel; A. Arm 3.3e-6 m (solver). Preload as saved: the four sliders, sear needles 1.4e-5 m
  (free rolling). After the A. Slider change every Preload re-solve turns A. Cam a little (≤ 2.1e-4 in the transform
  entries; A. Cam is under-defined in Preload, CAD-GND), so PX2 was not re-saved after the nose dowel.
- Gabriel's edits untouched: Slider M (PlateSliderV3_M) and PlateSliderV3 fillets, MirrorA. Cam, IgliCoating geometry,
  Tensioner, MidPlate. Only Concentric5, broken by his PlateSliderV3_M edit, was re-pointed.
- No file renamed or deleted. FrontSpacer / FrontLock have no STEP in `OneDrive\PX2\STEP`, so none was exported.
