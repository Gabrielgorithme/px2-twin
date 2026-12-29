# FEWER-SCREWS: established (audit round 1 passed, 2026-12-28)

- Front limb holder as in the CAD (2.5 mm 6061), contact, both cushions: 299 MPa medium (416 N per cushion), 440 MPa hardest (633 N), yield 276, simulated on assumed cushion stiffness: docs/fe/fewer_screws/front_results.json
- New front holder (middle 4.5, arms 2.7, 7075, two M4x10, cushion 9.8 tall), hardest cushion: 379 / 388 MPa at the hole edge at two densities, u 0.82 / 0.84, simulated: docs/fe/fewer_screws/front_results.json
- Middle arm's neck beside the rear pin, lever snapping back 2708 N (upper bound): 592 MPa with one tie screw, 591 with two, yield 460, simulated, one density, elastic: docs/fe/fewer_screws/midarm_results.json

## Superseded: do not use any more

- FE-RISER: FrontLimbHolder 154 MPa, margin 1.79 at 399 N per cushion (glued to the riser); in contact it is 299 MPa at 416 N
