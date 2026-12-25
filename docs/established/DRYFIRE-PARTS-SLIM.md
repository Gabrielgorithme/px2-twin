# DRYFIRE-PARTS-SLIM: established (audit round 1 passed, 2026-12-25)

- Slim Tensioner shape w13 at 5050 N cable load: worst u 0.79 (slot edge 362 / 361 MPa of 460), simulated on assumed loads, two densities; docs/dryfire/parts/tens.json w13, w13_fine
- Same shape at 5350 N: worst u 0.84 (slot edge 386 MPa), simulated, one density; docs/dryfire/parts/tens.json w13_5350
- Slim Tensioner w13: whole height 14.0 mm (read off the STEP) and 2.5 mm from the safety button to the arm (simulated, mesh distance); docs/dryfire/parts/README.md section 8

## Superseded: do not use any more

- Shape to draw: s9, 16.6 mm tall, u 0.79 -> w13, 14.0 mm tall, u 0.79
- Gap from safety button to arm 0.5 mm (s9) -> 2.5 mm (w13)
- Each cable 3.9 mm longer than today (s9, knob d 20) -> 2.4 mm (w13, knob d 18), hand geometry
