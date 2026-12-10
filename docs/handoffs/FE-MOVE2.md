# FE-MOVE2: finer station mesh at the front slot's rear end and the rear hole, re-solve, slow-slide check

**Result: FAIL, needs_human.** Frame 83 misses the far-field limit: max |du| `0.0329` > `0.03` (`simulated`), at 2 of
44,830 far vertices, both on the front lower screw hole edge. Frames 38 and 107 pass all limits; every peak is within
`5 %`. Limits and check unchanged (acceptance: a fail stops with needs_human). The field is re-exported and committed;
the accuracy tag stays, with its numbers updated.

## What changed since the spec was written
The spec starts from FE-MOVE's field on `a1c13faeb28921f8` (MidPlate alone, ungrooved). FE-EXPORT (12-09) moved the
field onto MID-BR's pick case on the final CAD, `0be9d9e03202f3f8`: MidPlateV2 tied to OutPlateV2 at the two front
screws, front screw rings held in y, rear holes of both plates held, stations `moving_midplate_v3`. Its `accuracy`
note says FE-MOVE's contact validation was *not repeated* on that mesh. So this task refines **0be9d's** mesh and
re-runs the slow-slide check **on the station model's own supports** (both plates and the tie); the a1c13 frames are
no longer the comparison (they had a different support model).

## Work done (`docs/fe/fe_move/move2.py`, `stations_midplate.py --move2`)
1. **Station study** `051d2348a7a76a2e` (`move2.station_case`): MID-BR's final-CAD pick case unchanged plus two h `0.5`
   balls: front slot rear end, centre (-181.0, 5.5, 15.5) r 3.5; rear hole, centre (-186.0, 5.5, 16.0) r 4.5 (FE-MOVE's
   worst points (-180.9, 5.8, 15.3) and (-185.3, 7.5, 18.8) inside both). Winder, 3 passes, `183,002` nodes (0be9d:
   `160,919`), `163 s`, `4.4 GB` on Winder. Governing peak at the groove edge `116.96 MPa` (0be9d `115.26`), still not
   converged there (`83.5 / 108.0 / 117.0` over three halvings, +7.7 % last; `simulated`), as FE-EXPORT's note says.
2. **Stations** `moving_midplate_v4` (387 stations, FE-MOVE's three paths and contact patch, FE-EXPORT's in-house
   tie): `50,950` surface vertices (`12,718` lite), factorised in `169 s`, all stations `697 s`; reference pick load
   vs CalculiX's own solution of 051d2348 in the bridge window: `118.08` vs `116.96 MPa`, **+0.96 %** (guard 2 %; p95
   node difference 1.01 %). Peak memory **4.9 GB** working set (`measured`), over the ~3 GB guideline: see Decisions.
3. **Re-export** (`python -m tools.fe export-all`): `2 exported, 88 skipped`; shared moving files `mv_05d340289e8b.*`,
   the fine texture in two files (Decision 2); committed, with the GPU-MOVE check data regenerated.
4. **Slow-slide frames** (`move2.truth_case`): FE-MOVE's step-6 model (two iglidur W300 sliders in frictional
   contact, mu 0.2, slider pitch free, pin force as a bearing load) on the station model: both final-CAD plates,
   MID-BR's supports and tie, the station mesh's refinement (spot balls h 0.5, front holes h 0.4, bridge ball h 0.6)
   and the station study's own groove-edge ball (r 0.63, h 0.105; the first run had r 1.5, h 0.15, Decision 3).
   Same metrics and limits as `study.run_slow_slide`.

## Slow-slide check against the re-exported field (`move2.json` `slow_slide`, all `simulated`)
Limits unchanged: far field max |du| <= 0.03; plate peak (far field) and bridge-window peak within 5 %. Truth frames:
FE-MOVE's step-6 contact model on the station model, with the station mesh's groove-edge ball copied (Decision 3).
Field: 051d2348 / `moving_midplate_v4`, files `mv_05d340289e8b.*` in `data/fe_fields`. Run:
`python docs/fe/fe_move/move2.py check`.

| Sample | xF, xR (mm) | N1, N2 (N) | Far field max abs du (limit 0.03) | worst vertex (B, mm), live / contact | Plate peak live vs contact (limit 5 %) | Bridge-window peak | Spot: slot rear end max du, peaks live / contact | Spot: rear hole max du, peaks | Support reaction vs expected (N) | Truth key, nodes, Winder s |
|---|---|---|---|---|---|---|---|---|---|---|
| 38 | -35.1, -55.1 | 8.68, -3.21 | **0.0043 pass** (FE-MOVE: 0.0057) | (2.27, 6.2, 10.69), 0.0196 / 0.0239 | 0.0247 vs 0.0246 at the groove edge, **+0.24 % pass** | same point, **+0.24 % pass** | 0.0007; 0.0166 / 0.0167 | 0.0004; 0.0104 / 0.0109 | (1.19, -0.01, 2.74) vs (1.19, 0, 2.74) | 759d4a49, 198,664, 680 |
| 83 | -109.9, -129.9 | 135.37, 11.64 | **0.0329 FAIL** (FE-MOVE: 0.0994) | (8.06, 3.5, 1.68), 0.0143 / 0.0472 | 0.3835 vs 0.3841 at (-180.3, 5.4, 15.0), **-0.16 % pass** (FE-MOVE: +0.49 %) | 0.2204 vs 0.2192, **+0.54 % pass** (FE-MOVE: +9.27 %) | 0.0217; 0.3835 / 0.3841 | 0.0118; 0.3145 / 0.3163 | (14.68, -0.41, 73.50) vs (14.70, 0, 73.50) | 5f233d35, 198,642, 873 |
| 107 | -160.7, -180.7 | 356.09, -111.09 | **0.0096 pass** (FE-MOVE: 0.0366) | (-197.6, 5.5, 11.5), 0.0304 / 0.0400 | 0.1466 vs 0.1405 at (-173.3, 7.1, 14.9), **+4.30 % pass** | 0.0549 vs 0.0547, **+0.49 % pass** (FE-MOVE: +12.42 %) | 0.0356 (inside the rear contact zone); 0.4150 / 0.4122 | 0.0095; 0.3956 / 0.3548 | (43.08, -5.83, 122.50) vs (46.72, 0, 122.50) | 68038fd4, 198,031, 500 |

Margins: far field 38: 86 % under the limit, 83: **10 % over**, 107: 68 % under; peaks: largest +4.30 % (frame 107, 14 %
under the 5 % limit). Both refined spots now agree to <= 0.022 outside the contact zones (FE-MOVE: up to 0.10).

**What fails in frame 83** (`python docs/fe/fe_move/move2_diag83.py`, same fields, nothing changed in the check): only **2 of 44,830**
far-field vertices exceed 0.03 (8 exceed 0.02), both on the wall of the front lower screw hole (9.5, 0.97), r 1.55, at
its corner with the plate face y 3.5. That hole carries the station model's y hold and the tie to OutPlateV2 (centroid
couplings), so the corner is singular, and the truth mesh does not resolve it: its own nodes within 0.13 mm of the
worst vertex read 0.047 / 0.035 / 0.015 / 0.007. Leaving 2.5 mm around the two front screw axes out of the far field
(as the check already does around the rear holes) gives 0.0217. That would be a narrower check, so it is not applied:
the fail stands and goes to Gabriel.

## Two-density convergence at the refined spots (`move2.json` `convergence`, `simulated`)
`move2.conv_case`: the station model loaded by sample 83's and 107's pins as linear 3 mm patches, both spot balls at
h 0.5 (the station mesh) and h 0.25. Run: `python docs/fe/fe_move/move2.py conv`. u = vm / 455.

| Sample | Spot | peak u h 0.5 | peak u h 0.25, own nodes | change (own nodes) | peak u h 0.25 interpolated onto h 0.5 nodes | max pointwise du (interpolated) | keys h 0.5 / h 0.25 |
|---|---|---|---|---|---|---|---|
| 83 | front slot rear end | 0.3747 at (-180.3, 6.4, 15.0) | 0.4051 at (-180.2, 5.1, 15.0) | **-7.50 %** | 0.3837 (-2.33 %) | 0.0268 | 863fa757 / 252ae001 |
| 83 | rear hole (-186, 16) | 0.3128 at (-186.7, 5.5, 14.7) | 0.3077 at (-186.7, 7.5, 14.7) | **+1.65 %** | 0.2465 (+26.9 %) | 0.1685 | 863fa757 / 252ae001 |
| 107 | front slot rear end | 0.4115 at (-180.7, 6.3, 15.2) | 0.4275 at (-180.6, 6.0, 15.1) | **-3.74 %** | 0.4213 (-2.34 %) | 0.0239 | 64144b3f / ba3832bf |
| 107 | rear hole (-186, 16) | 0.4173 at (-186.7, 5.5, 14.7) | 0.4137 at (-186.7, 7.5, 14.7) | **+0.87 %** | 0.2903 (+43.7 %) | 0.2020 | 64144b3f / ba3832bf |

The rear hole is converged at h 0.5 (peaks within 1.7 %); its large interpolated differences are an artefact of
interpolating onto a curved wall (Decision 6). The front slot rear end reads 3.7 to 7.5 % low at h 0.5 (u 0.375 vs 0.405
at sample 83, 0.411 vs 0.427 at 107, all far under 1). This is non-conservative there by up to 7.5 %, at u <= 0.43.
Nodes: 172,800 to 174,626 (h 0.5), 275,667 to 278,222 (h 0.25).

## Export (committed)
`python -m tools.fe export-all` on 051d2348 / `moving_midplate_v4`: `2 exported, 88 skipped`; second run
`0 exported, 90 skipped` (writes nothing; checked by content hash too).
- Self-check 1: decoded vs all 387 station tensors `0.003339` (comp) / `0.003378` (vm) MPa/N <= 2 eps `0.008518`: pass.
- Self-check 2: decoded at MID-BR's reference pins `117.295` vs `116.957 MPa` (+0.289 %, limit 2 %): pass.
- Mirrored plate shares the same `mv_05d340289e8b.*` names and URLs (test_fe_move).
- Axis: `n_rows 124,528`, `n_rows_lite 31,374`, `max_windows 14` (viewer bound 16), `50,950` vertices, `12,718` lite.
- Files (`measured`): coarse `41.58 MB`, fine `31.88 MB` + fine2 `31.88 MB` (rows 0 to 62,263 and 62,264 to 124,527;
  byte-identical to the single 63.76 MB file when joined), row `0.20 MB`. Lite prefix: coarse `10.38 MB`, fine `16.06
  MB` (all in the first fine file), row `0.05 MB`: `26.49 MB` = **25.1 %** of full.
- GPU-MOVE's check data (`SliderBody_MidPlateV2/_check/moving_5samples.*`) regenerated on the new field
  (`python -m px2_twin.twin.checks.fe_move_check_data`): peak live u at the five samples 0.0038 / 0.0810 / 0.4285 /
  0.5421 / 0.4970 (v3 field: 0.0039 / 0.0805 / 0.4782 / 0.6291 / 0.5759; the finer mesh lowers the latch-phase peaks by
  10 to 14 %).
- Old v3 files (`mv_fdfa5049da59.*`, `dmesh_77e3592d0e12.*`, the mirror's) are left in place, unreferenced (never delete).

## Decisions
1. **Refine 0be9d's mesh (FE-EXPORT's current field), not a1c13's, and run the truth frames on the station model's
   own supports** (both final-CAD plates, front screws tied, front rings held in y, rear holes held). Alternatives:
   refine a1c13 (no longer the twin's field: the work would not reach the twin); keep FE-MOVE's plate-alone truth model
   (would compare two different support models, so far-field differences would not be mesh error). Why: the check
   must judge the field the twin shows.
2. **The fine texture is split into two files** (`fe_moving.pack_content`: over `FINE_SPLIT_BYTES` = 45 MB, rows
   [0, ceil(n/2)) in `mv_<key>.fine.rgba16f`, the rest in `mv_<key>.fine2.rgba16f`; same content key). DESIGN_LOCK
   keeps committed files under 50 MB and the v4 fine texture is 63.76 MB. Readers: `load_moving_encoded` joins the
   sibling part, the catalogue adds `moving_urls.fine2`, `fe_stress.js` joins both at full detail and reads the lite
   prefix from the first part by Range (the exporter refuses a lite prefix that crosses the split), export-all's
   up-to-date check adds the parts. Fields under 45 MB are written exactly as before. Alternatives: commit one 64 MB
   file (against the lock); coarser chunking (measured: still over 50 MB within the viewer's 16 windows); leave the field
   uncommitted (the task could not finish). Tested by `test_fine_texture_split_round_trip_and_idempotent` and
   `test_real_moving_files_under_50mb_and_fine2_served`.
3. **Truth mesh copies the station mesh's groove-edge ball.** The 5 % peak compares the two fields at the groove edge,
   a singular corner (FE-EXPORT: not converged). Comparing an h 0.105 field with an h 0.15 truth there measures the
   mesh, not the load model. Same limits, same metrics, same far field; only the truth mesh changed. Alternative: keep
   h 0.15 (frame 38 then fails by a mesh artefact).
4. **Station solve ran at 4.9 GB peak working set** (`measured`, 183k nodes, PARDISO in core) against the ~3 GB guide,
   as FE-EXPORT's 4.1 GB run; commit charge fell to 0.4 GB free once during assembly and the Winder runner's heartbeat
   lapsed (one Winder request failed and was re-sent). PARDISO out-of-core is marked unstable in pypardiso's own source.
   Next time: run it when the PC is quieter, or assemble in chunks.
5. **Pinned test values follow the re-solve** (in the patch, not applied): `tests/test_fe_export.py` fe_key 051d2348 /
   `moving_midplate_v4`; `tests/test_fe_move.py` governing peak 116.96 MPa, twin_u 0.257; `tests/test_fe_dmesh.py` the
   new display mesh (50,950 / 101,952 full, 12,718 / 25,488 lite) and study key. Every check stays; only the identity of
   the study they read changes, which the acceptance's "re-solve, re-export" implies.
6. **The convergence table reports each mesh's own peak beside the interpolated comparison.** Interpolating the h 0.25
   field onto h 0.5 surface nodes on the rear hole's wall (r 1.51) lands just outside the fine mesh's chords and reads
   27 to 44 % low; each mesh's own surface-node peak differs by 0.9 to 1.7 %. Both are kept in `move2.json`.
   Alternative: report only the interpolated numbers (they would call a converged spot unconverged).
7. **Frame 83's fail is reported as is.** No narrower far field, no retuned limit, no further solve to explain it away
   (frozen acceptance). The accuracy tag in `manifest.d/FE-MOVE.json` stays, with its note rewritten to these numbers.

## Next steps (for Gabriel's decision)
- (a) Accept: leave the front screw holes out of the far field, as the rear holes already are, which needs Gabriel's
  OK to change the check. Frame 83 then reads 0.0217 and the accuracy tag can go (delete `accuracy` from
  `data/fe_fields/manifest.d/FE-MOVE.json`).
- (b) Refine: add h ~0.25 balls at the two front screw holes in both the station study and the truth frames (edit
  `move2.station_case` / `truth_case`), re-solve the station study (about 3 min on Winder, 4.9 GB), recompute the
  stations (about 12 min locally), re-export, and re-solve the three truth frames (about 15 min each on Winder). Then run
  `move2.py check`.
- (c) Keep the field as it is with the updated accuracy tag (the twin already shows it as approximate).
Cached keys to reuse: station 051d2348a7a76a2e; truth 759d4a49defdd18c (38), 5f233d35b5c3e45e (83), 68038fd46aa29003
(107); conv 863fa7575701d3ec, 252ae001657c1126, 64144b3f29f8e10b, ba3832bf3aafe1ec.

## Open test failures on this branch (found at the end of the session, not fixed)
Run: `python -m pytest tests/test_fe_export.py tests/test_fe_dmesh.py tests/test_fe_live.py px2_twin/web/3d/test_fe_tex.py
px2_twin/web/3d/ws_v/a/test_va_black.py tools/fe/test_fe.py`: **169 passed, 2 failed** (25 min). The targeted
`tests/test_line_endings.py tests/test_fe_move.py` pass (11).
- `tools/fe/test_fe.py::test_fe_field_demo_export`: the re-exported MidPlate field's twin-vs-FE coincident-point check
  reads `max_rel_diff_pct 34.74` (limit 5; main's field: 0.07) at one of 180 matching points (`p95_rel_diff_pct 0.0`).
  It comes from the 051d2348 export itself (the export kept in scratch by the last session has the same check block), not
  from the file split. Next: find that point (`tools/fe/twin.py` check block, coincident points within the new h 0.5
  balls or the groove ball), then decide whether it is a node on a singular corner or an export defect. Do not loosen
  the check.
- `px2_twin/web/3d/test_fe_tex.py::test_fe_tex_browser_selftest`: timed out waiting for `#va-fe-check` text (browser
  self-check page). Not diagnosed: it may be this branch's `fe_stress.js` two-file fetch, the new field's check data, or
  load on the PC (the run took 25 min). Re-run it alone first.
