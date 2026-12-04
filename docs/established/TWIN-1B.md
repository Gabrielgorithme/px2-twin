# TWIN-1B: established (audit round 1 passed, 2026-12-04)

- p2_pick (drawn design) has no FAIL: 48 PASS / 5 WARN; Ø5 rear pin 189.7 MPa loose / 85.2 stiff cocking, 341.4 MPa end caps on the mid sliders at 150 N (E35, mu 0.2), simulated; docs/handoffs/TWIN-1B.md
- Stowed lever as drawn clears SliderBody_MidPlateV2 by 0.408 mm (least 2D gap, same y layer), from CAD; data/twin/builds/p2_pick_lever_profile.json
- Latch on the pick converged at 0.025 mm / 0.0625 deg: min push 35.83 deg, sear break 3.6821 deg, N_ns 533.7 N, simulated; docs/handoffs/TWIN-1B.md section 3

## Superseded: do not use any more

- TWIN-1 latch min push 32.93 deg (0.05 mm / 0.125 deg, one-step contact jump) -> 35.83 deg converged
- TWIN-1 rear_pin_bending_loose 844.2 MPa (Ø3) -> 189.7 MPa (Ø5 as drawn by CAD-C)
- 'cam mass 16.82 g used so far' -> the build and BAL-04 use the frozen cam's 19.17 g; cam D 17.34 g changes loads by <= 3.4 %
