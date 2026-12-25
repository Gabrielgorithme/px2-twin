# DRYFIRE-PARTS: established (audit round 1 passed, 2026-12-25)

- Tensioner shape s9 at 5050 N cable load: worst u 0.79 (363 MPa of 460), knob 0.78, 12.9 shoulder screw 0.37 of 1080 MPa; simulated on assumed loads, two densities; docs/dryfire/parts/tens.json s9, s8, s7_fine
- Same shape with the 1.6 mm hole at 5350 N: worst u 0.84 (384 MPa) away from the hole; simulated, one density; docs/dryfire/parts/tens.json s8_5350
- Gap between the safety button and the arm above it: 3.9 mm today, 0.5 mm with s9; simulated (mesh distance); docs/dryfire/parts/README.md section 7

## Superseded: do not use any more

- Slot's lower rim 402 MPa, u 0.87 (shape s5) -> 363 MPa, u 0.79 (s9)
- Wing's front edge at the root 354 MPa, u 0.77 (s5, coarse mesh; 430 MPa and still climbing when refined) -> 363 MPa, u 0.79 (s9)
