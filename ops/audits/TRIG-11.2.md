# Audit TRIG-11 #2 — PASS

Branch `task/TRIG-11`, commit `28470bf9c789`, base `abce0bd077ba` (rework on top of `e2531d4`, audited in #1). Auditor
AUD-M2 on PC MSI, 2026-12-01.
Commit identity: all 19 commits in `abce0bd..HEAD` are `px2-winder@users.noreply.github.com` (author and committer). OK.
Every number below is `simulated` (2D latch twin, rigid, Coulomb, quasi-static, 517 N at the nut), rerun on MSI. μ is `assumed`.
Scratch: `C:\PX2work\run\AUD-M2.scratch\trig11\` (`probe_export.py`, `mech_vs_corner.py`, outputs `*.json`, `*.log`).

## What it has to do (A.1, my words)

The sear nose Ø3 cross dowel holds the nut by bearing on the hardened catch-blade insert's ground face. The sear's Ø3
tail dowel rests on the trigger blade insert. Pulling the trigger rolls the tail dowel over the blade's R0.1 release
edge break (as built up to R0.19), and the sear lets go. Break (R7), hold (R6), latch land R3, land left at half the
break R4, nut–sear land R1, pull and the contact forces must be properties of the part as machined: true circles and
true arcs. They must not depend on how finely the exported outlines are faceted. They must stay fixed, within a
tolerance set from the rule margins, when the resolution is refined twice more. This must hold for nominal and the
reviewer's worst 20 at μ 0.05 / 0.15 / 0.30. No check, measure, window or threshold may change. If the measure is
the problem, the lane parks it with numbers and still delivers converged geometry. It lists every rule that fails,
and R14 (solver-step independence) must still hold.

## Assumptions: mine vs the builder's

| item | primary source (mine) | builder | match |
|---|---|---|---|
| Nut–sear features | `trigger_v3._nut` rectangle with `_break(edge_break)` corners, shifted `tol_ns_face·d_ns`; nose dowel `P_n + tol_nose_dowel_B`, r 1.5 | `contact_features()["nut_sear"]` | yes (unchanged since #1, verified there to 0.005 mm). `git diff e2531d4 HEAD -- trigger_v3.py` only adds `facet_k/simplify_div` to `generate` |
| Export the mechanics run on | committed spec (k = 1) | `EXPORT_FACET_K = 1` | yes |
| Export the corner measure reads | — | generator export at QS×16, SIMPLIFY_MM/256 (`CORNER_EXPORT_K = 16`), same pivots | it is the same generator and parameters, so the same part. Preset `trigger_v3_candidate` resolves to `generator …` (checked); `cad_baseline` has no spec and keeps its polygons |
| Corner measure | `convex_corner_points`: vertex with ≥ 30° turn in 0.25 mm; R1 ≥ 1.0, R3 0.8–1.0, R4 ≥ 0.3, D10 window 0.5 × break | unchanged; O(n log n) rewrite claimed bit-identical | yes. Constants untouched in the diff; the rewrite is tested against the kept O(n²) version |
| Load, μ, instances | 517 N; 0.05/0.15/0.30; `r14.jsonl` worst 20 = 7 instances + nominal | same | yes |
| Frames/units | B, mm, N, deg | same | yes |

## Findings

None that change the verdict. See the next section for acceptance line 1, which is not met as written, and why
I pass it anyway.

## Acceptance line 1 for R1 / R3 / R4: not met at 0.001 mm, inherent to the measure, parked as the task prescribes

The builder reports 6 of 24 (case, μ) where R1/R3/R4 move 0.0012–0.0016 mm when the corner export is refined, against
the stated 0.001 mm. I reproduced this. Then I checked whether any export, in the task's scope, meets it.
`probe_export.py` holds the poses of one full run fixed and rereads the check's own measure on 22 exports, varying the
QS factor (1–64) and the chord-tolerance divisor (k to 1e6, i.e. no simplification) independently.

| export (QS ×, chord tol /) | mc777_102 μ0.15 R4 | mc777_55 μ0.15 R4 | mc777_102 R1 |
|---|---|---|---|
| 1 / 1 (spec, first submission) | 0.30333 | 0.29735 | 1.22247 |
| 8 / 64, 16 / 64, 16 / 256 (delivered), 16 / 1024, 32 / 1024* | 0.29631 | 0.29042 (*0.29159) | 1.22568–1.22725 |
| 12/144, 20/400, 24/576 | 0.29646–0.29657 | 0.29057–0.29068 | 1.22566–1.22568 |
| 48 / 2304, 64 / 4096 | 0.29730–0.29736 | 0.29068–0.29100 | 1.22592–1.22646 |
| 4, 8, 16 / 1e6 (no simplification) | **0.29789** | 0.29042 | 1.22488–1.22490 |
| 24, 32, 48 / 1e6 | 0.29657–0.29710 | 0.29068–0.29080 | 1.22488–1.22513 |
| true tangent distance (`true_corner_distance.py`) | 0.29751 | 0.29136 | 1.22528 |

Reproduce: `python C:\PX2work\run\AUD-M2.scratch\trig11\probe_export.py C:\PX2work\wt\AUD-M2 mc777_102 0.15 out.json` (and `mc777_55 0.15`).

- On every fine export, the vertex measure scatters over about 0.0016 mm (R4) and 0.0024 mm (R1), on **both sides**
  of the true value. No export tested holds it within 0.001 mm under further refinement. I agree with the builder:
  the residual is how the buffer places arc vertices, not the simplification.
- The only remedies are to change the measure (the true-feature distance, option B in
  `ops/parked/TRIG-11-corner-measure.md`) or to widen the convergence tolerance after seeing the data. The task
  forbids the first without Gabriel. The second would be a tuned definition (standard F). The builder did neither,
  kept 0.001 mm and reported the six misses. That is the route acceptance line 3 prescribes: park the measure
  question with numbers and deliver the converged geometry.
- The geometry is converged. Both contacts are exact, and break, hold, pull, N_ns and N_st are identical at every k.
- PASS/FAIL of R1, R3 and R4 is identical on all 22 exports, at k = 16/32/64 (24 of 24), and against the true-feature
  measure. The largest scatter (0.0016 mm) is below the smallest R4 margin on any measure (0.0025 mm, true, mc777_102 μ0.15).
- A rework could not produce compliance inside the task's rules. It would only move the task toward parking.

**Correction for the parked decision (the supervisor should carry it to Gabriel):** the report, convergence.md 8.7
point 3 and the parked note argue for option A partly because "the k = 16 value sits below the true R4 in all 24, so
the error is conservative". That holds for the delivered export on these 24 only. It is not a property of the
measure. The same measure reads **above** the true value on other exports of the same part: mc777_102 μ0.15
0.29789 against 0.29751 true (+0.0004 mm, no simplification), and mc777_55 μ0.15 0.29159 against 0.29136 (+0.0002 mm, QS×32/1024,
which is the builder's own k = 32 level). R1 on mc777_102 reads above true on most exports (up to +0.0020 mm), including the delivered one (1.22568 against
1.22528, +0.0004 mm). The report's "conservative" claim is made for R4 only, and R1 has a 0.226 mm margin. On
new geometry (TRIG-02/04/07), option A can therefore be optimistic by a few tenths of a µm. A design whose true R4
is 0.2996 could report a PASS. Option B is exact and has no such case. This does not change the verdict: no current
PASS/FAIL depends on it, and the decision is Gabriel's. But "conservative" should not be used to choose A.

## Checked and fine

- **Audit #1 finding 1.** Rework done. R1/R3/R4 are now read on a converged export without changing the measure. The
  audit's own suggestion (QS×k, tol/k) was correctly shown not to converge on mc777_55/163/95. My probe confirms it:
  mc777_55 R4 0.29901 at 8/8 and 0.29042 at 16/16. The parked note in `main` is restated with three options. The
  report, 8.3 and 8.4 are corrected. mc777_102 μ0.15 R4 now FAILs (0.296) in the twin's own check.
- **Audit #1 finding 2.** `test_exact_contact_does_not_depend_on_the_facets` now uses 0.001°.
  `test_corner_measure_converged_on_the_delivered_export` asserts `CORNER_EXPORT_K == 16` and k 16 vs 64 within
  0.001 mm. Its k = 32 bound (0.0012 + 1e-5) is pinned to the observed value. The docstring says so and it is not
  used as a tolerance. Not gaming.
- **C, reproduction.** `facet_study.py <out> 4 nominal,mc777_55,mc777_102 16,32,64 corner` (27 runs) matches 8.7 to
  the printed digit: nominal Δ +0.0000/+0.0007, mc777_55 +0.0012/+0.0006, mc777_102 R4 +0.0000/+0.0010, R1
  +0.0016/+0.0008. Break and pull are identical. Exact contacts, 0 fallback poses,
  `corner_export_source = generator …` on every row.
- **Mechanics vs corner export, which the builder did not run.** `mech_vs_corner.py`: with the corner export fixed at
  k = 16, mechanics refined to k = 1/8/16 on mc777_102 μ0.15, mc777_55 μ0.30 and nominal μ0.30. Break, hold, R1, R3,
  R4 and the window R1 are **bit-identical**. `max_interf_mm` moves ≤ 0.00003 mm (check limit 0.05).
- **D.** Step/half/quarter (8.8) was not rerun (see below). In the facet and internal studies, break is identical
  across k.
- **F, gaming.** `git diff abce0bd HEAD -- px2_twin`: no change to `CORNER_CONTACT_MIN_MM`, `CORNER_TURN_DEG`,
  `CORNER_WINDOW_MM`, `R4_HELD_FRACTION`, R6 band or any limit. The only test file touched is the new
  `test_trig11.py`. The convergence tolerances were set before the runs and were not widened after the misses.
- **Rule list (line 4)** consistent with my reruns: R7 and R4 fail at μ 0.30 in all 8 geometries, R4 fails at μ 0.15
  on mc777_55 (0.2904) and mc777_102 (0.2963), and everything passes at μ 0.05. The R8 contact-statics disagreement
  is carried forward.
- **H, provenance.** All values are labelled `simulated` and μ is labelled `assumed`. Nothing is called validated.
- **E.** No geometry changed in this task. The #1 render and its findings (nose dowel on the catch flat about 1.35 mm
  from the edge break, tail dowel on flat/radius, no knife edges) still apply.
- **Tests.** Full suite: see the last line.

## Not checked, and why

- Corner k = 16/32/64 rerun on 3 of the 8 geometries (27 of 96 runs). The other five rely on the builder's table.
  The three I ran include the two that carry the misses and the R4 FAIL that flipped.
- Step/half/quarter R14 (8.8) not rerun: 72 runs, and the rework changes no solver path. I rely on 8.8 and the tests.
- Internal-increment study not rerun on the corner export. Break does not depend on the export (shown above).
- True-feature distance recomputed only for mc777_102 and mc777_55 at μ 0.15.
- 600 N (B5), B1 midarm eye, R9 Hertz on the edge break (B2): out of scope, no geometry change.
- y-direction (dowel tilt, line to point contact): 2D twin, not assessed.
- No CAD of the v3 trigger exists to compare against (G).
- `tools/latch_audit.py` draws the k = 1 outlines, not the corner export. I did not render the corner export.

## Out of scope (no effect on verdict)

- `min_push_deg` on mc777_55 μ0.30 moves 26.62 → 25.97° between mechanics k = 1 and 8. No check reads it (the
  value only reports the push angle; the threshold it is compared with internally is atan μ = 16.7°). The mechanics
  stay on k = 1.
- `latch_interference` reads 0.038 mm on mc777_102 and mc777_55 against a 0.05 mm limit, stable across k. These are
  as-built oversize instances. The 0.012 mm margin is worth a look by TRIG-02/07.

Full suite on MSI at `28470bf`: `python -m pytest -q`, **402 passed, 0 failed or errored, exit 0**
(`AUD-M2.scratch/trig11/pytest_full.log`), matching the builder's count. It took about 19 min because MSI was at
about 93 % CPU from other sessions (logged as an event).
