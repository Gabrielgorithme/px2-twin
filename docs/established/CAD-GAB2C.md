# CAD-GAB2C: established (audit round 1 passed, 2026-12-05)

- Midarm (PlateMidarmV2 pair) clears the trigger group by >= 0.525 mm over trigger 0..20.51 deg and Safe 1.074 deg, minimum at the rear stop B x -183.52 with the trigger at rest; contact after 0.28 mm of carriage travel past the stop (simulated, CAD sweep): data/cad_snapshots/2026-12-05_CAD-GAB2C_midarm_strings.json
- Midarm shank with TriggerPocket: worst station 105.05 mm from the crank pin, max(1/A+e c/I) 0.3156 /mm2, 101.8 MPa at 645 N, u 0.20 vs 7075 Sy 503 (assumed model on simulated load): docs/cad/CAD-GAB2C.md
- The six *_ext string parts live in Assemblies/A. Strings.SLDASM (configs Load/Preload, fixed at identity; PX2 holds A. Strings-1 fixed at the origin), virtual strings removed (from CAD): docs/cad/CAD-STR/HOWTO.md

## Superseded: do not use any more

- TWIN-12 midarm shank 53.6 MPa at 645 N (worst station 110.9 mm) -> 101.8 MPa at 105.05 mm with the TriggerPocket (the twin's hand row still reads the pre-pocket outline)
- CAD-STR: string parts fixed at the PX2 top level with suppressed virtual strings -> parts in A. Strings, virtual strings removed
