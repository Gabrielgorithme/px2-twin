# TRIG-11 wip (rework after audit #1)

Audit: `ops/audits/TRIG-11.1.md` (main clone). Finding 1: deliver R1/R3/R4 converged with no measure change (a converged
export), correct report, convergence.md 8.4 / Alternatives and the parked note (three options). Finding 2: facet test at
0.001 deg; add a test that R3/R4 at the delivered resolution match a refined one within 0.001 mm.

## Found
- The auditor's route (k = 8 with QS x k, SIMPLIFY / k) is NOT converged on all 24: R3/R4 jump 0.0086 mm between
  k = 8/16/32 on mc777_55 (k 8->16), mc777_163 and mc777_95 (k 16->32). `audit_out/trig11r/facet_8_16_32.json`,
  table `audit_out/trig11r/facet_table_all.md`. Break/hold/pull/N_ns spread 0 at k = 1/8/16/32 in all 24.
- Cause: the DP simplification (chord tol / k) drops the vertex at the edge-break tangent point. Chord tol / k^2 keeps
  arc vertices; the measure then converges (mc777_55 mu 0.15 R4 0.29042 / 0.29100 at k 16 / 64; limit -> tangent
  point because an R <= 0.239 edge break gives >= 30 deg in the half window at the tangent vertex).

## Done (committed)
- `trigger_v3.generate(params, facet_k=1, simplify_div=None)`.
- sim: `EXPORT_FACET_K = 1` (mechanics on the spec file), `CORNER_EXPORT_K = 16` (corner measure on QS x 16,
  SIMPLIFY / 256), `_spec_geometry`, `_corner_geometry`; outputs `export_*`, `corner_export_*`, unrounded
  `corner_R1_latch_mm`, `corner_R3_latch_mm`, `corner_R4_mm`, `corner_R1_window_mm`. `convex_corner_points`
  searchsorted version, bit-identical to `_convex_corner_points_all_pairs` (test).
- facet_study `... [levels] [mech|corner]`, convergence_study reads the sim's corner outputs.
- Tests: facet 0.001 deg; corner converged mc777_55 mu 0.15 k 16 vs 64; corner points identical; not-refined guard.

## Running / next
1. `python docs/trigger_v3/facet_study.py audit_out/trig11r/corner_8_16_32_64.json 4 worst 8,16,32,64 corner`.
2. Step study: `python docs/trigger_v3/convergence_study.py audit_out/trig11r/conv_step.json 4 step` + fails table.
3. convergence.md 8.7 new, 8.3/8.4/8.6 corrected; re-park TRIG-11-corner-measure via helper (3 options); report.
4. latch_audit render, full pytest, submit.
