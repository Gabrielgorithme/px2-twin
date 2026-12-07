# CAD-Z Handoff: Assembly Verification and Prototype 2 Export Pack

Read-only verification and export of `OneDrive\PX2\Assemblies\PX2.SLDASM` completed with zero CAD edits (`166` files unchanged, `NutV2.SLDPRT` SHA-256 `9614f194...` intact, `0` rebuild errors and `0` missing mates across `PX2` and all 7 subassemblies in `Load` and `Preload`).

Full pack, BOM, meshes, 5-pose interference tables, drift report, `TRIG-CHK1`/`TRIG-CHK2`/`BAL-04` tables, and `Open for Gabriel` are in [`data/cad_exports/2026-12-07_p2/README.md`](../../data/cad_exports/2026-12-07_p2/README.md) and [`docs/cad/CAD-Z.md`](../cad/CAD-Z.md).

## Status & Gabriel Accepted Exception (Decision (a), 2026-12-07)

Gabriel decision (a) (`2026-12-07`) accepts the verified `2026-12-07_p2` export pack as-is, with SolidWorks / CAD kept completely untouched (read-only: `166` files unchanged, `NutV2.SLDPRT` SHA-256 `9614f194...` intact, `0` rebuild errors, `0` missing mates, pre-round4 backup `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-07_CAD-Z_run2_round4.zip`).

The three real CAD interferences found in the 5-pose 3D interference audit are accepted as an exception for `2026-12-07_p2` and deferred to the final manual task **`GAB-RELIEFS`** after the twin is done:
1. **`PlateMidarmV2` / `_M` `~0.8 mm` sear-boss clearance at `rear_stop` (`rear_stop`, new CAD-Z finding):** `PlateMidarmV2-2` and `PlateMidarmV2_M-1` interfere with `Sear-1`'s raised R3.05 pivot boss (`CAD-D4`, `z = 9.59 mm`) by **`1.0458 / 1.0459 mm³`** per side in the final `0.5 mm` of over-travel (`x_B = -183.00..-183.52 mm`, bbox `x [-194.62, -192.93], y [±0..±2.5], z [6.44, 7.86]`).
2. **`PlateMidarmV2` / `_M` `4.0° >= 2.47 mm` top-edge stow relief (`stowed`, `DESIGN_LOCK §6`):** `PlateMidarmV2` / `_M` vs `SliderBody_MidPlateV2` / mirror (`25.9062 / 17.1974 mm³` mesh; `26.389 / 17.442 mm³` SW) — the `4.0°`, `>= 2.47 mm` top-edge stow relief is deferred to `GAB-RELIEFS`.
3. **`HandleLeft` / `HandleRight` `140°` crank relief + `3x27 Dowel-1` centering (`full_draw`, `full_draw_latched`, `rear_stop`, `CORE-02`):** `PlateArm` / `_M` vs `HandleLeft/Right` (`0.1380 / 0.1385 mm³` at `full_draw`, `58.5145 / 58.4736 mm³` at `rear_stop`; handles lack `140°` crank relief) and `3x27 Dowel-1` vs `HandleLeft-1` (`9.1145 mm³`, pin protrudes to `y = +16.5 mm` past the `y = +15.2 mm` pocket wall).

`catch` (`x = -35.21`) and `mid_stroke` (`x = -108.00`) are completely clean (`0` real CAD clashes, `0` unexpected), and `PlateMidarmV2` vs `NutV2-1` at its actual `-4.58°` rear-stop pose is `0.0000 mm³`.

## Decisions

1. **Completed the full read-only `2026-12-07_p2` pack, snapshot, and README, initially stopped with `needs_human` on the real CAD interferences, and closed read-only as `ready` under Gabriel decision (a) (`2026-12-07`).**
   - **Alternatives:** (a) stop mid-audit without building the pack or README; (b) silently waive the new `PlateMidarmV2` vs `Sear-1` rear-stop clash or edit SolidWorks geometry.
   - **Why:** Editing geometry violates the read-only task constraint; waiving a newly discovered `1.046 mm³/side` solid clash at `rear_stop` would have misreported the frozen interference acceptance. Delivering the verified pack allowed Gabriel to choose option (a) on `2026-12-07`: accept `2026-12-07_p2` as-is with CAD untouched and defer all three reliefs to final manual task `GAB-RELIEFS` after the twin is done.
2. **Evaluated `NutV2-1` at its actual rear-stop angle (`-4.58°`, `TRIG-CHK2`) for the rear-stop interference check.**
   - **Alternatives:** Treat the `0.0529 mm³/side` overlap between `PlateMidarmV2` and `NutV2-1` at the saved Load pose (`+0.749°`) as a real CAD clash.
   - **Why:** At the actual rear-stop closing pose (`-4.58°`), `PlateMidarmV2` vs `NutV2-1` is `0.0000 mm³` (`pose_interference.json` `PlateMidarmV2_vs_NutV2_at_minus4p58deg_mm3 = 0.0`), so the `+0.749°` overlap is a pose artifact.
3. **Compared live 2026-12-07 CAD directly against `p2_pick` in `drift_report.json` while classifying `2026-12-07_CAD-Z_asbuilt.json` and `2026-12-07_p2` as `"not read yet"` in `data/cad_snapshots/classification.json`.**
   - **Alternatives:** Rewrite `px2_twin/core/drift.py` to read `2026-12-07_CAD-Z_asbuilt.json`.
   - **Why:** Rewriting `px2_twin/core/drift.py` would break Run 1 `tests/test_drift.py` expectations outside CAD-Z scope; adding `"not read yet"` classification entries keeps `tools.drift` CLI contracts intact while giving `drift_report.json` full live numbers against `p2_pick` for a future CORE task.
4. **Stored the 17.1 MB full-assembly AP214 STEP in `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-07.STEP` and referenced its SHA-256 in `manifest.json` and `README.md`.**
   - **Alternatives:** Commit the 17.1 MB STEP inside `data/cad_exports/2026-12-07_p2/`.
   - **Why:** Matches repository convention (`2026-11-30_v1` and `OneDrive\PX2\STEP\` store assembly STEPs outside git) while keeping all committed files under 50 MB (largest file `1.24 MB`).
