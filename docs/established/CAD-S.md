# CAD-S: established (audit round 1 passed, 2026-12-03)

- SlotMaster Slots and SlotsMidOnly are not offsets of PinPaths: Slots end caps 1.45 mm past the path ends, front outer arc R19.166048 vs 19.1; widths are the 4.2 mm D1/D2@Slots and D1@SlotsMidOnly (measured in CAD; data/cad_snapshots/2026-12-03_CAD-S_sketches.json)
- MidPlateV2 wall between MidPocket and the outer slot arc is 1.966 mm (under the 2.0 floor, inherited from the old pocket); bolt-hole wall 2.116 mm (simulated, CAD geometry; docs/cad/CAD-S.md)
- PlateSliderV3 arm is now part of Boss-Extrude1 (Sketch1); the front-pin dowel mates Concentric43/44/45 sit on that bore; volume 669.461733 mm3 (simulated; data/cad_snapshots/2026-12-03_CAD-S_sketches.json)

## Superseded: do not use any more

- SCOPE.md 'PlateArm Cut-StowClearance safe to fold' -> not foldable: the cut spans z -8.33..+2.00 mm through Boss-Extrude2/3/4 (docs/handoffs/CAD-S.md)
- MidPocket 55-point spline -> 4 lines + 6 tangent arcs (R30.70, R3.3, R0.6, R6, R30.04, R0.5); MidPlateV2 14460.603 -> 14452.738 mm3 including the SlotsMidOnly redraw (simulated)
