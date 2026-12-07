# STR-MODEL-CAD change log: sized strings and cables in CAD (2026-12-07)

- **Backups before edits:**
  - Round 1: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_STR-MODEL-CAD_run2.zip` (218 files, `testzip: None`, mtime `2026-12-06 23:18:46`).
  - Round 2: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-07_STR-MODEL-CAD_run2.zip` (218 files, `testzip: None`, `70,693,751` bytes, mtime `2026-12-07 01:00:53`).
  - Round 3: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-07_STR-MODEL-CAD_run2_round2.zip` (218 files, `testzip: None`, `70,660,197` bytes, mtime `2026-12-07 01:48:27`, contains `Components/Strings/PreloadPrimaryString_ext.SLDPRT`).
- **Snapshot:** `data/cad_snapshots/2026-12-06_STR-MODEL-CAD_strings.json`.
- **Tool:** `docs/cad/CAD-STR/sw_build_strings.py`, `docs/cad/CAD-STR/string_geometry.json` (`SIZED = True`, `PRELOAD_DX = 0.0`, knobs `(b)`), `data/string_spec.json`.
- **Frame & labels:** Frame B (mm, mm³, g, deg). `cad_read` = read from SolidWorks 33.5.0 (`part_check`, `sketch_audit`, `inventory_diff`, `InterferenceDetectionManager`, `ClosestDistance`); `assumed` = STR-SIZE nominal/upper cord diameter bands (`data/string_spec.json`).

## 1. Per-part state (`OneDrive\PX2\Components\Strings\`, `cad_read`)

| Part | Status (mtime) | Bodies | Volume (mm³) | Sketches (`diff_mm` vs JSON) | `sketch_audit` | Sweeps (Ø mm) |
|---|---|---|---|---|---|---|
| `LoadPrimaryString_ext` | Re-verified read-only (saved by STR-MODEL `2026-12-06 06:01:39`) | 7 | 2800.816 | `Path_EndMinus` 139.0000, `Path_BareMinus` 75.2503, `Path_Main` 100.0000, `Path_BarePlus` 75.2503, `Path_EndPlus` 139.0000, `Path_EyePlus` 36.2444, `Path_EyeMinus` 36.2444 (all `0.0000`) | `[]` (all 7 fully defined) | `Cord_EndMinus/Main/EndPlus` 2.673, `Cord_BareMinus/BarePlus` 1.895, `Cord_EyePlus/EyeMinus` 2.117 |
| `PreloadPrimaryString_ext` | **Redrawn & saved (Round 3)** (`2026-12-07 03:01:22`, 0 errors, 0 warnings) | 7 | 2802.945 | `Path_EndMinus` 139.0000, `Path_BareMinus` 75.6274, `Path_Main` 100.0000, `Path_BarePlus` 75.6274, `Path_EndPlus` 139.0000, `Path_EyePlus` 36.2444, `Path_EyeMinus` 36.2444 (all `0.0000`) | `[]` (all 7 fully defined) | `Cord_EndMinus/BareMinus/BarePlus/EndPlus` new (2.673/1.895/1.895/2.673), `Cord_Main` 3.0→2.673, `Cord_EyePlus/EyeMinus` 3.0→2.117 |
| `LoadCableP_ext` | **Redrawn & saved (Round 1)** (`2026-12-06 23:36:06`, 0 errors, 0 warnings) | 3 | 1212.346 | `Path_Span` 151.0952, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0→2.243, `Cord_EyeH1` 3.0→2.363, `Cord_EyeKnob` 3.0→2.957 |
| `LoadCableM_ext` | **Redrawn & saved (Round 1)** (`2026-12-06 23:43:11`, 0 errors, 0 warnings) | 3 | 1212.180 | `Path_Span` 151.0532, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0→2.243, `Cord_EyeH1` 3.0→2.363, `Cord_EyeKnob` 3.0→2.957 |
| `PreloadCableP_ext` | **Redrawn & saved (Round 1)** (`2026-12-06 23:46:07`, 0 errors, 0 warnings) | 3 | 1204.349 | `Path_Span` 149.0714, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0→2.243, `Cord_EyeH1` 3.0→2.363, `Cord_EyeKnob` 3.0→2.957 |
| `PreloadCableM_ext` | **Redrawn & saved (Round 2)** (`2026-12-07 01:12:30`, 0 errors, 0 warnings) | 3 | 1204.095 | `Path_Span` 149.0071, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0→2.243, `Cord_EyeH1` 3.0→2.363, `Cord_EyeKnob` 3.0→2.957 |

Note: `flat_mill_check` is built for milled plates and does not apply to flexible cord sweeps.

## 2. `inventory_diff` (before vs after, `cad_read`)

- **`PreloadPrimaryString_ext` (Round 3, volume `4288.171` → `2802.945 mm³`):**
  - `solid bodies 3 -> 7`
  - `body 0: cylinder faces 2 -> 1`, `torus faces 1 -> 0`, `convex R1.500 faces 3 -> 0`
  - `body 1: cylinder faces 2 -> 1`, `torus faces 1 -> 0`, `convex R1.500 faces 3 -> 0`
  - `body 2: plane faces 2 -> 0`, `cylinder faces 7 -> 2`, `torus faces 8 -> 1`, `convex R1.500 faces 15 -> 0`
- **`LoadCableP_ext` / `LoadCableM_ext` / `PreloadCableP_ext` / `PreloadCableM_ext` (Rounds 1–2):**
  - All `convex R1.500 faces 3 -> 0` on bodies 0–2 (`LoadCableP/M` and `PreloadCableP` also show `plane faces 2 -> 0` on one closed eye body).

**Explanation:** Every line is intended. Splitting the primary string into its 5 main build zones plus 2 eye loops adds 4 sweep bodies (`3 -> 7`), changing `Cord_Main` from the full throat-to-throat chain (`cylinder 7 -> 2, torus 8 -> 1`) to the 100 mm centre-serving segment, and replacing Ø3.0 (`R1.500`) profiles with STR-SIZE diameters (`Ø2.673 / Ø1.895 / Ø2.117 / Ø2.243 / Ø2.363 / Ø2.957`) eliminates all `R1.500` convex faces and consolidates closed-loop sweep faces.

## 3. Assemblies (`A. Strings.SLDASM` & `PX2.SLDASM`, `cad_read`)

- **`A. Strings.SLDASM`** (saved `2026-12-07 03:02:21`, `294,799` bytes, `0` errors / `0` warnings):
  - `Load` config: `LoadPrimaryString_ext-1`, `LoadCableP_ext-1`, `LoadCableM_ext-1` resolved (`sup=2`), fixed at `[0.0, 0.0, 0.0]`; `Preload*_ext-1` suppressed (`sup=0`). `whats_wrong == []`.
  - `Preload` config: `PreloadPrimaryString_ext-1`, `PreloadCableP_ext-1`, `PreloadCableM_ext-1` moved from `x = +231.724 mm` to identity `[0.0, 0.0, 0.0]`, re-fixed (`IsFixed() == True`), resolved (`sup=2`); `Load*_ext-1` suppressed (`sup=0`). `whats_wrong == []`.
- **`PX2.SLDASM`** (`233` resolved leaf components; rebuilt & saved in `Load` at `2026-12-07 03:12:46`, `4,869,243` bytes, `0` errors / `0` warnings):
  - `Load` (saved): `whats_wrong == []`; `A. Strings-1` fixed at identity `[0.0, 0.0, 0.0]`; `Load*_ext-1` resolved at `[0.0, 0.0, 0.0]`, `Preload*_ext-1` suppressed. `A. Cam-1/LeftCam-1` axle `[-65.0912, 84.9132, 23.4003]`, `phi = 174.60854°`; `MirrorA. Cam-3/MirrorLeftCam-1` axle `[-65.0912, -85.0132, 23.4003]`, `phi = -174.60854°`.
  - `compare_positions` in `Load` (before vs after `ForceRebuild3`): zero structural/cam/plate/limb/knob movement (`<= 1e-7 m`). Only `A. Slider-1/SearNeedle-1..9` orbited `2.485 mm` along their exact `R1.500 mm` pitch circle around `SearRollerAxle-1` (`[-201.8643, 0.0, 0.6511]`, unconstrained roller clocking), and concentric fasteners (`M4x30-1/3/4/5`, `M6x16-1..3`, `A. Cam-1/M4*`/`M3x8*`) spun around their axes (`translation <= 1.04e-8 m`).
  - `Preload` (switched in memory for read-only check, closed **without saving**): `whats_wrong == []`; `Preload*_ext-1` resolved at `[0.0, 0.0, 0.0]`, `Load*_ext-1` suppressed. `MirrorA. Cam-3/MirrorLeftCam-1` holds the exact brace pose `[-70.5063, -125.5361, 23.3571]`, `phi = +81.25861°`; `A. Cam-1/LeftCam-1` drifted in memory to `[-70.2161, 123.8283, 22.1910]`, `phi = -80.57649°` (known under-defined left `A. Cam` config-switch drift, `HOWTO.md` §3).
- **Disk mtime audit (`OneDrive\PX2`):**
  - Newer than Round 3 backup (`2026-12-07 01:48:27`): ONLY `Components\Strings\PreloadPrimaryString_ext.SLDPRT`, `Assemblies\A. Strings.SLDASM`, and `Assemblies\PX2.SLDASM`.
  - Newer than Round 1 backup (`2026-12-06 23:18:46`): ONLY the 5 string/cable parts redrawn in `STR-MODEL-CAD`, `A. Strings.SLDASM`, and `PX2.SLDASM`. Zero `~$` lock files, zero open windows.

## 4. Interference & minimum-clearance table at full draw (`Load`) and brace (`Preload`)

Measured in `PX2.SLDASM` (`Load`: 3 string comps + 75 nearby/key leaf comps; `Preload`: 3 string comps + 62 nearby/key leaf comps) using `IAssemblyDoc.InterferenceDetectionManager` (`TreatCoincidenceAsInterference = False`, `IncludeMultibodyPartInterferences = False`, `IgnoreHiddenBodies = True`) and `IModelDoc2.ClosestDistance` (`cad_read`). Worst-case upper-band clearances subtract `(d_max - d_nom)/2` (`assumed`, `data/string_spec.json`: primary served `0.086`, bare `0.044`, loop `0.074`; cable bare `0.051`, H1 eye `0.080`, knob eye `0.113 mm`).

### Interferences (`InterferenceDetectionManager`, `mm³`, `cad_read`)

**Non-cam interferences in both `Load` and `Preload`: `0` (`0.0000 mm³`)** across `NutV2`, `BoltGuide`, `BoltHoldArm`, `BoltHoldBracket`, `BoltHoldSpring`, `CableKnob-1/-2`, `Tensioner`, `IgliCoating`, `MidPlateV2`, `OutPlateV2`, `PlateSliderV3`, `LimbClamp`, `25mm Limb`, `PlateMidarmV2`, `FrontSpacer`, `FrontLock`, and all fasteners.

Every non-zero interference occurs strictly at the cam seats (`LeftCam-1` / `MirrorLeftCam-1`):

| Config | String / Cable | Component | Volume (mm³) | Frame B bbox (mm) | Explanation |
|---|---|---|---|---|---|
| `Load` | `LoadPrimaryString_ext-1` | `MirrorLeftCam-1` | 3.656 / 0.021 / 0.0006 | `[-73.0..-31.8, -118.5..-73.4, 22.4..27.8]` | Primary groove & R4.0 post seat; `PX2` cam is `(-0.050 y, +0.083 z)` mm from `string_paths.py` (`CAD-A2` pose mirrored about `y=0`), pressing the deeper `0.164 mm` sized cord slightly into the groove wall/floor |
| `Load` | `LoadPrimaryString_ext-1` | `LeftCam-1` | 2.271 / 0.207 / 0.024 | `[-57.5..-31.7, 56.0..97.7, 23.9..26.8]`; `[-81.2..-75.7, 74.7..78.3]` | Same primary track, R4.0 post eye, & R10 dead-end seat + `(-0.050 y, +0.083 z)` mm pose delta (`25.5003` vs `25.4172 mm`) |
| `Load` | `LoadCableP_ext-1` | `LeftCam-1` | 0.702 / 0.0085 | `[-66.1..-52.0, 55.7..65.0, 19.9..22.1]` | H1 boss eye & R11 cable groove seat + `(-0.050 y, +0.083 z)` mm pose delta (`21.3003` vs `21.2172 mm`) |
| `Load` | `LoadCableM_ext-1` | `MirrorLeftCam-1` | 0.649 / 0.182 / 0.037 | `[-70.1..-55.0, -95.3..-83.8]`; `[-66.1..-52.2, -68.8..-60.9]` | R11 & H1 groove seats + `(-0.050 y, +0.083 z)` mm pose/mirror delta |
| `Preload` | `PreloadPrimaryString_ext-1` | `MirrorLeftCam-1` | 10.254 / 0.377 | `[-103.3..-43.7, -158.7..-121.9, 23.9..27.0]` | Exact-pose `-y` cam primary groove & R4.0 post seat: `MirrorLeftCam-1` sits at `y = -125.5361 mm`, `-0.108 mm` from `string_paths.py`'s `-125.4277 mm` mirror, pushing the R33 groove floor into the cord along the wrap |
| `Preload` | `PreloadCableM_ext-1` | `MirrorLeftCam-1` | 1.423 / 0.894 | `[-55.8..-43.8, -144.0..-136.5]`; `[-77.6..-69.2, -135.8..-131.8]` | Exact-pose `-y` cam H1 eye & R11 groove seats + `-0.108 mm` y mirror offset |
| `Preload` | `PreloadPrimaryString_ext-1` | `LeftCam-1` | 54.869 / 20.891 / 6.319 / 0.010 | — | Known `LeftCam-1` in-memory `Preload` config-switch drift (`-1.60 mm y, -1.17 mm z, -0.68°`) |
| `Preload` | `PreloadCableP_ext-1` | `LeftCam-1` | 163.268 / 49.323 / 6.204 | — | Known `LeftCam-1` in-memory `Preload` config-switch drift |

### Minimum clearances (`ClosestDistance`, mm, `cad_read` nominal / `assumed` STR-SIZE upper band)

| String / Cable | Target component | `Load` nom / worst | `Preload` nom / worst | Notes / Frame B contact location |
|---|---|---|---|---|
| `CableP/M_ext-1` | `CableKnob-1/-2` | `0.0002 / 0.0` | `0.0002 / 0.0` | Designed knob eye seat (`0.0000 mm³` interference) |
| `PrimaryString_ext-1` | `NutV2-1` | **`0.1088 / 0.0228`** | `135.1011 / 135.0151` | Tightest in `Load` at R0.5 claw roll-out `[-181.622, -3.376, 25.502]` |
| `PrimaryString_ext-1` | `BoltGuide-1` | `4.1668 / 4.0808` | **`0.4672 / 0.3812`** | **Zero interference in `Preload`** (was `2.022 mm³`/side before CAD-E + STR-SIZE); tightest at `[-42.815, -3.4, 24.113]` (`100 mm` centre serving) |
| `CableP/M_ext-1` | `Tensioner-1` | `0.5213 / 0.4088` | `0.5215 / 0.4090` | Knob eye bottom (`z 18.522`) over Tensioner wing (`z 18.0`) |
| `CableP/M_ext-1` | `M6x16 Countersunk-1/-2` | `0.7693 / 0.6568` | `0.7692 / 0.6567` | Knob eye to knob screw head |
| `PrimaryString_ext-1` | `IgliCoating` / `MidPlateV2` / `OutPlateV2` | `1.0807 / 0.9947` | `1.1134 / 1.0274` | Cord bottom (`z 24.081` / `24.113`) over plate top (`z 23.0`) |
| `CableP/M_ext-1` | `ExtLimbClamp-2` / `MirrorExtLimbClamp-2` | `1.2954 / 1.2444` | `1.4993 / 1.4483` | `Preload` measured on exact-pose `-y` side |
| `CableP/M_ext-1` | `LimbClamp-2` / `MirrorLimbClamp1-3` | `1.3070 / 1.2560` | `5.3908 / 5.3398` | `Preload` measured on exact-pose `-y` side |
| `PrimaryString_ext-1` | `LimbClamp-1` / `MirrorLimbClamp-1` | `1.5246 / 1.4386` | `1.6182 / 1.5322` | `Preload` measured on exact-pose `-y` side (`LimbClamp-1`: `1.5972 mm`) |
| `PrimaryString_ext-1` | `ExtLimbClamp-1` / `MirrorExtLimbClamp-1` | `1.8070 / 1.7210` | `8.3733 / 8.2873` | — |
| `CableP/M_ext-1` | `M3x8 Countersunk-4/-3` | `2.8906 / 2.8396` | `3.2037 / 3.1527` | `Preload` measured on exact-pose `-y` side |
| `CableP/M_ext-1` | `25mm Limb` (`Preload`) | `3.2955 / 3.2445` | `3.3285 / 3.2775` | Bare cable over limb face (`z 16.8`) |
| `PrimaryString_ext-1` | `25mm Limb` (`Preload`) | `3.5246 / 3.4386` | `3.2135 / 3.1275` | Served primary over limb face (`z 30.0`) |
| `PrimaryString_ext-1` | `SliderBody_MidPlate2-1/-2` | `4.4759 / 4.3899` | `> 12` | Load at `[-183.927, ±4.835, 24.811]` |
| `PrimaryString_ext-1` | `BoltHoldArm-1` | `6.5465 / 6.4605` | `110.9205 / 110.8345` | Load at `[-183.51, 1.25, 26.754]` to arm underside `z 33.3` |
| `PrimaryString_ext-1` | `PlateMidarmV2-2` / `_M-1` | `27.9181 / 27.8321` | `18.7364 / 18.6504` | — |
| `PrimaryString_ext-1` | `PlateSliderV3-4` / `_M-2` | `57.2738 / 57.1878` | `24.5765 / 24.4905` | — |
| `CableP/M_ext-1` | `BoltGuide-1` | `30.6564 / 30.6054` | `30.6564 / 30.6054` | — |
| `CableP/M_ext-1` | `BoltHoldArm-1` | `31.0095 / 30.9585` | `31.0095 / 30.9585` | — |
