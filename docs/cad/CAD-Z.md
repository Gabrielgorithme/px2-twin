# CAD-Z: Read-Only Assembly Verification and Prototype 2 Export Pack (2026-12-07)

Read-only verification of `C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM` (SolidWorks 33.5.0). Zero features, sketches, mates, or SolidWorks files were edited or saved.

## 1. Integrity, Backups, and Outputs

- **Backups (pre-session):** `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-07_CAD-Z_run2_round2.zip` through `round5.zip` (`round3.zip`: 70,199,057 bytes; zero CAD changes across rounds 2–5).
- **Source assembly:** `PX2.SLDASM` (4,869,243 bytes, SHA-256 `4d71078e0e0f91ac2f88bae432e92f86fe5a3e929f09237b626633b14d26a8d0`).
- **Frozen `NutV2.SLDPRT`:** SHA-256 `9614f194cbad90b35808f743dda6a35a7e4e218aef2ce6a512f5d2f4a1c3d645` (unchanged).
- **Read-only disk check:** 166 files before, 166 after, 0 added, 0 removed, 0 modified, 0 lock files (`identical: true`).
- **AP214 STEP export:** `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-07.STEP` (17,106,764 bytes, SHA-256 `e7bc608ccaf23decde5a7e96864167d68bb9ce53c14858d5007ce480e0b12b1e`).
- **As-built snapshot:** `data/cad_snapshots/2026-12-07_CAD-Z_asbuilt.json` (classified in `data/cad_snapshots/classification.json`).
- **Export pack:** `data/cad_exports/2026-12-07_p2/` (`README.md`, `manifest.json`, `bom.csv`, `bom.json`, `mass_properties_load.json`, `mass_properties_preload.json`, `transforms.json`, `groups.json`, `checks.json`, `pose_interference.json`, `drift_report.json`, 115 `meshes/*.stl`, `raw/*.json`).
- **Builder scripts:** `data/cad_exports/tools/build_cadz.py`, `cadz_pose_interference.py`, `cadz_live_drift.py`.

## 2. Verification Summary (`CAD`)

- **Assembly health (`Load` and `Preload`):** 0 rebuild errors (`whats_wrong = []`), 0 bad mates, 0 missing references across `PX2` and all 7 subassemblies (`A. Riser`, `A. Handles`, `A. Cam`, `MirrorA. Cam`, `A. Arm`, `A. Slider`, `A. Strings`; 364 mates total).
- **Landmarks (Load & Preload, Frame B):** Nut pivot `(-185.9867, 16.0)`, Trigger pivot `(-215.8867, 6.0)`, Lever pivot `(-229.8867, 6.0)`, Sear pivot `(-195.4327, 9.5901)` — max residual `0.0033 mm`; body plates align across configurations to `9.21e-11 mm`.
- **Mass & BOM:** 116 BOM line items; visible Load mass `1990.4141 g` SW vs `1988.5884 g` composed STL (`-0.0917 %`, `d_com = 0.0060 mm`); visible Preload `1990.4053 g` vs `1988.6051 g` (`-0.0904 %`, `d_com = 0.0063 mm`).
- **Every mesh in its pose:** 115 STLs covering 246 part components (233 resolved in Load, 233 in Preload). All 6 sized strings/cables sit in pose (`0.004–0.043 mm` to cams, `0.010–0.091 mm` to CableKnobs, `0.184 mm` to NutV2, `PreloadPrimaryString_ext` `0.477 mm` sampled / `0.4672 mm` exact CAD to `BoltGuide-1`, closing Run 1 `CAD-10.1`).
- **Multi-pose interference (`manifold3d` on 226 manifold parts + KD-tree on 4 non-manifold parts `>= 5.8876 mm`):**
  - `catch` (`x = -35.21`): 0 real CAD clashes, 0 unexpected.
  - `mid_stroke` (`x = -108.00`): 0 real CAD clashes, 0 unexpected.
  - `stowed` (`x = -19.1777`): 2 real CAD clashes (`PlateMidarmV2-2` vs `MidPlateV2-1` `25.9062 mm³`, `PlateMidarmV2_M-1` vs `MirrorMidPlateV2-2` `17.1974 mm³`) — Gabriel's deferred `DESIGN_LOCK §6` stow relief.
  - `full_draw_latched` (`x = -180.50`): 1 real CAD clash (`3x27 Dowel-1` vs `HandleLeft-1` `9.1145 mm³`).
  - `full_draw` (`x = -180.7944`): 3 real CAD clashes (`3x27 Dowel-1` vs `HandleLeft-1` `9.1145 mm³`, `PlateArm` / `_M` vs `HandleLeft/Right` `0.1380 / 0.1385 mm³`).
  - `rear_stop` (`x = -183.5197`, crank `139.696°`): **7 real CAD clashes** — **new latch-blocking clash** `PlateMidarmV2-2` & `_M-1` vs frozen `NutV2-1` (`0.0529 mm³/side` at `th_twin = 0.00°` Load; **`1.8867 mm³/side`**, `0.367 mm` deep, bbox `x [-189.75, -187.39], z [8.75, 9.73]` at true rear-stop `th_twin = -4.58°` / `rot_B_CCW = +4.58°`, blocking nut closing at `th_twin = +0.84°`, 4th `~0.7 mm` top-edge relief flagged for Gabriel's sign-off / `GAB-RELIEFS`), **new CAD-Z finding** `PlateMidarmV2-2` & `_M-1` vs `Sear-1` R3.05 pivot boss (`1.0458 / 1.0459 mm³`, onset past `x = -183.00`), plus `PlateArm` / `_M` vs `HandleLeft/Right` (`58.5145 / 58.4736 mm³`) and `3x27 Dowel-1` vs `HandleLeft-1` (`9.1145 mm³`).
- **Live drift vs `p2_pick` (`drift_report.json`):** 20 match, 2 explained (`E_GPa` 35 vs 40, `NutV2` D2 vs A2 card), 6 drift (`secondary_post_B` CAD-A3 `(b)` move, `CableKnob-2` `-0.100 mm` HandleMiddle asymmetry, `NutV2` thickness `6.625` vs `6.60 mm`, `PinPathsLocal` `1.000 mm` overshoot, `RearPin_TravelLimit` `165.340` vs `164.342 mm`, `LeftCam-1` Preload in-memory drift `[-0.2902, +1.7079, +1.1661] mm`).
