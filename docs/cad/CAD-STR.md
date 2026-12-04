# CAD-STR change log: strings and cables as external parts built from numbers (2026-12-04)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-STR_run2.zip` (301 files, testzip None,
newer than every SolidWorks file). Snapshot: `data/cad_snapshots/2026-12-04_CAD-STR_string_parts.json`. Tool and how-to:
`docs/cad/CAD-STR/` (`string_geometry.py` → `string_geometry.json`, `sw_build_strings.py`, `HOWTO.md`). Decisions:
`docs/handoffs/CAD-STR.md`. Frame B, mm; geometry `cad_read` unless labelled.

## 1. New parts (`OneDrive\PX2\Components\Strings\`, each built and saved in its own window)

| Part (saved) | Planes (z, B) | Path sketches (segments) | Sweeps (Ø3.0 circular profile) | Volume mm³ |
|---|---|---|---|---|
| LoadPrimaryString_ext (13:31:24) | Plane_z25.4172 | Path_Main (19: 9 lines, 10 arcs), Path_EyePlus (3), Path_EyeMinus (3) | Cord_Main, Cord_EyePlus, Cord_EyeMinus | 4289.433 |
| LoadCableP_ext (13:31:49) | Plane_z21.2172, Plane_z20.0000 | Path_Span (3), Path_EyeH1 (3), Path_EyeKnob (3, on z 20) | Cord_Span, Cord_EyeH1, Cord_EyeKnob | 1854.259 |
| LoadCableM_ext (13:32:17) | same | same, to CableKnob-2 / MirrorLeftCam | same | 1853.960 |
| PreloadPrimaryString_ext (13:32:44) | Plane_z25.4499 | Path_Main (15), eyes | same | 4288.171 |
| PreloadCableP_ext (13:33:04) | Plane_z21.2499, Plane_z20.0000 | as Load | same | 1835.794 |
| PreloadCableM_ext (13:33:24) | same | same | same | 1835.338 |

- No external reference in any part. Every segment is a true line or arc, with coincident ends and tangent joints, and
  each sketch is fully defined by `sketch_define` (`sketch_audit`: "totalement contrainte", every sketch).
- Dimensions: the radii (R2.0 nut bend, R8, R6, R33, R10, R4.0 post, R11, R7.5 knob), the 19.82 tail, the string x
  183.643 from the origin (Load). The tangent points are located from the origin. The geometry has no other datum: no
  reference is allowed.
- `part_check`: clean, 3 bodies (not merged: the eyes overlap the span at the throat, as a splice does), no material
  (the virtual strings had none either).
- Volume check: π·1.5²·(sum of path lengths) = 4289.4 mm³ for the Load primary (606.829 mm).
- Bounding boxes: Load primary x from −185.143 (= −183.643 − 1.5), z 23.917–26.917 (= 25.417 ± 1.5). Load cable from
  x −199.496 (= knob −190.496 − 7.5 − 1.5), z from 18.5. Preload parts shifted by −231.724 in x.

## 2. Geometry from the numbers, and what had to be made exact

`string_geometry.py` expands `docs/cad/CAD-A3/string_paths.py` (CAD-A3's poses and cam outline, knobs at (b)) into
full chains. `string_paths.py` keeps only lengths and key points. Two exactness fixes were needed before SolidWorks
accepted the chains:
- **The cam pitch outline is rebuilt from its centres and radii.** The R8–R6 and R6–R33 lines are exact common tangents,
  and the R33/R10 junction lies on the line between the two centres. `string_paths.py`'s junction points are 4-decimal
  CAD reads, about 1e-5 rad off tangent.
- **The R10 centre is placed exactly 33 − 10 = 23 mm from the R33 centre.** The 4-decimal centres are 23.000045 apart,
  and SolidWorks returns an empty arc (length −1) for an R10 whose ends are 10.000045 from its centre. The leave point
  and throat are re-solved on that centre.

Effect on lengths against `string_paths.py`: Lp −0.000014 mm, fixed point → throat +0.00006 mm, all others 0 to 1e-6.

## 3. Lengths (cord centre line) against STR-03 §8

Read back from each part's sketches. They equal the JSON to 1e-4 mm.

| Segment | Load (full draw) | Preload (brace) | STR-03 §8 / TENS-OPT | Difference |
|---|---|---|---|---|
| Primary half, centre → fixed point (Lp) | **230.655** | **230.566** | 230.573 | +0.082 / −0.007 (CAD-A3's R2.0 nut bend, decision 3 there) |
| Fixed point → throat (R10 + tail 19.82) | 34.847 | 34.847 | 34.85 | −0.003 |
| Primary eye loop (R4.0) | 37.912 | 37.912 | 37.91 | +0.002 |
| Primary finished, with both eyes | 606.829 | 606.651 | 606.67 | +0.16 / −0.02 (= 2 × the Lp difference) |
| H1 eye loop (R8) | 54.697 | 54.697 | 54.70 | −0.003 |
| Cable lead (fixed point → H1 throat) | 7.998 | 7.998 | 19.998 − 12.0 | 0 |
| Knob eye loop (R7.5) | 55.685 | 55.685 | "as today's cable" | – |
| Cable, knob centre → fixed point, knobs at (a) (tool run with `a`) | 160.861 / 160.812 | 160.860 / 160.791 | 160.87 | −0.01 / −0.06 to −0.08 (−y knob at y −0.05) |
| **Cable, knob centre → fixed point, knobs at (b), as drawn in PX2**, +y / −y | **157.943 / 157.901** | **155.331 / 155.266** | TENS-OPT (b) 157.58 | +0.36 / −2.25: CAD-A2's poses are the pick's poses for the knob at (a) (CAD-A3 decision 2; section 6 below) |

## 4. PX2 (saved 13:44:10, the only assembly file saved)

| Configuration | Resolved, fixed at identity | Suppressed |
|---|---|---|
| Load | LoadPrimaryString_ext-1, LoadCableP_ext-1, LoadCableM_ext-1 | the four virtual strings (`Load/PreloadPrimary/SecondaryString^PX2-1`), the three Preload `_ext` parts |
| Preload | PreloadPrimaryString_ext-1, PreloadCableP_ext-1, PreloadCableM_ext-1 | the four virtual strings, the three Load `_ext` parts |

- The virtual strings are suppressed, not deleted. Each one's single InPlace mate is suppressed with it.
- **Rebuild:** Load and Preload each show only the pre-existing `MirrorA. Cam-3` warning. Zero new errors, no mate error.
- **Nothing else moved:** all 225 component transforms per configuration match the before-snapshot (1e-7 m). The only
  differences are the suppressed virtual strings, the new parts, and `MirrorA. Cam-3`'s four mirrored M4x12. Those were
  regenerated by that mirror feature on a forced rebuild under new instance numbers (−25…−28 → −37…−40) at the same
  place (2e-14 m).
- **Only PX2 was saved** (`Save3` silent, no referenced documents). The mtimes of every other SolidWorks file under
  OneDrive\PX2 were checked unchanged. 112 loaded documents read "modified" after the configuration switches (rebuild
  only). As in CAD-A3 decision 11, they were not re-saved.

## 5. Cord in the grooves, interference and clearances

Interference: the three strings of each configuration against every leaf part whose box comes within 2 mm (42 in Load,
34 in Preload). Volumes in mm³. Clearances from `IMeasure`, minimum distance in mm.

| | Load | Preload | CAD-A3 |
|---|---|---|---|
| Primary on LeftCam / MirrorLeftCam | 0.186 / 0.158, interference body z 24.4–26.4, over the wrap: the cord on the groove bottom | touching (distance 0), no volume | 0.15 in both |
| Cable on its CableKnob | 0.042 / 0.043 | 0.006 / 0 (touching) | none reported |
| Cable on its cam (cable layer) | touching, zero volume | touching, zero volume | – |
| Primary on BoltGuide-1 walls | 4.119 clearance | **2.022 per side**, B x −44.2, z 23.95–25.26 | 2.022 (BAL-05's wall cut, done last) |
| Anything else | none | none | none |

- The knob groove is a torus R7.5 × R1.5 about the knob axis, exactly the cord drawn at the R7.5 pitch. Its 0.04 mm³
  over about 35 mm of wrap is the coincident surface, not a clash.
- Clearances, Load / Preload:

  | From | To | Load | Preload |
  |---|---|---|---|
  | Primary | NutV2 | 0.188 (R2.0 bend about the frozen nut's R0.5 edge) | – |
  | Primary | SliderBody Mid/OutPlateV2 | 0.917 | 0.95 |
  | Primary | LimbClamp | 1.0 | 1.078 |
  | Primary | ExtLimbClamp | 1.27 | 7.41 |
  | Primary | BoltSpring | 2.155 | – |
  | Cable knob eye | Tensioner wing top | 0.5 (cord bottom z 18.5 over the wing at z 18.0) | 0.5 |
  | Cable knob eye | its own M6x16 screw head | 0.763 | 0.763 |
  | Cable | ExtLimbClamp | 5.2 | 5.32 |
  | Cable | LimbClamp | 5.22 | 7.68 |
  | Cable | slider plates, BoltGuide | ≥ 17 | ≥ 17 |

  Everything else is ≥ 15 mm.

## 6. Poses for the knob at (b) (not applied here)

The twin gives the (b) poses: TENS-OPT `docs/tens_opt/slot_dial.json`, row (b), `simulated`. Against CAD-A2's poses
in PX2 (`string_paths.POSES`, `cad_read`):

| Pose | Cam axle B, CAD → twin (b) | Δ axle | Cam angle φ, CAD → (b) | Δφ |
|---|---|---|---|---|
| Load (full draw) | (−65.0865, 84.9630) → (−65.0747, 84.2725) | (+0.012, −0.690) | 174.6085° → 175.0747° | +0.466° |
| Preload (brace) | (−70.5048, 125.4277) → (−71.1819, 128.0828) | (−0.677, +2.655) | 278.7414° → 273.3892° | −5.352° |

With those poses in `string_paths.py`, the cable reads 157.573 (full draw) and 157.574 (brace), against TENS-OPT's
157.58. The primary reads 230.658 / 230.573. One cable length closes both configurations. Re-posing the limbs and cams
is a limb-mate task (CAD-A2's scope). After it, rerun this tool with the new poses (`HOWTO.md`).
