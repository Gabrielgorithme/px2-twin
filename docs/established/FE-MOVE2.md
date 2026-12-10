# FE-MOVE2: established (audit round 1 passed, 2026-12-10)

- Slow-slide frame 83 on field b7aa265e passes: far field max du 0.0211 (limit 0.03), governing peak +2.40 % (simulated, docs/fe/fe_move/move2.json slow_slide)
- Front screw holes at h 0.25: pointwise du <= 0.0025 against the coarser first mesh away from the hole-edge rings, sample 83 (simulated, move2.json convergence_front_holes_first)
- CalculiX on Winder fails with an allocation error at 308,028 nodes (convf h 0.125, key be26a6588f043041) (measured, docs/handoffs/FE-MOVE2.md)

## Superseded: do not use any more

- Frame 83 far-field fail 0.0329 on 051d2348 (front lower screw hole edge) -> 0.0211 pass on b7aa265e
