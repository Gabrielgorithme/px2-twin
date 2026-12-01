# Audit TRIG-01 #1 — PASS
Branch `task/TRIG-01`, commit `a2f3e45a44`, base `d2976cb52e`, audited 2026-12-01 03:37–05:15 on Winder by AUD-W.

Verdict in one line: the break angle no longer depends on the step or on the hold lattice, on the submitted commit, in every case I ran (30 of 30, of which 6 are mine and not the builder's); the break sits exactly where a closed-form friction balance puts it; no check, threshold or test was touched; the suite is green. Three things in scope do not block and need a follow-up (N1 to N3): the report leaves out results of shipped presets that moved, one number is called "measured", and the suite now takes four times as long.

Every number below is `simulated` (2D latch twin, rigid parts, Coulomb friction, 517 N at the nut) unless marked `assumed`. Frame B, mm, N, deg.
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, `S` = `C:\PX2work\run\AUD-W.scratch\T1` (my scripts and outputs, not in git). The as-built instances are the reviewer's files, copied read-only from OneDrive to `audit_out/review_runs/` in my clone.

## What it has to do (A.1, my words)
At 517 N the string turns the nut open, the nut bears on the sear nose dowel, and the sear tail dowel (Ø2) rests on the trigger blade: ground face, then a stoned edge break (R0.1 nominal, 0.05–0.20 in the instances), then the spine. A finger turns the trigger slowly and can only push. On the face the load line passes on the closing side of the trigger pivot (hold −4.5°), so the finger works against it. Once the dowel is on the edge break the normal swings; when the reaction, tilted by the friction angle against the slide, passes the trigger pivot, the trigger runs ahead of the finger and the sear lets go. That angle is a property of the geometry, μ and the load. It must not depend on the output step, the travel step or any internal increment, and R3, R4, R7, which are read at or relative to it, must not either.

Loads and paths: 517 N horizontal on the nut at the string height; nut → nose dowel → sear → tail dowel → blade → trigger pivot; sear and trigger return springs (constant torques, preset). Friction 0.05 / 0.15 / 0.30 at both contacts. Nothing geometric is changed by this task (`data/` untouched), so section E (part sanity) has no part to look at.

## Assumptions: mine vs the builder's
| Point | Mine | Builder | Difference |
|---|---|---|---|
| What "break" is | first trigger angle where no non-negative finger torque holds the trigger, or contact is lost | same (`_static_hold`, `_pull_pose`) | none. Checked against a closed form, see C3 |
| Friction direction | against the actual slide at both contacts, so more friction breaks later | same | none. Mutation with the sign flipped fails 4 tests (C8) |
| Which cases | reviewer's worst 20 = 20 (case, μ) rows over 7 instances in `r14.jsonl`, plus nominal | nominal + those 7 at 3 μ = 24 | none. I added mc777_16 and mc777_190 (named in review B4, not in the list) and 12 instances nobody picked |
| Which code the acceptance runs were made on | the submitted commit, committed constants | one commit earlier, hold lattice 2^-8; final code on nominal only (declared) | closed by my reruns (C1, C2) |
| String torque on the nut | — | 517 N × (string height − nut pivot height), inherited from the old evaluator | not this task's; inconsistent with the string travel the same solver computes, see O1 |
| Pin friction at the three pivots | exists | not modelled, not listed | `assumed` zero. About 47 N·mm at the trigger pivot (0.15 × 210 N × 1.5 mm) against a slope of about 870 N·mm/° near the break: order 0.05° later. Hand estimate, O5 |
| Shipped presets | every moved result declared | one declared (frozen break) | N1 |

## Findings
None that block.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | — | — | — |

## Defects that do not block (in scope, follow-up requested)

**N1. The report does not declare every result of a shipped preset that moved** (the supervisor's third question: the answer is no). It names one: `frozen_2026_11_29` break 7.75 → 7.998°. Full list, base → this commit, full twin run of each preset:

| preset | break deg | latched nut angle deg | peak pull N | hold angle deg | latched N_st N | overtravel mm | other |
|---|---|---|---|---|---|---|---|
| `frozen_2026_11_29` | 7.75 → 7.9976 | −0.3994 → −0.4634 | 17.67 → 17.63 | 1.82 → 1.83 | 601.3 → 602.2 | 2.3149 → 2.3050 | string lift 0.1755 → 0.1679 mm; μ_min 0.0317 → 0.032 |
| `frozen_cad_nut_z16` | **7.75 → 8.2520** | 10.6118 → 10.5626 | 11.51 → 11.48 | 1.81 → 1.83 | 382.1 (same) | 3.3822 → 3.3672 | N_ns 791.7 → 791.6 |
| `cad_baseline` | 7.75 → 7.7441 | −0.3905 → −0.4634 | 35.27 → 35.17 | 1.81 → 1.83 | 1226.8 → 1229.2 | 2.9168 → 2.9055 | Hertz 1865.4 → 1865.5 MPa |
| `trigger_v3_candidate` (μ 0.15) | 3.375 → 3.7571 | 0.0568 → 0.0039 | 27.67 → 27.51 | −4.68 → −4.50 | 216.5 → 218.2 | 2.2399 → 2.2007 | R4 check 0.409 → 0.320 (limit 0.3) |

No check changes status in any of the four (the three old presets keep their FAILs, the candidate keeps all PASS). The candidate's moves are in the report, except that its "before" column is the faceted intermediate (0.405 / 0.322 / 0.292), not `origin/main` (0.409 at μ 0.15).
Reproduce: `%PY% %S%\run_preset.py <tree> <preset> <out.json>` on a `git archive d2976cb52ef7` tree and on the clone, then `%PY% -I %S%\diff_presets.py`.
Why it does not block: nothing changes status, the old presets are the design being replaced, and the table is now on record here. Follow-up: copy it into the lane's report or the handoff.

**N2. One simulated number is called "measured".** `ops/reports/TRIG-01.md` line 94: "measured earlier: reduces, does not remove (k = 8 vs 16 still 0.04° apart)". It is a simulated comparison of export resolutions. The word is reserved for physical measurements (CLAUDE.md; same slip handled for CAD-00 by request CAD-1796080841).
Reproduce: `git grep -n -i "measured" a2f3e45 -- ops/reports/TRIG-01.md`.
Why it does not block: one word in a table of rejected alternatives, and the report's header labels every number `simulated`. Follow-up: replace by "simulated earlier".

**N3. The full suite takes four times as long.** Same PC, same night, back to back, both while four study workers of mine and other lanes' sweeps were running (CPU at 100 % at 03:57):

| | tests | wall time |
|---|---|---|
| base `d2976cb` | 46 passed | about 8 min 40 s (started 04:21, ended 04:29:42) |
| this commit | 60 passed | 34 min 0 s (03:46:48 → 04:20:48) |

Of the 25 extra minutes, about 9.5 are the 14 new tests (`test_break_is_independent_of_the_hold_lattice` 105 + 109 s, `test_more_friction_never_breaks_earlier` 102 s, step independence 89 + 82 s). The rest is existing tests on the three old presets, which have no exact features and go through the polygon contact at every hold-lattice point up to about 8°: `test_latch_geometry_frame_b_alignment_and_phase_continuity` 89 → 292 s, `test_latch_contact_baseline_vs_frozen` 52 → 188 s, `test_end_to_end_golden_presets` 58 → 178 s, `test_cycle_trajectory_continuity` 30 → 88 s. A single run of a frozen preset goes 24 → 58 s; the lane's "minutes each" is per test, which runs it several times, not per run. The builder's 27 min is consistent with mine.
Reproduce: `%PY% -m pytest -q -p no:cacheprovider --durations=25` in the clone and in the base tree.
Why it does not block: green, and the acceptance asks for green. It costs every lane on every submission, on a PC already saturated at 01:30. Follow-up: a task to make the polygon pull path cheaper (not by coarsening the lattice), or to mark the slow preset tests so lanes outside TRIG run them once.

## Checked and fine

**C1. R14, step (the acceptance), on the submitted commit and committed 2^-6 lattice.** Travel / trigger step 0.05 mm / 0.125°, half, quarter. 30 (case, μ): the builder's 24 plus mc777_16 and mc777_190. Break, R3, R4, R1, hold angle, peak pull, N_ns, N_st: bit-identical at the three levels in 30 of 30. Contact model `exact`, 0 fallback poses, captured and released in all 90 runs. My numbers equal the builder's table to the last digit (nominal 3.376221 / 3.757080 / 4.306641°, R3 0.881, R4 0.377 / 0.320 / 0.238).
`%PY% %S%\aud_study.py %S%\out\step.json 4 step "nominal,pivot_nut[z]-0.048,mc777_55,mc777_102,mc777_163,mc777_131,mc777_95,mc777_193,mc777_16,mc777_190"` then `%PY% -I %S%\summ.py %S%\out\step.json`
This is by construction as much as by test: the output step no longer enters the solve (the hold lattice is fixed and nested in every grid), and the travel step only reaches the latching phase, whose pose is then re-solved. The tests that can actually fail are C2 and C4.

**C2. Hold lattice 2^-6, 2^-8, 2^-10°, same 30 (case, μ), submitted commit.** Same eight quantities bit-identical in 30 of 30; `exact`, 0 fallbacks. Same command with `lattice` and `out\lattice.json`.

**C3. The break is where the physics puts it (my own derivation, independent of `_finger_torque`).** A trigger loaded by the dowel, its return spring and the finger runs away when tan(neutral angle) = μ + τ_return / (N_st · arm). At the last held lattice point and the first not-held one:

| μ | neutral angle at break−2^-12° / at break | closed form | solver finger force |
|---|---|---|---|
| 0.05 | 4.9020 / 4.9058° | 4.9045° | +0.0049 / −0.0024 N |
| 0.15 | 10.7918 / 10.7956° | 10.7944° | +0.0044 / −0.0021 N |
| 0.30 | 19.4531 / 19.4571° | 19.4552° | +0.0029 / −0.0026 N |

The closed form is bracketed by the two lattice points at all three μ; the contact is on the release-edge break each time. `%PY% %S%\cone.py`

**C4. Every internal increment halved twice (standard D), from the committed lattice**, nominal, mc777_55, mc777_190 at 3 μ: 8 of 9 move by at most one break-lattice step (0.000244°), always earlier, as the lattice refines. mc777_55 at μ 0.15: 3.705078 → 3.704956 → **3.696533°** (−0.0085°), R4 0.297 → 0.298. This is the builder's declared miss, same numbers; they traced it to a vertex change of the still-faceted nut–sear contact (TRIG-11 by the supervisor's direction of 00:30). I did not retrace the cause. 0.0085° is 0.23 % of the break. `... aud_study.py %S%\out\internal.json 4 internal "nominal,mc777_55,mc777_190"`

**C5. Twelve instances nobody selected** (mc777_0, 25, … 275) at 3 μ, lattice 2^-6 and 2^-8: break, R3, R4, hold, N_ns, N_st identical in 36 of 36; `exact`, 0 fallback poses. Peak pull differs in one instance (mc777_75: 17.59 / 17.61 N at μ 0.05, 26.58 / 26.60 at 0.15, 36.04 / 36.05 at 0.30): the peak is sampled on the hold lattice and a finer lattice finds 0.1 % more. Not one of the four quantities in the acceptance, and inside R14's own 1 % force tolerance. `... aud_study.py %S%\out\sample.json 4 lattice "mc777_0,...,mc777_275" 1,2`

**C6. The old presets are not sitting on a lattice artifact.** They keep the polygon contact, and the builder warns that facet spikes remain there. `frozen_2026_11_29`: 7.997559° at 2^-6, 2^-8 and 2^-10. `frozen_cad_nut_z16`: 8.251953° at 2^-6 and 2^-8. `cad_baseline`: 7.744141° at 2^-6 and 2^-8. So going back to 2^-6 did not pick a lattice that hides a spike in any shipped preset. `%PY% %S%\run_lattice.py <preset> <6|8|10> <out.json> noconv`

**C7. The pre-break frame (supervisor's first two questions).**
- It is a pose the solver solved, by the same `_pull_pose` contact solve as every other pose, at the last angle of the 2^-6 hold lattice that the hold test accepted. For the frozen preset that is 7.984375° (frame shows 7.984), 0.0132° before the break at 7.997559°. It is not interpolated. It is not the last point of the break lattice (7.997314°); "pre-break" here means within one hold-lattice step.
- It lies on the smooth continuation of the grid poses: sear −1.369 / −1.402 / −1.436 / **−1.468**, nut 0.223 / 0.259 / 0.295 / **0.330**, finger 1.31 / 0.90 / 0.49 / **0.12** N at 7.25 / 7.5 / 7.75 / 7.984°. Trigger-pull frames stay monotone.
- It is a frame only. The pull curve is unchanged, and no check reads it except the "whole creep" figure in a note.
- The test: `tests/` has no diff against the base, bound 5.0 unchanged. I recomputed the test's quantity from the frames: 4.692 on base, 5.023 on this commit with the last frame removed, 4.789 as committed. The three figures in the report are right.
- On its merits: before, the animation left for the firing frames from the last grid point (7.5° on base with the break reported at 7.75), up to one step early. Starting from the last held pose is the truer picture. I agree with the lane.
- What stays weak is the test, not the frame: the 5.0 bound has 0.21° of margin and measures the first `relax(2)` firing frame (trigger 7.984 → 12.718°), which is pseudo-time, not physics.
`%PY% -I %S%\frames.py`, and `%PY% -I %S%\anim_step.py` (same interpolation as the test, on the saved runs).

**C8. Gaming (F).** `git diff d2976cb52ef7 HEAD --stat -- tests tools data px2_twin/core docs/trigger_v2 pyproject.toml` is empty. In `sim.py` 15 lines are removed: the polygon probe block of `_eval_trigger_forces` (kept as fallback, re-indented) and the version string. `TOL`, `CORNER_CONTACT_MIN_MM` (1.0 / 0.3), `CORNER_TURN_DEG`, `CORNER_WINDOW_MM`, `R4_HELD_FRACTION` (0.5), `R6_BAND_DEG`, `CONV_TOL` are unchanged. The moves go against the design where it matters: R4 at μ 0.15 0.409 → 0.320, and the break at μ 0.30 leaves the R7 band. The lattice decision is in the decisions log (02:06) with its reason.
Tests bite: with the friction sign flipped at the sear–trigger contact in a scratch copy, `test_more_friction_never_breaks_earlier`, both energy tests and the force-spike test fail.

**C9. Energy (conservation check).** My own path integral over 0–3.25° of trigger, 1/64° spacing: finger work equals string work (through the nut torque arm) + springs + μ·N·|slip| at both contacts to within 0.01 N·mm at μ 0, 0.15 and 0.30 (totals 20.58, 63.70, 113.95 N·mm). The statics are internally consistent. Against the string's actual travel they are not: see O1. `%PY% %S%\energy.py`

**C10. Suite.** 60 passed on the submitted commit (N3 for the time). Commits: 18, all `px2-winder` with the noreply address as author and committer. No file over 25 kB added, nothing personal in the diff. Clone left unmodified (`git status` clean).

## Out of scope (does not change the verdict)

**O1. The string torque and the string travel disagree by 25 %.** The force balance takes the string torque on the nut as 517 N × 8.5 mm (string height above the nut pivot). The pose solve of the same code moves the string 6.33 mm per radian of nut rotation (0.00786 mm for 0.0712° between 0 and 1° of trigger). With the real string travel the μ = 0 work balance is off by +17 % over 0–1° and +15 % over 0–3.25° (finger 20.58 N·mm against 17.48). One of the two is wrong: either the nut face is not vertical where the string sits and the torque is about 25 % lower (then N_ns, N_st, the pull and every Hertz figure drop with it), or the string rides with the nut and the displayed string position is wrong. The formula is inherited from the old evaluator; the builder's energy tests cannot see it because they use the torque arm on both sides. It does not move the break (the break is a change of sign of a lever arm, C3). It does scale R8 and R9. This belongs in TRIG-12, which is the work-balance task. `%PY% %S%\energy.py`, columns "string F*dx" and "via nut arm".

**O2. The twin still shows the trigger-pull check green on the smaller of two pulls.** `latch_trigger_pull` reads the old evaluator: 27.5 N at μ 0.15, 37.3 N at μ 0.30. The statics that now decide the break give 33.8 and 58.6 N at 0° of trigger (limits 30 and 45). I reproduce the statics values (33.83 / 31.61 / 29.39 / 25.42 N at 0 / 1 / 2 / 3°, μ 0.15) and they satisfy the work balance of C9; the old evaluator's 27.5 N at 0° is 6.3 N below them. Declared by the lane, decided by the supervisor at 23:57 (R8 judged on the larger pull until TRIG-12). Until then the scorecard is green where the stricter number fails.

**O3. "Relies on oil" is not enough for R4.** Over the 22 geometries I ran (nominal, the 7 worst-list instances, mc777_16, _190, and 12 unselected):

| μ | break deg | R7 > 4° | R4 mm | R4 < 0.3 | R3 mm |
|---|---|---|---|---|---|
| 0.05 | 3.099–3.494 | 0 of 22 | 0.327–0.391 | 0 of 22 | 0.790–0.915 (1 below 0.8: mc777_250) |
| 0.15 | 3.510–3.901 | 0 of 22 | 0.266–0.334 | **5 of 22** (mc777_250 0.266, _190 0.288, _55 0.297, _16 0.299, _175 0.299) | same |
| 0.30 | 4.104–4.500 | 22 of 22 | 0.177–0.254 | 22 of 22 | same |

The report lists one R4 failure at μ 0.15 (its 8 geometries) and says the contact relies on oil for R4 and R7. Among the 12 instances nobody picked, 2 fail R4 at μ 0.15, and nominal sits at 0.320 against 0.3. So the oiled case does not pass over the tolerance band. The standard allows "passes oiled, fails dry" on this contact and nothing wider. For TRIG-04 / 06 and for the supervisor's oil decision; the 900-run set has to be rerun with this solver before any pass rate is quoted.

**O4. R14 as the twin implements it still fails on the latching side.** The minimum push angle moves with the travel step in all 30 (case, μ): 0.17–0.50° between step and quarter step (mc777_131: 26.511 / 26.180 / 26.013°), above the check's 0.2° tolerance between step and half step in 8 of the 10 geometries. `frozen_cad_nut_z16` keeps `latch_convergence` FAIL for that reason (26.15 vs 25.81), as on base. The limit is 12°, the review called these harmless, and the acceptance names break, R3, R4, R7 only. The lane says the latching phase still uses `relax()` but gives no number.

**O5. Pin friction** at the pivots is not in the model (see the assumptions table). Hand estimate, `assumed`: the break about 0.05° later at μ 0.15.

**O6.** The exact-contact chain is fitted with a 0.005 mm tolerance and a 0.003 mm guard; both are solver constants labelled `assumed` in the report. No pose fell back to polygons in any of my 279 study runs, so the "mixed" path is untested on real instances apart from the unit test.

## Not checked, and why
- The 900-run tolerance set with the new solver: about 7 h at this PC's load. 22 geometries only (O3).
- 600 N: not in this task's acceptance (B5 is another task). Nothing here was run at 600 N.
- `facet_study.py` (export facet resolution k = 1, 2, 4) and the builder's section 5 figures: not rerun, time.
- The cause of the mc777_55 miss (C4): I reproduced the number, not the trace to the nut–sear vertex.
- All-increments study on 3 of the 8 geometries only; lattice 2^-10 on the old presets for `frozen_2026_11_29` only.
- The exact features against the CAD export: the builder's fit test compares them with the spec's own outlines (it passes in my suite run); I did not compare the spec with the CAD again, since no geometry changed.
- How the extra frame looks in the viewer: I cannot look at a screen. Checked numerically only (monotone, on the pose curve).
- Third direction (tilt along y, dowel end contact), elastic deformation, the real shape of a hand-stoned edge: outside a 2D rigid model.
- The MSI: not run there.
- Whether `tests/test_trajectory_continuity.py` should keep a 5.0 bound with 0.21° of margin: a question for the lane that owns the test.
