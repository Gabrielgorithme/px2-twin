# PLATE-R075-CHECK: established (audit round 1 passed, 2026-12-21)

- PlateSliderV3_M and PlateSliderV3 rated window corner = lane-face-to-head-wall chain, CAD radius 0, edges 0.69 / 2.88 / 3.93 mm, head 4.2 mm: requires the r 0.75 corner-radius end mill (measured from CAD, docs/mfg/PLATE-R075-CHECK_corners.json, docs/mfg/MACHINING_NOTES.md)
- PlateSliderV3_M window corner with r 0.75 at the 12-21 7075 values: fatigue u 0.951 (321.6 / 338 MPa, E37), yield u 0.699; r 0.5 u 1.09 (simulated, docs/handoffs/PLATE-R075-CHECK.md)

## Superseded: do not use any more

- PlateSliderV3_M window corner r 0.75 fatigue margin 1.12 (u 0.896) against 358.9 MPa -> u 0.951 against 338 MPa (ledger #24)
