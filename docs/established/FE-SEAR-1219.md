# FE-SEAR-1219: established (audit round 1 passed, 2026-12-20)

- Twin Sear L2_latched_600N_mu030_4140 on SEAR-CAD's 12-20 7075-T6 sear: 146.8 MPa peak, u 0.319 vs 460 MPa (simulated, converged -0.5 %, fe_key f059a61ad6cdfcdf), docs/fe/sear_1219/latched.json and data/fe_fields/manifest.d/FE-TRIG.json
- Unrounded sear layer steps are singular: axle-lug step 401 MPa at h 0.05 mm, +60 % per halving (simulated, not a design value); the R0.25 drawing-note round is required, docs/handoffs/FE-SEAR-1219.md

## Superseded: do not use any more

- FE-TRIG Sear field 469.2 MPa FE / 457.2 MPa twin vs 655 MPa (u 0.70, 4140 CAD-D2 sear, key 5a4516362bb60960) -> 146.8 MPa vs 460 MPa (u 0.319, key f059a61ad6cdfcdf)
