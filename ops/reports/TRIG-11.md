# TRIG-11 Contact geometry that does not depend on faceting (dowels, edge breaks as exact arcs)

Branch `task/TRIG-11`, second submission (rework after `ops/audits/TRIG-11.1.md`), 2026-12-01, PC Winder.
The rework is 12 commits on top of `e2531d4`, plus ops state commits. The first report is at
`ops/reports/_archive/TRIG-11.submission1.md`.
Every number is `simulated` (2D latch twin, rigid parts, Coulomb friction, quasi-static, 517 N at the nut). μ is
`assumed`. Nothing is measured or validated. Frame B, mm, N, deg. Tables and commands are in
`docs/trigger_v3/convergence.md` sections 8.7 and 8.8. Study outputs are in `audit_out/trig11r/` (git-ignored).

## Result

Both contacts of the pull statics are exact (first submission). With that, break, hold, pull, N_ns and N_st are
identical at export refinement k = 1, 8, 16 and 32 in all 24 (case, μ) of nominal plus the worst 20.

**New: the corner measure of R1 / R3 / R4 is now read on a converged export.** No measure, window or threshold was
changed. The measure reads outline vertices.

| export the corner measure is read on | largest move of R1 / R3 / R4 when refined | mc777_102 μ 0.15 R4 |
|---|---|---|
| spec file, k = 1 (first submission) | 0.017 mm over k = 1–8 | 0.303 PASS (wrong) |
| QS × k, chord tolerance / k (TRIG-01 levels; the audit's k = 8) | **0.0086 mm** over k = 8 / 16 / 32 (mc777_55, mc777_163, mc777_95) | 0.296 |
| **QS × 16, chord tolerance / 16² (delivered, `sim.CORNER_EXPORT_K`)** | **0.0016 (R1) / 0.0012 (R3, R4)** over k = 16 / 32 / 64; 18 of 24 within 0.001 | **0.2963 FAIL** |
| true-feature distance (parked option) | 0 (exact) | 0.2975 FAIL |

Why the vertex measure moved:
- The export's simplification (chord tolerance / k) drops the vertex at an edge break's tangent point. That vertex is
  where the measure converges to: for an edge break of R ≤ 0.239 mm, the tangent vertex already has ≥ 30° of turn in
  its half window.
- A chord tolerance of / k² keeps the arc vertices.
- The delivered values sit 0.0000–0.0012 mm below the true-feature R4 in all 24, so the error is conservative.
- PASS / FAIL of R1 / R3 / R4 is identical at k = 16, 32 and 64.
- **R4 at mc777_102 μ 0.15 is now a FAIL in the twin's own check (0.296); the first submission reported a PASS at
  0.303.**

Corrected from the first submission:
- Its claim that a finer export "would not stop the vertex measure moving" was right only for the 1/k refinement,
  and it gave no numbers.
- The audit's premise that the check-minus-true difference is a definitional offset does not hold: it is export
  error.
- The parked question now offers three options with the converged numbers.

Noticed and fixed within the task:
- `facet_study`, `convergence_study` and `true_corner_distance` measured R1 / R3 on the spec file's k = 1 outlines.
  That is `gate3_tolerance.run_case`'s `at_latch`, in `docs/trigger_v2/` and not changed. They now read the sim's own
  unrounded corner outputs.
- The check rounds R4 to 0.001 mm, which hid moves smaller than the tolerance. The sim now outputs the unrounded
  `corner_R1_latch_mm`, `corner_R3_latch_mm`, `corner_R4_mm` and `corner_R1_window_mm`.
- `convex_corner_points` was O(n²). It now locates each window with `searchsorted` and returns bit-identical results
  (test on 18 outlines × 3 placements). This keeps the 3000-vertex corner export affordable.
- The misleading comment at `sim.py` about the nut–sear force (audit, out of scope) is corrected.

## Acceptance

| line | result | number | command |
|---|---|---|---|
| break, R3, R4, R7, hold for nominal + worst 20 at μ 0.05 / 0.15 / 0.30 within a stated tolerance when the geometry is refined twice more | **break / R7, hold, pull, N: PASS. R3 / R4 / R1: PASS in 18 of 24, FAIL in 6 of 24 by ≤ 0.0006 mm over the 0.001 mm tolerance** | Break, hold, pull and N spread 0 at k = 1 / 8 / 16 / 32 (24 of 24). Corner export k = 16 → 32 / 64: R3 / R4 ≤ 0.0012 mm (mc777_55, all μ: +0.0012 at 32, +0.0006 at 64), R1 ≤ 0.0016 mm (mc777_102, all μ: +0.0016 / +0.0008). The residual reverses with k and persists with no simplification at all (mc777_102 μ 0.15 R4 0.29789 at QS × 4 / 8 / 16, 0.29671 at × 32). It is below the smallest R4 margin (0.0037 mm), and PASS / FAIL is identical at every k ≥ 16. | `python docs/trigger_v3/facet_study.py audit_out/trig11r/facet_8_16_32.json 4 worst 1,8,16,32 mech`; `python docs/trigger_v3/facet_study.py audit_out/trig11r/corner_8_16_32_64.json 4 worst 8,16,32,64 corner`; `python docs/trigger_v3/convergence_tables.py facet=<file>` |
| tolerance stated and justified against the rule margins, not chosen to pass | PASS | Unchanged from the first submission (set before these runs): break 0.001°, hold 0.01°, R1 / R3 / R4 0.001 mm, pull 0.05 N, each below the smallest margin (convergence.md 8.3). The six misses are reported, not absorbed by a wider tolerance. | convergence.md 8.3 |
| preferred route: true arcs; no check, corner measure or threshold changed; a measure question parked with numbers | PASS | Exact circle-on-chain contacts for both dowels. The corner measure is read on a finer export of the same generator; `CORNER_TURN_DEG`, `CORNER_WINDOW_MM`, `CORNER_CONTACT_MIN_MM`, `R4_HELD_FRACTION` are untouched. `convex_corner_points` returns bit-identical results (test). Parked question restated with three options. | `git diff e2531d4 HEAD -- px2_twin/sims/latch_contact/sim.py`; `ops/parked/TRIG-11-corner-measure.md` |
| every rule that fails on the converged geometry listed | PASS (list below) | R7 and R4 at μ 0.30 everywhere; R4 at μ 0.15 on mc777_55 and mc777_102; R8 by the contact statics | convergence.md 8.8 |
| R14 step independence still holds; pytest green | PASS / see last line | step / half / quarter: **0 of 24 differ** (unrounded R4 ≤ 0.000011 mm). pytest: see below. | `python docs/trigger_v3/convergence_study.py audit_out/trig11r/conv_step.json 4 step`; `python -m pytest -q` |
| SUP 03:00: start with the exact nose dowel; mc777_55 μ 0.15 converged | PASS (first submission) | internal increments ×1 / ½ / ¼: 3.700684 / 3.700684 / 3.700623° | `python docs/trigger_v3/convergence_study.py <out> 4 internal` |

Audit #1 findings:
1. Delivered: R1 / R3 / R4 are read on a converged export with no measure changed. The audit's specific route (k = 8,
   tolerance / k) was run on all 24 and does not converge (0.0086 mm). The report, convergence.md 8.3 / 8.4 and the
   parked note are corrected; the parked note now has three options.
2. The facet test now uses the stated 0.001° (`test_exact_contact_does_not_depend_on_the_facets`). New:
   `test_corner_measure_converged_on_the_delivered_export` (mc777_55 μ 0.15, k = 16 against 64 within 0.001 mm; the
   observed k = 32 miss of 0.0012 mm is pinned and named in the docstring, it is not a tolerance),
   `test_corner_points_identical_to_all_pairs` and `test_spec_whose_outlines_are_not_the_generators_is_not_refined`.

Rules that FAIL on the delivered geometry (517 N; for TRIG-02 / TRIG-04 / TRIG-07, not fixed here):

| rule | where | value |
|---|---|---|
| R7 break 2–4° | μ 0.30, nominal and all 7 instances | 4.276–4.495° (nominal 4.311) |
| R4 ≥ 0.3 mm | μ 0.30, nominal and all 7 | 0.2015–0.2368 mm (nominal 0.2351) |
| R4 ≥ 0.3 mm | μ 0.15, mc777_55 | 0.2904 |
| R4 ≥ 0.3 mm | μ 0.15, mc777_102 | 0.2963 (was reported 0.303 PASS) |
| R8 pull, contact statics (the reported pull is still the legacy one: 27.14 / 36.67 N, PASS) | nominal, trigger 0° | 33.45 N at μ 0.15 (limit 30), 57.95 N at μ 0.30 (limit 45) |

At μ 0.05 everything passes. The dry contact (μ 0.30) fails R4 and R7 everywhere, so the release relies on oil (first
lines of the TRIG-10 handoff). Nominal R3 is 0.8793 mm and R1 is 1.3448 mm.

## Assumptions

| input | value | label |
|---|---|---|
| String force at the nut | 517 N (preset `trigger_v3_candidate`) | simulated (upstream draw_force) |
| Friction, both contacts | 0.05 / 0.15 / 0.30, Coulomb, same at both | assumed |
| As-built instances | the reviewer's (`r14.jsonl`, `mc.jsonl`), copied from `<onedrive_px2>/DigitalTwin/audit_out/review_runs/` | assumed (tolerance bands D12) |
| Catch insert and blade geometry | as the generator builds it; contact features from `trigger_v3.contact_features` | design parameters |
| Corner export | QS × 16, SIMPLIFY_MM / 256 (1.2e-5 mm), same features and pivots as the spec | solver/export parameter, chosen from the study (k = 8 still jumped, k = 32 / 64 change nothing in pass/fail; mean run 34 s at k = 16 against 44 / 65 s at 32 / 64) |
| Fit tolerances | features on outlines 0.005 mm, overlap guard 0.003 mm, spec-vs-generator 1e-6 mm | solver parameters |

## Alternatives considered

| option | converged? | mc777_102 μ 0.15 R4 | run cost (Winder, loaded) | changes a measure? |
|---|---|---|---|---|
| a. corner on the spec export k = 1 (first submission) | no, 0.017 mm | 0.303 PASS | mean 25.5 s | no |
| b. whole twin on QS × 8, tolerance / 8 (audit's suggestion) | no, 0.0086 mm | 0.296 FAIL | mean 42.3 s | no |
| **c. corner on QS × 16, tolerance / 256; mechanics on the spec (delivered)** | 0.0012 / 0.0016 mm, 18 of 24 within 0.001 | **0.2963 FAIL** | mean 34.2 s | **no** |
| d. true-feature distance | exact | 0.2975 FAIL | not timed in the twin | yes, parked |

I picked c: it is the only option that converges the check's own measure without changing it. Its residual is
conservative and below every margin. Option d is the exact limit; adopting it changes the rule's measure, so it is
Gabriel's call (`ops/parked/TRIG-11-corner-measure.md`).

I also tried no simplification at all (chord tolerance 1e-9 mm): R4 still steps by 0.0012 mm at QS × 32, and the
outlines reach 9000–18000 vertices. It was not adopted.

## What I did not do or check

- The 6 (case, μ) that miss the 0.001 mm tolerance by up to 0.0006 mm are not fixed. The residual comes from where
  shapely's buffer places arc vertices. I found no export that removes it. Option d would.
- The mechanics (relax, contact searches, interference) stay on the k = 1 spec outlines. They were shown
  k-independent for break, hold, pull, N_ns and N_st (24 of 24). `max_interf_mm` and `min_push_deg` were not
  compared across k.
- The corner export is generated once per spec content and level per process (about 7 s under load). A mean
  candidate run went from 25.5 s (k = 1, mechanics study) to 34.2 s.
- `tools/latch_audit.py` renders the mechanics outlines (k = 1). It does not draw the corner export.
- The internal-increment study (audit D) was not rerun on the corner export. It moves only the break, which does not
  depend on the export.
- 600 N (B5), the B1 midarm eye, R9 on the edge break (B2): not run; no geometry changed.
- 2D only: no y-tilt of the dowels.
- Winder was at 100 % CPU throughout (logged as an event). Latch runs were 2–3× slower than in the morning.

## For the next lane

- `sim.EXPORT_FACET_K` (mechanics, default 1) and `sim.CORNER_EXPORT_K` (corner measure, default 16). A
  generator-backed spec is refined only when its outlines equal the generator's k = 1 export of its parameters.
  Otherwise its own outlines are used (`corner_export_source` says which).
- New output fields: `export_facet_k`, `export_source`, `corner_export_facet_k`, `corner_export_source`,
  `corner_R1_latch_mm`, `corner_R3_latch_mm`, `corner_R4_mm`, `corner_R1_window_mm` (all unrounded). TRIG-02 / 04 /
  07: read R1 / R3 / R4 from these fields, not from `gate3_tolerance`'s `at_latch`, which uses the k = 1 spec outlines.
- `trigger_v3.generate(params, facet_k=1, simplify_div=None)`. Committed spec files stay at k = 1.
- `facet_study.py ... [mech|corner]` refines one export or the other.
- Decision needed: `ops/parked/TRIG-11-corner-measure.md` (A delivered, B true-feature, C old).

pytest: `python -m pytest -q` full suite on the final code, **402 passed, 0 failed or errored, exit 0** (`audit_out/trig11r/pytest_full.log`; `-q` plus `addopts -q` prints no summary line). `pytest px2_twin/sims/latch_contact/test_trig11.py`: 9 passed.
