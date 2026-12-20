# CAM-FLOOR: established (audit round 1 passed, 2026-12-20)

- Gabriel's LeftCam (sha d5ce3f0b...6333d2) is FE-1212 trial 18: 6240.447 mm3, 238 faces (measured, CAD read-back on Winder; docs/handoffs/CAM-FLOOR.md)
- Ramp-down floor end (30 deg + R0.5 foot): floor-end u 0.810, cam part max u 0.899 at the R4.5 top edge, 190 gr fatigue basis (simulated, converged; docs/cam_floor/factors.json)
- String clearance at the floor end stays >= 1.032 mm with the re-shape (simulated geometry, shot/draw/latch/dry timelines; docs/cam_floor/clear_rampdown.json)

## Superseded: do not use any more

- MARGIN-SWEEP 'his LeftCam is FE-1212 trial 13' -> trial 18 (CAD read-back, 6240.447 mm3, 238 faces)
- Floor-end R0.2 step foot as cam hot spot u 0.928 at 190 gr -> 0.810 with the ramp + R0.5 foot; governing spot moves to the R4.5 top edge (0.899)
