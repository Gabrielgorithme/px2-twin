# TRIG-GLUE: established (audit round 1 passed, 2026-12-03)

- A glued 7075 nut + steel catch piece cannot keep the bond in shear/compression: bond peel 91-186 MPa, shear 86-90 MPa at 600 N mu 0.30 (L2, all three geometries), simulated loads / assumed stresses, docs/trigger_glue/tg_study.json
- Adhesive design allowable (DP460 MEK/abrade/MEK 24.1 MPa x scatter 0.7 x 50 C 0.6 x home 0.8 = 8.1 MPa static; x fatigue 0.3 = 2.4 MPa; peel 1.0 MPa), assumed, docs/handoffs/TRIG-GLUE.md section 6
- No adhesive-retained steel catch piece is fail-safe: with the bond lost the piece slides outboard (G1/G2) or the string head pulls off (G3), simulated loads / assumed FE, docs/trigger_glue/tg_study.json lost
