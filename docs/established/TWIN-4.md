# TWIN-4: established (audit round 1 passed, 2026-12-04)

- Effort table: 52 rows (43 active), each k re-derived from its source and reproducing AS-SIZE table 2 (27 rows x 5 cases), STR-16, TRIG-NUT, TRIG-CHK1, TRIG-MFG and STR-08 printed values; assumed models on simulated loads; px2_twin/effort/rows.json, docs/twin/effort_model.md
- Highest utilisation on the as-drawn parts: cam primary post root R0.2, u 0.814 at a 154 gr shot (409.5 vs 503 MPa) and 1.029 at dry fire EA 300 (517.7 MPa); simulated loads, assumed FE model; px2_twin/effort/rows.json row cam_post_root
- Latch utilisation: steel nut riser fillet u 0.876 at N_ns 895.8 N (fatigue 763.5 MPa), R9a at 1.3 mrad u 0.961 at 600 N, trigger cheek shear-out bound u 0.884 at N_st 385.4 N; simulated loads, assumed models; docs/twin/effort_model.md

## Superseded: do not use any more

- AS-SIZE cam rows at root R0.25 (post root 378 MPa at 154 gr) -> CAD-A R0.2 rows for colouring (410 MPa); R0.25 kept as reference rows in px2_twin/effort/rows.json
- AS-SIZE Tensioner hand rows (ear root u 0.45 at 154 gr) -> no model (grey) until TENS-ROOT, per TENS-OPT section 10; kept as reference rows
