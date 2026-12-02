# TRIG-20 Latch corner rules R1/R3/R4 measured on the true features (Gabriel's decision A)

Branch `task/TRIG-20`, 10 commits on `d07a8dec` (main with TRIG-11 merged), 2026-12-02, PC Winder, one session.
Every number is `simulated` (2D latch twin, rigid parts, Coulomb friction, quasi-static, 517 N at the nut); μ and the
tolerance bands are `assumed`. Nothing measured or validated. Frame B, mm, deg. Full tables and commands:
`docs/trigger_v3/corner_measure.md`. Study outputs: `audit_out/trig20/` (git-ignored).

## Result

`latch_corner_contact` now measures R1 / R3 / R4 as the distance along the flat from the exact contact point to the
nearer tangent point where an edge break starts, on the generator's true features (`_ExactST.flat_distance`), wherever
the spec carries them; the vertex measure is kept for specs without features (`cad_baseline`, `frozen_*`). Every run
says which (`corner_measure_R1`, `corner_measure_R3_R4`, the check note), and the vertex figures stay in the output
beside it (`corner_vertex_*`). Limits (1.0 / 0.3 mm), R3 band, D10 window and its edge interpolation unchanged.

| | result |
|---|---|
| step independence, 24 (case, μ), k = 1/2/4/8 | R1, R3, R4 bit-identical (spread 0), break identical, 0 polygon fallbacks |
| before/after, 24 pairs | 0 status changes; true − vertex R4 −0.0001…+0.0012 mm |
| expected figures | mc777_102 μ 0.15 R4 **0.2975 FAIL**; mc777_55 μ 0.15 **0.2913 FAIL**; nominal 0.3750 / 0.3181 / 0.2360 (μ 0.30 FAIL) |
| band, 300 instances, R4 pass vertex → true | μ 0.05 300 → 300; μ 0.15 258 → **259**; dry 0 → 0 |
| band, all Gate 3 rules | μ 0.05 222 → 222; μ 0.15 189 → 190; dry 0 → 0 |
| the one change in 900 runs | mc777_101 μ 0.15 R4 FAIL → PASS, 0.29953 → **0.30010** (on the limit, 0.0001 mm) |

Oil (SUP's delegated decision): unchanged by the measure. Dry fails R4 (and R7, R8) in 300/300; oiled at μ 0.15 R4
still fails in 41/300; only μ 0.05 passes R4 everywhere. The release relies on oil, and oil alone is not enough at
μ 0.15.

Also in this task (noticed): the vertex measure is not always conservative, contrary to TRIG-11 8.4: it reads up to
0.0018 mm *above* the true figure (mc777_56 μ 0.05, R4 0.3623 vs 0.3605). `tools/latch_audit.py` called its windowed
vertex figure "the same rule as latch_corner_contact"; it now says what it is and also reports the twin's measure.
The corner measure's vertex diagnostic is computed once per run instead of three times (values unchanged).

## Acceptance

| line | status | number | command |
|---|---|---|---|
| 1. true-feature measure wherever the spec has features, vertex only otherwise, each row says which; limits not edited | PASS | 900/900 band runs and 96/96 facet runs `true_feature` for R1 and R3/R4; frozen preset `vertex`; `CORNER_CONTACT_MIN_MM` {ns 1.0, st 0.3}, `R4_HELD_FRACTION` 0.5 unchanged (diff) | `python -m pytest -q px2_twin/sims/latch_contact/test_trig20.py` |
| 2. step independence k = 1/2/4/8, nominal + worst 20 (24 pairs) | PASS | spread 0 for R1, R3, R4 and the break in 24/24 | `python docs/trigger_v3/facet_study.py audit_out/trig20/facet_true_worst.json 4 worst 1,2,4,8 true`; `python docs/trigger_v3/corner_measure_tables.py audit_out/trig20/facet_true_worst.json` |
| 3. before/after table, 24 pairs at μ 0.05/0.15/0.30 | PASS | 0 rows change status. FAIL on the new measure (reported, not fixed): R4 μ 0.30 in 8/8 (0.2024–0.2372), R4 μ 0.15 mc777_55 0.2913 and mc777_102 0.2975 | same tables, section 2 of the doc |
| 4. tests: vertex-pinned test changed only to the true-feature figure of the same rule and limit, listed | PASS | one test: `test_trig11.py::test_corner_measure_converged_on_the_delivered_export`, assertions unchanged, its `corner_R*` fields now carry the true-feature figure (reason: Gabriel's decision A); one comment line added. No other test, check or limit touched | `git diff origin/main -- px2_twin/sims/latch_contact/test_trig11.py` |
| 5. pass count over the band dry / μ 0.15 / μ 0.05 on the new measure, oil | PASS | R4 0 / 259 / 300 of 300; all rules 0 / 190 / 222 | `python docs/trigger_v3/band_corner.py run audit_out/trig20/band_true.jsonl 4 0.05,0.15,0.30 "" 0`, then `near`, the vertex rerun, `summary` (doc section 3) |

Tests run: `python -m pytest -q px2_twin/sims/latch_contact tests/test_golden.py tests/test_drift.py tests/test_line_endings.py`
exit 0 (`audit_out/trig20/pkg_tests.txt`). Full suite not run (CPU rule of 2026-12-01).

## Assumptions

- Tolerance bands D12 and the 300 instances: the reviewer's (`mc.jsonl`, seed 777), `assumed`.
- μ 0.05 / 0.15 / 0.30: `assumed`.
- Implementation choices (decisions log, TRIG): both ends of the flat are measured, the nearer counts (p1 governed in
  every run); a contact off the flat reads 0; R1 / R3 at latch are read on the trigger-pull frame at 0° (exact statics
  pose) instead of the `pull_away` frame (polygon pose); frames count only if the exact contact has |gap| ≤ 0.003 mm.
- Band vertex "before" status for 858 of 900 runs is inferred (true value > 0.002 mm from every limit, measures differ
  ≤ 0.0018 mm where both were computed); the other 42 runs computed it.

## Alternatives considered

None: the measure is Gabriel's choice. The only alternative was the implementation of "at latch" (pull_away vs
trigger-pull 0° frame); the statics frame was taken because it is where the contact is exact, and it reproduces
`true_corner_distance.py` to the digit.

## What I did not do or check

- The dowel side of each contact is a circle with no edge; its body's vertex distances are not part of the new measure.
  Where the vertex measure was computed (96 facet + 42 band runs) its governing body was always the nut (R1) and the
  trigger (R4), and on nominal the sear-side vertices are 2.19 / 6.48 mm away, but this is not checked in the other
  858 band runs.
- R3 (0.8–1.0) is reported, not enforced by `latch_corner_contact` (as before); the one band R3 FAIL (mc777_250, 0.7868)
  comes from the band summary, not the twin's check.
- The half-step R14 check (`latch_convergence`) now compares the true-feature corner; it ran only inside the package
  tests, not in a study.
- 600 N not run (the task asks 517 N figures).
- mc777_101 μ 0.15 passes R4 by 0.0001 mm; not investigated further.

## For the next lane

- New outputs: `corner_measure_R1`, `corner_measure_R3_R4`, `corner_vertex_{R1_latch,R3_latch,R4,R1_window}_mm`,
  `corner_vertex_R1_body`, `corner_vertex_R4_body`; per frame `corner_true_{ns,st}_mm` and `_at`. `corner_R*` keep their
  names and now hold the measure the check reads.
- `docs/trigger_v3/band_corner.py` is a resumable band driver (4 workers ≈ 75 min for 900 runs on a loaded Winder).
- TRIG-10 handoff: R4 still fails dry everywhere and in 41/300 at μ 0.15; oil remains required.
