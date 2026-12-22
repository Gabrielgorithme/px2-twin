# DRYFIRE-EA-LOAD: established (audit round 1 passed, 2026-12-21)

- Dry fire on today's p2_sized (limb E 37, knob (b)), true peak cable Ts 3005 / 3245 / 3481 / 7381 N and string half Tp 1470 / 1584 / 1712 / 3542 N at EA 222.5 / 272 / 312.8 / 1200 kN (simulated; docs/dryfire/ea_load/ea_load.json)
- HMPE stiffening factor from a 1e-3 1/s test to the dry fire's 8-25 1/s: 1.15, band 1.04-1.25 (assumed, sourced from SK75 / SK76 fibre and yarn tests; docs/dryfire/ea_load/SOURCES.md)
- TENSIONER-RESOLVE's dry-fire crossing loads 1466.3 / 1661.3 N (EA 222.5 / 272) are at limb E 35, the p2_sized preset; at E 37 they are 1497 / 1697 N (simulated; docs/dryfire/ea_load/ea_load.json)

## Superseded: do not use any more

- TENSIONER-RESOLVE scaled true-peak Ts 2798 / 3117 N at EA 222.5 / 272 -> 3005 / 3245 N (E 37), 2906 / 3137 N (E 35)
- DRY-LOADS true peak at EA 222.5 (b, E35) Tp 1390 / Ts 2749 / axle 3589 N, on the rigid-clamp limb -> 1418 / 2906 / 3802 N on today's build
- STRING_EA_2026-12-10 shot-rate stiffening '+0 to +15 %, no source' -> factor 1.15, band 1.04-1.25
