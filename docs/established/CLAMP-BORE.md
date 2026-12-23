# CLAMP-BORE: established (audit round 1 passed, 2026-12-23)

- Limb clamp axle bore in a dry fire (cable 3481 N): permanent strain over 1 % in 1.9 / 2.0 mm3, down to 0.7 / 0.8 mm at the axle's inner end, in compression; simulated, two meshes (volume within 5 %, depth not converged); docs/dryfire/clamp_bore/bore.json
- Cam axle bending tension at mid-length in a dry fire (axle load 4534.5 N) about 2200 MPa (2162-2241), simulated, elastic, limb twist left out; docs/dryfire/clamp_bore/bore.json
- Dent left in the clamp bore about 0.02 mm after a dry fire, no deeper after a second one; simulated, one density, elastic part extrapolated from 15 % load; docs/dryfire/clamp_bore/cycle.json

## Superseded: do not use any more

- DRYFIRE-GAINS clamp bore end, tension 341 / 300 MPa, u 0.74 / 0.65: the axle's inner end was held to ground (fe_bow.py pin_end_hi), which is not physical
- DRYFIRE-GAINS pressed mark under the pin's end, 1.8 % at the wall and up to 0.6 mm deep: same hold
- Cam axle 695 MPa, u 0.53 in a dry fire: used a 17.2 mm span; AXLE-BEND re-judges it
