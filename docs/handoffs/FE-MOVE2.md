# FE-MOVE2: finer station mesh at the front slot's rear end and the rear hole, re-solve, slow-slide check

**Status (continuation 3, 12-10 04:00): FAIL, needs_human.** On the option (b) field (b7aa265e / `moving_midplate_v5`)
frame 107 fails the 5 % governing-peak limit: **+7.49 %** at the CAD groove edge (limits unchanged, nothing retuned).
Frame 38 passes (far 0.0034, peak +3.55 %, solved 12-10 06:01); frame 83 is still queued on Winder (see Next steps). The accuracy tag in
`manifest.d/FE-MOVE.json` stays, its note rewritten to these numbers.

## Continuation 3: slow-slide check on b7aa265e (`move2.json` `slow_slide`, `simulated`)
`python docs/fe/fe_move/move2.py check` against the committed export `mv_cd76ecc1af68.*`. Limits unchanged: far field
max |du| <= 0.03; plate peak (far field) and bridge-window (governing) peak within 5 %.

| Sample | xF, xR (mm) | N1, N2 (N) | Far field max abs du (limit 0.03) | worst vertex (B, mm), live / contact | Far-field peak live vs contact (limit 5 %) | Bridge-window (governing) peak live vs contact (limit 5 %) | Front holes max du (lower / upper) | Spots max du: slot rear end / rear hole | Support reaction vs expected (N) | Truth key, nodes, Winder s |
|---|---|---|---|---|---|---|---|---|---|---|
| 38 | -35.1, -55.1 | 8.68, -3.21 | **0.0034 pass** | (2.36, 6.2, 10.72) groove edge, 0.0257 / 0.0223 | 0.0257 vs 0.0248 at the groove edge (2.36, 6.2, 10.76), **+3.55 % pass** | same point, **+3.55 % pass** | 0.0002 / 0.0004 | 0.0007 / 0.0004 | (1.19, -0.01, 2.74) vs (1.19, 0, 2.74) | 2b74af08, 221,719, 3,459 |
| 83 | -109.9, -129.9 | 135.37, 11.64 | not solved (queued) | | | | | | | dd773fbd7626445a |
| 107 | -160.7, -180.7 | 356.09, -111.09 | **0.0113 pass** (051d2348: 0.0096) | (2.27, 6.2, 10.69) groove edge, 0.0538 / 0.0425 | 0.1456 vs 0.1406 at (-173.3, 7.1, 14.9), **+3.59 % pass** | 0.0575 vs 0.0535 at the groove edge, **+7.49 % FAIL** (051d2348: +0.49 %) | 0.0012 / 0.0006 | 0.0356 (inside the rear contact zone) / 0.0086 | (43.07, -5.83, 122.50) vs (46.72, 0, 122.50) | 26914db5, 220,945, 2,049 |

Margins (frame 38): far field 89 % under its limit; both peaks 29 % under (3.55 vs 5 %), the worst point again the
groove-edge corner. Margins (frame 107): far field 62 % under its limit; far-field peak 28 % under; **governing peak 50 % over** (7.49 vs
5 %). The front screw hole edges that failed frame 83 on 051d2348 now read du <= 0.0012 in frame 107.

**What fails.** The governing peak sits on the groove-edge corner (2.27, 6.2, 10.69), the station study's own singular
point (85.7 / 109.8 / 121.3 MPa over three halvings, +9.4 % last). The truth mesh carries the same groove ball as the
station mesh (h 0.105 vs the station's pass C h 0.106 mm, same centre: `groove_ball()`), but gmsh does not mesh
twice alike (below), so the two fields sample that corner on different node sets; at a corner that moves 9 % per
halving, 7.5 % between two meshes of the same nominal size is the expected scatter. At frame 107 the value there is
small (u 0.054 to 0.058, under half the far-field peak of 0.146). It is still a fail under the frozen check.

**Queue finding.** tools/fe's client waits `timeout_s + 120 s` from submission, queue time included. At 5,400 s,
frame 107's client got its answer with one minute left; frame 83's timed out at 03:53, one minute after Winder started
it (that solve runs on with nobody reading it, to about 04:30); frame 38 was solved from an earlier submission whose
client was gone. An orphan's `.frd` cannot be read back safely: `move2.py finish <slot>` (added) rebuilds the result
only when the re-meshed `.inp` is byte-identical to the solved one, and for frame 38 it is not (18,468,517 vs
18,437,597 bytes: gmsh with several threads is not repeatable), so it refused and wrote nothing. `move2.py bg` now
uses 7,200 s (the runner's cap).

## Continuation 6: two-density check at the front screw holes (`move2.json` `convergence_front_holes_first`, `simulated`)
The planned pair (FRONT_BALLS at h 0.25 vs h 0.125) cannot be solved: sample 83's h 0.125 solve `be26a6588f043041`
(308,028 nodes) **failed on Winder** at 06:05 after 221 s, `*ERROR in u_realloc: error allocating memory` while
CalculiX built the matrix structure (exit 16, `.frd` empty). It is deterministic, so it was not re-queued, and
sample 107's pair was not queued (its h 0.125 partner is the same size). The available pair, from cached solves only
(`python docs/fe/fe_move/move2.py convf_first`, Decision 17): coarse = the first run's `conv_83_h0.5` `863fa757`
(front holes only MID-BR's h 0.4 balls at y 5.5, so the hole-edge rings at the plate's h; 174,626 nodes), fine =
`convf_83_fh0.25` `f69554c6` (the station and truth meshes' h 0.25 face balls; 198,425 nodes). Same pins (sample 83 as
flat 3 mm patches), u = vm / 455, plate surface within 2.0 mm of each hole axis.

| Sample | Front hole (x, z) | peak u coarse, at | peak u fh 0.25 (own nodes), at | change | max pointwise du | max du off the edge rings (> 0.3 mm from face and wall) |
|---|---|---|---|---|---|---|
| 83 | (9.5, 0.97) lower | 0.0403 at (8.12, 3.5, 1.79) | 0.0157 at (11.0, 7.5, 0.43) | coarse +158 % | 0.0284 | **0.0025** |
| 83 | (10.28, 18) upper | 0.0404 at (9.68, 7.5, 19.46) | 0.0221 at (9.68, 7.5, 19.46) | coarse +83 % | 0.0183 | **0.0019** |
| 107 | both | pending: `convf_107_fh0.25` `3e0a62ccc89320c8` not solved | | | | |

Away from the hole-edge rings the two densities agree to du <= 0.0025 (u = 1 is the allowable), so the h 0.25 field is
converged there. On the rings themselves (the hold and tie corner, singular) the coarse mesh reads 1.8 to 2.6 times
higher, and its lower-hole peak sits where 051d2348's frame-83 far-field fail sat ((8.06, 3.5, 1.68)): that fail was
the coarse mesh at a singular corner. The ring values are small (u <= 0.04) and mesh-dependent by nature; no third
density was possible to bound them (out of memory at h 0.125).

## Continuation 2: option (b), front screw holes refined (`move2.py` `FRONT_BALLS`, all `simulated` unless marked)
- **Where the fail sat.** Frame 83's two far vertices over 0.03 lie on the front lower screw hole's wall where it meets
  the plate face y 3.5. MID-BR's h 0.4 front-hole balls (r 2.0, centred at y 5.5) end 2.53 mm from that edge ring, so
  the ring was meshed at the plate's h. `FRONT_BALLS`: one r 2.0 ball on each front hole axis at each mid-plate face
  (y 3.5 and 7.5), h `0.25`, in the station mesh and in the truth mesh alike (Decision 8).
- **Station study** `b7aa265e1bdf282f` (`move2.station_case()`, checkpoint slot `stations_fh`): 3 passes, `207,366`
  nodes (051d2348: 183,002), Winder 626 s, 9.4 GB on Winder. Pass A's peak sits on the same groove-edge point as
  051d2348's (so the truth frames keep the same groove ball, `move2.groove_ball()` checks it). Governing peak at the
  groove edge `121.27 MPa` (051d2348: 116.96, +3.7 %), still not converged: 85.7 / 109.8 / 121.3 MPa over three
  halvings (+9.4 % last), the singular corner FE-EXPORT already flags; the mesh change 12 mm away moves the sampled
  value there, not the physics.
- **Stations** `moving_midplate_v5` (`stations_midplate.py --move2`): `58,838` surface vertices (`14,690` lite);
  the tie to OutPlateV2 now applied by the Woodbury identity (Decision 9): factorised in `30 s` at `3.57 GB` RSS
  (`measured`; v4: 169 s, 4.9 GB); reference pick load vs CalculiX's own solution of b7aa265e in the bridge window
  `121.348` vs `121.266 MPa`, **+0.07 %** (guard 2 %; p95 node difference 0.07 %; v4 +0.96 %).
- **Export** (`python -m tools.fe export-all`): `2 exported, 88 skipped`; second run `0 exported, 90 skipped`
  (writes nothing). Shared moving files `mv_cd76ecc1af68.*` (mirrored plate: same names and URLs, test_fe_move).
  Self-check 1: decoded vs all 387 station tensors `0.003466` (comp) / `0.003537` (vm) MPa/N <= 2 eps `0.008518`:
  pass. Self-check 2: decoded at MID-BR's reference pins `121.351` vs `121.266 MPa` (+0.070 %, limit 2 %): pass.
  Twin field check: governing peak 121.27 MPa twin vs FE (+0.0 %), 171 coinciding points, worst **0.08 %** (limit 5 %;
  was 34.74 % before Decision 10). Axis: `n_rows 20,824` (v4: 124,528), `max_windows 5` (v4: 14), `58,838`
  vertices, `14,690` lite. Files (`measured`): coarse `48.01 MB`, fine `10.66 MB` (one file: under the 45 MB split
  threshold), row `0.24 MB`, all under the 50 MB limit (coarse by 4 %). Lite prefix `14.76 MB` = **25.1 %** of full.
  The fine rows hold each vertex's influence-line residual above eps; the dense-penalty solve's ~1 % noise put most
  vertices above it, the Woodbury solve is smooth (Decision 9), hence 6x fewer rows. GPU-MOVE's check data
  regenerated (`python -m px2_twin.twin.checks.fe_move_check_data`). v4's files `mv_05d340289e8b.*` and its display
  meshes stay in place, unreferenced (never delete). Pinned identities follow the study (Decision 5): fe_key
  b7aa265e / `moving_midplate_v5`, governing peak 121.27 MPa / u 0.2665, display mesh 58,838 / 117,728 full, 14,690 /
  29,432 lite.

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

## First run: slow-slide check on 051d2348 (`move2.json` `slow_slide` until the refined frames replace it, all `simulated`)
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

## First run: two-density convergence at the two spots (`move2.json` `convergence`, `simulated`)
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

## First run: export on 051d2348 (superseded by the b7aa265e export above)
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
8. **Front-hole refinement as four r 2.0 face balls, not two r 3.0 balls through the thickness** (continuation 2). The
   first try (r 3.0 at y 5.5, h 0.25) gave pass A `250,809` nodes, which would have taken the local station
   factorisation to an estimated 8 to 10 GB on a 16 GB PC shared with three agents; it was stopped after pass A (its
   Winder pass ran to the end, unused). The face balls cover the hole-edge rings where the fail sat (ring r 1.55, ball
   r 2.0) at a quarter of the volume: 207,366 nodes. Same balls in the truth mesh, so both fields see the same
   discretisation of that singular corner. Alternatives: refine only the lower hole (the upper hole is the same
   detail under the same tie; it costs little); h 0.2 (more nodes for a corner that does not converge anyway).
9. **The tie penalty is applied by the Woodbury identity** (`stations_midplate.LowRankTieSolver`). Each tie term
   alpha c c^T is rank one; adding it to K made a dense block over both rings that filled the PARDISO factor. With
   the finer rings the run ran this PC out of commit twice (a watchdog stopped it at 0.3 and 1.45 GB free).
   Factorising K alone and correcting with the four rank-one terms is exact for the same penalty: reference vs
   CalculiX +0.07 % (the dense form gave -0.58 / -1.34 / +0.96 % on earlier meshes, FE-EXPORT's "1 % solver
   noise"), 30 s and 3.6 GB instead of 169 s and 4.9 GB. Alternatives: run the old form when the PC is quiet
   (8+ GB); a coarser tie ring (changes the support model).
10. **Exporter check 2 reads the mapped values before the peak projection** (`tools/fe/twin.py`). The 34.74 % outlier
   of `test_fe_field_demo_export` was not a mapping error. With `peak_to_nearest_vertex: "fe_node"` (FE-COCK) the
   exporter raises the twin vertex nearest the FE peak, which in that mode is an FE node, to the FE peak (86.8 ->
   116.96 MPa on 051d2348's groove edge, `peak_vertex_lifted_from_MPa`), and check 2 then compared that lifted value
   with the same node's own 86.8: +34.7 % by construction. Without the lift the worst coinciding point reads 0.08 %
   (`measured` on the committed field). Check 2 now compares the interpolated values as mapped (its purpose: do
   twin vertices on FE nodes carry the FE nodal values); the lift stays recorded in the check and is tested by check
   1. The 5 % limit and the test are unchanged. Alternatives: drop `fe_node` for this field (the twin would show a
   peak 26 % under the FE's); exclude the lifted vertex from check 2 (same effect, one point fewer).
11. **The browser self-check is not changed** (continuation 2, measured on this PC with other agents running). Run
   alone it fails only `moving.hot_spot_ok`, which is red on main too (FIX-FETEX, awaiting Gabriel; not touched); it did
   not time out: the check page ended 617 s after navigation (`res.phase_s`): viewer ready 31, FE off 19, FE switch-on
   and compile 119, probes and upload sweep 48, sections 4 to 8b 82, 8c to 8e (sample-step ratio and the next two
   checks) 122, 8f to 9 13, section 9 (GPU-MOVE's moving checks, added 12-09 14:14 after the wait was set to 600 s)
   183. Frame time with FE off was 1.25 s at 1576 x 908 (FE-COCK, idle: ~0.65 s per step even at 320 x 200). The
   field this branch exports is 14 % larger than main's (50,950 vs 44,650 vertices) and v5 adds 15 % more; that is a
   few percent of the 617 s. The cost is section 9 plus a loaded PC, not this branch: the earlier timeout was the
   25-min multi-test run. Not fixed here (it is GPU-MOVE's section and FIX-FETEX's test); see Next steps.

12. **Frame 107's +7.49 % governing-peak fail is reported as is, and the task stops before frames 38 and 83**
   (continuation 3). One frame over a limit already decides the check; the frozen acceptance says stop with the
   table. Not done: comparing the groove corner on a narrower window, a coarser corner sample, or re-meshing until the
   number lands under 5 % (each would be a retune). `move2.py finish` only accepts a byte-identical `.inp`, so no
   result can come from a different mesh than the one solved. Frame 83 stays queued so the table can be completed.

13. **Option (a), by the coordinator for Gabriel (12-10 04:05, DESIGN_LOCK section 0).** The refined field v5
   (b7aa265e / `moving_midplate_v5`, front screw-hole edges now pass) stays in the twin with its `approximate` label
   and the check's numbers in its note; no check change, no CAD change. Option (b), a small fillet on the groove-edge
   corner where frame 107's +7.49 % sits, is recorded for Gabriel's next mid-plate CAD pass. Frames 83 and 38 are
   finished on this mesh if Winder solves them by 08:30, else reported as pending.
14. **`move2.py bg` gives the client a 14,400 s wait** (continuation 4). tools/fe's client waits `timeout_s + 120 s`
   from submission, queue included, and the runner clamps every solve to 7,200 s (`run2/coord/winder_runner.py`),
   so a 7,200 s client behind two 35 to 55 min frames would be orphaned again, and an orphan cannot be read back
   (gmsh re-meshes differently, `finish` refuses). The longer wait changes nothing on Winder. Alternative: queue only
   when the queue is empty (would need someone at the PC).
15. **The two related test failures** (Gabriel: fix them or show they are the known main-red one). The demo-export
   outlier is fixed by Decision 10: `tools/fe/test_fe.py::test_fe_field_demo_export` passes on this branch (1 passed,
   1.9 s, 12-10 04:06). The browser self-check is `px2_twin/web/3d/test_fe_tex.py`, whose only failing check run
   alone is `moving.hot_spot_ok` (Decision 11): that file is listed in `run2_state/MAIN_RED.md` (12-10 03:30) as red
   on main on its own, and FIX-FETEX is queued for it. Not changed here.

16. **`move2.py finish` reads the mesh back from the solved `.inp` instead of re-meshing** (continuation 4). A re-mesh
   never reproduced the solved mesh (gmsh with several threads), so an orphaned solve was lost. Now
   `mesh_from_inp` parses nodes and C3D10 elements per body from the `.inp`, tools/fe's own `write_inp` rewrites it,
   and the finish runs only if: (1) the `.inp` predates the logged `solve start` of the very request whose
   `solve done` it uses; (2) the rewrite is identical line for line except `*CLOAD` values (same node and DOF),
   each within `1e-5 N`. Round trip on frame 107's solved `.inp` (`measured`): 220,945 nodes, 126,508 elements,
   everything identical except 2,422 bearing-load components, max difference `2.65e-6 N` (loads recomputed from
   `%.9g` coordinates; pin load 356 N). Guard (1) refuses frame 83's 03:52 orphan (its `.inp` was re-meshed at 03:56).
   The solved `.inp` is kept as `<job>.inp.solved` and restored afterwards. Alternative: keep byte identity (then no
   orphan can ever be read, and the queue lost frame 83 three times tonight).

17. **Front-hole convergence from the cached pair (first-run h 0.5 mesh vs fh 0.25), not a re-queued h 0.125**
   (continuation 6). The h 0.125 solve failed on Winder with an allocation error at 308,028 nodes; it would fail
   again, and the 107 h 0.125 case is the same size. `move2.py convf_first` compares two solves already cached (no
   Winder time): it shows the h 0.25 field converged off the singular edge rings (du <= 0.0025) and the old mesh
   over-reading the rings. Alternatives: an h 0.18 partner (new solves, past this session's window); CalculiX with
   the out-of-core or iterative solver (a tools/fe change outside this task).
18. **Hand in with frame 83 and sample 107's front-hole pair as pending if not solved** (coordinator 06:12, DESIGN_LOCK
   section 0). The field keeps its `approximate` label (option (a), Decision 13), so the remaining Winder solves only
   add numbers to the accuracy note. Queued requests were left as they were.

## Next steps
Option (a) is applied (Decision 13). Done in continuation 5 (12-10 06:05): frame 38 solved on Winder (3,481 s,
client read it) and checked, row filled above, `move2.json` `slow_slide` and the `FE-MOVE.json` accuracy note updated.
Left: frame 83 and the front-hole convergence pairs, by 08:30 (Winder is ours until 10:00). Winder queue at 06:05, in
the runner's order (request file names in `C:/PX2work/fe_cache/_winder_queue`):
1. Convergence sample 83 h 0.125, `be26a6588f043041` (308,028 nodes), solving since 06:01; client PID 19448 waits to
   about 08:07.
2. A riser job from another task (about 5 min).
3. Convergence sample 83 h 0.25, `f69554c6311862dc`, client PID 21472 (queued 05:08, waits to about 09:08).
4. Frame 83, `dd773fbd7626445a`, client PID 20760 (queued 05:08, waits to about 09:08). Its last solve took 4,002 s,
   so expect it near 09:00, after the 08:30 cut-off: report it as pending if so.
If a client dies after Winder has started its solve, do not re-queue: wait for the runner's `solve done` line in
`C:/PX2work/run2_state/winder_runner.log`, then `python docs/fe/fe_move/move2.py finish <slot>` (slots `truth4_83`,
`convf_83_fh0.25`, `convf_83_fh0.125`). If its request never started (gone from `_winder_queue` with no `solve start`
line), re-queue it with `move2.py bg truth <slot>` or `move2.py bg convf <slot>`.
When frame 83 is cached: `python docs/fe/fe_move/move2.py check` (about 3 min; fills `slow_slide`), fill its row, and
update the `accuracy` note (it stays `approximate`: frame 107 fails). When 83's pair is cached: queue sample 107's pair
(`3e0a62ccc89320c8`, `bc43e144a6c01550`) with `move2.py bg convf convf_107_fh0.25 convf_107_fh0.125`, then
`move2.py convf`. Anything not solved by 08:30 is reported as pending. Tests: `tests/test_line_endings.py
tests/test_fe_move.py`.
