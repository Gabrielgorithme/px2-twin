# MAINRED-ANIM: established (audit round 1 passed, 2026-12-14)

- main red on test_animate.py was CAD-TOUCH's drawing-only limb crown offset (max 0.96 mm, LIMB_CROWN_OFFSET in px2_twin/web/3d/animate.js) read by the limb self-test as 0.908 mm off the sim centreline (simulated); FE-MOVE3 not involved (docs/handoffs/MAINRED-ANIM.md)

## Superseded: do not use any more

- viewer.js limb self-test reference: bare sim centreline -> sim centreline + limbCrownOffset(s) along the rig's left normal; same 0.5 mm limit (px2_twin/web/3d/viewer.js selftestAnim)
