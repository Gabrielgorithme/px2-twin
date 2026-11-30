# TRIG-01 work in progress (session ending 2026-12-01 ~00:30). NOT submitted.

## Headline for the next session
R14 across the solver *step* holds (0/24 (case, mu) differ, break/R3/R4, step 1, 1/2, 1/4; both with hold lattice
2^-6 (audit_out/trig01/s2/conv_step.*) and so far with 2^-8 (s3/conv_step.log, partial)). But the break is NOT
converged in the solver's internal lattice, because the faceted geometry produces one-point spikes in the finger
force at facet transitions, and the hold test reads such a spike as a run-away:

- nominal mu 0.30, hold lattice 2^-8: F = 15.17 N at 3.51074 deg, **-13.82 N at 3.51172 deg**, +26.11 at 3.51270,
  14.52 from 3.51367 on (scratch C:\PX2work\run\TRIG.scratch\spur.py). Same at PULL_DIFF 2^-9 and 2^-11, so it is
  the contact normal read at a vertex-vertex transition (`_contact_force_dir`, PULL_PROBE 0.01 deg), not the
  derivative.
- Result: break nominal mu 0.15 / 0.30 = 3.5117 / 3.5117 at lattice 2^-8 (s3), 3.924 / 4.125 at 2^-9 (s3 internal x1/2),
  3.923 / 4.124 at 2^-6 (s2). mc777_193 mu 0.30: 4.546 at 2^-6, 4.159 at 2^-7/2^-8 lattices (s2 internal).
- Facet refinement of the export (docs/trigger_v3/facet_study.py, s2/facet_nominal*.json, lattice 2^-6) moves break by
  up to 0.29 deg, R3 0.940 -> 0.888, R4 mu0.30 0.292 -> 0.241 (k = 1..16); k = 8 and 16 agree within 0.04 deg.

So the code on this branch (HOLD_SCAN_DEG = 2^-8, committed) gives a spurious nominal break of 3.51 deg at mu 0.15/0.30.
Do not submit it as is. pytest not rerun since that change.

## Root cause and fix to build next (pick by comparison, protocol "alternatives")
The spikes and the facet dependence share one cause: contact normals from polygon facets. Candidates:
(a) Smooth normal at the sear-trigger contact: when the deepest point is within ~one facet of a vertex, take the
    normal from the vertex-normal interpolation (or the average of the probe at +PROBE and -PROBE). Small change in
    sim.py; must pass the virtual-work and energy tests and remove the spike at 3.51172.
(b) Generate the spec finer (QS*8, SIMPLIFY/8) into a NEW spec file and point a new preset at it (data/cad_snapshots
    and presets are not TRIG paths: request). Reduces but may not remove vertex spikes.
(c) Analytic contact for circles (dowels, edge breaks) from the generator's features. Exact, most work.
Do NOT add a "minimum run-away width" to the break test: that is a tuned definition.
After the fix: rerun `convergence_study.py ... step` and `... internal`, and facet_study (k 1,2,4,8), all nominal +
r14 instances at mu 0.05/0.15/0.30. Runtimes on Winder with 2^-8 lattice: step study ~45 min at 6 procs; internal
x1/4 runs take ~10 min each (lattice 2^-10), the internal study ~1.5 h.

## Also done this session (keep)
- Peak pull sampled on the hold lattice (was output grid only: mc777_102 pull +2.0..3.6 N at quarter step, s2).
- Energy-conservation test with friction (test_trig01.py), passed 7/7 with lattice 2^-6.
- origin/main merged (no twin code changed).
- latch_audit render looked at (audit_out/trig01/audit3): at pre_break the sear tail dowel sits on the trigger spine
  edge break: the break happens on the round (same zone as review B2).
- docs/trigger_v3/convergence.md: DRAFT; sections 1, 4, 6 stand; sections 2, 3, 5 need the final numbers
  (placeholders STEP_TABLE etc., filled by docs/trigger_v3/convergence_tables.py).
- docs/trigger_v3/pull_models.py: statics vs legacy pull at 517 N nominal: 19.8/18.6, 34.1/27.7, 58.7/37.4 N at
  mu 0.05/0.15/0.30 (trigger 0 deg); agree within 0.07 N once the sear opens (3 deg). Filed SUP-1796079103 for TRIG-04.
- Filed SUP-1796078470 (facet discretisation follow-up). If the fix above lands in TRIG-01, note that in the report.
- Runs left going at session end: audit_out/trig01/s3/conv_step.* and conv_internal.* (2^-8 code). Use them as
  evidence of the spike, not as results.

## s3 runs finished (code at HOLD_SCAN 2^-8, peak pull on the scan lattice)
- Step mode: 0 of 24 (case, mu) differ; largest spread over all 24: break 0, R3 0, R4 0, hold 0, pull 0 N
  (the mc777_102 pull spread is gone).
- Internal mode (all internal increments x1, x1/2, x1/4): 24 of 24 differ; largest spread break 0.614 deg,
  R4 0.096 mm, pull 3.1 N. Tables: audit_out/trig01/s3/tables.md. This is the facet-transition spike above.
