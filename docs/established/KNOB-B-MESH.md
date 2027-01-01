# KNOB-B-MESH: established (audit round 1 passed, 2027-01-01)

- Knob B's thread, play 0.02, 4 N.m, ringing counted: u 0.71 in 25 000 shots (largest knob), 0.57 in a 5050 N dry fire, read at 0.13 / 0.41 mm because the raw peak never settles (simulated, lengths assumed; docs/dryfire/knob_mesh/judge.json)
- Upper edge of the bar's knob hole, 5050 N dry fire: 263 MPa, u 0.57, settled from 0.3 to 0.0375 mm (simulated; docs/dryfire/knob_mesh/edge.json)
- Ringing in an ordinary shot raises the swing by 1.16 at the knob's first thread, 1.35 at its last, 1.24 at the hole's upper edge, 1.36 at the screw's seat (simulated, 30 shots, worst case; docs/dryfire/knob_mesh/ringfactor.json)

## Superseded: do not use any more

- Hole's upper edge 357 MPa, u 0.78 in a dry fire (one node of a coarse contact mesh; the Effort row still carries it on the safe side)
- Knob screw fatigue u 0.36 (highest node of the glued core): 0.12 on nominal stress
- Bar's knob hole fatigue u 0.52 without ringing: 0.58 with it
