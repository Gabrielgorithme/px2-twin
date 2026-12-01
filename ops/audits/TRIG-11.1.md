# Audit TRIG-11 #1 — REWORK

Branch `task/TRIG-11`, commit `e2531d4f48eb`, base `80f8ee666403`. Auditor AUD-M on PC MSI, 2026-12-01.
Commit identity: all 6 commits are `px2-winder@users.noreply.github.com` (author and committer). OK.
Every number below is `simulated` (2D latch twin, rigid, Coulomb, quasi-static, 517 N at the nut), reproduced on MSI.
Scratch: `C:\PX2work\run\AUD-M.scratch\` (scripts `limit_study.py`, `probe_ns.py`, `chain_check.py`; outputs `*.json`, `*.log`).

## What it has to do (A.1, my words)

The nut is held by the sear's Ø3 nose cross dowel bearing on the hardened catch-blade insert of the nut. The sear is
held by its Ø3 tail dowel on the trigger's blade insert. Pulling the trigger rolls the tail dowel off the trigger blade's
flat, over its R `edge_break_mm` release edge, and the sear lets the nut go. Every quantity the trigger rules read
(break angle R7, hold angle R6, latch land R3, land left at half the break R4, nut-sear land R1, pull R8, N_ns, N_st)
must come from the contact as machined, true circles and true R0.1 (as-built up to R0.19) arcs. It must not depend on
how many facets the exported outlines carry. The sear–trigger contact was made exact in TRIG-01. This task makes the
nut–sear contact exact and shows that break, R3, R4, R7 and hold are converged within a stated tolerance for nominal
and the reviewer's worst 20, at μ 0.05 / 0.15 / 0.30. No check definition, corner measure or threshold may change. If
a measure must change, the lane parks it and still delivers converged geometry.

## Assumptions: mine vs the builder's

| item | primary source (mine) | builder | match |
|---|---|---|---|
| Nut catch insert | `trigger_v3._nut`: rectangle on the face plane through C_ns, normal d_ns, `ns_blade_len_in` inward, `R_p − r_c − 0.05` outward, thickness `blade_t`, all corners `_break(edge_break)`, shifted `tol_ns_face·d_ns` | `contact_features()["nut_sear"]`: face line, outer arc of radius eb centred at b − eb·t − eb·d, end line | yes. The arc and lines are those of `_break` on that rectangle. `_resolve_ns_exact` verifies them on the outline to 0.005 mm |
| Nose dowel | `P_n + tol_nose_dowel_B`, r = `dowel_d_mm/2` = 1.5 | same | yes |
| Chain actually kept | my `chain_check.py`, all 8 geometries | not tabulated | full chain (face, catch edge break, insert end) kept on all 8. The sear–trigger chain drops `spine` on mc777_55 / 102 / 95 (oversize trigger body, TRIG-01 behaviour) |
| Force directions | pull statics: u = force on the nut; `_eval_trigger_forces`: force on the sear | `-(ux,uy)` / `(ux,uy)` | yes, both consistent with their polygon branches. The inline comment at `sim.py:1541` says "force ON the sear" for a vector that is the force on the nut (comment only) |
| Load, μ, instances | 517 N; μ 0.05/0.15/0.30; `r14.jsonl` = 20 (case, μ) rows over 7 instances | same; 8 geometries × 3 μ = 24 ⊇ worst 20 | yes |
| Frames / units | B, mm, N, deg; sim internal N mirror | unchanged | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **Acceptance line 1 is not met for R3 / R4 (and R1), and the in-scope route that meets it was dismissed on a claim the data contradicts.** The task allows "an export proven converged". The report and `ops/parked/TRIG-11-corner-measure.md` say a finer export "would not stop the vertex measure moving". It does stop: from k = 8 the check's own measure is stable within 0.0004 mm, against the stated 0.001 mm tolerance. The delivered state is the k = 1 export, where the check is unconverged by 0.017 mm and **reports a PASS that is a FAIL**: mc777_102 at μ 0.15 gives R4 0.303 (k = 1) against 0.296 (converged check) and 0.2975 (true features). The question parked for Gabriel offers only "true-feature measure or vertex measure". It omits the option that changes no measure, a converged export (k ≥ 8), and it rests on the wrong premise. Required: (a) deliver R3 / R4 / R1 converged without changing any measure. One route is a converged export: show k = 8 / 16 / 32 stable within 0.001 mm on all 24 (case, μ), then make the preset/twin use that resolution or an equivalent. (b) Correct the report, convergence.md §8.4 / "Alternatives" and the parked note so the decision is put to Gabriel with all three options and the converged numbers. | Both contacts exact, check's measure at k = 1 / 2 / 4 / 8 / 16 / 32 (mm). **mc777_102 μ 0.15:** R4 0.303 / 0.313 / 0.311 / 0.296 / 0.296 / 0.296; R3 0.8660 / 0.8756 / 0.8739 / 0.8590 / 0.8590 / 0.8590; R1 1.2225 / 1.2280 / 1.2257 / 1.2257 / 1.2257 / 1.2261. **nominal:** R3 0.8813 / 0.8813 / 0.8821 / 0.8829 / 0.8829 / 0.8827; R4 μ 0.30 0.237 / 0.237 / 0.238 / 0.239 / 0.239 / 0.239. mc777_102 μ 0.05 / 0.30 R4 at k = 8 / 16 / 32: 0.358 / 0.358 / 0.358 and 0.207 / 0.207 / 0.207. Break, hold, pull and N_ns are identical at k = 16 and 32 to k = 1. Converged check minus true: R4 −0.0015 (mc777_102 μ 0.15), R3 +0.003 (nominal). This is a definitional offset; the parked question is the right place for it. | `python docs/trigger_v3/facet_study.py <out> 4 nominal,mc777_102 16,32` (my run: `AUD-M.scratch/facet_fine.json`), with `facet_study.py <out> 4 worst 1,2,4,8` for k ≤ 8; true value: `python docs/trigger_v3/true_corner_distance.py <out> mc777_102 1,8 0.15` → R4_true 0.297510 at k = 1 and 8, check 0.303 / 0.296 |
| 2 | **The new facet test is 5× looser than the stated break tolerance, and no test pins the corner measures' convergence.** `test_exact_contact_does_not_depend_on_the_facets` asserts \|Δbreak\| < 0.005° and \|ΔN_ns\| ≤ 0.5 N between k = 1 and 4. §8.3 states 0.001° as the convergence tolerance. A regression that moved the break by 0.004° under refinement (four times the tolerance) passes. Tighten it to the stated tolerance. Once finding 1 is fixed, add a test that R3/R4 at the delivered resolution match a refined one within 0.001 mm. | stated 0.001°; test 0.005°. Observed spread 0, so tightening costs nothing | `px2_twin/sims/latch_contact/test_trig11.py:146-147` |

## Checked and fine

- **C, reproduction.** Facet study rerun on MSI, 96 runs (`facet_study.py … 4 worst 1,2,4,8`). The `convergence_tables.py facet=` table is **identical row for row** to convergence.md §8.2: break / hold / pull / N_ns spread 0 in 24 of 24, fallback 0. Internal increments ×1 / ½ / ¼ on mc777_102 (3 μ): 3.745850 / 3.745728 / 3.745667° at μ 0.15, matching §8.5 exactly; fallback 0.
- **Limiting case** (my `limit_study.py`). I ran nut–sear as polygon (exact disabled) at k = 4 / 8 / 16 against exact. The polygon converges onto the exact result. mc777_102 μ 0.30: break 4.346680 → 4.342041 → 4.342041° against exact 4.342041; N_ns 793.0 → 787.8 → 787.7 against 787.7 N. Nominal μ 0.15: N_ns 750.0 at k = 4 / 8 / 16 against exact 748.6. My `probe_ns.py` traces that 1.4 N (0.19 %) residual to the polygon method's 0.05° probe rotation: the polygon normal is rotated 0.05° from the exact one (fn_x −0.0427 vs −0.0436), and the contact point moves 0.009 mm. So exact is the probe→0 limit. Pull difference 0.08 N, break difference ≤ 0.0012°.
- **D, step / increments.** Break moves within one coarse lattice step (≤ 0.00018°, under 1/5 of the tolerance). The drift is in the same direction at each halving (−0.00012, −0.00006°) on mc777_102 μ 0.05 / 0.15. That is one-directional but below lattice resolution, so not a finding.
- **Refined twice more.** k = 16 and 32 (twice past TRIG-01's k = 8), with both contacts exact: break, hold, pull, N_ns and N_st are bit-identical to k = 1 for nominal and mc777_102 at all three μ.
- **F, gaming.** No test, threshold, check, window or tolerance band is edited in `git diff 80f8ee666403 HEAD`. The only test change is the new `test_trig11.py`. The stated tolerances sit below the smallest margins: R4 0.001 mm against a 0.0025 mm margin, break 0.001° against 0.095°. They are not the largest values that pass.
- **Rule list (acceptance line 4)** reproduces: R7 and R4 fail at μ 0.30 in all 8 geometries; R4 fails at μ 0.15 on mc777_55 (0.297 check / 0.291 true). The mc777_102 μ 0.15 R4 FAIL is reported honestly in the true-feature column. R8 statics vs legacy disagreement carried forward (SUP-1796079103).
- **E, look at the part.** `tools.latch_audit` render (`AUD-M.scratch/audit/trigger_v3_candidate_contacts.png`):
  - At latch, the nose dowel bears on the ground flat of the catch insert, about 1.38 mm from the catch edge break. At break it is about 1.0 mm away, so it never rolls onto the corner.
  - At pre-break, the tail dowel sits at the start of the trigger blade's release edge break.
  - The contacts are on flats and radii, not knife edges. This task changes no geometry.
- **H, provenance.** All numbers are labelled `simulated`, μ is `assumed`, and nothing is called validated.
- **Tests.** `pytest px2_twin/sims/latch_contact`: 67 passed. Full suite: see the last line of this report.
- Output fields `ns_contact_model / ns_exact_poses / ns_fallback_poses` are present. `cad_baseline` resolves to None, so it keeps the polygon contact (tested).

## Not checked, and why

- Facet levels k = 16 / 32 were run on nominal and mc777_102 only (12 runs, about 70 s each on MSI), not on all 24. Finding 1 asks the lane to do all 24.
- True-feature corner distances: I recomputed only mc777_102 μ 0.15 (k = 1 and 8). For the other 23 I rely on the builder's table.
- Internal-increment study: mc777_102 only. My case filter named only that instance, so nominal was not run. Step-mode R14 was not rerun; I rely on the builder's §8.5 and the passing tests.
- 600 N (B5), the B1 midarm eye and R9 Hertz on the edge break (B2): out of scope here, with no geometry change.
- The latching and firing phases still use `relax()` on polygons. Only the pull statics use exact contacts. The R3 latched pose comes from `relax()`, which the facet data show is stable, but I did not audit `relax()` itself.
- y-direction (dowel tilt, line contact turning into a point contact across the cheeks): 2D twin, not assessed.
- No CAD of the v3 trigger exists to compare against (G). The generator is the only geometry source.

## Out of scope (no effect on verdict)

- `sim.py:1541` comment: "normal chain (nut) -> dowel = force ON the sear" sits next to a negated vector that is the force on the nut. The maths is right; the comment misleads.

Full suite on MSI at `e2531d4`: `python -m pytest -q`, 371 passed, 0 failed or errored, exit 0 (`AUD-M.scratch/pytest_full.log`). The count differs from the report's 348 because of the merged `origin/main` tests.
