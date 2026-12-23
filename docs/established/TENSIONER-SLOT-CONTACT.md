# TENSIONER-SLOT-CONTACT: established (audit round 2 passed, 2026-12-22)

- Tensioner knob-slot edge at B(-187.7, 36.4, 17), contact model, knob clamp 4.17 kN (low end of BOW-PAPER's 5.0-5.6 N.m): 175 MPa at the 1349 N shot, u 0.52 on 338 MPa; 253 MPa, u 0.75 with a loose screw (simulated, one density; docs/tens_resolve/slot_contact/results.json low_shot, loose_h40)
- Same edge in the dry fire, clamp 4.17 kN, elastic: 493 MPa at 3005 N (u 1.07 on 460), 538 MPa at 3245 N (u 1.17, converged -0.1 %); clamp 5.83 kN: 459 / 506 MPa (u 1.00 / 1.10); yield from about 2840 N (low clamp) / 3010 N (high clamp), inter/extrapolated (simulated; results.json low_*, high_*)
- Same edge at 3481 N, elastic-plastic, clamp 4.17 kN: 2.1 mm3 yielded, 0.5 mm deep in a 4.4 mm wall, 0.21 % plastic strain, a local spot (simulated, one density, plastic curve assumed; results.json low_3481)

## Superseded: do not use any more

- Tensioner wing masked peak 109-110 MPa/kN (4.5 mm mask round the knob) -> slot edge from the contact model: 175 MPa at the shot, 164-166 MPa/kN in the dry fire at 4.17 kN of clamp
- Slot edge 517 MPa at 3117 N (linear model) -> 538 MPa at 3245 N (contact model, clamp 4.17 kN)
