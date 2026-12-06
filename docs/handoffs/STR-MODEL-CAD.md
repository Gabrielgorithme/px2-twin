# STR-MODEL-CAD handoff (round 1 partial — SolidWorks froze on part 5 of 6)

**For Gabriel, in plain words.** Three more string/cable parts are now redrawn and saved at their real STR-SIZE diameters (`LoadCableP_ext`, `LoadCableM_ext`, `PreloadCableP_ext`), in addition to `LoadPrimaryString_ext` which was verified clean from STR-MODEL. That puts 4 of the 6 string parts at their sized diameters on disk. SolidWorks then stopped answering inside `resize_string_part` on `PreloadCableM_ext` (job 15 ran over 16.8 minutes with no reply), so `PreloadCableM_ext`, `PreloadPrimaryString_ext`, moving the Preload parts to the origin in `A. Strings`, saving `PX2`, and running the brace/full-draw interference table remain for Round 2 after SolidWorks is restarted.

Change log: [STR-MODEL-CAD.md](file:///C:/PX2work/wt2/w2/docs/cad/STR-MODEL-CAD.md). Snapshot: `data/cad_snapshots/2026-12-06_STR-MODEL-CAD_strings.json`. Backup before first edit: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_STR-MODEL-CAD_run2.zip` (218 files, `testzip: None`).

## 1. Completed & verified (`cad_read`)

- **`LoadPrimaryString_ext.SLDPRT`** (saved by STR-MODEL, re-verified read-only): clean, 7 bodies, `2800.816 mm³`, all 7 path sketches totally constrained (`diff_mm = 0.0000` vs `string_geometry.json`), sweeps `2.673 / 1.895 / 2.673 / 1.895 / 2.673 / 2.117 / 2.117 mm`.
- **`LoadCableP_ext.SLDPRT`** (redrawn & saved): clean, 3 bodies, `1212.346 mm³`, all 3 sketches totally constrained (`Path_Span 151.0952`, `Path_EyeH1 53.2450`, `Path_EyeKnob 55.5957 mm`, `diff_mm = 0.0000`), sweeps `3.0 → 2.243 / 2.363 / 2.957 mm`.
- **`LoadCableM_ext.SLDPRT`** (redrawn & saved): clean, 3 bodies, `1212.180 mm³`, all 3 sketches totally constrained (`Path_Span 151.0532`, `Path_EyeH1 53.2450`, `Path_EyeKnob 55.5957 mm`, `diff_mm = 0.0000`), sweeps `3.0 → 2.243 / 2.363 / 2.957 mm`.
- **`PreloadCableP_ext.SLDPRT`** (redrawn & saved): clean, 3 bodies, `1204.349 mm³`, all 3 sketches totally constrained (`Path_Span 149.0714`, `Path_EyeH1 53.2450`, `Path_EyeKnob 55.5957 mm`, `diff_mm = 0.0000`), sweeps `3.0 → 2.243 / 2.363 / 2.957 mm`.
- **Disk safety check:** Only those 3 redrawn cable files have mtimes newer than the backup zip; no assembly or other part file was touched.

## 2. Still pending for Round 2

- `PreloadCableM_ext.SLDPRT` (hung in SW job 15, untouched on disk) and `PreloadPrimaryString_ext.SLDPRT` (not started).
- `A. Strings.SLDASM`: move `PreloadPrimaryString_ext-1`, `PreloadCableP_ext-1`, `PreloadCableM_ext-1` from `x = +231.7239 mm` to identity `[0, 0, 0]` fixed (`PRELOAD_DX = 0.0`).
- `PX2.SLDASM`: rebuild and save in `Load` (`whats_wrong: []` verified in pre-edit baseline), then measure interferences and minimum clearances in `Load` and `Preload` (without saving the `Preload` in-memory `LeftCam-1` drift).

## Decisions

1. **Verified `LoadPrimaryString_ext` read-only instead of redrawing it.** Alternative: re-run `resize_string_part` on it anyway. Rejected: it was already saved at the sized diameters by STR-MODEL and passed `measure`, `sketch_audit`, and `part_check` cleanly with `diff_mm = 0.0000`, so redrawing it would only add SolidWorks risk for zero change.
2. **Redrew the 4 cable parts before `PreloadPrimaryString_ext`.** Alternative: start with `PreloadPrimaryString_ext`, which froze SolidWorks in STR-MODEL. Choosing the smaller 3-sketch cable parts first secured 3 more completed parts before SolidWorks froze again on `PreloadCableM_ext`.
3. **Dismissed a verified non-modal `swBalloonTip` toast via `WM_CLOSE` between parts.** `EditDelete()` inside `resize_string_part` deletes `GetSketchPoints2()`, which includes the non-deletable sketch origin, leaving a `swBalloonTip` window (`WS_EX_TOOLWINDOW`, text `"Entities which do not belong to the active sketch cannot be deleted."`) that caused `cad_tools.quiet()` to raise. Dismissed only after asserting `cls == "swBalloonTip"` and exact text; kept the strict stop rule for any `#32770` or unknown dialog.
4. **Stopped with `needs_human` when SolidWorks stopped answering in job 15 (> 1008 s on `PreloadCableM_ext`).** Alternative: wait longer or kill SolidWorks. DESIGN_LOCK §6 forbids killing SolidWorks or retrying silently when it stops answering, and 4/6 parts are safely saved on disk.
5. **Planned `PX2.SLDASM` save in `Load` only (never save after switching to `Preload`).** Pre-edit baseline read confirmed `A. Cam-1/LeftCam-1` drifts in memory from the brace pose to `(-70.2127, 123.8092)` `phi -80.56054°` on a `Preload` config switch (while `MirrorLeftCam-1` holds `(-70.5063, -125.5361)` `phi +81.25861°`). Saving in `Load` and only switching to `Preload` in memory for the read-only interference check preserves the saved brace cam pose.
