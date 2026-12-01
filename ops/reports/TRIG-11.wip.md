# TRIG-11 wip (rework after audit #1)

Audit: `ops/audits/TRIG-11.1.md` (main clone). Finding 1: deliver R1/R3/R4 converged with no measure change (a converged
export), and correct report, convergence.md 8.4 / Alternatives and the parked note (three options). Finding 2: facet
test at the stated 0.001 deg; add a test that R3/R4 at the delivered resolution match a refined one within 0.001 mm.

## Done (committed on task/TRIG-11)
- `trigger_v3.generate(params, facet_k=1)`: export refinement (QS x k, SIMPLIFY_MM / k).
- `sim.EXPORT_FACET_K = 8`, `sim._spec_geometry`: a generator-backed spec whose committed outlines equal the
  generator's k = 1 export (pivots not compared: as-built instances move pivots) runs on the k = 8 export; any other spec
  is unchanged. Output fields `export_facet_k`, `export_source`. Cache slice includes `export_facet_k`.
- facet_study / convergence_study / true_corner_distance: level k = `sim.EXPORT_FACET_K`; R1/R3 at latch measured on
  the sim's own output outlines (gate3_tolerance measures on the spec file, k = 1: wrong since the change);
  `R4_raw_mm` = the check's value before rounding to 0.001.
- Tests (test_trig11.py): facet test at 0.001 deg (k 1 vs 4); `test_delivered_export_is_converged_for_the_corner_measure`
  (mc777_102 mu 0.15, k 8 vs 16, R1/R3/R4 within 0.001 mm, R4 = 0.296); `test_spec_whose_outlines_are_not_the_generators_is_not_refined`. All pass.
- Comment at sim.py ~1541 corrected (force on the nut).
- Sanity: mc777_102 mu 0.15 k = 8: R4 0.296, R3 0.8590, R1 1.2257 (matches auditor).

## Running / next
1. `python docs/trigger_v3/facet_study.py audit_out/trig11r/facet_8_16_32.json 4 worst 1,8,16,32` (~80 min on Winder).
   Table: `python docs/trigger_v3/convergence_tables.py facet=audit_out/trig11r/facet_8_16_32.json`.
   Interim (rounded): nominal R3 0.8829/0.8829/0.8827 at k 8/16/32, R4 0.379/0.379/0.378.
2. Step study on new geometry: `python docs/trigger_v3/convergence_study.py audit_out/trig11r/conv_step.json 4 step`, fails table.
3. convergence.md: new 8.7 (converged export), fix 8.3 observed column, rewrite 8.4 (no longer "the one facet-dependent
   quantity"; check-minus-true is a definitional offset), 8.5/8.6 at k = 8.
4. Re-park `TRIG-11-corner-measure` via helper with three options (true-feature measure / vertex measure on the converged
   export (delivered) / vertex measure at k = 1 (old)), converged numbers.
5. Report rewrite, latch_audit render, full pytest, submit.
