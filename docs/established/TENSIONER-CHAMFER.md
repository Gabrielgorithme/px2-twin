# TENSIONER-CHAMFER: established (audit round 2 passed, 2026-12-28)

- Tensioner with his chamfers back (2.0 mm on both faces of both arms, 1.0 mm elsewhere, no pocket under the middle): governing rear corner 359 MPa, u 0.78 at 5050 N; 381 MPa, u 0.83 at 5350 N (simulated, submodels at two densities driven by a light whole-joint solve; limit 391 MPa); docs/dryfire/parts/chamfer.json sub
- Room round the metal that fills the Tensioner's pocket: 0.92 mm to the sear over the firing cycle (launch.launch, sample 220), 1.14 mm to StopBlock98A at rest; today's part beside the pocket is 0.83 mm from the sear (simulated, mesh set px2_2026-12-27); docs/dryfire/parts/chamfer.json clear

## Superseded: do not use any more

- Filled pocket 1.09 mm to the sear and 1.27 mm to StopBlock98A (session 1 of this task, no saved output): now 0.92 mm and 1.14 mm
