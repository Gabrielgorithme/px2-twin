# PLATE-FIX: established (audit round 1 passed, 2026-12-16)

- PlateSliderV3_M window corner with the head-pocket floor round at r 0.75: 347.6 MPa at the E40 rear stop (321.6 at E37), converged +0.8 %, fatigue margin 1.12 at 25 000 cycles; r 0.5 gives 397.4 MPa (0.98, fails): simulated, docs/fe/platefix/corners.json, docs/handoffs/PLATE-FIX.md
- SliderBody_OutPlateV2 front slot rear end at E37 in 7075-T6: 278.0 MPa, margin 1.29 against fatigue at 25 000 cycles (358.9 MPa, assumed) and 1.81 against Sy 503: simulated stress, docs/fe/platefix/verdicts.json
- All frame, slider and arm plates are 7075-T6, Plate (SS) in the CAD (five parts changed, +4.07 % mass each, +6.88 g total): measured on the CAD, docs/fe/platefix/cad_read_2026-12-15_platefix.json

## Superseded: do not use any more

- FE-MOVE3: OutPlateV2 failing spot u 1.007 (6061-T6, 276 MPa) -> 7075-T6: fatigue margin 1.29, Sy margin 1.81 (docs/handoffs/PLATE-FIX.md)
- FE-COCK: PlateSliderV3_M window corner 517 MPa singular / not_converged -> 347.6 MPa converged with the r 0.75 tool radius
- FE-RISER s4b: riser rear end 'sharp corner' 369 -> 984 MPa -> edge of a flat-on-flat holder contact patch in a bonded model, not a riser corner; mean bearing 7.7 MPa latched / 38 MPa dry fire (assumed)
