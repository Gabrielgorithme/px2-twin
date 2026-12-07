# STR-MODEL-CAD change log: sized strings and cables in CAD (partial, round 2)

- **Backups before edits:**
  - Round 1: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_STR-MODEL-CAD_run2.zip` (218 files, `testzip: None`, mtime `2026-12-06 23:18:46`).
  - Round 2: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-07_STR-MODEL-CAD_run2.zip` (218 files, `testzip: None`, `70,693,751` bytes, mtime `2026-12-07 01:00:53`).
- **Snapshot:** `data/cad_snapshots/2026-12-06_STR-MODEL-CAD_strings.json`.
- **Tool:** `docs/cad/CAD-STR/sw_build_strings.py` (`resize_string_part`), `docs/cad/CAD-STR/string_geometry.json` (`SIZED = True`, `PRELOAD_DX = 0.0`, knobs `(b)`).
- **Mtime audit:** Across all `.SLDPRT` and `.SLDASM` files under `C:\Users\gabri\OneDrive\PX2`, only `Components\Strings\PreloadCableM_ext.SLDPRT` (`2026-12-07 01:12:30`) has `LastWriteTime` newer than the Round 2 backup zip (plus the `~$PreloadPrimaryString_ext.SLDPRT` lock file created at `01:12:57`). Combined with Round 1 (`LoadCableP_ext` `23:36:06`, `LoadCableM_ext` `23:43:11`, `PreloadCableP_ext` `23:46:07`) and STR-MODEL (`LoadPrimaryString_ext` `06:01:39`), 5 of 6 parts are saved at STR-SIZE diameters; no other `.SLDPRT` or `.SLDASM` was saved. No string/cable STEP files exist in `OneDrive\PX2\STEP`.
- **Session stop:** SolidWorks stopped answering inside job 11 on `PreloadPrimaryString_ext` (ran > 631 s with `save=False` and no stdout output after creating `~$PreloadPrimaryString_ext.SLDPRT` at `01:12:57`). Left running for the coordinator without killing SolidWorks or deleting the lock (`needs_human`, DESIGN_LOCK §6).

## 1. Per-part state (`OneDrive\PX2\Components\Strings\`, `cad_read`)

| Part | Status | Bodies | Volume (mm³) | Sketches (`diff_mm` vs JSON) | `sketch_audit` | Sweeps (Ø mm) |
|---|---|---|---|---|---|---|
| `LoadPrimaryString_ext` | Verified on disk (saved by STR-MODEL `06:01:39`) | 7 | 2800.816 | `Path_EndMinus` 139.0000, `Path_BareMinus` 75.2503, `Path_Main` 100.0000, `Path_BarePlus` 75.2503, `Path_EndPlus` 139.0000, `Path_EyePlus` 36.2444, `Path_EyeMinus` 36.2444 (all `0.0000`) | `[]` (all 7 fully defined) | `Cord_EndMinus/Main/EndPlus` 2.673, `Cord_BareMinus/BarePlus` 1.895, `Cord_EyePlus/EyeMinus` 2.117 |
| `LoadCableP_ext` | **Redrawn & saved** (`23:36:06`, 0 errors, 0 warnings) | 3 | 1212.346 | `Path_Span` 151.0952, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0 → 2.243, `Cord_EyeH1` 3.0 → 2.363, `Cord_EyeKnob` 3.0 → 2.957 |
| `LoadCableM_ext` | **Redrawn & saved** (`23:43:11`, 0 errors, 0 warnings) | 3 | 1212.180 | `Path_Span` 151.0532, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0 → 2.243, `Cord_EyeH1` 3.0 → 2.363, `Cord_EyeKnob` 3.0 → 2.957 |
| `PreloadCableP_ext` | **Redrawn & saved** (`23:46:07`, 0 errors, 0 warnings) | 3 | 1204.349 | `Path_Span` 149.0714, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0 → 2.243, `Cord_EyeH1` 3.0 → 2.363, `Cord_EyeKnob` 3.0 → 2.957 |
| `PreloadCableM_ext` | **Redrawn & saved (Round 2)** (`2026-12-07 01:12:30`, 0 errors, 0 warnings) | 3 | 1204.095 | `Path_Span` 149.0071, `Path_EyeH1` 53.2450, `Path_EyeKnob` 55.5957 (all `0.0000`) | `[]` (all 3 fully defined) | `Cord_Span` 3.0 → 2.243, `Cord_EyeH1` 3.0 → 2.363, `Cord_EyeKnob` 3.0 → 2.957 |
| `PreloadPrimaryString_ext` | **Pending** (SolidWorks hung in job 11 > 631 s with `save=False`; untouched on disk, `2026-12-04 13:32:44`, volume `4288.171`) | — | — | — | — | Still Ø3.0 |

Note: `flat_mill_check` is built for milled plates and does not apply to flexible cord sweeps.

## 2. `inventory_diff` (before vs after, `cad_read`)

- **`LoadCableP_ext`:** `body 0: convex R1.500 faces 3 -> 0`, `body 1: convex R1.500 faces 3 -> 0`, `body 2: plane faces 2 -> 0`, `body 2: convex R1.500 faces 3 -> 0`.
- **`LoadCableM_ext`:** `body 0: convex R1.500 faces 3 -> 0`, `body 1: convex R1.500 faces 3 -> 0`, `body 2: plane faces 2 -> 0`, `body 2: convex R1.500 faces 3 -> 0`.
- **`PreloadCableP_ext`:** `body 0: plane faces 2 -> 0`, `body 0: convex R1.500 faces 3 -> 0`, `body 1: convex R1.500 faces 3 -> 0`, `body 2: convex R1.500 faces 3 -> 0`.
- **`PreloadCableM_ext` (Round 2):** `body 0: convex R1.500 faces 3 -> 0`, `body 1: convex R1.500 faces 3 -> 0`, `body 2: convex R1.500 faces 3 -> 0` (before volume `1835.338` → after `1204.095 mm³`).

**Explanation:** Every line is intended. Replacing the Ø3.0 circular profile (`R1.500`) on all three sweeps with the STR-SIZE cord diameters (`Ø2.243 / Ø2.363 / Ø2.957`) removes all `R1.500` convex faces. On one closed eye loop body (`body 2` on Load cables, `body 0` on PreloadCableP), the resized circular-profile sweep merges the two throat end-cap planar faces (`plane faces 2 -> 0`).

## 3. Assemblies (`A. Strings.SLDASM` & `PX2.SLDASM`, pre-edit baseline `cad_read`)

- **`A. Strings.SLDASM`** (not edited):
  - `Load` config: `LoadPrimaryString_ext-1`, `LoadCableP_ext-1`, `LoadCableM_ext-1` resolved (`sup=2`), fixed at `[0.0, 0.0, 0.0]`.
  - `Preload` config: `PreloadPrimaryString_ext-1`, `PreloadCableP_ext-1`, `PreloadCableM_ext-1` resolved (`sup=2`), still fixed at `x = +0.231724 m` (`+231.7239 mm`). Must be set to identity `[0.0, 0.0, 0.0]` in Round 2 once the Preload parts are redrawn in Frame B (`PRELOAD_DX = 0.0`).
- **`PX2.SLDASM`** (not edited; 253 components in both configs):
  - `Load`: `whats_wrong: []`; `LeftCam-1` axle `[-65.0911, 84.9132, 23.4003]`, `phi = 174.60854°`; `MirrorLeftCam-1` axle `[-65.0911, -85.0132, 23.4003]`, `phi = -174.60854°`.
  - `Preload`: `whats_wrong: []`; `MirrorLeftCam-1` axle `[-70.5063, -125.5361, 23.3570]`, `phi = +81.25861°` (exact brace pose); `LeftCam-1` drifted in memory on config switch to `[-70.2127, 123.8092, 22.1794]`, `phi = -80.56054°` (known under-defined left `A. Cam` in `Preload`, `CAD-GAB2C.md` / `HOWTO.md`). Round 2 must rebuild and save `PX2.SLDASM` in `Load` before switching to `Preload` (without saving afterwards) for the interference check.

## 4. Interference & clearance table

**Pending:** Not run because `PreloadPrimaryString_ext` is still at Ø3.0 and `A. Strings` Preload transforms are still at `x = +231.7239 mm`.

## 5. To finish (Round 3 after SolidWorks restart & lock cleanup)

1. New round-3 backup zip of `C:\Users\gabri\OneDrive\PX2` (and archive the stale `~$PreloadPrimaryString_ext.SLDPRT` lock file after SolidWorks restart).
2. Verify `dialogs()` and `open_windows()`. Close any verified startup `swWelcomeScreen` (`WM_CLOSE`) and hide any verified `swBalloonTip` (`ShowWindow(..., SW_HIDE)` — note `WM_CLOSE` alone did not dismiss `swBalloonTip` in Round 2; never touch `#32770` or unknown dialogs) before entering `quiet()`.
3. Run `PreloadPrimaryString_ext` **first** in the fresh SolidWorks session (with `CAD_STR_DIR` set to the worktree's `docs\cad\CAD-STR`). If `resize_string_part` hangs again on `PreloadPrimaryString_ext`, run it in small steps (open + `inv0` in one call, redraw sketches without `_define`, then `sketch_define` per sketch and add the 4 new sweeps one at a time) to isolate which step blocks SolidWorks, then verify `inventory_diff`, `sketch_audit`, `part_check`, and `save_verified`.
4. In `A. Strings.SLDASM` (`Preload` config), set `PreloadPrimaryString_ext-1`, `PreloadCableP_ext-1`, and `PreloadCableM_ext-1` transforms to identity, keep them fixed, rebuild both configs, and save `A. Strings.SLDASM`.
5. Open `PX2.SLDASM` in `Load`, rebuild, verify `whats_wrong == []` and `nothing_moved` vs baseline, and save `PX2.SLDASM` in `Load` (do not save after switching to `Preload`).
6. Switch `PX2.SLDASM` to `Preload` in memory (without saving) and measure interferences + minimum clearances (`IMeasure`) in both `Load` and `Preload` against cam grooves, posts, `NutV2`, `BoltGuide`, `BoltHoldArm`, slider/carriage plates, `LimbClamp`/`ExtLimbClamp`, `CableKnob`, and `Tensioner`, including STR-SIZE tolerance-band worst-case clearances.
