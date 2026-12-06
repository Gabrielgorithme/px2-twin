# MID-BR: established (audit round 1 passed, 2026-12-06)

- MidPlateV2 front bridge with the 66.1 mm2 stow groove: 113.8 MPa vm / 120.7 MPa p1 at E40 (3D h0.30, sharp edge, not converged +19%), design 147.9/156.9 MPa with notch allowance 1.3 (assumed); in 7075-T6 SF >= 1.54 static on every case, fatigue SWT 1.93 (simulated; docs/carriage/MID-BR/mid_br_compare.json, docs/handoffs/MID-BR.md)
- During cocking and let-down the front pin bears on the slot's lower flank at every stroke point (N1 1.5-441 N total at E40, front pin x -163.5..-22.3, never in the stow arc); the bridge is loaded by stack bending, within 1.3% for MidPlateV2 shares 0.41-1.0 (simulated; docs/carriage/MID-BR/bridge_study_metrics.json)
- Stow cut-outs to draw: MidPlateV2 groove 68.41 mm2 pocket from the inner face, floor |y| 6.20, B x -24.33..+4.80 z 9.67..23.0 (sweep 66.1 + fin trim 1.83 + R1.1); outer through-cut 2.83 mm2; FrontSpacer through notch 34.57 mm2, walls 1.10/1.32 mm to its M3 holes (design, CAD geometry; docs/cad/MID-BR_design.md)

## Superseded: do not use any more

- CAR-W C5/D4 bridge 279 MPa (SF 0.86 on 6061) at a 15.5 N MidPlateV2 share of a top-strip load -> that load does not occur; the groove bridge is 113.8/120.7 MPa (3D, E40), design 147.9/156.9, with MidPlateV2 in 7075-T6 (docs/handoffs/MID-BR.md)
- CAD-CARW groove bounds 'B x -24.31..+10.04, z 4.61..23.0' (min z and max x swapped) -> x -24.31..+4.61, z 10.04..23.0; outer layer 2.07 mm2 -> 2.31 mm2 sweep in two pieces, 2.83 mm2 as drawn (docs/carriage/MID-BR/groove_outline.json)
- MidPlateV2 material 6061-T6 (CAD-03) -> 7075-T6 (MID-BR D1)
