# CAD-STOW: established (audit round 2 passed, 2026-12-06)

- MidPlateV2 & mirror stow bridge passes in 7075-T6 with Cut-StowGroove (2.70 mm) and Cut-StowStep1/2 (2.90/3.25 mm): L1 E40 SF 3.61 (126.0 MPa), L4 100 N abuse lever SF 2.62 / bound SF 1.38, fatigue SF_SWT 2.158 (simulated, allowables/loads assumed, docs/cad/CAD-STOW/bridge_fe_verify.json).
- Stow sweep across str -8..phi 104.1 deg clears MidPlateV2/_M and Cut-StowStep1/2 by >= 0.3000 mm, FrontSpacer by >= 0.5148 mm, IgliCoating MidPocket by >= 0.3389 mm, with 0.0000 mm3 carriage interference and stowed top z_B 22.8005 mm saved / 22.8075 mm rear-cap stop (measured from CAD, docs/cad/CAD-STOW.md).
- SliderBody_SlotMaster MidPocket outer-layer update eliminated the pre-existing R0.5 FAIL and R0.6 WARN on MidPlateV2, its mirror, and IgliCoating while keeping PlateSliderV3/_M and Gabriel's tooth untouched (measured from CAD, docs/cad/CAD-STOW.md).
