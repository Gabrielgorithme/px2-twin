# FE-TEST-1219: established (audit round 1 passed, 2026-12-19)

- MidPlate2 R3.5 window-corner fillet, latched 517 N mu 0.30: 108.99 MPa von Mises, converged -0.07 % (round-edged 12-17 plate STEP, c945a58dfd2db8b7), u 0.395 vs 6061-T6 Sy 276, simulated; docs/fe/handle/fe_handle_results.json solves.midplate2_latched_517_mu030_fillet_step
- On the twin's faceted MidPlate2 the fillet peak is a weak singularity (117.95/129.31/139.40 MPa at h 0.16/0.08/0.04 mm, simulated); it is masked as not_converged (centre (-225.6, 9.0, 13.4), r 2.3 mm) in data/fe_fields/manifest.d/FE-HANDLE.json
- MidPlate2 latched twin field = c9d8dfe195bfe6b2: governing twin peak 92.76 MPa u 0.336 at (-199.68, 7.74, 17.77), 196 matching points, max diff 0.02 %, simulated; data/fe_fields/SliderBody_MidPlate2/latched_517_mu030.json

## Superseded: do not use any more

- MidPlate2 latched field 39e2c89bbf349c6f (fillet peak 102.15 MPa in 1.6 mm elements, twin -6.44 %) -> c9d8dfe195bfe6b2 with the fillet masked, its value 108.99 MPa from the round-edged solve
- Session 2's label 'new rear bush hole' for the MidPlate2 peak spot -> the R3.5 window-corner fillet, unchanged since 12-07 (the rear bush hole is at (-222.897, 6.5), r 3.25 -> 3.0)
