# LEVER-RING: established (audit round 2 passed, 2026-12-28)

- Mid arm rear M3 at part (-16.5, 17.5): 2.06 mm of metal round the head recess, 3.61 mm round the clear hole (measured on the 25 Dec CAD export's outline); docs/handoffs/LEVER-RING.md
- Lever snap back at 2708 N, new shape: elastic hole-edge peaks 782 MPa in the arm and 877 MPa in the mid arm, over the 460 MPa yield; pin bending 686 MPa (simulated, two densities, mid arm edge not converged); docs/cad/LEVER-RING/pin_results.json
- Side force on the carriage at the worst cocking load with the ring: 21.0 / 23.6 / 35.1 N for 50 / 80 / 120 N sideways on the grip (simulated, one density, plus hand calculation); docs/cad/LEVER-RING/side_push.json and docs/handoffs/LEVER-RING.md

## Superseded: do not use any more

- Work ahead (LEVER-RING/AHEAD.md): 60 N on the carriage at a 100 N side push and 540 MPa at the rear eye at 150 N; it left out the hand bar that ties the two arms
- Work ahead (LEVER-RING/AHEAD.md): arm hole edge 511 MPa (u 1.11) in the snap back; 782 MPa on the finer mesh
