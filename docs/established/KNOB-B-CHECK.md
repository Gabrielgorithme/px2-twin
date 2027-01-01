# KNOB-B-CHECK: established (audit round 2 passed, 2027-01-01)

- Knob B screw: M6 x 10 ISO 10642, seat D13.6, flat tap hole 8.6 +-0.05 from the spigot's end: 0.13 mm of thread spare past the screw's end and 1.1 mm of metal under the top at worst. At the head end it takes only 2.0 mm without full thread (standard allows 3.0), so each bought screw needs the README's hand check (computed; docs/dryfire/knob_b/thread.json, README.md)
- Knob B in a 5050 N dry fire, worst knob size: u 0.80 at 0.02 mm of spigot play, 0.91 at 0.03 (misses 0.85), two meshes; over yield at 0.06 (508 MPa, smallest knob, one density) (simulated; docs/dryfire/knob_b/results.json)
- Low rear edge with ringing on B's own bar: u 0.88 at 2 % damping, two meshes, against 1.00 for today's bar in the same runs; 1.02 with frequencies 3 % higher (simulated; docs/dryfire/knob_b/ring.json)

## Superseded: do not use any more

- KNOB-LOOK: screw M6 x 12 in a D12.8 seat, replaced by M6 x 10 in a D13.6 seat
- KNOB-LOOK: low rear edge u 0.88 read on A's bar, now read on B's own bar (same value, two meshes)
