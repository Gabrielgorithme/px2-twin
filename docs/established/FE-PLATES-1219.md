# FE-PLATES-1219: established (audit round 1 passed, 2026-12-20)

- OutPlateV2 cocking-cycle peak 262.3 MPa is u 0.709 at 7075-T6 fatigue 369.8 MPa (simulated; docs/handoffs/FE-PLATES-1219.md)
- Slider plates with pin D moved on px2_2026-12-20: OutPlateV2 rear stop 114.85 MPa (u 0.311), MidPlate2 latched 90.85 MPa (u 0.246) at 369.8 MPa (simulated; data/fe_fields/manifest.d/FE-PLATES-1219.json, docs/handoffs/FE-PLATES-1219.md)
- BackerBar7075 3D FE 688.5 MPa vs 460, u 1.50 (simulated, key b4c8b03f2e2e6e25), part superseded by BackerFlatHSS2x4 (docs/fe/plates1219/backer.json)

## Superseded: do not use any more

- OutPlateV2 cycle peak u 0.950 against 6061-T6 276 MPa -> u 0.709 against 7075-T6 369.8 MPa (same 262.3 MPa)
- OutPlateV2 rear stop field aa3c84f4 (125.41 MPa) -> 24b75513 (114.85 MPa); MidPlate2 latched c9d8dfe1 (92.76) -> 55f96d3e (90.85)
- BackerBar7075 hand u 0.84 -> simulated u 1.50 (part replaced)
