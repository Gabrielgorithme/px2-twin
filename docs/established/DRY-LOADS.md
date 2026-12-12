# DRY-LOADS: established (audit round 2 passed, 2026-12-12)

- Dry fire on p2_sized (b, E35, EA 222.5 kN): true peak cable 2749 N / string half 1390 N / axle 3589 N against crossing 1457 / 677 N; normal 154 gr shot 1404 N is already the true peak (simulated; docs/handoffs/DRY-LOADS.md A.2-A.3, docs/dryfire/dry_loads.json)
- Largest round post a 3 mm shank allows at 0.2 mm/side: main string post R4.09, H1 cable boss R8.21, the groove having to cover all but 251-281 / 235-289 deg (from CAD + assumed cutter model; docs/dryfire/cutter_envelope_b.json)
- A stadium post stretched away from the pull keeps today's cutter clearance (main 0.29 mm, H1 0.40 mm) for any stretch to 12 mm; main section x1.25 at 3.2 mm, x2.11 at 5.7 mm (scaled; docs/dryfire/stadium_post_trial4.json)

## Superseded: do not use any more

- Round post limits R4.33 (main) / R9.15 (H1) with the groove on the eye's bearing arc only -> R4.09 / R8.21 (groove must cover the legs inside the flange)
- Main post margin 1.01 at R4.33 with the stop pair -> 0.86 at R4.09; 1.0 needs the stadium stretched 3.2 mm (scaled)
- 2 mm shank 'R5.33 on the eye's arc' -> R5.09 (main), R9.21 (H1)
