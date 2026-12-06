# STR-MODEL-CAD change log: sized strings and cables in CAD (partial, round 1)

- **Backup before first edit:** `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_STR-MODEL-CAD_run2.zip` (218 files, `testzip: None`, mtime `2026-12-06 23:18:46`).
- **Snapshot:** `data/cad_snapshots/2026-12-06_STR-MODEL-CAD_strings.json`.
- **Tool:** `docs/cad/CAD-STR/sw_build_strings.py` (`resize_string_part`), `docs/cad/CAD-STR/string_geometry.json` (`SIZED = True`, `PRELOAD_DX = 0.0`, knobs `(b)`).
- **Mtime audit:** Only `LoadCableP_ext.SLDPRT` (`23:36:06`), `LoadCableM_ext.SLDPRT` (`23:43:11`), and `PreloadCableP_ext.SLDPRT` (`23:46:07`) have `LastWriteTime` newer than the backup zip. No other `.SLDPRT` or `.SLDASM` under `OneDrive\PX2` was saved. No string/cable STEP files exist in `OneDrive\PX2\STEP`.
- **Session stop:** SolidWorks stopped answering inside `resize_string_part("PreloadCableM_ext")` (MCP job 15 ran > 1008 s after `inv0 done at 4.8 s`). Left running for the coordinator (`needs_human`, DESIGN_LOCK §6).

## 1. Per-part state (`OneDrive\PX2\Components\Strings\`, `cad_read`)

| Part | Status | Bodies | Volume (mm³) | Sketches (`diff_mm` vs JSON) | `sketch_audit` | Sweeps (Ø mm) |
|---|---|---|---|---|---|---|
| `LoadPrimaryString_ext` | Verified on disk (saved by STR-MODEL `06:01:39`) | 7 | 2800.816 | `Path_EndMinus` 139.0000, `Path_BareMinus` 75.2503, `Path_Main` 100.0000, `Path_BarePlus` 75.2503, `Path_EndPlus` 139.0000, `Path_EyePlus` 36.2444, `Path_EyeMinus` 36.2444 (all `0.0000`) | `[]` (all 7 fully defined) | `Cord_EndMinus/Main/EndPlus` 2.673, `Cord_BareMinus/BarePlus` 1.895, `Cord_EyePlus/EyeMinus` 2.117 |
| `LoadCableP_ext` | **Redrawn & saved** (`23:36:06`, 0 errors, 0 warnings) | 3 | 1212.346 | `Path_Span` 151.0952, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0 → 2.243, `Cord_EyeH1` 3.0 → 2.363, `Cord_EyeKnob` 3.0 → 2.957 |
| `LoadCableM_ext` | **Redrawn & saved** (`23:43:11`, 0 errors, 0 warnings) | 3 | 1212.180 | `Path_Span` 151.0532, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0 → 2.243, `Cord_EyeH1` 3.0 → 2.363, `Cord_EyeKnob` 3.0 → 2.957 |
| `PreloadCableP_ext` | **Redrawn & saved** (`23:46:07`, 0 errors, 0 warnings) | 3 | 1204.349 | `Path_Span` 149.0714, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0 → 2.243, `Cord_EyeH1` 3.0 → 2.363, `Cord_EyeKnob` 3.0 → 2.957 |
| `PreloadCableM_ext` | **Pending** (SolidWorks hung in job 15 > 1008 s; untouched on disk, `2026-12-04 13:33:24`) | — | — | — | — | Still Ø3.0 |
| `PreloadPrimaryString_ext` | **Pending** (not started; untouched on disk, `2026-12-04 13:32:44`) | — | — | — | — | Still Ø3.0 |

Note: `flat_mill_check` is built for milled plates and does not apply to flexible cord sweeps.

## 2. `inventory_diff` (before vs after, `cad_read`)

- **`LoadCableP_ext`:** `body 0: convex R1.500 faces 3 -> 0`, `body 1: convex R1.500 faces 3 -> 0`, `body 2: plane faces 2 -> 0`, `body 2: convex R1.500 faces 3 -> 0`.
- **`LoadCableM_ext`:** `body 0: convex R1.500 faces 3 -> 0`, `body 1: convex R1.500 faces 3 -> 0`, `body 2: plane faces 2 -> 0`, `body 2: convex R1.500 faces 3 -> 0`.
- **`PreloadCableP_ext`:** `body 0: plane faces 2 -> 0`, `body 0: convex R1.500 faces 3 -> 0`, `body 1: convex R1.500 faces 3 -> 0`, `body 2: convex R1.500 faces 3 -> 0`.

**Explanation:** Every line is intended. Replacing the Ø3.0 circular profile (`R1.500`) on all three sweeps with the STR-SIZE cord diameters (`Ø2.243 / Ø2.363 / Ø2.957`) removes all `R1.500` convex faces. On one closed eye loop body (`body 2` on Load cables, `body 0` on PreloadCableP), the resized circular-profile sweep merges the two throat end-cap planar faces (`plane faces 2 -> 0`).

## 3. Assemblies (`A. Strings.SLDASM` & `PX2.SLDASM`, pre-edit baseline `cad_read`)

- **`A. Strings.SLDASM`** (not edited):
  - `Load` config: `LoadPrimaryString_ext-1`, `LoadCableP_ext-1`, `LoadCableM_ext-1` resolved (`sup=2`), fixed at `[0.0, 0.0, 0.0]`.
  - `Preload` config: `PreloadPrimaryString_ext-1`, `PreloadCableP_ext-1`, `PreloadCableM_ext-1` resolved (`sup=2`), still fixed at `x = +0.231724 m` (`+231.7239 mm`). Must be set to identity `[0.0, 0.0, 0.0]` in Round 2 once the Preload parts are redrawn in Frame B (`PRELOAD_DX = 0.0`).
- **`PX2.SLDASM`** (not edited; 253 components in both configs):
  - `Load`: `whats_wrong: []`; `LeftCam-1` axle `[-65.0911, 84.9132, 23.4003]`, `phi = 174.60854°`; `MirrorLeftCam-1` axle `[-65.0911, -85.0132, 23.4003]`, `phi = -174.60854°`.
  - `Preload`: `whats_wrong: []`; `MirrorLeftCam-1` axle `[-70.5063, -125.5361, 23.3570]`, `phi = +81.25861°` (exact brace pose); `LeftCam-1` drifted in memory on config switch to `[-70.2127, 123.8092, 22.1794]`, `phi = -80.56054°` (known under-defined left `A. Cam` in `Preload`, `CAD-GAB2C.md` / `HOWTO.md`). Round 2 must rebuild and save `PX2.SLDASM` in `Load` before switching to `Preload` (without saving afterwards) for the interference check.

## 4. Interference & clearance table

**Pending:** Not run because `PreloadCableM_ext` and `PreloadPrimaryString_ext` are still at Ø3.0 and `A. Strings` Preload transforms are still at `x = +231.7239 mm`.

## 5. To finish (Round 2 after SolidWorks restart)

1. New round-2 backup zip of `C:\Users\gabri\OneDrive\PX2`.
2. Verify `dialogs()` and `open_windows()`. Note: `resize_string_part` deletes all sketch points including the non-deletable sketch origin, which raises a non-modal `swBalloonTip` (`"Entities which do not belong to the active sketch cannot be deleted."`) that causes `cad_tools.quiet()` to raise on the next call; dismiss any verified `swBalloonTip` (never `#32770`) before entering `quiet()`.
3. Run `resize_string_part` (with `CAD_STR_DIR` set to the worktree's `docs\cad\CAD-STR`) on `PreloadCableM_ext`, then `PreloadPrimaryString_ext`, saving and closing after each with `inventory_diff`, `sketch_audit`, and `part_check`.
4. In `A. Strings.SLDASM` (`Preload` config), set `PreloadPrimaryString_ext-1`, `PreloadCableP_ext-1`, and `PreloadCableM_ext-1` transforms to identity, keep them fixed, rebuild both configs, and save `A. Strings.SLDASM`.
5. Open `PX2.SLDASM` in `Load`, rebuild, verify `whats_wrong == []` and `nothing_moved` vs baseline, and save `PX2.SLDASM` in `Load` (do not save after switching to `Preload`).
6. Switch `PX2.SLDASM` to `Preload` in memory (without saving) and measure interferences + minimum clearances (`IMeasure`) in both `Load` and `Preload` against cam grooves, posts, `NutV2`, `BoltGuide`, `BoltHoldArm`, slider/carriage plates, `LimbClamp`/`ExtLimbClamp`, `CableKnob`, and `Tensioner`, including STR-SIZE tolerance-band worst-case clearances.
