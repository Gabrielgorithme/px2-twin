# CAD-C: established (audit round 1 passed, 2026-12-03)

- Ø5 rear pin on STR-03's pick: 243 MPa worst while cocking (E40, mu 0.3, loose bound) vs 500; end caps at 150 N hand 370 MPa on the mid 4.3x0 sliders vs 563 MPa on the outer 2x2, so the rear stop must stay on the mid sliders; simulated; docs/handoffs/CAD-C.md §1, docs/cad/CAD-C/pin_check.py
- As-built rear-pin geometry: slot 6.2 (rear extremity B -187.0697 mid plates / -187.3697 out plates), carriage boss R4.75 wall 2.25 mm, midarm eye R4.75 wall 2.20 mm, least slot wall 2.43 mm (MidPlateV2 rear end); from CAD; data/cad_snapshots/2026-12-03_CAD-C_carriage_pin.json
- SliderBody_MidPlate2's front face is 4.636 mm from the rear pin at the rear stop; it now carries an R5.25 relief (0.5 mm clearance to the boss, 3.55 mm to the nut pivot bore); from CAD; docs/cad/CAD-C.md

## Superseded: do not use any more

- STR-03 §6 'Ø5 scaled from TRIG-22 ≈ 293 MPa' -> 243 MPa computed on the pick (simulated, end-cap case 370 MPa added)
- TRIG-22 'the boss sweeps an empty slab y 8.1..10.0' -> SliderBody_MidPlate2 fills it behind B -187; relief R5.25 cut
- TRIG-22 'MidPlateV2 front-end wall about 3.3' -> front-cap walls >= 2.90 mm, governed by the bottom edge (from CAD)
