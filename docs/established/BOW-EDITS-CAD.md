# BOW-EDITS-CAD: established (audit round 1 passed, 2026-12-28)

- Lever arm to trigger at the rear stop: 2.49 / 1.94 / 1.27 mm (toe / front / nose), simulated, read from the saved CAD: python -m tools.trigger_room, docs/handoffs/BOW-EDITS-CAD.md
- Lever hub R5.7 covers the stop bolt by at least 0.83 mm over the whole lever travel, simulated, read from the saved CAD: docs/cad/BOW-EDITS-CAD/swing.json
- Limb clamp as drawn, R0.5 at the axle hole's floor, dry fire 4750 N: 304 MPa von Mises on the round away from the axle's pressed patch, u 0.66 of 460, simulated, one density: docs/cad/BOW-EDITS-CAD/clamp_fe.json

## Superseded: do not use any more

- Hub over the stop bolt 0.85 mm (a sum, docs/handoffs/BODY-PINS.md) -> 0.83 mm read from the CAD
