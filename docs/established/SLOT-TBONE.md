# SLOT-TBONE: established (audit round 1 passed, 2026-12-21)

- MidPlateV2 + mirror backer slot is the T-bone (Sketch19 relief centres within 0.0005 mm of slot_poly_tbone, end wall planar 2.00 mm + within 0.0017 mm to 2.05, back wall 2.55 mm), plates b04fe3b2 / 6011308b; measured in CAD; data/cad_snapshots/2026-12-20_SLOT-TBONE.json
- 408 N T-bone slot edge average bearing on the nominal end flat 85.7 MPa (minus) / 53.9 MPa (plus), u 0.23 / 0.15 vs 369.8 MPa; simulated (h 0.08, key ccb57ab8263f3536); docs/hss_fatigue/slot_table.json
- MidPlateV2 walls with the T-bone slot: slot->pin D hole 2.263 mm, slot->outline 3.428 mm (rule >= 1.0); measured in CAD; docs/slot_tbone/data/walls.json

## Superseded: do not use any more

- HSS-FATIGUE's 408 N T-bone estimate (~86 MPa, u ~0.23, force-ratio scaling) -> solved 85.7 MPa, u 0.23 (key ccb57ab8263f3536)
- HSS-FATIGUE's 408 N old-slot estimate (320 MPa, u 0.86) -> collected s408_h080 319 MPa, u 0.86 (key ea85453157cfa90f); the old slot itself is superseded by the T-bone save
- SEAR-BACKER's MidPlateV2 walls 1.52 / 3.19 mm -> 2.263 / 3.428 mm
