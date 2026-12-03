# TRIG-NUT: established (audit round 1 passed, 2026-12-03)

- One-piece hardened-steel nut (C-open final, tn_geom.SteelNutT) at 600/517 N mu 0.30, glue none: riser fillet R1.0 max principal envelope 776.5/669.1 MPa, with N_ns tolerance 793.6/681.1 vs 1000/763.5 (margins 21 %/10.8 %), assumed FE; docs/trigger_nut/tn_final.json
- On the steel-nut outline every TRIG-CHK2 closing row (both eyes) and TRIG-CHK1 nominal latch row is unchanged (N_ns within 0.1 N, R9a 2883 MPa at 1.3 mrad); the sear clears the added steel by >= 0.864 mm at the riser/blend and 0.048 mm at the R0.15 tip fillet, simulated; docs/trigger_nut/tn_latch.json
- CAD-D1 steel-nut profile: 59-row CAD-D-format chain (rows 1-8 and 58-59 exact, 9-57 = CAD-D rows 10-58), area 122.367 mm2, within 0.0093 mm of the FE outline, assumed design values; docs/trigger_nut/tn_drawing_table.json

## Superseded: do not use any more

- TRIG-MFG insert / nut-pocket drawing rows and CAD-D section 3.3 insert -> steel-nut table docs/trigger_nut/tn_drawing_table.json (no insert)
- First-pass C-open fill-top kink 500 -> 856 MPa (not converged) -> R1.0 tangent blend, <= 342 MPa on every mesh
- First-pass R9a at W 6.60 'about 2875-2893 MPa (0.3 % lower)' -> unchanged 2883 MPa: TRIG-CHK1 already used the 6.40 contact length (6.60 - 2 x 0.10)
