# AS-SIZE-FE: established (audit round 1 passed, 2026-12-04)

- CableKnob 6061-T6 thin lip (0.76 mm, groove flank to countersink): 115 MPa per kN of cable (rope-wrap load; 146 cos-law) + 33 MPa per kN of M6 preload; 358 MPa at 154 gr E40 (c) with 8 kN preload, margin 0.77 (simulated, converged +3.2 %); docs/handoffs/AS-SIZE-FE.md section 2, docs/as_size_fe/report.json
- LimbClamp 7075-T6 wall 3.0 (CAD-B STEP): governing 347 MPa at the half-bore blind-end corner at 154 gr E40 (c), clamp 1985 N, margin 1.45 (1.11 with the load on half the width); plate root 177 MPa (simulated); docs/handoffs/AS-SIZE-FE.md section 2, docs/as_size_fe/report.json
- M6x16 countersunk 10.9 at the CableKnob: joint slips at any reachable preload, so tension + bending governs: margin 1.31 / 1.07 at 5 kN, 1.09 / 0.92 at 8 kN (arm 2.5 / 3.5 mm) at 154 gr E40 (c) (hand, assumed); docs/as_size_fe/hand_xcheck.json

## Superseded: do not use any more

- AS-SIZE CableKnob countersink bearing 67 MPa at 154 gr E35 (margin 4.12; 94 MPa / 2.94 at E40 (c)) -> 3D FE lip 226-358 MPa at 2-8 kN preload (margin 1.22-0.77, 6061)
- AS-SIZE M6 'clamped' shear row (98 MPa, margin 5.55 at E35) -> preload + bending once the joint slips: margin 1.07-1.31 at 5 kN, 0.92-1.09 at 8 kN
- AS-SIZE LimbClamp 99 MPa at 154 gr E35 (140 at E40 (c), margin 3.59) as the governing stress -> 3D FE 347 MPa at the half-bore blind-end corner (margin 1.45); the plate value itself is confirmed within 26 % (177)
