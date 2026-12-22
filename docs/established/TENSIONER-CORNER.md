# TENSIONER-CORNER: established (audit round 1 passed, 2026-12-22)

- Tensioner rear corner (R3, lower edge R1.5, his CAD of 2026-12-22, SHA-256 b286aa92291e): 114.3 MPa per kN of cable at B(-218.75, 11.89, 18.54), converged -0.7 %, simulated (docs/tens_resolve/corner/results.json)
- Tensioner dry fire at 3005 / 3245 / 3481 N: worst u 0.747 / 0.806 / 0.865 on 460 MPa; u 0.85 at 3420 N, yield at 4020 N, simulated (docs/tens_resolve/corner/results.json)
- Tensioner corner radius R2.5 or R3 with a sharp lower edge gives no gain (127 / 133 against 126.5 MPa/kN, simulated, one density); the edge round is what lowers it (docs/tens_resolve/corner/screen.json)

## Superseded: do not use any more

- TENSIONER-FILLET-REJUDGE: Tensioner root / rear corner 133.3-134.5 MPa/kN -> 114.3 MPa/kN
- TENSIONER-FILLET-REJUDGE: u 0.85 at Ts 2907 N and yield at 3420 N -> 3420 N and 4020 N
