# FE-MOVE3: established (audit round 2 passed, 2026-12-14)

- Outer plate (SliderBody_OutPlateV2, 6061-T6) cycle peak at design case E37: 278.0 MPa, u 1.007 (bound share 0.5 N1, mu 0.2), front slot rear end, sample 94 latch/close; derived share u 0.571; simulated; docs/fe/fe_move/move3.json cycle_E37, docs/handoffs/FE-MOVE3.md
- Same at E40: 300.6 MPa, u 1.089, samples 92-96 exceed; derived share u 0.617; simulated; move3.json cycle_E40

## Superseded: do not use any more

- Outer plate cycle peak 263.0 MPa u 0.953 'pass' as the governing result -> it is the E35 twin-timeline value; the design case E37 gives u 1.007 (fails by 0.7 %)
