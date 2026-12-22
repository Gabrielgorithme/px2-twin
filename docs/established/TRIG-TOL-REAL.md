# TRIG-TOL-REAL: established (audit round 1 passed, 2026-12-22)

- Recommended trigger rest -1.00 deg (band -0.90 to -1.10, trimmed halves only): build with every tolerance at its worst end holds at -0.21 deg at half travel (331 N, mu 0.30) and pulls 10.4 N (331 N, mu 0.05, r 38 mm); simulated, assumed bands; docs/trig_tol_real/tol_real.json
- Worst of 28 tolerance draws at rest -0.80, 331-408 N: hold at latch -4.85 deg, hold at half travel -0.62 deg, shortest travel 2.89 deg, pull 11.5 N; simulated, assumed bands; docs/trig_tol_real/tol_real.json
- Gap between latched sear roller and trigger halves: 0.254 mm at rest -0.80, 0.203 mm at -1.00, worst draw 0.047 mm at -1.10; computed from CAD, assumed bands; docs/trig_tol_real/tol_real.json

## Superseded: do not use any more

- Trigger rest set point -0.80 deg (SEAR-BUSH, bench sheet section 3), now -1.00 deg with the trimmed halves
- Rest limit 'never past -1.0 deg' (TRIG-HW, old R6 block), now -1.10 deg on the R4 block
