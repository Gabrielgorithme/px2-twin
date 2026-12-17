# LIMB-PATH: CAD change log (2026-12-17, session 2)

Backup checked before the first edit: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-17_LIMB-PATH_run2_round2.zip`
(testzip OK, 351 entries, both limb parts inside). Session 1 had saved nothing.

## Files saved
| File | What changed |
|---|---|
| `Components\25mm Limb.SLDPRT` (Load) | Sketch1 redrawn (below); new `Plane1`; Sketch3 moved onto Plane1; TipPinHoleSketch re-attached; Fillet1 edge re-picked |
| `Components\25mm Limb Preload.SLDPRT` | same, from the Preload fit |
| `Assemblies\A. Riser.SLDASM` | limb holder mates re-pointed (below); no component moved (57 components, both configurations, < 1e-9) |
| `Assemblies\PX2.SLDASM` | 9 cam/clamp mates re-pointed to the new limb faces; `Angle1` 41.979387 → **42.751°**, `AngleRightCam` → 317.249°, `AnglePreloadCam` 130.588214 → **124.7881°**, `AnglePreloadRightCam` → 235.2119° (STR-REPOSE values) |
| `Assemblies\MirrorA. Cam.SLDASM` | MirrorLeftCam-1 turned about its axle 88.509° → 82.709° (CAD-A2 decision 9: the right cam is rigid in Preload, its brace angle lives in this file) |
| `Components\Strings\{Load,Preload}{PrimaryString,CableP,CableM}_ext.SLDPRT` | path sketches redrawn to the new cam poses (section "Strings and cables") |

Not saved: everything else. After the rebuilds, ArmSpacer, PlateArm_ M, LimbClamp, MirrorLimbClamp(1), MirrorLimbClampSpacer,
A. Arm, A. Slider, A. Handles, A. Cam and A. Strings were flagged dirty by the rebuild alone (no edit); they were closed without saving.

## Limb parts
- **Sketch1** (both parts): CAD-TOUCH's 7 segments (Load: 58 line, R220, R65.2, 50.2 line, R656, R1401.9, 47 line) deleted;
  construction Line1 (0,0)–(0,300) and its 300 mm dimension kept. Drawn: 1 line + 13 tangent arcs + 1 line from
  `data/limb_path/sketch1_fit.json`, every joint merged and tangent. Fully defined with design-intent dimensions only:
  butt offset from the root line (Load 0.480, Preload 0.183 mm, start point horizontal with the origin), first-line angle
  to Line1 (Load 1.751°, Preload 0.682°), the two line lengths, each arc's radius and arc length (CAD-TOUCH's style).
  Knots equal the fit to 1e-9 mm. Script: `docs/limb_path/sw_draw_path.py`.
  - Last straight: **17.000 mm** (fit: 20). Path length **287.00 mm** in both parts (CAD-A2's 58 + 182 + 47; CAD-TOUCH
    had left 287.71 Load / 287.20 Preload). See handoff decision 5.
  - The chain is shifted −0.0047 (Load) / −0.0041 mm (Preload) along y so the butt point is exactly on the Right/Front
    plane where Sketch3 sits: max distance to the simulated samples 0.015 mm (fit alone 0.010), tolerance 0.05.
  - Tightest radius: Load R342.89 (= the simulation's c / strain), Preload R1540.8 (simulation's tightest 1512.4).
- **Plane1** (new, before Sketch3): perpendicular to the first line at its start point. **Sketch3** (the 5 × 30 slot
  profile) moved onto it by `ChangeSketchPlane`; its centre relation to the origin replaced by coincident with the path
  start. Result: butt and tip end faces square to the path (butt face normal along the 1.751° / 0.682° start tangent).
- **TipPinHoleSketch**: moved to the new −n flat face of the last straight; its two edge dimensions (7.0 from the end
  face edge, 12.5 from the side edge) re-created on the new edges; Ø3.2 kept. Hole 7.0 from the end face as before (TIP-PIN).
- **Fillet1** (R2): back on the +n butt edge (the pad side), the edge it had before. `fillet_reapply` had picked the −n
  butt edge (its recorded midpoint is ambiguous in z); corrected by hand and checked by face areas (the +n first-line face
  lost 50 mm², as before the edit).
- `inventory_diff` against the before-inventory, every line explained: plane faces 8 → 6 (the root line and the tip
  line remain, CAD-TOUCH's 50 mm middle line is gone), and the old arc radii (R62.7/67.7, R217.5/222.5, R653.5/658.5,
  R1399.4/1404.4 Load; R121.6/126.6, R217.5/222.5, R5936/5941 Preload) disappear: they belonged to the deleted arcs.
  No fillet lost, no feature error, `sketch_audit` empty.
- Volume 41549.4 / 41475.0 → 41446.5 / 41446.7 mm³ (Load / Preload; mass 78.75 g, GFRP UD).

## A. Riser
Both limbs stay exactly where they were (Transform2 equal to < 5e-14 in both configurations).
- `Coincident27` (Load) / `Coincident15` (Preload): butt face → the limb's **Front Plane** (the part's YZ plane, the plane
  of the path start; the part's plane names are not the standard axes: Front = YZ, Right = XZ, Top = XY).
- `Coincident28` / `Coincident16` (root flat face on the RearLimbHolder flat) deleted and replaced by
  **`LimbMidPlane_Load` / `LimbMidPlane_Preload`**: distance 2.5 mm from the holder flat to the limb's **Right Plane**
  (the plane through Sketch1's Line1). The simulated root rocks on the front edge of the flat, so no limb face lies on it.
- `LimbInnerEdge_Load` / `LimbInnerEdge_Preload` (tangent, riser face to the limb's inner R2.5 edge): re-pointed to the
  new first-line R2.5 face (the old root-line face no longer exists).

## PX2
- Load: `Angle1`, `AngleRightCam` → the −n face of the new last straight; `Coincident24`, `RightClamp_Coincident24` →
  its +n face. Preload: `Concentric10`, `RightClamp_Concentric10` → the new last-straight R2.5 edge (z 32.5 side);
  `AnglePreloadCam`, `AnglePreloadRightCam` → the −n face; `ClampRollPreload` → the +n face.
- Cam axles (LimbClamp R3.025 bore axis), measured, against STR-REPOSE (`data/limb_path/str_repose_poses.json`):

| | measured CAD, B mm | STR-REPOSE, simulated | off by |
|---|---|---|---|
| Load, left | (−65.3115, 85.7683) | (−65.305, 85.833) | 0.065 mm |
| Load, right | (−65.3115, −85.8683) | mirror | 0.035 mm (the CAD's existing 0.1 mm left/right offset in y) |
| Preload, left | (−71.1482, 127.9893) | (−71.1475, 128.000) | 0.011 mm |
| Preload, right | (−71.1476, −128.0859) | mirror | 0.086 mm (same existing offset) |

  Cam to clamp angle, Preload: left 82.709°, right −82.709° (mirror). Load cam turned +0.30° against CAD-A2 (STR-REPOSE: +0.32°).
- What's Wrong empty in both configurations of PX2 and A. Riser after the last rebuild.
- Moved by the rebuild and saved in PX2 although unrelated: the 9 `A. Slider` SearNeedle rollers (0.26–0.36 mm round
  their axle; they are under-defined and re-solve on any rebuild), and fasteners spinning about their own axes
  (A. Handles M4x30 / M6x16, A. Cam screws, nuts, washers; no translation).

## Interference (PX2, coincidence not counted)
| Pair | Load (full draw) | Preload (brace) | Simulated (STR-REPOSE) |
|---|---|---|---|
| limb vs LimbCushion (TPU pad) | 93.5 mm³, s 5.2–18.1, depth 1.08 mm | 75.8 mm³, s 5.6–18.2, depth 0.876 mm | press s 5.1–18.9, squeeze 0.89–1.11 / 0.85–0.87 mm |
| limb vs TopCylLimbRetainer (crown) | 0.68 mm³, s 21.4–26.7, mean depth 0.005 mm | 0.023 mm³, s 15.2–15.6, 0.002 mm | contact 742 N at s 22.0 / 331 N at s 15.4 |
| limb vs RearLimbHolder, butt corner | 0.37 mm³ (≈0.076 mm) | not measured (≈0.03 mm expected) | – |
| limb vs RearLimbHolder, flat front edge | 0.30 mm³, s −44.4…−40.0 | – | rocking contact at s −41.6 / −42.5 |
| limb vs LimbClamp | 0.85 mm³, s 206–222 | – | sim grips the last 20 mm, the clamp is 30 mm long |

Same values on all four limbs (Load). The crown is touched, not cut: the overlap is the fit tolerance on the simulated
contact (handoff decision 6).

## Strings and cables (re-posed with the CAD-STR tool, `docs/cad/CAD-STR/HOWTO.md`)
- `docs/cad/CAD-A3/string_paths.py` `POSES` set to the cam poses read from the CAD after the edit (LeftCam-1 transform):
  Load axle (−65.3115, 85.7683), φ 174.90244° (was CAD-A2's (−65.0865, 84.9630), 174.60854°); Preload (−71.1480,
  127.9890), φ 273.59710° (was (−70.5048, 125.4277), 278.74137°). Knobs (b), groove planes and the nut kink unchanged
  (Tensioner at today's setting, Gabriel 12-16).
- **Tool fix:** `string_paths.py` converted its B-frame cam outline (`_LOAD_OUTLINE`, read in CAD-A2's Load pose) into
  the cam frame with the *current* `POSES["Load"]`. Any Load pose change therefore moved the outline on the cam: the
  first regeneration put the Load primary 67.9 mm³ into LeftCam (baseline 2.27). It now uses `OUTLINE_READ_POSE`
  (CAD-A2's Load pose). With the old poses the generator still reproduces the committed `string_geometry.json` exactly.
- All six parts redrawn in place (`rebuild_string_part`, saved): every path length read back equals the JSON
  (diff 0.0000 mm), clean, fully defined. The two primaries were redrawn twice (before and after the tool fix); the
  cables were unaffected by the fix (identical JSON).
- Lengths drawn (string_geometry.py, knobs b), CAD-A2 poses → new: Load primary half 229.648 → 229.901 mm; Preload
  primary half 230.025 → 230.058; Preload cable knob centre to fixed point 154.870 → 156.997 (+2.13, the brace tip
  moving with the re-solved pose); Load cable 156.894 → 156.977.
- String / cable vs cam interference (mm³), new vs STR-MODEL-CAD's baseline (`docs/cad/STR-MODEL-CAD.md` section 4):

| Config | Pair | new | baseline |
|---|---|---|---|
| Load | primary vs LeftCam | 1.77 / 0.015 | 2.27 / 0.21 / 0.02 |
| Load | primary vs MirrorLeftCam | 7.67 / 0.03 | 3.66 / 0.02 |
| Load | cable P vs LeftCam | 0.10 / 0.06 | 0.70 / 0.01 |
| Load | cable M vs MirrorLeftCam | 1.57 / 0.35 / 0.11 / 0.08 | 0.65 / 0.18 / 0.04 |
| Preload | primary vs LeftCam | 0.11 | 54.9 / 20.9 / 6.3 (config-switch drift then) |
| Preload | primary vs MirrorLeftCam | 10.30 / 0.36 | 10.25 / 0.38 |
| Preload | cable M vs MirrorLeftCam | 1.39 / 0.97 / 0.06 | 1.42 / 0.89 |

  All at the cam seats (cord on its groove bottom, as before). The mirror side carries the CAD's existing ≈0.1 mm
  left/right offset of MirrorA. Cam. NutV2 0.000.

## Not done in this session (next session)
No STEP export, no `data/cad_snapshots/` file, no twin re-export yet.
