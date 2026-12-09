# FE-RISER-MAT: established (audit round 1 passed, 2026-12-09)

- Riser bodies (RiserLeft#1, RiserRight#1) quoted at 7075-T6 Sy 503 MPa; dry-fire slot end 344.7 MPa, u 0.685, margin 1.46 (simulated); docs/fe/riser/results.json, docs/handoffs/FE-RISER-MAT.md
- Stiffness effect of riser bodies E 68.9->71.7 GPa: riser-body stresses change 0 to +4.1 % (assumed bound, series load path at the slot end); worst-case slot end 358.7 MPa, margin 1.40; docs/handoffs/FE-RISER-MAT.md
- No riser-body quoted spot exceeds its allowable; u<1 holds for every quoted FE-RISER solve (exemption removed); tests/test_fe_riser.py

## Superseded: do not use any more

- FE-RISER: RiserLeft dry-fire slot end margin 0.80 on 6061-T6 (fails yield) -> margin 1.46 on 7075-T6 (passes)
- FE-RISER decision 24 / FAILING_SPOT_KEYS exemption (39b2262dad764fcf) -> removed
- Riser-body allowable 276 MPa (6061-T6) in FE-RISER manifest entries and results -> 503 MPa (7075-T6)
