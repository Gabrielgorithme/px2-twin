# CAD-RESYNC-RISER: established (audit round 1 passed, 2026-12-30)

- Riser half as saved 12-30 (R6 window corner), dry fire at the string's pull alone: 307.6 MPa at the corner by the body and 308.9 MPa at the neighbour window's corner, u 0.67 of 460 MPa, simulated, two meshes: docs/cad/CAD-RESYNC-RISER/riser_solve.json
- The twin's mesh set is px2_2026-12-30 (212 parts; only Tensioner, RiserLeft and RiserRight differ from px2_2026-12-29): data/meshes/px2_2026-12-30
- Masses from the CAD, not weighed: RiserLeft 97.10 g, RiserRight 97.10 g, Tensioner 80.16 g: docs/cad/CAD-RESYNC-RISER/sw_export.json

## Superseded: do not use any more

- Effort row riser_window_end u 0.91 in a dry fire (R3 corner), now 0.67
- Effort row riser_window_end_fatigue u 0.48 in the shot (R3 corner), now 0.38
- Tensioner rear corner 359 MPa at 5050 N, now 357 MPa (u 0.78 both)
