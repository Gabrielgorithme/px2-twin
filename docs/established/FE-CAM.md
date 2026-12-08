# FE-CAM: established (audit round 2 passed, 2026-12-08)

- Cam H1 boss root at 154 gr E40(c) with R0.55 root fillet: 507.7 MPa, margin 0.99 (simulated, converged; docs/fe/cam/results.json smallest_fixes.candidates.fixA_154_E40_h1r055_fine, key df7a0c4efdddd135)
- R0.55/R0.2 H1 root ratio 0.70 -> 154 gr E35 H1 root ~368 MPa with p2_pick loads, margin 1.37 (simulated + linear scaling; results.json smallest_fixes.outcome_E40_c)
- No boss/fillet change keeping the cam functions survives DRY-PAST (b) EA300 dry fire: H1 root 1365 (baseline) / ~1508 MPa (fixB, single mesh) vs Sy 503 (simulated; results.json)

## Superseded: do not use any more

- R0.55 H1 root check 567.9 MPa (single mesh, h 0.07) -> 507.7 MPa converged at the true peak
- Handoff claim 'a fillet on the z=0 step is outside this task' -> it is an FE-only, function-keeping candidate (fixC), coded, not yet solved
