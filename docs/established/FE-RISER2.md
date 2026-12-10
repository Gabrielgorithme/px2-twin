# FE-RISER2: established (audit round 1 passed, 2026-12-10)

- Whole fused riser dry fire peak 346.7 MPa at the window end nearest the body seat, +0.4 % two-density, margin 1.45 at Sy 503 (simulated, docs/fe/riser/results.json key 508ec309ab445a78; docs/handoffs/FE-RISER2.md)
- RiserRight own solves vs mirrored RiserLeft: peaks -0.4 % latched (25.9 MPa), +0.3 % shot (31.1 MPa); vertex rule fails only at support-model spots (simulated, docs/fe/riser/right_vs_mirror.json)

## Superseded: do not use any more

- FE-RISER submodel slot-end 344.7 MPa as the governing dry-fire number -> whole-riser converged 346.7 MPa (submodel agrees within 0.6 %)
- RiserRight latched/shot 'approximate' mirrored fields -> own solved fields 7c3070cfe0b150e9 / 4154930fc8d03446 in data/fe_fields/manifest.d/FE-RISER2.json
