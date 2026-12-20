# TOY-ACC: established (audit round 1 passed, 2026-12-20)

- The sear is animated:false in the 12-17 and 12-20 part maps (contract outline worst vertex 0.729 mm, rms 0.26 mm off the mesh Sear+SearRoller, limit 0.5 mm); the twin now turns it by poses.sear about the pivot at the map's fitted CAD angle 0.2183 deg, marked sim angle (simulated pose, CAD outline): px2_twin/web/3d/viewer.js useDisplayDrivers, px2_twin/web/3d/twin/partmap_px2_2026-12-20.json

## Superseded: do not use any more

- TOY-ACC exception table first version (E1 5.42 MPa / 0.0155 % / 1.32 mm, E8 0.362 deg / 0.164 mm, E9 after_shot only at 0.102 m/s) -> E1 5.45 MPa / 0.0156 % / 1.33 mm, E8 0.364 deg / 0.165 mm, E9 after_shot + ring_down at 0.184 m/s (docs/handoffs/TOY-ACC.md)
- TOY-TRIG 'lever frozen after the break until the run ends' -> frozen only until BAL-03's end; grabbing it in the ring-down or settle ends the replay at rest, uncocked (px2_twin/web/3d/toy/mode.js shotSkippable)
