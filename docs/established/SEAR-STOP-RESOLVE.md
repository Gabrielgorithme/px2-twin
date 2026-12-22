# SEAR-STOP-RESOLVE: established (audit round 1 passed, 2026-12-22)

- Sear stop, 408 N shot, secant 200 MPa block, rounded Sear (adea466f): nose-arm corner 305 MPa, u 0.90 vs 338 MPa (simulated, +2.1 % from h 0.1 to 0.05, key ba172913a380944d); 600 N 402 MPa, u 0.87 (scaled by block force): docs/fe/sear_stop/stop.json
- Same case: roller-axle bore 290 MPa, u 0.86 (converged -0.3 %); nose-dowel bore edge 263 MPa, u 0.78 (converged +1.4 %), simulated, no fretting factor: docs/fe/sear_stop/stop.json
- Nose-arm corner R1.5 plus axle lugs R2.2 bring the stop case to u 0.74 (corner) and 0.82 (axle bore) at 408 N (simulated, one density, key 0fdb4149637a2dbc; not in the CAD): docs/fe/sear_stop/proposal.json

## Superseded: do not use any more

- SEAR-CAD s20 nose-dowel hole edge 292.4 / 385.5 MPa (408 / 600 N): model holes 2.79 deg off the outline -> 263 / 342 MPa
- SEAR-CAD s20 nose-arm corner 283 / 372.7 (375.6 fine) MPa, u 0.817 at 600 N -> 305 / 402 MPa, u 0.90 / 0.87
- Effort rows sear_stop_lug_408 / _600: 218.1, 292.4 / 287.0, 375.6 MPa -> 227.2, 305.0 / 299.3, 401.8 MPa
