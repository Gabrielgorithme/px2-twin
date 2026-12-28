# BOLT-HINGE: established (audit round 1 passed, 2026-12-28)

- Bolt hold arm's hinge load in a dry fire: 52 N at most with the M2 screw, 71 N with an M3, worst of 266 runs (simulated on assumed inputs) - docs/fe/bolt_hinge/hinge.json
- Hinge screw M3 x 10: u 0.41 in 8.8, 0.59 in A2-70 stainless; M2 x 10: u 1.20 in 8.8 (hand on simulated load, 5.0 mm lever) - docs/fe/bolt_hinge/hinge.json
- Bracket ear with the M3 hinge: at most 104 MPa, u 0.54 of 193 MPa, 0.3 mm off the hinge hole and at the spring hole's rim, thread held both sides (simulated, one density at this load direction) - docs/fe/bolt_hinge/hold.json

## Superseded: do not use any more

- EAR-AND-NECK: an 8.8 M2 hinge screw bends at about 118 N -> 43 N (thread core, 5.0 mm lever)
- EAR-AND-NECK: spring hole's rim 466 MPa (u 2.42) with all 280 N on the hinge -> at most 104 MPa (u 0.54) at the real load
- DRYFIRE-HITS: hinge screw M2x10 worst 336 MPa, u 0.53 -> 769 MPa, u 1.20 in 8.8 (more runs, 5.0 instead of 3.5 mm lever)
