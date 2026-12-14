# SEAR-BEARING: established (audit round 1 passed, 2026-12-14)

- No stock ball bearing fits the sear roller: OD-6 bearings that fit the 5.2 slot have C0 74-98 N (two 692 side by side: 196 N) vs N_st 380.3 N at 600 N, s0 <= 0.52 (maker ratings, N_st simulated); docs/sear_bearing/sear_bearing.json
- Roller rolling friction mu_st above ~0.015 fails R8 (600 N mu 0.30: 30.82 N at 0.017, 46.2 N at 0.075), so a plain-bushing roller is out; a ball bearing (0.0005) gives 26.47 N (simulated); docs/sear_bearing/feel_table.json
- Ø7 roller (DIN 179 A 4x7x8 bush), axle moved 0.5 along the force line, block unchanged: R1/R3/R4/R6/R8 equal to Ø6 to 0.01; R7 +0.26 to +0.31 deg; R7 RSS 3.98 deg at D12 (Ø6 3.65) and 4.23 deg at the wide band (simulated corners, linear scaling assumed); docs/sear_bearing/od7_table.json, od7_tol_table.json

## Superseded: do not use any more

- TRIG-FIX roller source 'DIN 179 4x7 drill bush ground to Ø6' (needs hardened grinding, excluded by the 12-14 hobby rule) -> the same bush used at OD 7, cut to 5.0, axle moved 0.5 (proposal pending Gabriel and a CAD task; docs/handoffs/SEAR-BEARING.md §5)
