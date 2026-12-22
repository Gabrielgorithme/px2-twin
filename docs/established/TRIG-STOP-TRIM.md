# TRIG-STOP-TRIM: established (audit round 1 passed, 2026-12-22)

- Trigger over-travel stop is 21.75 deg from rest on the saved TriggerLeft/TriggerRight (simulated, rigid, SolidWorks STEP meshes); margin 1.93 deg over the 19.82 deg the roller needs; docs/cad/TRIG-STOP-TRIM/measure.json
- Wall beside the stop-bolt window is 1.464 mm; u 0.48 by hand bound (assumed) and 0.10 by plane-stress FE (simulated, one density) at a 150 N finger pull on the stop, against 460 MPa; docs/handoffs/TRIG-STOP-TRIM.md, docs/cad/TRIG-STOP-TRIM/wall_u.json

## Superseded: do not use any more

- TRIG-INSERT: over-travel stop 20.56 deg and margin 0.74 deg -> 21.75 deg and 1.93 deg
- TRIG-STOCK: over-travel first contact 19.87 deg (its rest at -0.805 deg) -> 20.94 deg in the same frame
