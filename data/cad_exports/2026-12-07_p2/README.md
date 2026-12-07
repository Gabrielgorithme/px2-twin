# PX2 Prototype 2 CAD Export Pack `2026-12-07_p2` (Task CAD-Z)

Read-only verification and export of `OneDrive\PX2\Assemblies\PX2.SLDASM` (SolidWorks 33.5.0). Frame B, mm, g, N, MPa, deg.

**Provenance.** Zero physical measurements exist in this pack (`measured_values_in_pack = 0`).
- **Geometry, poses, volumes, meshes, landmarks, mates:** read-only `CAD` from SolidWorks (`CadSnapshot` layer).
- **Masses, CoM, inertias:** `assumed` (STL display tessellation volume × SolidWorks / `PX2 Materials` database card density, cross-checked against SolidWorks whole-assembly `IMassProperty2` to within `-0.092 %`).
- **Engineering check tables (TRIG-CHK1, TRIG-CHK2, BAL-04):** `simulated` on `assumed` inputs as cited from their handoffs.

## 1. Source, STEP Export, and Integrity

| Item | Value |
|---|---|
| Source assembly | `C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM` (4,869,243 bytes, SHA-256 `4d71078e0e0f91ac2f88bae432e92f86fe5a3e929f09237b626633b14d26a8d0`) |
| Frozen `NutV2.SLDPRT` | `C:\Users\gabri\OneDrive\PX2\Components\NutV2.SLDPRT` (SHA-256 `9614f194cbad90b35808f743dda6a35a7e4e218aef2ce6a512f5d2f4a1c3d645`, unchanged) |
| Read-only disk check | 166 files before, 166 after, 0 added, 0 removed, 0 modified, 0 lock files (`identical: true`) |
| Backups (pre-session) | `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-07_CAD-Z_run2_round2.zip`, `round3.zip` (70,199,057 bytes), `round4.zip`, & `round5.zip` (zero CAD changes across rounds 2–5) |
| Full-assembly STEP | `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-07.STEP` (AP214, 17,106,764 bytes, SHA-256 `e7bc608ccaf23decde5a7e96864167d68bb9ce53c14858d5007ce480e0b12b1e`) |
| As-built snapshot | `data/cad_snapshots/2026-12-07_CAD-Z_asbuilt.json` |

### Pack Files & Conventions

| File | Content |
|---|---|
| `manifest.json` | Source hashes, STEP path/SHA-256, Load/Preload world-to-B transforms, landmark residuals |
| `bom.csv`, `bom.json` | 116 deduplicated BOM rows with SW materials, densities, volumes, masses, STEP cross-references, `DESIGN_LOCK` notes |
| `mass_properties_load.json` | Load configuration (`__assembly__` + 253 component rows, BAL layout; not named `mass_properties.json` per TWIN-1C Decision 1 so `shot_energy.masses` `cad_export='auto'` and `bolt` keep reading `2026-11-30_v1`) |
| `mass_properties_preload.json` | Preload configuration as solved on open, mapped to Frame B |
| `transforms.json` | `Load` and `Preload` poses (`p_B = p_part @ R + T`, row-major `R_rowvec`, `T_mm` in mm) |
| `groups.json` | 21 moving-part groups, 364 mates classified into inter-group joints and intra-group mates |
| `meshes/*.stl` | 115 binary STL files (part frame, mm, SolidWorks display tessellation) |
| `pose_interference.json` | Exact 3D `manifold3d` boolean interference check across 6 poses + clearances |
| `drift_report.json` | Live 2026-12-07 CAD vs `p2_pick` (`str03_pick_camD_30x5 + p2_pick_latch_spec`) comparison |
| `checks.json` | Self-checks, mass sums, group rigid motion, string poses, interference summary |
| `raw/*.json` | Read-only SolidWorks API extracts (`cadz_load_raw.json`, `cadz_preload_raw.json`, mate graphs, interference lists) |

- **Inertia convention:** `inertia_com_B_gmm2` is the tensor about the CoM on B axes with off-diagonal `−∫xy dm` (SolidWorks `GetMomentOfInertia(0)` sign flipped on export).
- **Rebuild scripts:**
  - `python -m data.cad_exports.tools.build_cadz`
  - `python -m data.cad_exports.tools.cadz_pose_interference`
  - `python -m data.cad_exports.tools.cadz_live_drift`

## 2. Assembly Health & Frame Landmarks (`CAD`)

- **Rebuild & mates:** **0 rebuild errors (`whats_wrong = []`), 0 bad mates, 0 missing references** across `PX2.SLDASM` and all 7 subassemblies (`A. Riser`, `A. Handles`, `A. Cam`, `MirrorA. Cam`, `A. Arm`, `A. Slider`, `A. Strings`) in both `Load` and `Preload` (364 total mates: 31 + 46 + 66 + 23 + 26 + 143 + 29 + 0).
- **Preload frame alignment:** `SliderBody_MidPlateV2-1` and all body plates agree between Load and Preload to `9.21e-11 mm` (grounded at Frame B in Run 2).

| Landmark | Component | Expected B (x, z) mm | CAD Load & Preload B (x, z) mm | Bore Ø mm | Residual mm |
|---|---|---|---|---|---|
| Nut pivot | `A. Slider-1/NutV2-1` | (-185.99, 16.0) | (-185.9867, 16.0) | 3.02 | 0.0033 |
| Trigger pivot | `A. Slider-1/TriggerLeft-1` | (-215.89, 6.0) | (-215.8867, 6.0) | 3.00 | 0.0033 |
| Lever pivot | `A. Arm-1/PlateArm-1` | (-229.89, 6.0) | (-229.8867, 6.0) | 3.05 | 0.0033 |
| Sear pivot | `A. Slider-1/Sear-1` | (-195.4327, 9.5901) | (-195.4327, 9.5901) | 3.00 | 0.0000 |

## 3. BOM & Mass Summary (`CAD` / `assumed`)

- **BOM:** 116 line items (`bom.csv`, `bom.json`), 253 total components (246 part components: 233 resolved in `Load`, 233 resolved in `Preload`, 6 suppressed in both: `M3x8 Countersunk-2/-3`, `BoltSpring-1` superseded by `CAD-E`, `IgliCoating-2/-3/-4`).
- **Load visible physical mass:** **1990.4141 g** (SolidWorks `IMassProperty2`) vs **1988.5884 g** (composed STL × SW density, diff **-0.0917 %**, CoM `[-228.1191, 0.3962, 2.2940]` mm vs SW `[-228.1190, 0.3967, 2.2880]`, `d_com = 0.0060 mm`). Including hidden (`HandleStock-1`, `IgliCoating-5/-6`): 2164.8928 g SW vs 2162.8597 g STL (`-0.0939 %`, inertia diff `0.1118 %`).
- **Preload visible physical mass:** **1990.4053 g** (SW) vs **1988.6051 g** (STL, diff **-0.0904 %**, CoM `[-228.7364, 0.3423, 2.2624]` mm, `d_com = 0.0063 mm`).
- **Key `DESIGN_LOCK` material notes recorded in `bom.csv`:**
  - `NutV2.SLDPRT`: SW card `AISI Type A2 Tool Steel` (7.86 g/cm³, 5.855 g); ordered/frozen rev B is **D2 hardened tool steel 58–61 HRC** (`DESIGN_LOCK §3`).
  - `Sear.SLDPRT`: SW card `1.7225 (42CrMo4)` (7.80 g/cm³, 5.530 g, DIN equivalent of **4140 Q&T**).
  - `TriggerReleaseBlock.SLDPRT`: SW card `1.2842 (90MnCrV8)` (7.61 g/cm³, 0.305 g, O1 equivalent, **hardened 58–61 HRC**).
  - Dowels & pins (`3x10`, `3x27`, `3x33`, `3x7.5`, `5x33`, `2x10`, `StopPin2x24`, `SearRollerAxle`, `TriggerBlockDowel`, `TriggerPivotPin`): SW card generic `Alloy Steel`; buy/twin spec is **hardened ISO 8734 m6 dowel (Rm ~1300 MPa)** (`DESIGN_LOCK §4`).
  - Cams, LimbClamps, Tensioner, PlateMidarmV2/_M, PlateSliderV3/_M, MidPlateV2/_M, SliderSpacer, TriggerLeft/Right, BoltHoldArm, EccentricBush: **7075-T6** (`2.81 g/cm³`).
  - `25mm Limb` / `25mm Limb Preload`: SW card `GFRP UD glass-epoxy (bow limb)` (`1.90 g/cm³`, E = 40 GPa vs twin assumed 35 GPa).
  - Strings/cables (`*_ext.SLDPRT`): SW material `(unassigned)` (`1.00 g/cm³` default); Dyneema-class cord (`STR-SIZE` / `BAL-04`).

## 4. Every Mesh in Its Pose (`CAD`)

- **100 % coverage:** 115 binary STL files on disk, 115 referenced, 0 unreferenced, 0 resolved parts without mesh or mass, 0 temp paths (`every_component_has_entry.pass = true`).
- **All 6 sized string/cable meshes verified in pose (`checks.json → strings_in_pose`):**

| String / Cable Component | Config | BBox B min (mm) | BBox B max (mm) | Key Clearances in Pose (mm) |
|---|---|---|---|---|
| `LoadPrimaryString_ext-1` | Load | [-184.847, -118.579, 24.081] | [-31.407, 118.579, 26.754] | LeftCam `0.019`, MirrorLeftCam `0.020`, NutV2 `0.184` |
| `LoadCableP_ext-1` | Load | [-199.445, 29.549, 18.522] | [-50.161, 96.704, 22.399] | LeftCam `0.032`, CableKnob-1 `0.010` |
| `LoadCableM_ext-1` | Load | [-199.446, -96.704, 18.522] | [-50.161, -29.648, 22.399] | MirrorLeftCam `0.043`, CableKnob-2 `0.091` |
| `PreloadPrimaryString_ext-1` | Preload | [-104.121, -159.972, 24.113] | [-41.481, 159.972, 26.786] | LeftCam `0.032`, MirrorLeftCam `0.004`, **BoltGuide-1 surface `0.477`** (`0.4672` exact CAD per `STR-MODEL-CAD`, closing Run 1 `CAD-10.1`) |
| `PreloadCableP_ext-1` | Preload | [-199.444, 29.551, 18.522] | [-41.799, 145.538, 22.431] | LeftCam `0.023`, CableKnob-1 `0.012` |
| `PreloadCableM_ext-1` | Preload | [-199.444, -145.538, 18.522] | [-41.799, -29.651, 22.431] | MirrorLeftCam `0.027`, CableKnob-2 `0.011` |

- **Known pose-solve notes (non-faults):**
  - `LeftCam-1` in `Preload`: known under-defined configuration-switch drift in SolidWorks memory (`delta_vs_y_mirror = [+0.2902, -1.7079, -1.1661] mm` vs `MirrorLeftCam-1`, `STR-MODEL-CAD`); `MirrorLeftCam-1` holds the exact brace pose.
  - `sear` group motion: `Sear-1`, `SearRoller-1`, `SearRollerAxle-1`, and `SearSpring-1` have `0.0000 mm` deviation between Load and Preload; the `2.5924 mm` `max_member_deviation_mm` is solely the 9 free-rolling `SearNeedle` pins orbiting the roller pitch circle without a phase-angle mate.

## 5. Multi-Pose 3D Interference Audit (`CAD`)

Exact `manifold3d` boolean intersection of all 226 manifold visible Load meshes (4 non-manifold meshes — `RearLimbHolder-2`, `RiserRight-1`, `LeftCam-1`, `MirrorLeftCam-1` — checked separately via KD-tree distance in every pose and clear by `>= 5.8876 mm`) across 6 linkage poses:

| Pose | Rear pin x_B (mm) | Crank opening (deg) | Real CAD clashes | Pose artifacts | Unexpected | Non-manifold min clear (mm) | Tightest non-clash clearances (mm) |
|---|---|---|---|---|---|---|---|
| `stowed` | -19.1777 | 7.013 | **2** | 0 | 0 | 13.0209 | PlateMidarmV2 vs Trigger `46.42`, stowed top `z_B = 22.8005` |
| `catch` | -35.2100 | 28.230 | **0** | 0 | 0 | 13.0691 | PlateMidarmV2 vs Trigger `48.14`, MidPlate2 vs PlateSliderV3 `142.91` |
| `mid_stroke` | -108.0000 | 71.749 | **0** | 0 | 0 | 13.0504 | PlateMidarmV2 vs Trigger `28.37`, SliderSpacer vs BoltHoldArm `49.30` |
| `full_draw` | -180.7944 | 133.600 | **3** | 7 | 0 | 7.3116 | PlateMidarmV2 vs Trigger `1.4357`, MidPlate2 vs PlateSliderV3 `1.8380` |
| `full_draw_latched` | -180.5000 | 133.009 | **1** | 7 | 0 | 7.4625 | PlateMidarmV2 vs Trigger `1.8671`, MidPlate2 vs PlateSliderV3 `2.0218` |
| `rear_stop` | -183.5197 | 139.696 | **7** | 9 | 0 | 5.8876 | PlateMidarmV2 vs Trigger `0.4676`, MidPlate2 vs PlateSliderV3 `0.7436`, NutV2 at `-4.58°`: **CLASH `1.8867 mm³/side` (`0.367 mm` deep, blocks at `+0.84°`)** |

### Real CAD Interferences Found (`pose_interference.json`)

1. **`stowed` (2 items, `25.9062` & `17.1974 mm³`):** `PlateMidarmV2-2` vs `SliderBody_MidPlateV2-1` and `PlateMidarmV2_M-1` vs `MirrorSliderBody_MidPlateV2-2` (`26.389 / 17.442 mm³` in SW static check). Expected: Gabriel's deferred `DESIGN_LOCK §6` `PlateMidarmV2` top-edge stow relief (`4.0°`, `>= 2.47 mm`) is not yet in CAD.
2. **`full_draw_latched` (1 item, `9.1145 mm³`):** `3x27 Dowel-1` vs `HandleLeft-1`. Crank pin extends to `y = +16.5 mm` past `HandleLeft-1` inner pocket wall `y = +15.2 mm` (present through `full_draw` and `rear_stop`).
3. **`full_draw` (3 items):** `3x27 Dowel-1` vs `HandleLeft-1` (`9.1145 mm³`), plus `PlateArm-1` vs `HandleLeft-1` (`0.1380 mm³`) and `PlateArm_ M-1` vs `HandleRight-1` (`0.1385 mm³`) — handles lack 140° crank relief (`CORE-02`).
4. **`rear_stop` (7 items):**
   - **NEW latch-blocking finding:** `PlateMidarmV2-2` vs frozen `NutV2-1` (`0.0529 mm³` at `th_twin = 0.00°` Load; **`1.8867 mm³`** at true rear-stop `th_twin = -4.58°` / `rot_B_CCW = +4.58°`) and `PlateMidarmV2_M-1` vs frozen `NutV2-1` (`0.0529 mm³` at Load; **`1.8867 mm³`** at `-4.58°`), `0.367 mm` deep, bbox `x [-189.75, -187.39], y [±0.00, ±2.50], z [8.75, 9.73]` mm — midarm top edge blocks nut closing at `th_twin = +0.84°` (`0.8356°`) so the crossbow will not latch; needs a `~0.7 mm` relief on the `PlateMidarmV2` / `_M` top edge since `NutV2` is frozen.
   - **NEW CAD-Z finding:** `PlateMidarmV2-2` vs `Sear-1` (`1.0458 mm³`) and `PlateMidarmV2_M-1` vs `Sear-1` (`1.0459 mm³`), bbox `x [-194.62, -192.93], y [±0.00, ±2.50], z [6.44, 7.86]` mm — midarm upper edge clips the `Sear-1` R3.05 pivot boss (raised to `z 9.59` in `CAD-D4`) in the final `0.5 mm` of over-travel (`0.0000 mm³` at `x = -183.00`, `1.0459 mm³` at `x = -183.52`).
   - `PlateArm-1` vs `HandleLeft-1` (`58.5145 mm³`) and `PlateArm_ M-1` vs `HandleRight-1` (`58.4736 mm³`).
   - `3x27 Dowel-1` vs `HandleLeft-1` (`9.1145 mm³`).

### Accepted Exception (Gabriel Decision (a), 2026-12-07) & 4th Relief Pending Sign-Off

Gabriel decision (a) (`2026-12-07`) accepted the `2026-12-07_p2` export pack as-is with CAD kept untouched (read-only), deferring the original three CAD reliefs (`PlateMidarmV2` `~0.8 mm` sear-boss clearance at `rear_stop`, `PlateMidarmV2` `4.0° >= 2.47 mm` top-edge stow relief, and `HandleLeft`/`HandleRight` `140°` crank relief + `3x27 Dowel-1` centering) to final manual task **`GAB-RELIEFS`** after the twin is done.

**NOT covered by decision (a) — pending Gabriel's sign-off / addition to `GAB-RELIEFS`:** the **4th latch-blocking `PlateMidarmV2` / `_M` vs frozen `NutV2-1` relief (`~0.7 mm` on the `PlateMidarmV2` / `_M` top edge)** identified after correcting the nut closing rotation sign (`+4.58°` CCW in Frame B).

### SolidWorks Static Interference Summary (`raw/cadz_interference_*.json`)

- **Load (159 entries):** 38 limb-root / retainer overlaps (incl. intended `0.85 mm` root squeeze and `BottomCylLimbRetainer`/`TopCylLimbRetainer` `3644.6 mm³`), 110 hardware/body items (predominantly M2.5/M3/M4/M6 tap-drill thread overlaps, `MidPlate2` vs `IgliCoating-1/-7` `56.96 mm³` pre-existing, `PlateMidarmV2` stowed vs `MidPlateV2`, `Tensioner` rear block vs `MidPlateV2` `4.06 mm³` / `HandleMiddle` `3.24 mm³` / `Riser` `0.31 mm³`, `HandleLeft` vs `HandleSwivel` `10.71 mm³`), and 11 small string-cam seat offsets (`<= 3.656 mm³`, explained by `STR-MODEL-CAD`).
- **Preload (9 entries):** all 9 are between `25mm Limb Preload-3` and `A. Cam-1` / `A. Riser-1` parts due to the known under-defined `LeftCam-1` in-memory configuration-switch drift (`STR-MODEL-CAD`).

## 6. Drift Report (`drift_report.json`, Live CAD vs `p2_pick`)

Official `tools.drift` continues to evaluate Run 1 snapshots (`classification.json` marks `2026-12-07_CAD-Z_asbuilt.json` and `2026-12-07_p2` as `"not read yet"` pending a CORE update). Live CAD vs `p2_pick` (`str03_pick_camD_30x5 + p2_pick_latch_spec`): **20 match, 2 explained, 6 drift**:

| Field | Status | Twin (`p2_pick`) | CAD (`2026-12-07`) | Delta | Note |
|---|---|---|---|---|---|
| `limbs_strings.E_GPa` | explained | 35.0 GPa | 40.0 GPa | -5.0 GPa | Gabriel assumed 35 GPa vs SW card 40 GPa |
| `latch.nut_material_name` | explained | D2 / O1 58–61 HRC | AISI Type A2 Tool Steel | — | Ordered/frozen D2 rev B; SW card holds A2 |
| `limbs_strings.secondary_post_B (+y)` | drift | [-188.187, 27.677] mm | [-190.4962, 38.4992] mm | [2.3092, -10.8222] mm | `CAD-A3` moved CableKnobs to TENS-OPT `(b)`; `p2_pick` holds old anchor |
| `derived:secondary_post_neg_B (-y)` | drift | [-190.4962, -38.4992] mm | [-190.4962, -38.5992] mm | [0.0, 0.1] mm | `HandleMiddle` 21.1 vs 21.0 mm (`-0.100 mm` y asymmetry on `CableKnob-2`) |
| `latch.nut_thickness_mm` | drift | 6.60 mm | 6.625 mm | -0.025 mm | `NutV2` ordered band 6.60–6.65 mm (frozen rev B) |
| `cad_internal:pin_paths_local_stow_x_B` | drift | -19.179735 mm | -18.179735 mm | -1.000 mm | **Open for Gabriel** |
| `cad_internal:rear_pin_travel_limit_max_mm` | drift | 164.342 mm | 165.340 mm | -0.998 mm | **Open for Gabriel** |
| `cad_internal:preload_left_cam_origin_y_z` | drift | [-70.5063, 125.5361, 23.3571] mm | [-70.2161, 123.8282, 22.1910] mm | [-0.2902, 1.7079, 1.1661] mm | Known `LeftCam-1` Preload in-memory switch drift |

## 7. `TRIG-CHK1` Result Tables (`simulated` / `assumed`, `docs/handoffs/TRIG-CHK1.md`)

### Nominal Part, True Runs (517 N | 600 N, μ 0.05–0.30, μ_st 0.001–0.005, dry nut–sear)

| Rule | Limit | 517 N | 600 N | Margin | Verdict |
|---|---|---|---|---|---|
| Capture | yes | yes (10/10) | yes (10/10) | — | PASS |
| Release (nut–sear dry μ 0.30 included) | yes | yes | yes | — | PASS |
| R1 contact to edge-break tangent | ≥ 1.0 mm | 1.311–1.427 | 1.311–1.427 | 0.311 mm | PASS |
| R3 engagement | 0.8–1.0 mm | 0.879 | 0.879 | 0.079 mm | PASS |
| R4 sear–trigger to release tangent | ≥ 0.3 mm | 0.587–0.620 | 0.601–0.631 | 0.287 mm | PASS |
| R6 hold angle | −5…−2° | −4.50 | −4.50 | 0.50° | PASS |
| R7 creep to break | 2–4° (≥ 1.5) | 2.923–3.302 | 2.796–3.135 | 0.70° | PASS |
| R8 pull, old groove ±4.5 mm (arm 25.08–34.24) | 15–30 N (cap 45) | 15.62–25.62 | 17.43–28.78 | 1.22 N (4.1 %) | PASS (nominal) |
| R9a nose Ø3, 0 mrad | ≤ 3000 MPa | 1771–1851 | 1908–1994 | 33 % | PASS |
| R9a nose, **1.3 mrad** (TRIG-FIX tilt chain) | ≤ 3000 MPa | 2698–2766 | 2812–2883 | 117 MPa (3.9 %) | **PASS** |
| R9a nose, **2.0 mrad** (Run 1 band low) | ≤ 3000 MPa | 3005–3080 | 3132–3211 | −211 MPa | FAIL as written |
| R9a nose, **5.6 mrad** (Run 1 band high) | ≤ 3000 MPa | 3887–3984 | 4052–4154 | −1154 MPa | FAIL as written |
| R9a roller Ø6 on block face R6 (0…5.6 mrad) | ≤ 3000 MPa | ≤ 1170…2617 | ≤ 1261…2728 | 8.3 % at 5.6 mrad | PASS |
| R12 closer push / interference | ≥ 12°, 0 int | 32.93–36.19°, 0 | 32.93–36.19°, 0 | 16.2° over atan 0.30 | PASS |
| Self-hold | μ_min < μ | 0.0 | 0.0 | — | PASS |

### Tolerance Monte Carlo Yield & Decided ±3.0 mm Finger Groove (436 True Runs)

- **At old ±4.5 mm groove (60 runs/cell):** D12 misses R6 (57/60 at 517 N, 54/60 at 600 N) and R8 (55/60 low 14.13 N, 57/60 high 31.13 N); Wide misses R3 (57/60 at 600 N), R6, and R8; Drawn tolerances close R3 (60/60) and R6 (60/60, −4.91°), leaving R8 at 56/60 at 600 N (30.64 N).
- **With Gabriel's decided ±3.0 mm groove (R4.0 scallop, 1.016 mm deep, R0.5 lips, arms 26.08–32.16 mm):** **436/436 PASS** (`15.04–29.93 N` at D12, `15.20–29.86 N` Wide, `16.02–29.47 N` Drawn, `16.63–27.68 N` Nominal, cap `<= 29.93 N` vs 45 N).

### Exceptions & Decisions Accepted (`TRIG-CHK1` / `DESIGN_LOCK §3`)

1. **R9a judged at 1.3 mrad TRIG-FIX tilt chain** (line-reamed H6 bores + pins bonded in place, ≤ 2901 MPa across all 436 runs) rather than Run 1's un-reamed `2.0–5.6 mrad` band.
2. **Finger groove narrowed to ±3.0 mm** (Gabriel 12-03, `DESIGN_LOCK §3`) and **pull window widened to 15–45 N** (`DESIGN_LOCK §3` evening decision; high trigger pull not a problem, spring-scale bench check planned).
3. **R8 lower bound judged on physical statics only** (`legacy` model reported at `12.39–17.06 N`, not judged).
4. **Drawn tolerances (`insert/catch ±0.04, block face ±0.01, plate holes ±0.01`)** close R6 and R3; superseded on the nut by **frozen one-piece hardened D2 tool-steel `NutV2`** (`DESIGN_LOCK §3`).

## 8. `TRIG-CHK2` Result Tables (`simulated` / `assumed`, `docs/handoffs/TRIG-CHK2.md`)

### Pass 3 Metal-Only Retention (Glue = 0, 600 N μ 0.30 & 517 N) & R12 Closing

| Check (600 N μ 0.30 unless noted) | Dry Result | Limit | Verdict |
|---|---|---|---|
| R12 closing on real midarm eye (CAD R4.0 & TRIG-22 R4.75) | captured 6/6, int 0, push `32.93°`, nut `−4.58°`, least gap `0.30 mm` | ≥ 12°, 0 int | **PASS** |
| Nut shoulder (avg bearing on worst flat 0.24, W 6.55) | `198.4 MPa` (517 N: `170.9`; 324 stacks: `143.2–200.1 MPa`) | 250 MPa | PASS (superseded by D2 nut) |
| Nut inboard stop as drawn (Ø0.8 end, 0.09 wall) | `529 MPa` average | 250 MPa | FAIL (fixed by P3-3) |
| Nut inboard stop with Decision P3-3 (heel riser 0.25 flat) | `190.4 MPa` (517 N: `164.1 MPa`) | 250 MPa | PASS (superseded by D2 nut) |
| Nut hook (heel lift, glue = 0) | `≤ 225.9 N`, `59.5 MPa` face (517 N: `210.7 N`, `55.5 MPa`) | 250 MPa | PASS (superseded by D2 nut) |
| Insert tip (dry ÷ bonded ratio `1.006` at L3) | `755.3 MPa` fatigue (517 N), `876.3 MPa` static (600 N) | 763.5 / 1000 MPa | PASS (1.1 % / 12 %) |
| Trigger release block floor (dry, no lips) | peak `139.3 MPa` (517 N: `119.9 MPa`), seated `≥ 0.82 mm` | 250 MPa | **PASS** (44 %) |
| Trigger block lips / pocket end wall | `0 N` needed (`180 MPa` bound) / `≤ 57.5 N`, `7.1 MPa` | Sy 503 / 250 MPa | **PASS** |

### Thin Sections `< 2.0 mm` (Pass 2/3, 600 N μ 0.30)

| Part / Location (Frame B) | Least Section (mm) | Stress (600 N) | Limit |
|---|---|---|---|
| Nut bore ligament (notch to bore) | 1.70 | tension `362.6 MPa`, von Mises `315.3 MPa` (dry) | Sy 503 (7075); **D2 nut higher** |
| Nut pocket end to bore (P3-3) | 1.92 | von Mises `≤ 406.5 MPa`, p95 `315.6 MPa` | Sy 503 (superseded by D2 nut) |
| Nut hook over heel (0.40 step) | 0.95 | von Mises `≤ 406.5 MPa`, p95 `317.4 MPa` | Sy 503 (superseded by D2 nut) |
| Sear centre plate: roller lug / pivot boss | 1.0 radial / 0.9 fork / 1.55 boss | `106 MPa` net (`~317 MPa` Kt3) / `134 MPa` Kt3 | 4140 Sy ≥ 655 (SF ≥ 2.1) |
| Sear cheeks: lock-pin / boss / nose-dowel | 1.55 / 1.55 / 1.80 | `77` bearing / `45` / `97` bearing, `170` bend | 4140 Sy ≥ 655 / R9b 250 |
| Trigger 7075: backing wedge / lips | 0→2.0 / 0.80 | von Mises p95 `242.7 MPa` (dry) / `180 MPa` bound | 7075 Sy 503 |

### Exceptions & Decisions Accepted (`TRIG-CHK2` / `DESIGN_LOCK §3, §6`)

1. **`R9c` retired and structural adhesive banned** (`DESIGN_LOCK §3`): Pass 2 showed `295–312 MPa` nut heel peel and `121 MPa` block peel; metal carries 100 % of latch loads.
2. **One-piece hardened D2 tool-steel `NutV2` (58–61 HRC, frozen rev B)** ordered from PCBWay (`DESIGN_LOCK §3`), eliminating the nut pocket, insert, hook, and inboard-stop checks. `TriggerReleaseBlock` remains dry mechanical capture (captured with `TriggerBlockDowel` Ø1 dowel in `CAD-D3`).
3. **`LimbClamp` / `MirrorLimbClamp` two-setup exception** (`DESIGN_LOCK §6`): allowed in two setups (`x`, then `z`); not flagged.

## 9. `BAL-04` After-Shot Loads (`simulated` / `assumed`, `docs/handoffs/BAL-04.md`)

Static reference on the STR-03 pick (`cam D`, `30 × 5 mm` limbs, `E = 35 GPa`, `E_stored = 15.068 J`): full draw `Tp = 179.8 N/half`, `Ts = 501.5 N/cable`, `axle = 680.0 N`, `tip clamp = 663.8 N`, `strain = 0.770 %` (rear stop 1.8 mm: `+4 %`, `0.788 %`).

### Peak Loads After Departure & Ratios to Full Draw (`BAL-03` Lumped, `EA = 300 kN`)

| Case | v (m/s) | Tp N/half (ratio) | Ts N/cable (ratio) | Axle N (ratio) | Tip clamp N (ratio) | Peak at |
|---|---|---|---|---|---|---|
| **154 gr** | 50.2 | **679.0 (3.78)** | **1310.9 (2.61)** | **1702.0 (2.50)** | **1407.1 (2.12)** | stop, all four |
| **250 gr** | 41.2 | 447.1 (2.49) | 869.2 (1.73) | 1128.6 (1.66) | 937.0 (1.41) | stop, all four |
| **400 gr** | 33.3 | 270.2 (1.50) | 547.8 (1.09) | 713.1 (1.05) | 643.7 (0.97) | Tp stop; others snap |
| **Dry fire** | 123.0 | **858.4 (4.77)** | **1657.2 (3.30)** | **2146.0 (3.16)** | **1774.8 (2.67)** | stop, all four |

- **Cord stiffness `EA` sensitivity (`75 / 300 / 1200 kN`):** 154 gr is flat above 300 kN (`500 / 679 / 666 N` Tp); dry fire swings 5× (`359 / 858 / 1929 N` Tp; `708 / 1657 / 3690 N` Ts; `913 / 2146 / 4785 N` axle). At `E = 40 GPa`, linear scaling adds `+14 %`.
- **`BAL-11` distributed-string caveat:** unconverged 8-segment peaks (up to `15,499 N` clamp at 154 gr, `26,246 N` dry fire) are **indication only** (`BAL-04` Decision 1); `Tp` agrees within `8 %` (`622 N` vs `679 N`).

### Part Survival & Run 2 Follow-Up Closures

| Part | Load Seen | `BAL-04` Status & Run 2 Closure |
|---|---|---|
| Primary string, eyes, dead end | Tp (`679 N` 154 gr; `858–1929 N` dry fire) | Holds at 154 gr; dry fire at `EA 1200 kN` not shown safe without physical cord test |
| Cam R4.0 primary post & lug | Tp | `AS-SIZE` 3D FE (`7075-T6`, lug `-2.5°`): holds with no yield up to **`EA = 320 kN`** (`~270 kN` at E40; `478 MPa` at EA 300 vs Sy 503); fails at `EA 1200` (`1075 MPa`) |
| Cable & H1 boss | Ts (`1311 N` 154 gr; `1657–3690 N` dry fire) | Holds (`AS-SIZE` H1 boss `990 MPa` at EA 1200) |
| `CableKnob`, screw, `Tensioner` | Ts (`1311 N` 154 gr; `~1500 N` E40) | `TENS-ROOT` / `TENS-ROOT2` / `CAD-A3` upgraded `Tensioner` to **7075-T6** dog-leg slot & root blocks |
| Cam axle (Ø6 `6X25`) & bores | Axle (`1702 N` 154 gr; `2146 N` dry fire) | Steel pin `60 / 76 MPa` mean shear; bore walls `AS-SIZE` / `AS-SIZE-FE` |
| Tip clamp (`LimbClamp`) | Clamp (`1407 N` 154 gr; `1775 N` dry fire) | `AS-SIZE` 3D FE (`7075-T6` wall 3.0 mm + `TIP-PIN` 3×10 dowels): `99 MPa` at 154 gr, **`278 MPa` at EA 1200 (SF 1.81)** |

### Reversed Limb-Strain Fatigue (`BAL-11` Ring-Down vs `0.78 %` Allowable)

| Case | Peak Reversed Strain % | Fraction of 0.78 % | Max Same-Sign After Departure % | Range at Peak Node % |
|---|---|---|---|---|
| 154 gr | **0.049** | 6.3 % | 0.296 | 0.148 |
| 250 gr | 0.042 | 5.4 % | 0.244 | 0.120 |
| 400 gr | 0.019 | 2.4 % | 0.214 | 0.078 |
| Dry fire | **0.147** | 18.8 % | 0.659 | 0.366 |

### Exceptions & Decisions Accepted (`BAL-04` / `DESIGN_LOCK §2`)

1. **Brief cocking-peak limb strain accepted** (`DESIGN_LOCK §2`, Gabriel 12-05): `0.77 %` stays on the latched full-draw state; brief cocking peak (`0.81 %` / `0.781 %` with `CAR-W`) is accepted and not escalated unless `> 0.81 %`.
2. **Accidental dry fire survival goal** (`DESIGN_LOCK §2`): `7075-T6` cam post closes dry fire without yield up to `EA 320 kN` (`~270 kN` at E40); stiffer cord (`EA 1200 kN`) remains open pending physical cord `EA` test.

## Open for Gabriel

1. **Stowed height `23.228` against `23.0` (`STOW-01`):** Nominal saved CAD stowed carriage top is `22.8005 mm` (`<= 23.0 mm`; rear-cap no-play `22.8075 mm`), but under `±0.05 mm` slot play (`STOW-01`) the carriage top reaches **`23.228 mm`** on 3/9 corner cases and 17/121 play grid points (`+0.228 mm` above the `23.0 mm` limit).
2. **`PinPathsLocal` `1.000 mm` past the master:** `SliderBody_OutPlateV2` `PinPathsLocal` rear-pin line extends to `x_B = -18.1797 mm`, **`1.000 mm` past** master `PinPaths-SliderBody_SlotMaster` (`-19.1797 mm`). Physical slot end caps stop the carriage at stow within `0.002 mm`; model-only mismatch.
3. **`RearPin_TravelLimit` `165.340` against `164.342`:** `A. Slider` distance-limit mate `RearPin_TravelLimit` allows `0.900..165.340 mm` from the front end of `PinPathsLocal`, against the master stow-to-stop span of **`164.342 mm`** (`+0.998 mm`).
4. **Real CAD interferences found by CAD-Z (original 3 accepted under Gabriel decision (a), 2026-12-07, deferred to `GAB-RELIEFS`; 4th latch-blocking relief pending Gabriel's sign-off / addition to `GAB-RELIEFS`):**
   - **PENDING SIGN-OFF (4th latch-blocking relief, NOT covered by decision (a)):** `PlateMidarmV2` / `_M` vs frozen `NutV2-1` at `rear_stop` (`0.0529 mm³/side` at `th_twin = 0.00°` Load; **`1.8867 mm³/side`**, `0.367 mm` deep, bbox `x [-189.75, -187.39], y [±0..±2.5], z [8.75, 9.73]` at true rear-stop `th_twin = -4.58°` / `rot_B_CCW = +4.58°`). Midarm top edge blocks nut closing at `th_twin = +0.84°` (`0.8356°`) so the crossbow will not latch; needs a **`~0.7 mm` relief on the `PlateMidarmV2` / `_M` top edge** (since `NutV2` is frozen, blendable with the adjacent `~0.8 mm` sear-boss relief).
   - **Accepted in decision (a):** `PlateMidarmV2` / `_M` vs `Sear-1` R3.05 pivot boss at `rear_stop` (**`1.0458 / 1.0459 mm³`** per side, bbox `x [-194.62, -192.93], y [±0..±2.5], z [6.44, 7.86]`, occurring only in the final `0.5 mm` of over-travel past `x = -183.00`). Needs a small `~0.8 mm` relief on the `PlateMidarmV2` top edge above the sear boss.
   - **Accepted in decision (a) (`DESIGN_LOCK §6`):** `PlateMidarmV2` / `_M` vs `MidPlateV2` / mirror at `stowed` (`25.9062 / 17.1974 mm³` mesh; `26.389 / 17.442 mm³` SW) — needs Gabriel's `4.0°`, `>= 2.47 mm` top-edge stow relief.
   - **Accepted in decision (a) (`CORE-02`):** `PlateArm` / `_M` vs `HandleLeft/Right` (`0.138 mm³/side` at `full_draw`, `58.5 mm³/side` at `rear_stop`; handles lack 140° crank relief) and `3x27 Dowel-1` vs `HandleLeft-1` (`9.1145 mm³`, pin protrudes to `y = +16.5` past pocket wall `y = 15.2`).
5. **Remaining low-priority model sync items:**
   - `LeftCam-1` in-memory `Preload` switch drift (`[-0.2902, +1.7079, +1.1661] mm` vs `MirrorLeftCam-1`, `STR-MODEL-CAD`).
   - `HandleMiddle` `21.1` vs `21.0 mm` width causing `-0.100 mm` y asymmetry on `CableKnob-2` (`y = -38.5992` vs `+38.4992`).
   - Twin `p2_pick` update & `tools.drift` CORE task to absorb `2026-12-07_CAD-Z_asbuilt.json`, `CAD-A3` CableKnob `(b)`, and `NutV2` `6.625 mm` width.
   - Static Load pre-existing overlaps (`MidPlate2` vs `IgliCoating-1/-7`, `BottomCylLimbRetainer` vs `TopCylLimbRetainer`).
