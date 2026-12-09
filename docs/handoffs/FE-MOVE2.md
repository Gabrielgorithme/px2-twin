# FE-MOVE2: finer station mesh at the front slot's rear end and the rear hole, re-solve, slow-slide check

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
3. **Re-export** (`python -m tools.fe export-all`): `2 exported, 88 skipped`; shared moving files `mv_05d340289e8b.*`.
4. **Slow-slide frames** (`move2.truth_case`): FE-MOVE's step-6 model (two iglidur W300 sliders in frictional
   contact, mu 0.2, slider pitch free, pin force as a bearing load) on the station model: both final-CAD plates,
   MID-BR's supports and tie, the station mesh's refinement (spot balls h 0.5, front holes h 0.4, bridge ball h 0.6)
   and the station study's own groove-edge ball (r 0.63, h 0.105; the first run had r 1.5, h 0.15, Decision 3).
   Same metrics and limits as `study.run_slow_slide`.

## Slow-slide check: status at handover (not finished)
Limits unchanged: far field max |du| <= 0.03, plate peak (and bridge-window peak) within 5 %. One frame checked so
far, on the **first** truth mesh (groove-edge ball r 1.5 h 0.15, coarser than the station mesh's r 0.63 h 0.105),
against the re-export `mv_05d340289e8b.*` (`docs/fe/fe_move/move2.json` `slow_slide_groove_ball_h0p15`, `simulated`):

| Sample | xF, xR (mm) | N1, N2 (N) | Far field max abs du (limit 0.03) | worst vertex (B, mm), live / contact | Plate peak live vs contact (limit 5 %) | Bridge-window peak | Spot: slot rear end max du | Spot: rear hole max du | Support reaction vs expected (N) |
|---|---|---|---|---|---|---|---|---|---|
| 38 | -35.1, -55.1 | 8.68, -3.21 | **0.0077 pass** (FE-MOVE: 0.0057) | (1.27, 6.2, 9.78), 0.0122 / 0.0200 | 0.0247 vs 0.0234, **+5.67 % FAIL** | same point, +5.67 % | 0.0010 | 0.0001 | (1.19, -0.01, 2.74) vs (1.19, 0, 2.74) |
| 83 | | | solving | | | | | | |
| 107 (final truth mesh, matched groove ball) | -160.7, -180.7 | 356.09, -111.09 | **0.0096 pass** (FE-MOVE: 0.0366) | (-197.6, 5.5, 11.5), 0.0304 / 0.0400 | 0.1466 vs 0.1405 at (-173.3, 7.1, 14.9), **+4.30 % pass** | 0.0549 vs 0.0547, **+0.49 % pass** (FE-MOVE: +12.42 %) | 0.0356 (inside the rear contact zone; peaks 0.415 / 0.412) | 0.0095 (peaks 0.396 / 0.355) | (43.08, -5.83, 122.50) vs (46.72, 0, 122.50) |

Frame 107 (`move2.json` `slow_slide`, truth `68038fd46aa29003`, 198,031 nodes, 500 s on Winder, `simulated`) passes
all three limits. The x reaction is 8 % under the 0.5 mu (|N1| + |N2|) estimate (FE-MOVE's plate-alone frame: 4.45 %):
part of the friction goes into the front-ring y hold and tie, z matches to 0.01 N. The front slot rear end now agrees
pointwise to 0.036 (it lies inside the rear slider's contact zone at this frame, so it is not in the far field); the
rear-hole spot's peak reads 0.396 live vs 0.355 contact (+11.5 %, live on the safe side) with max |du| 0.0095.

What frame 38 shows: the plate peak and the bridge peak are the same point, the groove edge (2.31, 6.2, 10.78), a
singular corner that does not converge (+7.7 % per halving in 051d2348). There the station mesh has h 0.105 and the
first truth mesh h 0.15; half a halving at ~8 % per halving is about 4 %, most of the 5.67 %. The truth frames were
re-queued with the station study's own groove-edge ball (`move2.GROOVE_BALL`, same centre, r and h as tools/fe's
pass C of 051d2348) so the two meshes match at that corner (Decision 3). The far field and both refined spots agree.

## Convergence check at the spots: queued
`move2.conv_case`: the station model (both plates, supports, tie, mesh) loaded by sample 83's and sample 107's two
pins as linear flat 3 mm patches, the two spot balls at h 0.5 and at h 0.25; `python docs/fe/fe_move/move2.py conv`
writes the peak u per spot ball at both densities and the pointwise max |du| (fine solve interpolated onto the coarse
solve's plate surface nodes) to `move2.json` `convergence`.

## Export (done, kept out of git, see Decision 2)
`python -m tools.fe export-all` with the manifest on 051d2348 / `moving_midplate_v4`: `2 exported, 88 skipped`.
- Self-check 1: decoded vs all 387 station tensors `0.003339` (comp) / `0.003378` (vm) MPa/N <= 2 eps `0.008518`: pass.
- Self-check 2: decoded at MID-BR's reference pins `117.295` vs `116.957 MPa` (+0.289 %, limit 2 %): pass.
- Mirrored plate shares the same `mv_05d340289e8b.*` names (both field JSONs list the same files).
- Axis: `n_rows 124,528`, `n_rows_lite 31,374`, `max_windows 14` (viewer bound `FE_MV_WMAX = 16`), `50,950` vertices,
  `12,718` lite.
- Sizes (`measured`): coarse `41.58 MB`, **fine `63.76 MB`**, row `0.20 MB`; total `105.54 MB`. Lite prefix: coarse
  `8 * 2 * 51 * 12718 = 10.38 MB`, fine `8 * 2 * 32 * 31374 = 16.06 MB`, row `0.05 MB`: `26.49 MB` = **25.1 %** of full.
- The fine file is over the 50 MB per-file rule. main's current v3 fine file (`mv_fdfa5049da59.fine.rgba16f`, FE-EXPORT)
  is already `55.35 MB`. Smaller chunks do not fix it (`measured` on the v4 stations: w_chunk 24 -> 57.31 MB with
  max_windows 17, w_chunk 16 -> 55.92 MB with 26 windows, both over the viewer's 16).
- The second export-all run was not repeated after moving the files out (repeat it when they go back in).

## Decisions
1. **Refine 0be9d's mesh (FE-EXPORT's current field), not a1c13's, and run the truth frames on the station model's
   own supports** (both final-CAD plates, front screws tied, front rings held in y, rear holes held). Alternatives:
   refine a1c13 (no longer the twin's field: the work would not reach the twin); keep FE-MOVE's plate-alone truth model
   (would compare two different support models, so far-field differences would not be mesh error). Why: the check
   must judge the field the twin shows.
2. **The re-exported field is not committed yet.** Its fine texture is 63.76 MB, over DESIGN_LOCK's 50 MB file rule
   (main's v3 is already 55.35 MB). The files are in `scratch/move2/export_051d/` (same relative paths), the manifest
   and test edits in `scratch/move2/reexport_tests_manifest.patch`; `data/fe_fields` and `tests/` are back at main's
   state, so the branch stays consistent. Alternatives: commit it (permanent 64 MB blob in history against a stated
   rule); change the encoder's chunking (measured above: no size under 50 MB within the viewer's 16 windows). Splitting
   the fine texture into two files (exporter, backend loader and `fe_stress.js`) is the real fix and is outside this task.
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

## Next steps
Solves queued on Winder at 00:03 as tools/fe background jobs (a detached process each; `fe.solve(case)` on the same
case returns "running" while one is alive, then the cached result: never relaunch):
- truth frames (`move2.truth_case`, `femove2_ss3_*`): 38 `759d4a49defdd18c`, 83 `5f233d35b5c3e45e` (re-sent 00:12 after a
  runner heartbeat lapse), 107 `68038fd46aa29003` (done, checked: pass)
- convergence (`move2.conv_case`): 83 h0.5 `863fa7575701d3ec`, 83 h0.25 `252ae001657c1126`, 107 h0.5 `64144b3f29f8e10b`,
  107 h0.25 `ba3832bf3aafe1ec`
- Status: `cat C:/PX2work/fe_cache/<key>/progress.json`. A first truth frame took 883 s and 9 GB on Winder.
Then:
1. Put the export back: copy `scratch/move2/export_051d/data/...` over `data/...` and `git apply
   scratch/move2/reexport_tests_manifest.patch` (or edit the manifest as in the patch and run `python -m tools.fe
   export-all`: cached stations, about 1 min). Run export-all a second time: it must write nothing.
2. `python docs/fe/fe_move/move2.py check` (reads the three truth frames by key, the field from data/fe_fields; or
   `check scratch/move2/export_051d/data/fe_fields` before the files go back; frame 107 is done, 38 and 83 rewrite the
   table in `move2.json` `slow_slide`) and
   `python docs/fe/fe_move/move2.py conv`; fill the two tables above.
3. Pass: remove `accuracy` from `data/fe_fields/manifest.d/FE-MOVE.json`, keeping FE-EXPORT's not-converged groove-edge
   wording only if the coordinator wants it elsewhere. Fail: update the note's numbers and stop with needs_human.
4. The 50 MB question (Decision 2) has to be settled before the field is committed: split the fine file, or Gabriel's
   OK for one file over 50 MB.
