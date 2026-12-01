# TRIG-01 Step-independent break detection (review B4)

Branch `task/TRIG-01`, COMMITS commits ahead of `origin/main`, 2026-12-01, PC Winder. Every number is `simulated`
(2D latch twin, rigid parts, Coulomb friction, quasi-static, 517 N at the nut). Details and all tables:
`docs/trigger_v3/convergence.md`.

## Result

The trigger pull is solved as contact-constrained statics (earlier sessions), and the sear tail dowel against the
trigger blade is now an exact contact: a true circle on the blade's true face line, R0.1 release-edge-break arc and
spine line, taken from the generator's features (`trigger_v3.contact_features`, `sim._ExactST`). This is the
supervisor's candidate (c), limited to that one contact. The one-point force spikes at facet transitions are gone and
the break no longer depends on the step, on the hold lattice or (to 0.005°) on how finely the export facets arcs.

| | before this session (faceted, lattice 2^-6 / 2^-8) | now (exact contact) |
|---|---|---|
| nominal break, μ 0.05 / 0.15 / 0.30 | 3.406 / 3.923 / 4.124° at 2^-6; 3.406 / 3.512 / 3.512° at 2^-8 | 3.376 / 3.757 / 4.307° at 2^-6, 2^-8 and 2^-10 |
| largest spread over 24 (case, μ), step ×1, ½, ¼ | 0 | 0 (break, R3, R4, hold, pull) |
| largest spread over 24 (case, μ), hold lattice 2^-6, 2^-8, 2^-10 | break 0.61°, R4 0.096 mm, pull 3.1 N (all increments together) | 0 (break, R3, R4, hold, pull) |
| every internal increment ×1, ½, ¼ | 24 of 24 differ | INTERNAL_SUMMARY |
| break vs facet resolution of the export (nominal, k = 1, 2, 4) | up to 0.29° | up to 0.005° |
| finger force across 3.50–3.52°, μ 0.30, 2^-10° spacing | 15.17 / −13.82 / +26.11 / 14.52 N | steps below 0.2 N (test) |
| poses that fell back to the polygon contact | n/a | 0 in every run |
| nominal R3 / R4 (μ 0.05, 0.15, 0.30) / hold | 0.940 / 0.405, 0.322, 0.292 / −4.68° | 0.881 / 0.377, 0.320, 0.238 / −4.50° |

The values in the last row moved because the contact point is now the true tangent point, not a dowel vertex up to
0.058 mm away. The checks that read them are unchanged.

Also in this task (noticed, small, fixed):
- With the trigger body milled oversize the 7075 stands up to 0.02 mm proud of the blade spine (instances
  mc777_55, _102, _95). The exact chain is fitted to the outlines feature by feature and drops the spine there.
- Output fields `st_contact_model`, `st_exact_poses`, `st_fallback_poses` say which contact model each run used.
- Hold-lattice default back to 2^-6° (decision logged): same results as 2^-8 and 2^-10, and the frozen-baseline
  tests, which have no exact features, stay runnable.
- Earlier sessions: peak pull sampled on the hold lattice; energy-conservation and virtual-work tests.

Rules that FAIL on this geometry with the converged solver (values, not fixed here; design work for TRIG-04/06/07):

| rule | where | value |
|---|---|---|
| R7 break 2–4° | dry (μ 0.30): nominal and all 7 instances | 4.28–4.50° (nominal 4.307°) |
| R4 ≥ 0.3 mm (`latch_corner_contact`) | dry (μ 0.30): nominal and all 7 instances | 0.208–0.241 mm (nominal 0.238) |
| R4 ≥ 0.3 mm | μ 0.15: instance mc777_55 | 0.297 mm |
| R8 pull (new statics, not the reported legacy value) | nominal, trigger at 0° | 33.8 N at μ 0.15 (limit 30), 58.6 N at μ 0.30 (limit 45) |

At μ 0.05 and 0.15 everything else passes in these 8 geometries (R3 0.853–0.915 mm, break 3.29–3.90°, reported
pull 17.3–27.5 N). The sear–trigger contact therefore relies on oil for R4 and R7: for the handoff's first lines
(TRIG-10).

## Acceptance

| line | result | number | command |
|---|---|---|---|
| R14: nominal and the reviewer's worst 20 give the same break, R3, R4, R7 at step, half, quarter step, at μ 0.05, 0.15, 0.30 | PASS | 0 of 24 (case, μ) differ; spreads 0 (nominal + the 7 instances of the worst-20 list × 3 μ = the worst 20 and 4 more) | `python docs/trigger_v3/convergence_study.py audit_out/trig01/s5/conv_step.json 5 step` (run at hold lattice 2^-8; STEP6_SUMMARY) |
| same at internal lattice 2^-6, 2^-8, 2^-10 (supervisor, 2026-12-01 00:30) | PASS | 0 of 24 differ; spreads 0 | `python docs/trigger_v3/convergence_study.py audit_out/trig01/s5/conv_lattice.json 5 lattice` |
| no check or threshold changed | PASS | 15 lines removed in `sim.py` vs `origin/main`: the polygon probe block of `_eval_trigger_forces` (re-indented, kept as fallback) and the version string. No test file other than the new `test_trig01.py` touched | `git diff origin/main...HEAD -- px2_twin/sims/latch_contact/sim.py \| grep "^-[^-]"` ; `git diff origin/main...HEAD --stat` |
| pytest green | PYTEST_RESULT | PYTEST_NUMBERS | `python -m pytest -q` |

## Assumptions

| input | value | label |
|---|---|---|
| String force at the nut | 517 N (preset `trigger_v3_candidate`, from draw_force) | simulated |
| Friction at both contacts | 0.05 / 0.15 / 0.30, Coulomb, same at both | assumed |
| Sear and trigger return spring torques | preset `LatchSpec` values | assumed |
| Rigid parts, 2D, line contact along y | — | assumed |
| Tail dowel is a true Ø2 cylinder; blade face is flat; release edge is a true R0.1 (0.05–0.20 in the instances) | generator features | assumed (as-designed; a stoned edge is not a true arc) |
| As-built instances | reviewer's `r14.jsonl`, `mc.jsonl`, `corners.jsonl` (bands of D12) | assumed bands, simulated results |
| Feature fit tolerance 0.005 mm, polygon-overlap guard 0.003 mm (= export chord tolerance) | solver constants | assumed |

## Alternatives considered

The wip note listed three fixes for the facet spikes; the supervisor chose before this session:

| | fix | outcome |
|---|---|---|
| a | smooth the polygon normal near vertices | rejected by the supervisor (a patch TRIG-11 would throw away) |
| b | finer export (QS × 8) in a new spec | measured earlier: reduces, does not remove (k = 8 vs 16 still 0.04° apart); needs paths outside the lane |
| c | exact contact from the generator's features, sear–trigger only | built; results above |

A minimum run-away width in the hold test was never an option (a tuned definition).

## What I did not do or check

- Nut–sear contact is still polygon on polygon (TRIG-11). The nose dowel bears through its deepest vertex: contact
  point up to ±0.05 mm off, N_st at latch 237 / 232 / 234 N at facet k = 1, 2, 4, finger-force steps of about 0.8 N
  when the vertex changes (nominal μ 0.30 at 4.75°). A step within one lattice step of the break could move the break
  by about 0.035°. Not seen in 24 (case, μ); not excluded for other instances.
- R3/R4 still measure to the facet vertices of the edge break (check definition, untouched). R3 0.881 is the flat
  land to the first vertex.
- INTERNAL_NOT_DONE
- The 900-run tolerance set was not rerun with the new solver: only nominal and the 7 worst-list instances. The
  pass rates in `docs/trigger_v2/03_tolerances.md` are from the old solver and no longer hold.
- 600 N overload not run (B5 is another task). Nothing here was run at 600 N.
- The reported pull (R8) still comes from the legacy evaluator; the statics give higher values while the sear is
  being driven closed (request SUP-1796079103, TRIG-04).
- Third direction (tilt along y, dowel end contact), elastic deformation, and the true shape of a hand-stoned edge.
- Latching and firing phases still use `relax()` with its 0.004 mm overlap tolerance; only the pull was reworked.
- Specs without generator features (frozen baseline, `cad_baseline`) keep the faceted contact and its spikes.
- Test-suite run time: the pull statics make the three frozen-baseline latch tests slow (minutes each with the
  PC loaded). I did not measure the suite on an idle PC or compare with `origin/main`.
- PC: Winder became slow under my own load (10 study workers plus pytest; a process listing hung for 2 min).
  Logged with the helper. No tool failure.

## For the next lane

- TRIG-04/06/07 start from: break 3.376 / 3.757 / 4.307°, R3 0.881, R4 0.377 / 0.320 / 0.238, hold −4.50°, legacy pull
  18.36 / 27.51 / 37.28 N (nominal, μ 0.05 / 0.15 / 0.30). The contact reaches the edge break at 2.95° of trigger.
- TRIG-11: `_ExactST` takes any circle against a chain of lines and arcs; `trigger_v3.contact_features` is where the
  nose dowel / catch blade features would be added. The per-pose polygon guard (`ST_GUARD_MM`) and the feature fit
  check (`_resolve_st_exact`) are the pattern to keep.
- Any spec whose generator module has `contact_features(parameters)` gets the exact contact automatically; the
  output says so in `st_contact_model`. A changed spec whose outlines do not match its parameters falls back to
  polygons silently in the numbers but visibly in that field.
- Study drivers: `docs/trigger_v3/convergence_study.py <out> [procs] [step|lattice|internal] [cases]`,
  `facet_study.py`, `convergence_tables.py kind=file ...`. Outputs under `audit_out/trig01/s5/` (git-ignored).
- CAD-05 / TRIG-10: nothing geometric changed in this task.
