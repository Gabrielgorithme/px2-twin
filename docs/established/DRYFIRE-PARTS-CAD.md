# DRYFIRE-PARTS-CAD: established (audit round 2 passed, 2026-12-25)

- Drawn slim Tensioner, knob at his CAD's place (0.53 mm back from the slot's front end), 5050 N dry fire, cable pulling 9 N up: pocket corner 368-377 MPa, u 0.82 (simulated, arm alone scaled to two contact solves; 396 MPa, u 0.86, with 30 N down); docs/dryfire/parts/drawn_sub.json 'real pull'
- Same part, knob at the slot's front end: slot edge 362 / 360 MPa, u 0.79 (simulated, two densities), docs/dryfire/parts/drawn.json; pocket corner 344-353 MPa with 9 N up (simulated, scaled), drawn_sub.json 'real pull'
- Same part, knob at his CAD's place, screw clamped at 9.6 kN: the shoulder marks the slot's outer side wall in a 5050 N dry fire, 1.2 % plastic strain, about 1 mm3 (simulated, elastic-plastic with an assumed curve, one density); at 5.3 kN the screw slides 0.5 mm to the front end; docs/dryfire/parts/drawn.json tip_cad_tight_ep, tip_cad

## Superseded: do not use any more

- DRYFIRE-PARTS-SLIM's worst spot u 0.79 at 5050 N: it holds only with the knob at the slot's front end; at his CAD's place the pocket corner governs the arm at u 0.82, and the slot's side wall can take a mark
