# TRIG-01 work in progress (session 2026-11-30, late)

## State
- Solver: contact-constrained statics; hold lattice now 2^-8 deg (2^-6 missed a short run-away window at
  mc777_193 mu 0.30: 4.546 -> 4.159 deg); peak pull sampled on the hold lattice (mc777_102 pull moved +2..3.6 N at
  quarter step before).
- Studies rerun on that code into audit_out/trig01/s3/ (step + internal). Previous runs in s2/ (before the two fixes).
- docs/trigger_v3/convergence.md written; placeholders STEP_TABLE / INTERNAL_TABLE / FACET_TABLE are filled from
  `python docs/trigger_v3/convergence_tables.py s3/conv_step.json s3/conv_internal.json s2/facet_nominal.json s2/facet_nominal_k16.json`.
  Section 5 instance numbers came from s2: re-check against s3.
- Requests filed: SUP-1796078470 (facet discretisation, not converged, follow-up task), SUP-1796079103 (pull models
  disagree, for TRIG-04).

## Next
1. If s3 shows 0/24 differences in step mode and internal spreads ~1e-3 deg: fill tables, write ops/reports/TRIG-01.md,
   run full pytest, check commit identity, submit.
2. If s3 step mode shows differences: investigate before submitting.
