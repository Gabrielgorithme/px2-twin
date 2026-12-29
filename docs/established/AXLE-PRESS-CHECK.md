# AXLE-PRESS-CHECK: established (audit round 1 passed, 2026-12-28)

- Solid clamp (closed_clamp.step, pocket opened 0.10), limb pressure, worst 1x1 mm mean, frictionless, LIMB-PRESS's solver: shot 48.5 MPa (u 0.63 of 77), dry fire 71.3 MPa (u 0.55 of 129), simulated, two densities, docs/axle_play/crosscheck_judged.json
- CalculiX on the same clamp, limb 37 GPa in every direction, friction 0.15, pressure from balanced nodal forces: shot 64.1 MPa, dry fire 104 MPa (LIMB-PRESS's solver 55.1 / 100.8), simulated, one density, worth about 10-20 %, docs/axle_play/contact_forces.json
- CalculiX's printed contact pressures on pocket.py's mesh add up to 1.6 (dry fire) to 2.7 (shot) times the force on the axle-side wall, so one scale factor does not correct their peak, simulated, docs/axle_play/contact_forces.json

## Superseded: do not use any more

- LIMB-PRESS: its solver 'within 7 %' of CalculiX on the one-piece clamp in the dry fire (scaled printed pressures) -> CalculiX from balanced forces 70.8 MPa against 96.9, 27 % lower
