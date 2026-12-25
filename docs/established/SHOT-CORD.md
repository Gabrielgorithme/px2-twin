# SHOT-CORD: established (audit round 1 passed, 2026-12-24)

- Shot load set for fatigue, 190 gr, limb E 37 GPa, cord EA 313 kN, per side: cable 1520 N, string 880 N, axle 2020 N, limb end 1720 N, simulated on assumed inputs, docs/ballistics/cord/loads.json
- Likely cord stiffness in a normal shot: EA 209 kN (170 to 250), assumed (estimated from sources, not measured on his cord), cable about 1250 N simulated, docs/ballistics/cord/loads.json
- Cam in his CAD (d13) at the new shot set: u 0.71 at 25 000 cycles, margin 1.41 against 1.3, simulated (scaled from existing solves), docs/ballistics/cord/parts.json

## Superseded: do not use any more

- Shot loads for fatigue 1376 / 627 / 1764 / 1489 N (cable / string / axle / limb end, EA 222.5 kN, tied cam)
- Cam (d13) shot fatigue u 0.50 at cable 1376 N
- Knob screw M6x20 shot fatigue u 0.88 (hand upper bound at 1376 N), now 0.97
