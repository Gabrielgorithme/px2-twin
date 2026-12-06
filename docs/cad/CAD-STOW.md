# CAD-STOW change log: MidPlateV2 bridge fix & stow groove, MidPocket, FrontSpacer notch (2026-12-06)

Scope (`MID-BR_design.md`, `CAD-CARW.md` D4): draw MID-BR's `SliderBody_MidPlateV2` / `MirrorSliderBody_MidPlateV2` 7075-T6 material change, stow groove (`|y| 3.50-6.20`), flat-millable two-step groove-to-pocket transition (`Cut-StowStep1` `|y| 6.20-6.40`, `Cut-StowStep2` `|y| 6.40-6.75`), outer-layer `MidPocket` enlargement (`SliderBody_SlotMaster` -> `MidPlateV2`, mirror, `IgliCoating`), and `FrontSpacer` through-notch on both sides (`FrontSpacer-1`, `FrontSpacer-2`); verify `PlateSliderV3` / `PlateSliderV3_M` and Gabriel's tooth unchanged; check 1 deg stow sweep (`>= 0.3 mm`), stowed top (`<= 23.0 mm`), stowed interference (`0`), and exact-CAD 2D/3D bridge FE. Frame B = PX2 world (`Load`: x forward, z up, `|y|` from centre plane). All geometry values `from CAD` (SolidWorks 33.5.0, nominal) unless labelled.

Backups:
- Pre-edit: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_CAD-STOW_run2.zip`
- Round 2 start: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_CAD-STOW_run2_round2.zip`
- Round 3 start: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_CAD-STOW_run2_round3.zip`
- Round 4 start: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_CAD-STOW_run2_round4.zip`

Snapshot: [`2026-12-06_CAD-STOW_stow.json`](file:///C:/PX2work/wt2/w2/data/cad_snapshots/2026-12-06_CAD-STOW_stow.json)

## Who did what
- **Round 1 (`run2/CAD-STOW`, committed `a00e647d` + saved CAD):** generated tangent-arc/line contours in [`stow_req.py`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/stow_req.py), [`stow_contours.py`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/stow_contours.py), and [`stow_contours.json`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/stow_contours.json); updated `SliderBody_SlotMaster` (`MidPocket`), `SliderBody_MidPlateV2` (7075-T6, `StowGroove`, `Cut-StowGroove`, `Chamfer-StowEdge`), `MirrorSliderBody_MidPlateV2` (rebuilt via `MirrorStock`, 7075-T6), `IgliCoating` (rebuilt `Cut-MidPocket`), and `FrontSpacer` (`StowNotch`, `Cut-StowNotch`).
- **Round 2 (committed `33c32bd5`):** pre/post `inventory_diff`, `flat_mill_check(d, "all")` on `SlotMaster`, `FrontSpacer`, `IgliCoating`, `MidPlateV2`, and mirror, 1 deg stow sweep, `asm_check`, initial STEPs.
- **Round 3 (committed `67841a78` + saved CAD):** replaced `Chamfer-StowEdge` (which needed a 90 deg chamfer mill and narrowed the `|y| 6.20` step edge to `0.9879 mm`) with two pure line+arc blind pockets cut by the same Ø2 flat end mill from the inner face (`StowStep1`/`Cut-StowStep1` depth `2.90 mm` -> `|y| 6.40`, `StowStep2`/`Cut-StowStep2` depth `3.25 mm` -> `|y| 6.75`); rebuilt `MirrorSliderBody_MidPlateV2`, re-exported both STEPs, and wrote [`bridge_fe_verify.py`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/bridge_fe_verify.py). Note: [`stow_steps.py`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/stow_steps.py) / [`stow_steps.json`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/stow_steps.json) record the initial `3.20 mm` design study (`bowl (2.84, 12.48)`), whereas the final drawn `Cut-StowStep2` is `3.25 mm` deep (`bowl (2.84, 12.36)`), which `bridge_fe_verify.py` models verbatim.
- **Round 4 (this session):** ran [`bridge_fe_verify.py`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/bridge_fe_verify.py) -> [`bridge_fe_verify.json`](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STOW/bridge_fe_verify.json), verified SHA-256 of all 11 CAD paths vs pre-edit backup, verified STEP mtimes/sizes, re-ran `inventory_diff` vs pre-edit backup, `flat_mill_check(d, "all")`, and B-rep ligaments on `MidPlateV2` and its mirror, re-ran `asm_check` (`Load`/`Preload`), `IInterferenceDetectionMgr`, closer-bushing rotation check, and the 108-pose 1 deg stow sweep on `PX2.SLDASM`, and updated snapshot, changelog, and handoff.

## Part changes (volume, mass, material before -> after)
| Part | Change | Material before -> after | Volume before -> after (mm3) | Mass before -> after (g) | Clean / underdef |
|---|---|---|---|---|---|
| `SliderBody_SlotMaster` | Originating sketch `MidPocket` updated to 4 lines, 4 arcs (zero splines, fully defined): lower-front `R1.1` bowl `Arc7` + `Line5` wall (`122 deg` to `Line1`) + `Arc5` (`R30.039`) + top-rear relief `Line6` (`153 deg` to `Line1`). Replaces old `R0.6`/`R6.0` lower-front and `R0.5`/vertical top-rear corners. | master (0 bodies) | — | — | `True` / `[]` |
| `SliderBody_MidPlateV2` | Material changed to `7075-T6, Plate (SS)`. Added `StowGroove` / `Cut-StowGroove` (6 lines, 4 arcs, fully defined; `2.70 mm` blind pocket from inner face `|y| 3.50` to floor `|y| 6.20`, leaving `1.300 mm` web), `StowStep1` / `Cut-StowStep1` (5 lines, 2 arcs, zero splines, fully defined: `R29.28` + `R1.1` bowl, `2.90 mm` deep to `|y| 6.40`, `1.100 mm` web), and `StowStep2` / `Cut-StowStep2` (5 lines, 2 arcs, zero splines, fully defined: `R29.78` + `R1.1` bowl, `3.25 mm` deep to `|y| 6.75`, `0.750 mm` web). Rebuilt `Cut-MidPocket` from `SlotMaster`. | `6061-T6 (SS)` -> `7075-T6, Plate (SS)` | `12882.917 -> 12688.150` (`-194.767`) | `34.784 -> 35.654` (`+0.870`) | `True` / `[]` |
| `MirrorSliderBody_MidPlateV2` | Rebuilt via `MirrorStock` from `SliderBody_MidPlateV2`; material changed to `7075-T6, Plate (SS)`. | `6061-T6 (SS)` -> `7075-T6, Plate (SS)` | `12882.917 -> 12688.150` (`-194.767`) | `34.784 -> 35.654` (`+0.870`) | `True` / `[]` |
| `FrontSpacer` | Added `StowNotch` (3 lines, 2 arcs, fully defined: `29.7 deg` lower edge from horizontal, `R1.1` end arc, `R29.94` upper arc) + `Cut-StowNotch` (through cut across `|y| 7.50-10.50`). Used on both sides (`FrontSpacer-1`, `FrontSpacer-2`). Unchanged since Round 2. | `6061-T6 (SS)` (unchanged) | `558.220 -> 455.030` (`-103.190`) | `1.507 -> 1.229` (`-0.278`) | `True` / `[]` |
| `IgliCoating` | Rebuilt `Cut-MidPocket` from updated `SliderBody_SlotMaster` `MidPocket` (eliminating `R0.5` FAIL and `R0.6` WARN). Unchanged since Round 2. | `iglidur W300` (unchanged) | `1287.744 -> 1286.057` (`-1.687`) | `1.597 -> 1.595` (`-0.002`) | `True` / `[]` |

## Untouched parts verification (SHA-256 vs pre-edit backup)
| File | SHA-256 identical to pre-edit backup | Clean / volume (mm3) | Notes |
|---|---|---|---|
| `Components/PlateSliderV3.SLDPRT` | `True` (`2d098b51b5af...`) | `True` / `959.966` | Unchanged; Gabriel's tooth (`x_C 8.00`, `Chamfer1`, `Fillet8`) untouched |
| `Components/PlateSliderV3_M.SLDPRT` | `True` (`289b0fd74fdc...`) | `True` / `913.031` | Unchanged |
| `Components/SliderBody_OutPlateV2.SLDPRT` | `True` (`aca603ea5f77...`) | `True` / `7855.870` | Unchanged |
| `Components/FrontLock.SLDPRT` | `True` (`030bc29df978...`) | `True` / `1302.514` | Unchanged |
| `Assemblies/PX2.SLDASM` | `True` (`ce42dd4caf5a...`) | `Load` & `Preload` clean | Left unsaved (no assembly edits needed) |
| `Assemblies/A. Slider.SLDASM` | `True` (`3200fcacdfbf...`) | `whats_wrong = []` | Unchanged |

## `inventory_diff` against pre-edit backup (every line explained)
- `SliderBody_MidPlateV2`:
  - `Chamfer1: edges 3 -> 2`: **intended.** In the backup, `Chamfer1` (`1.0 mm x 45 deg`) chamfered 3 vertical edges: the front `Cut-MidPocket` exit at `z_B 23.0`, the `Cut-Slots`/`Cut-SlotsMidOnly` step, and the old `Cut-MidPocket` top-rear 90 deg exit at `B (-9.007, 23.0)`. `MidPocket` Piece B replaced that vertical wall (`Line4`) with the `153 deg` slanted relief (`Line6`), superseding the old corner chamfer.
  - `body 0: concave R0.500 faces 1 -> 0`, `concave R0.600 faces 1 -> 0`, `concave R6.000 faces 1 -> 0`: **intended.** These were the three replaced `MidPocket` arcs (`Arc6 R0.5`, `Arc3 R0.6`, `Arc4 R6.0`), now replaced by `R1.1` bowl `Arc7` and tangent straight wall `Line5`.
- `MirrorSliderBody_MidPlateV2`:
  - `body 0: concave R0.500 faces 1 -> 0`, `concave R0.600 faces 1 -> 0`, `concave R6.000 faces 1 -> 0`: **intended.** Mirrors `SliderBody_MidPlateV2` via `MirrorStock`.
- `FrontSpacer`: `clean: True`, `items: []`.
- `IgliCoating`:
  - `body 1: cylinder faces 35 -> 33`, `concave R0.500 faces 1 -> 0`, `concave R0.600 faces 1 -> 0`, `concave R6.000 faces 1 -> 0`: **intended.** Same `MidPocket` update propagated to `IgliCoating`'s `Cut-MidPocket` (removing 3 small arcs and adding 1 `R1.1` arc -> net `-2` cylinder faces).

## `flat_mill_check(d, "all")` & B-rep ligaments / walls
- `FrontSpacer` (best axis `z`, fails `x:3, y:3, z:0`): **0 FAIL, 0 WARN.**
  - M3 clearance hole walls to `Cut-StowNotch` (flagged `< 2.0 mm`): **`1.1372 mm`** (at `(-18.0, 246.187)` -> `B (10.30, 18.0)`) and **`1.3433 mm`** (at `(-1.0, 245.387)` -> `B (9.50, 1.0)`), matching MID-BR (`1.10 / 1.32 mm`, compression-clamped by M3x25s).
- `IgliCoating` (best axis `z`, fails `x:17, y:17, z:0`): **0 FAIL, 1 WARN** (`Cut-NutPinHole` R1.0, pre-existing). Pre-edit had 1 FAIL (`Cut-MidPocket` R0.5) and 2 WARN; both `MidPocket` items are now cleared.
- `SliderBody_MidPlateV2` (best axis `z`, fails `x:31, y:29, z:1`):
  - **4 WARN** (pre-existing `Cut-Extrude12` R0.75 at rear; `Cut-MidPocket` R0.6 WARN removed). `Cut-StowStep1` and `Cut-StowStep2` produce **0 FAIL, 0 WARN** in `z`.
  - **1 FAIL** (`Cut-Slots/Cut-StowGroove`, "sharp internal corner along the tool axis (walls at 100 deg), length 2.70 mm" at part `(-18.793, 224.438, 1.3)`): **false positive on a convex fin tip.** Measured face normals at the edge midpoint `(-18.7934, 224.4383, 2.65)`: `Cut-Slots` (`R19.166`, concave) `n0 = [0.980555, -0.196247, 0]`, `Cut-StowGroove` (`R1.0`, convex) `n1 = [0.355401, 0.934714, 0]`, `dot(n0, n1) = +0.165055 > 0` (exterior turn `80.5 deg` = `99.5 deg` **convex** material corner). `flat_mill_check` flags it because `Cut-Slots` extends across `z 0..4` while `Cut-StowGroove` ends at `z = 1.3`, so the edge parameter midpoint sits at the `z = 1.3` step where `_probe` lands on the lower slot cylinder wall. `Cut-StowGroove`, `Cut-StowStep1`, and `Cut-StowStep2` are all cut directly with a Ø2 flat end mill, inner face up (single set-up).
  - **MidPlateV2 ligaments (B-rep `IModelDoc2.ClosestDistance`, flagged `< 2.0 mm`):**
    - Web thicknesses: groove floor (`|y| 6.20..7.50`) **`1.3000 mm`**, `Cut-StowStep1` floor (`|y| 6.40..7.50`) **`1.1000 mm`**, `Cut-StowStep2` floor (`|y| 6.75..7.50`) **`0.7500 mm`**.
    - Outer-layer bridge `Cut-Slots` (`R19.166`) to `Cut-MidPocket` (`|y| 6.75..7.50`): **`2.1411 mm`** to `Arc5` (`R30.039`), **`1.6879 mm`** to lower-front `Line5` (`B (1.044, 10.156)` to `(2.475, 11.051)`).
    - `Cut-Slots` (`R19.166`) to `Cut-StowStep1` (`|y| 6.20..6.40`): **`1.1712 mm`** (at `z_part 1.3`); to `Cut-StowStep2` (`|y| 6.40..6.75`): **`1.6100 mm`** (at `z_part 0.75`).
- `MirrorSliderBody_MidPlateV2` (best axis `z`, fails `x:32, y:30, z:1`):
  - **4 WARN** (pre-existing `R0.75`), **1 FAIL** (`SliderBody_MidPlateV2_Mirrored`, `at_mm [0.0, 47.887, -1.0]`, pre-existing rear trigger corner; the `Cut-MidPocket` R0.5 FAIL present in backup is eliminated).

## Exact-CAD bridge FE verification (`bridge_fe_verify.json`)
Coupled 2D membrane (`MidPlateV2 + OutPlateV2`, true `Cut-MidPocket` void, 4 thickness layers) and 5-layer 3D TET10 submodel (`x_B -30..9.5`, `z_B 6..23.6`) on the exact as-drawn `Cut-StowGroove` (`2.70 mm`), `Cut-StowStep1` (`2.90 mm`), and `Cut-StowStep2` (`3.25 mm`) geometry (`7075-T6`, `Sy_B209_min = 455 MPa` `assumed`, `notch_allowance = 1.3` `assumed`, peak memory `1.98 GB` commit / `1.61 GB` working set, `3166.6 s`).
- **2D convergence (`h0 = 0.35 -> 0.20`):** `109,270 -> 202,152` DOF; `L1` bound `86.094 -> 80.408 MPa` vm (all shares within `0.7 %`: `80.408..80.957 MPa`); `L4_40 = 3.783 MPa/N`; `L3 = 2.937 MPa/N` (`simulated`).
- **3D TET10 convergence (`h0 = 0.42 -> 0.34`, 5 layers):**
  - `h0 = 0.42` (`86,944` tets, `402,468` DOF): `L1` `108.415 vm / 137.208 p1 MPa` at `B (2.81, 10.51, 6.75/7.12)`; `L4_40` `6.716 vm / 7.032 p1 MPa/N`.
  - `h0 = 0.34` (`113,361` tets, `523,119` DOF): `L1` `96.952 vm / 108.146 p1 MPa` at `B (-11.21, 18.80, 6.20)`; `L4_40` `5.068 vm / 5.758 p1 MPa/N` at `B (2.20, 11.00, 6.20)`.
- **Design cases in `7075-T6` (with `1.3` notch allowance; stresses `simulated`, stroke loads `simulated`, handling/stowing/allowables `assumed`):**
  - `L1_cocking_E40`: **`126.0 MPa`** vm / **`140.6 MPa`** p1 -> **`SF 3.61`** (`>= 1.5`).
  - `L1_cocking_600N` (`600/517`): **`146.3 MPa`** vm / **`163.2 MPa`** p1 -> **`SF 3.11`** (`>= 1.5`).
  - `L3_handling_2g` (`25.5 N/side`): **`117.4 MPa`** vm -> **`SF 3.87`** (`>= 1.5`).
  - `L4_stow_normal_20N_lever` (share `0.527`): **`34.7 MPa`** vm -> **`SF 13.1`** (`>= 1.5`).
  - `L4_stow_abuse_100N_lever` (share `0.527`): **`173.6 MPa`** vm -> **`SF 2.62`** (`>= 1.5`).
  - `L4_stow_abuse_100N_bound` (share `1.0`): **`329.5 MPa`** vm -> **`SF 1.38`** (`>= 1.0`).
- **Fatigue `L1` (`1e5` cycles, `R = 0`, machined `ka = 0.838`):** `sigma_ar = 214.6 MPa` -> **`SF_SWT = 2.158`**, **`SF_Goodman = 2.22`** (`>= 1.0`).

## Stow sweep & interference (`PX2.SLDASM` `Load`, 1 deg sweep `str_-8 .. phi 104.1 deg`)
Rigid-body sweep on world-transformed CAD solid bodies along the CAD slot arc (`slot_c = (-15.2097, 0)`, `R17.0`, `pitch = 22.8254 mm`, `base = 28.8108 deg`; saved stowed pose `rear_pin = (-19.1775, 5.9998)`, `phi0 = 104.0001 deg`, `tilt0 = -55.1089 deg`). Units: mm; all values `from CAD`.

| Pose | `x_pin` | `tilt (deg)` | `top z_B` | `P-Mid (+)` | `P-Mid (-)` | `P-FS (+)` | `P-FS (-)` | `HT->IgPk` | `P->Steps` | `Sp-Mid` | `Scr-Mid (+/-)` | `CB-FS` | `CB-Groove` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `str -8` | -43.2097 | 0.00 | 32.9054 | 0.6000 | 0.6000 | 25.6775 | 25.6775 | 24.3360 | 9.3384 | 4.2754 | 5.7500 / 4.7500 | 41.53 | 11.69 |
| `str -4` | -39.2097 | 0.00 | 32.9054 | 0.6000 | 0.6000 | 21.6880 | 21.6880 | 20.4096 | 6.0358 | 4.2754 | 5.7500 / 4.7500 | 37.55 | 8.15 |
| `phi 0` | -35.2097 | 0.00 | 32.9054 | 0.6000 | 0.6000 | 17.7024 | 17.7024 | 16.5186 | 3.5084 | 4.2754 | 5.7500 / 4.7500 | 33.58 | 5.07 |
| `phi 10` | -32.3976 | -0.74 | 32.8286 | 0.5213 | 0.5213 | 14.7941 | 14.7941 | 13.5236 | 2.4434 | 4.1975 | 5.6708 / 4.6708 | 30.66 | 3.55 |
| `phi 20` | -29.9260 | -2.90 | 32.5810 | 0.3466 | 0.3466 | 12.0827 | 12.0827 | 10.3228 | 1.5351 | 4.0589 | 5.4160 / 4.4160 | 27.83 | 3.23 |
| `phi 30` | -27.8028 | -6.34 | 32.1167 | 0.3000 | 0.3000 | 9.7902 | 9.7902 | 6.9853 | 1.3500 | 4.0581 | 4.9399 / 3.9399 | 25.14 | 3.23 |
| `phi 40` | -26.0006 | -10.89 | 31.3766 | 0.3000 | 0.3000 | 8.2411 | 8.2411 | 3.5863 | 1.3500 | 3.5648 | 4.1839 / 3.1839 | 22.66 | 3.20 |
| `phi 50` | -24.4742 | -16.34 | 30.3040 | 0.3000 | 0.3000 | 7.6106 | 7.6106 | 0.8208 | 0.3000 | 2.8217 | 3.0917 / 2.0917 | 20.41 | 3.10 |
| `phi 60` | -23.1754 | -22.52 | 29.3917 | 0.3000 | 0.3000 | 5.4482 | 5.4482 | 0.7341 | 0.3000 | 2.5834 | 1.9736 / 0.9736 | 18.46 | 2.34 |
| `phi 70` | -22.0596 | -29.28 | 28.5717 | 0.3000 | 0.3000 | 3.0297 | 3.0297 | 0.6931 | 0.3000 | 2.6128 | 1.9835 / 0.9835 | 16.87 | 2.83 |
| `phi 80` | -21.0890 | -36.48 | 27.3639 | 0.3000 | 0.3000 | 0.7038 | 0.7038 | 0.7260 | 0.3000 | 1.5632 | 2.0337 / 1.0337 | 15.72 | 3.75 |
| `phi 90` | -20.2325 | -44.05 | 25.7471 | 0.3000 | 0.3000 | 0.5224 | 0.5224 | 0.7369 | 0.3000 | 0.6054 | 2.0195 / 1.0195 | 14.85 | 4.37 |
| `phi 100` | -19.4647 | -51.90 | 23.7215 | 0.3000 | 0.3000 | 0.5229 | 0.5229 | 0.6961 | 0.3000 | 0.6071 | 1.9687 / 0.9687 | 13.14 | 4.93 |
| `103.971` (rear cap) | -19.1797 | -55.09 | **22.8075** | 0.3000 | 0.3000 | 0.5236 | 0.5236 | 0.3769 | 0.3000 | 0.3459 | 1.9828 / 0.9828 | 12.55 | 5.14 |
| `104.0001` (**saved**) | -19.1777 | -55.11 | **22.8005** | 0.3000 | 0.3000 | 0.5236 | 0.5236 | 0.3684 | 0.3000 | 0.3356 | 1.9826 / 0.9826 | 12.55 | 5.14 |
| `104.1` (front cap) | -19.1706 | -55.19 | **22.7768** | 0.3000 | 0.3000 | **0.5148** | **0.5148** | **0.3389** | 0.3000 | **0.3003** | 1.9818 / 0.9818 | 12.53 | 5.14 |
| `104.6` (+0.5° sens.) | -19.1355 | -55.59 | 22.6571 | 0.1587 | 0.1587 | 0.3720 | 0.3720 | — | 0.1924 | 0.1237 | 1.8415 / 0.8415 | — | — |

Columns: `P-Mid (+/-)` = `PlateSliderV3/_M` to `MidPlateV2/_M`; `P-FS (+/-)` = `PlateSliderV3/_M` to `FrontSpacer-1/-2`; `HT->IgPk` = `PlateSliderV3` head/tooth faces to `IgliCoating-5` `Cut-MidPocket` (byte-identical to Round 2); `P->Steps` = `PlateSliderV3` to `Cut-StowStep1` & `Cut-StowStep2`; `Sp-Mid` = `SliderSpacer` to `MidPlateV2/_M`; `Scr-Mid` = `M2.5x16` to `MidPlateV2` / `MirrorMidPlateV2`; `CB-FS` / `CB-Groove` = `2x1 Oblong Slider Trimmed-1` to `FrontSpacer-1` / `Cut-StowGroove`.

- **Full 1 deg sweep minimums (`str_-8` .. `phi 104.1`, 108 poses):**
  - `PlateSliderV3` / `_M` to `MidPlateV2` / `_M`: **`0.3000 mm`** (limit `>= 0.300`).
  - `PlateSliderV3` to `Cut-StowStep1` / `Cut-StowStep2`: **`0.3000 mm`** (limit `>= 0.300`).
  - `PlateSliderV3` / `_M` to `FrontSpacer-1/-2`: **`0.5148 mm`** (limit `>= 0.300`).
  - `PlateSliderV3` head/tooth faces to `IgliCoating` `Cut-MidPocket`: **`0.3389 mm`** (`PlateSliderV3` outer lane to `IgliCoating` rubbing face keeps its designed `0.1000 mm` running gap; `OutPlateV2` `0.5000 mm`; `FrontLock` `>= 1.2849 mm`).
  - `SliderSpacer` to `MidPlateV2` / `_M`: **`0.3003 mm`**.
  - `M2.5x16` to `MidPlateV2` / `_M`: **`1.9445 / 0.9445 mm`**; to `FrontSpacer-1/-2`: **`3.1037 / 2.1037 mm`**.
  - **Interference (`IInterferenceDetectionMgr` stowed + `CheckInterferenceBetweenTwoBodies` across 108 poses):** **`0.0000 mm3`** for every carriage plate, spacer, and screw against `MidPlateV2`, `MirrorMidPlateV2`, `FrontSpacer-1/-2`, `OutPlateV2`, `MirrorOutPlateV2`, `FrontLock`, `IgliCoating`, and `BoltGuide`.
  - Pre-existing non-edit overlaps in `IInterferenceDetectionMgr` (saved stowed pose): `PlateSliderV3-4` / `M2.5x16-1` tap-drill (`7.5581 mm3`, modelled Ø2.05 minor dia, `CAD-CARW`), and `2x1 Oblong Slider Trimmed-1/-2` / `MidPlateV2` & mirror (`4.8873 mm3` per side in `Cut-SlotsMidOnly` from `Parallel14` holding the bushings at their upright/stow angle; rotated `+27..+35 deg` to align along the slot, overlap drops to **`0.0000 mm3`**).

## Assembly & STEP exports
- `PX2.SLDASM` (`Load` and `Preload`): `whats_wrong = []`, `mate_errors = []`, `nothing_moved = {}` across config switch, `FrameB_X` unsuppressed, `A. Slider` `whats_wrong = []`, `RearPin_TravelLimit` (`0.900..165.340`) intact.
- AP214 STEP exports (`C:\Users\gabri\OneDrive\PX2\STEP\`, all `ok=True`, `errors=0`, `step_mtime >= part_mtime`):
  - `SliderBody_MidPlateV2.step`: `299.2 kB` (`306,377 B`)
  - `MirrorSliderBody_MidPlateV2.step`: `299.4 kB` (`306,575 B`)
  - `IgliCoating.step`: `160.5 kB` (`164,348 B`)
  - `FrontSpacer.step`: `40.5 kB` (`41,436 B`)
