# PLAY-SMALL-FAULTS: established (audit round 1 passed, 2026-12-23)

- p2_pick's drawn limb mid-plane is within 0.048 mm of its bend rule at full draw (simulated drawing check; px2_twin/web/3d/animate.js splitLimb, docs/handoffs/PLAY-SMALL-FAULTS.md)
- Play holds 3 FE shader programs, all built before a bolt is loaded; 0 are built after the break, 250 gr and dry (counted in a headless page; px2_twin/web/3d/test_toy_fe.py)

## Superseded: do not use any more

- p2_pick limb drawn 0.55 mm off at full draw (run2/specs/PLAY-SMALL-FAULTS.md)
- p2_sized animates 8 parts in selftest=anim: 13 since the 12-22 part map (run2/specs/PLAY-SMALL-FAULTS.md)
