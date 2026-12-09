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
   plus a groove-edge ball h 0.15 at the governing peak. Same metrics and limits as `study.run_slow_slide`.
