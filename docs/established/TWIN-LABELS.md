# TWIN-LABELS: established (audit round 1 passed, 2026-12-22)

- Release dowel with the block seated, 34.3 N on it at N_st 420.4 N (600 N string): bending 109 MPa, u 0.073 of 1500 MPa; shear 21.9 MPa, u 0.036 of 600 MPa; hand formulas and allowables assumed, dowel load simulated (one density, roller friction 0.05 assumed); px2_twin/effort/rows.json
- Cheek bearing on the release dowel with the block seated: 17.2 MPa, u 0.069 of 250 MPa at N_st 420.4 N; hand formula and allowable assumed, dowel load simulated (one density); px2_twin/effort/rows.json
- Play's hand gauge marks 120 N (requirement, LimitsSpec.hand_force_target); the hand model's cap stays 150 N (assumed); px2_twin/web/3d/toy/gauge.js

## Superseded: do not use any more

- release_dowel_bending u 0.89 at N_st 420.4 N (whole N_st on the dowel): now an inactive reference row
- trigger_cheek_bearing u 0.84 at N_st 420.4 N (whole N_st on the dowel): now an inactive reference row
- release_dowel_shear u 0.45 at N_st 420.4 N (whole N_st on the dowel): now an inactive reference row
