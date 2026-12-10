# FE-WTAIL: established (audit round 1 passed, 2026-12-10)

- RiserRight dry-fire slot-end peak 347.3 MPa, u 0.690 / margin 1.45 at 7075-T6 Sy 503, own converged solve a5dae517d31dbcd2 (simulated, docs/fe/riser/results.json, docs/handoffs/FE-WTAIL.md)
- RiserRight own dry fire vs mirrored RiserLeft: peak +0.17 %, 0.064 mm apart, p95 vertex diff 0.88 % of peak; vertex rule fails only on 7 bonded-seat-edge vertices (simulated, docs/fe/riser/right_vs_mirror.json)
- Every RiserRight twin field (latched, shot, dry fire) is its own solve, none tagged approximate (simulated, data/fe_fields/manifest.d/FE-RISER2.json)

## Superseded: do not use any more

- RiserRight dry fire = RiserLeft 346.7 MPa mirrored, tagged approximate (FE-RISER2 decision 14) -> own solve 347.3 MPa, margin 1.45, a5dae517d31dbcd2
