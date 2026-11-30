# TRIG-01 work in progress (session 2026-11-30, late)

## Done
- Solver (commit 1714bee): trigger pull as contact-constrained statics, break bisected on a fixed 2^-12 deg lattice,
  hold scanned on a fixed 2^-6 deg lattice. Energy-conservation test with friction added (test_trig01.py, 7 tests pass).
- origin/main merged (no twin code changed by it).
- Step study (`docs/trigger_v3/convergence_study.py <out> <procs> step`): earlier run (audit_out/trig01/convergence.log)
  gave 0/24 (case, mu) differences at step, 1/2, 1/4 for break, R3, R4. Rerun in audit_out/trig01/s2/.
- Internal mode (`... internal`) halves HOLD_SCAN, PULL_SCAN, PULL_DIFF, PULL_PROBE, PULL_ANGLE_TOL, BREAK_LATTICE:
  first rows move the break by ~0.0004 deg (nominal mu 0.05: 3.405518 -> 3.405884).

## Open finding (important)
The contact normal at the sear-trigger contact jumps in 5-7 deg steps as the contact rolls over the faceted round
(generator: QS = 24, SIMPLIFY_MM = 0.003). Nominal trace (scratch nearbreak.py): normal angle 18.4 -> 22.8 (3.0 deg)
-> 29.7 (3.44) -> 35.7 (3.94) -> 41.3 (4.125); the break lands on such a jump at every mu:
3.4055 / 3.9233 / 4.1240 deg at mu 0.05 / 0.15 / 0.30. So the break is step-independent but may depend on facet size.
`docs/trigger_v3/facet_study.py` regenerates with QS*k, SIMPLIFY/k (k = 1, 2, 4, 8) -> audit_out/trig01/s2/facet_nominal.*

## Next
1. Read facet results. If the break moves with k, R14 in spirit is not met: fix (finer export / smoothed normal) or
   report with alternatives.
2. Note: with the new solver nominal mu 0.30 break 4.124 deg > R7 limit 4; R4 0.292 < 0.3 at mu 0.30. Report.
3. Write docs/trigger_v3/convergence.md and ops/reports/TRIG-01.md, submit.
