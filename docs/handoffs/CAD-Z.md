# CAD-Z Handoff: Assembly Verification and Prototype 2 Export Pack

Read-only verification and export of `OneDrive\PX2\Assemblies\PX2.SLDASM` completed with zero CAD edits (`166` files unchanged, `NutV2.SLDPRT` SHA-256 `9614f194...` intact, `0` rebuild errors and `0` missing mates across `PX2` and all 7 subassemblies in `Load` and `Preload`).

Full pack, BOM, meshes, 5-pose interference tables, drift report, `TRIG-CHK1`/`TRIG-CHK2`/`BAL-04` tables, and `Open for Gabriel` are in [`data/cad_exports/2026-12-07_p2/README.md`](../../data/cad_exports/2026-12-07_p2/README.md) and [`docs/cad/CAD-Z.md`](../cad/CAD-Z.md).

## Status & Gabriel Accepted Exception (Decision (a), 2026-12-07)

Gabriel decision (a) (`2026-12-07`) accepted the verified `2026-12-07_p2` export pack as-is with SolidWorks / CAD kept completely untouched (read-only: `166` files unchanged, `NutV2.SLDPRT` SHA-256 `9614f194...` intact, `0` rebuild errors, `0` missing mates; pre-round5 backup `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-07_CAD-Z_run2_round5.zip`, zero CAD changes across rounds 2–5), deferring three reliefs to the final manual task **`GAB-RELIEFS`** after the twin is done:
1. **`PlateMidarmV2` / `_M` `~0.8 mm` sear-boss clearance at `rear_stop` (`rear_stop`, CAD-Z finding):** `PlateMidarmV2-2` and `PlateMidarmV2_M-1` interfere with `Sear-1`'s raised R3.05 pivot boss (`CAD-D4`, `z = 9.59 mm`) by **`1.0458 / 1.0459 mm³`** per side in the final `0.5 mm` of over-travel (`x_B = -183.00..-183.52 mm`, bbox `x [-194.62, -192.93], y [±0..±2.5], z [6.44, 7.86]`).
2. **`PlateMidarmV2` / `_M` `4.0° >= 2.47 mm` top-edge stow relief (`stowed`, `DESIGN_LOCK §6`):** `PlateMidarmV2` / `_M` vs `SliderBody_MidPlateV2` / mirror (`25.9062 / 17.1974 mm³` mesh; `26.389 / 17.442 mm³` SW) — the `4.0°`, `>= 2.47 mm` top-edge stow relief is deferred to `GAB-RELIEFS`.
3. **`HandleLeft` / `HandleRight` `140°` crank relief + `3x27 Dowel-1` centering (`full_draw`, `full_draw_latched`, `rear_stop`, `CORE-02`):** `PlateArm` / `_M` vs `HandleLeft/Right` (`0.1380 / 0.1385 mm³` at `full_draw`, `58.5145 / 58.4736 mm³` at `rear_stop`; handles lack `140°` crank relief) and `3x27 Dowel-1` vs `HandleLeft-1` (`9.1145 mm³`, pin protrudes to `y = +16.5 mm` past the `y = +15.2 mm` pocket wall).

**NEW 4th latch-blocking relief — NOT yet in Gabriel's decision (a) exception list; explicitly flagged for Gabriel's sign-off / addition to `GAB-RELIEFS`:**
4. **`PlateMidarmV2` / `_M` `~0.7 mm` top-edge nut-closing relief at `rear_stop` (`rear_stop`, CAD-Z round 5 correction):** Correcting the `cadz_pose_interference.py` nut rotation sign (`rot_B_CCW = +4.58°` from CAD `Load` `th_twin = 0.00°` to true rear-stop `th_twin = -4.58°`, verified by `0.0000 mm³` clearance to sear-nose dowel `3x10 Dowel-1`) shows `PlateMidarmV2-2` and `PlateMidarmV2_M-1` clash with frozen `NutV2-1` by **`0.0529 mm³/side`** at CAD `Load` (`th_twin = 0.00°`) and **`1.8867 mm³/side`** (`0.367 mm` deep, bbox `x [-189.75, -187.39], y [±0.00, ±2.50], z [8.75, 9.73]` mm) at true rear-stop `th_twin = -4.58°`. The midarm top edge blocks nut closing at `th_twin = +0.84°` (`0.8356°`) before latch engagement so the crossbow will not latch. Since `NutV2.SLDPRT` is frozen (`DESIGN_LOCK §3`), this requires a **4th `~0.7 mm` relief on the `PlateMidarmV2` / `PlateMidarmV2_M` top edge** (blendable with the adjacent `~0.8 mm` sear-boss relief) for Gabriel's sign-off / `GAB-RELIEFS`.

`catch` (`x = -35.21`) and `mid_stroke` (`x = -108.00`) are completely clean (`0` real CAD clashes, `0` unexpected).

## Decisions

1. **Completed the full read-only `2026-12-07_p2` pack, snapshot, and README, recorded Gabriel decision (a) (`2026-12-07`) for the original 3 reliefs, and surfaced the newly verified 4th `PlateMidarmV2/_M` vs frozen `NutV2-1` latch-blocking relief (`1.8867 mm³/side`) for Gabriel's sign-off / `GAB-RELIEFS` while keeping CAD read-only.**
   - **Alternatives:** (a) stop mid-audit without updating the pack or README; (b) edit SolidWorks geometry in CAD-Z or omit the 4th relief from the exception list.
   - **Why:** Editing geometry violates the read-only task constraint; omitting the `1.8867 mm³/side` latch-blocking clash would misreport the frozen interference acceptance. Recording it as `REAL_CAD_INTERFERENCE` across the pack, snapshot, and README lets Gabriel sign off on adding this 4th `~0.7 mm` `PlateMidarmV2/_M` top-edge relief to `GAB-RELIEFS` alongside the three reliefs accepted under decision (a).
2. **Compared live 2026-12-07 CAD directly against `p2_pick` in `drift_report.json` while classifying `2026-12-07_CAD-Z_asbuilt.json` and `2026-12-07_p2` as `"not read yet"` in `data/cad_snapshots/classification.json`.**
   - **Alternatives:** Rewrite `px2_twin/core/drift.py` to read `2026-12-07_CAD-Z_asbuilt.json`.
   - **Why:** Rewriting `px2_twin/core/drift.py` would break Run 1 `tests/test_drift.py` expectations outside CAD-Z scope; adding `"not read yet"` classification entries keeps `tools.drift` CLI contracts intact while giving `drift_report.json` full live numbers against `p2_pick` for a future CORE task.
3. **Stored the 17.1 MB full-assembly AP214 STEP in `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-07.STEP` and referenced its SHA-256 in `manifest.json` and `README.md`.**
   - **Alternatives:** Commit the 17.1 MB STEP inside `data/cad_exports/2026-12-07_p2/`.
   - **Why:** Matches repository convention (`2026-11-30_v1` and `OneDrive\PX2\STEP\` store assembly STEPs outside git) while keeping all committed files under 50 MB (largest file `1.24 MB`).
