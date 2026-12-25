# STRING-SWING: established (audit round 1 passed, 2026-12-25)

- String peak at the cam post in one dry fire, bolt guide in its way: 3100 N per side (9 in 10 under it), band 2300 to 3460, typical 2800 N; simulated on assumed inputs, EA 313 kN; docs/dryfire/swing/load.json
- Bolt guide bending from the string's hits in a dry fire: 198 MPa typical, 282 MPa in 9 of 10, 437 MPa worst of 30 draws, against 276 MPa yield; simulated load, hand beam; docs/dryfire/swing/guide.json
- Cam axle in a dry fire: 1780 MPa at 4750 N, about 1000 dry fires (167 to 7300); the clamp solve's 2258 MPa is real bending of a clamp free to lean; estimate; docs/dryfire/count/others.json

## Superseded: do not use any more

- String dry-fire load 2630 N (DRYFIRE-SETTLE, first swing only) -> 3100 N
- String u 0.85 in a dry fire on 3091 N -> 1.00
- Cam string post neck u 1.40 in a dry fire -> 1.65 elastic, permanent strain 0.40 -> 0.50 %
