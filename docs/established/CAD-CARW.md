# CAD-CARW: established (audit round 1 passed, 2026-12-05)

- Carriage plates (PlateSliderV3/_M) clear MidPlate2 by 0.549 mm at the rear stop (pin B -183.52), 0.698 at -0.5 mm, 1.738 at full draw; from CAD (transform poses): data/cad_snapshots/2026-12-05_CAD-CARW_carriage.json
- MidPlateV2 stow groove needed for Gabriel's tooth (front x_C 8.0, Chamfer1): 66.1 mm2 in |y| 3.5-6.2 at 0.3 mm clearance, B x -24.31..+10.04, z 4.61..23.0, plus 2.07 mm2 in the outer layer; simulated sweep on CAD geometry: docs/cad/CAD-CARW.md
- Head-spacer-head screw is M2.5x16 ISO 4762 (head top |y| 9.90, tip |y| 8.60), SliderSpacer |y|<=3.90 177.654 mm3; from CAD: docs/cad/CAD-CARW.md

## Superseded: do not use any more

- CAR-W design 5 MidPlateV2 groove 58.2 mm2 (tooth to x_C 4.0) -> 66.1 mm2 for the as-drawn tooth to x_C 8.0 (docs/cad/CAD-CARW.md)
- CAD-GAB2 PlateSliderV3/MidPlate2 overlap 2.73 mm3 (first contact 0.47 before the stop) -> 0.549 mm clearance at the stop
