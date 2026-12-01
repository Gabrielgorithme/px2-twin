# Audit TRIG-12 #2 — REWORK

Branch `task/TRIG-12`, commit `3b71713` (base `6bd16c0`), 2026-12-01, auditor AUD-W on WINDER. Re-audit after TRIG-12.1 (AUD-W2, rework, F1–F4).
Commit identity: all 9 commits since base are px2-winder@users.noreply.github.com, author and committer (`git log 6bd16c07334a..HEAD --format='%ae %ce'`).

Scratch: `C:\PX2work\run\AUD-W.scratch\TRIG12\` (`repro\` = `git archive HEAD`, `aud\` = my scripts and logs). From the clone root `C:\PX2work\wt\AUD-W`:
- `set PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`
- `set A=C:\PX2work\run\AUD-W.scratch\TRIG12\aud`

All forces and pulls below are `simulated` (2D latch twin). Finger positions, springs, friction and every R9 constant are `assumed`. Geometry read from the snapshot is labelled CAD. Nothing is validated.

**In one line:** the physics, the governing rule and R8 are right now and reproduce bit for bit. Three things in scope are not done:
- the R9 restatement leaves out figures that are in the branch, and one verdict flips (F1);
- no test sees the sim's reported pull or forces revert to the old evaluator (F2);
- three committed JSON files are CRLF (F3).

All three are small fixes.

## What it has to do (A.1, my words)

The string (517 / 600 N) pulls forward in the NutV2 groove and turns the nut open about its bore. The nut leans on the sear, the sear on the trigger, and the finger holds the trigger. The pull is the finger force that starts the release: the peak over the travel to the break. It includes:
- Coulomb friction at both contacts, against the sliding of the solved release motion;
- the two return springs (not in the CAD, so `assumed`).

The task has to:
- say which of the two evaluators is physically right, with an independent virtual-work check (both models equal at μ 0);
- take the string torque from the CAD nut face;
- report R8 as D5 writes it, at both loads and three frictions, over a finger band on the real blade, with springs ×0 / ×1 / ×2;
- restate N_ns, N_st, R9 and Hertz with the right arm;
- make nothing about R8 easier unless the CAD shows it.

## Assumptions: mine vs the builder's

| Item | Mine (primary sources) | Builder | Agree? |
|---|---|---|---|
| String arm | From the snapshot (`latch_polygons.parts.NutV2-1`): the R 2.75 groove arc (faces y ±3.4) and the R 2.25 arc (slot walls y ±1.5) are concentric about B(−184.1053, 25.0831). A string free to roll bears along the common normal, so the force passes through the groove centre: arm 9.0831 about the z 16 bore. The string's slope to the cams (z 25.389, 116 mm span) adds about 1.4 N vertical × 1.88 mm, which is 0.05 %. | 9.0831 (CAD); 8.0831 about z 17 | yes |
| Finger seat | Concave R 26 front edge about B(−190.9867, −23.4156); vertical tangent at B(−216.9867, −23.4156), arm 29.4156 for a −x pull | same; band s ±9 mm (18 mm pad); upper limits at the smallest arm (19.22, force normal to the edge); lower limits at the bottom of the edge (45.68, along x) | yes (#1 F1 closed) |
| D5 | 15–30 N at μ 0.15; ≥ 10 at μ 0.05; ≤ 45 at μ 0.30; at 517 and 600 N (`00_constraints.md` D5) | same | yes (#1 F4 closed) |
| Friction sense | Against the solved slip. v3: slip_ns +0.378, slip_st +18.06 mm/rad. As-built: slip_ns −0.099 mm/rad (the nut opens, the hold is self-opening), so its pull sense is (−,+). Both signs are definite. | same | yes |
| Springs | Not in CAD (CAD-09); preset constant torques | same, with spot-face equivalent | yes |
| R9 figures on file | Everything in the branch after the 14:30 merge: 02_profiles and 05_review (merged v3), the TRIG-03 report, and **ops/audits/TRIG-03.2.md** | 02_profiles, 05_review, TRIG-03 report; the merged v3 nut-blade rows are replaced by TRIG-03 A2's | **no: F1** |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **R9 restatement incomplete, and its headline "No verdict flips" is wrong against the figures in the branch (acceptance line 9; #1 F3 not fully closed).** `pull_model_r9.py` restates a hand-picked list (`FIGURES`). Two sets of figures in the branch are missing. **(a)** Audit TRIG-03.2. It was committed at 14:18, after the table was written (14:03–14:08), but it was merged into this branch at e770aec (14:30) before the final report commit (14:38). Its F4 shows that A2's 9.35 MPa bond alone holds only on the nominal footprint, and its F3 gives the shoulder flat with the brief's 0.1 breaks. **(b)** The merged v3 nut-blade figures, which audit #1 F3 named as an example ("R9c nut bond 13.8 → 14.7"); the table replaced them with TRIG-03 A2's, a branch design in rework. The report, pull_model.md §4.2 and request SUP-1796130560 tell TRIG-03 "9.987 MPa, PASS, 0.13 % margin". That is the nominal-footprint figure an open audit has already set aside. | Builder's own factor, N_ns 600 N μ 0.30: 985.3 / 922.5 = 1.0681. **R9c A2 bond alone, generated flat floors: 9.91 → 10.58 MPa > 10, PASS → FAIL (a flip).** Width 6.4: 10.22 → 10.92. Merged v3 bond alone at release (05_review B3): 13.8 → 14.74. R9b A2 shoulder flat (brief 0.1 breaks): 290 → 310, 334 → 357 against 250. Merged v3 R9b nut blade: 103 → 110 (PASS). | `%PY% %A%\r9_missing.py`; `findstr /n "9.91 10.22" ops\audits\TRIG-03.2.md`; `findstr /n /c:"No verdict flips" ops\reports\TRIG-12.md docs\trigger_v3\pull_model.md` |
| F2 | **No test fails if the sim's reported pull and forces revert to the legacy evaluator (safety item; standard: tests fail when the feature is broken).** The new tests call `governing`, `force_envelope` and `seat_is_cad` directly; mutations M1–M3 of those are caught. Nothing runs `auto_test` or `LatchContactSim.run` and checks what it reports. These are the numbers the scorecard row `latch_trigger_pull`, the Hertz row, `peak_trigger_pull_N` and every sample's `N_ns_N` / `N_st_N` come from. The only other readers are `test_sim.py` (frozen preset, 5 < peak < 45, row PASS) and `test_cycle_contract.py` (frame vs peak consistency), and neither can tell which model fed them. A refactor (TRIG-14, a TRIG-18-style speed-up) could silently put the row back on 27.5 N. That is the regression this task exists to prevent. | M4′ (all three feeds of the peak and the forces reverted to legacy: `latched_fi`, `record()`, scan lattice): v3, 517 N, μ 0.15 run: the reported peak goes **35.89 → 27.51 N** (the old evaluator's value), and the latched N_ns / N_st go 804.5 / 295.8 → 753.1 / 218.2 N. **`test_trig12.py`: 12 passed (not caught).** M5 (only the latched forces reverted, so the Hertz row reads legacy again): 12 passed, not caught. By grep, `test_sim.py` and `test_cycle_contract.py` are the only other tests that read these outputs, and they cannot see the difference (above). | `cd %A%\..\repro` then `%PY% %A%\mutate2.py .` (M4′) and `%PY% %A%\mutate.py .` (M1–M5); logs `%A%\mutate2.log`, `%A%\mutate.log` |
| F3 | **Three committed outputs are CRLF.** `.gitattributes` is `* -text`; the repo is LF. CRLF has cost CORE-02 #1, CORE-03 #3 and CORE-20 #1 a full audit cycle each, and CORE-29's planned test (`*.json` under docs/) would fail on these. The writers use `write_text` without `newline="\n"`, so the bytes depend on the PC. The first submission's LF commit (b597a42) converted `pull_model_cases.json` and `pull_model_tables.json` by hand. The rework regenerated `pull_model_cases.json` on Windows, so it is CRLF again. `pull_model_study.py` has the same writer. | `pull_model_cases.json`, `pull_model_r8.json`, `pull_model_r9.json`: `i/crlf`. Content identical to my regeneration once CR is stripped. | `git ls-files --eol docs/trigger_v3/`; `git show --stat b597a42` |

What closes them (my view; the lane decides):
- **F1.** Add the rows (TRIG-03.2 F3 and F4; the merged v3 nut blade R9b and R9c, or say in one line why the merged design is not restated). Correct "No verdict flips" and the R9c line. Tell TRIG-03 the generated-floor figure too: a new request, or an amended SUP-1796130560.
- **F2.** One test on a real v3 run (`auto_test`, μ 0.15, 517 N, about 30 s), asserting:
  - `peak_trigger_pull` equals the largest of `peak_models`, and is above legacy;
  - `latched_fi["N_ns"]` and `["N_st"]` are ≥ every model's latched forces;
  - `pull_model_governing` is not `legacy` while `string_seat_is_cad` is false.
- **F3.** `newline="\n"` in the four writers; recommit the three files with `git diff --ignore-cr-at-eol` empty.

## Earlier findings (audit #1)

| #1 | Status |
|---|---|
| F1 finger band | **Closed.** Band centred on the rearmost point of the CAD R 26 edge, ±9 mm of arc (an 18 mm pad, wider than the 15 mm asked for), with the band-width sensitivity tabulated. Upper limits at the smallest arm in the band, taking the smaller of normal and −x (19.223 mm, ×1.977). Lower limits at the largest arm anywhere on the edge (45.684, ×0.832). My own geometry gives the same seat and the same arms. The as-built 600 N μ 0.15 cell I would have flagged (28.4 PASS) now reads 45.6 FAIL. |
| F2 governing rule could lapse on an audit | **Closed in code.** `seat_is_cad` (contact arm within 0.05 of 9.0831 and string off the floor) decides, not a verdict. It is false on both presets (v3 6.329 on the floor; as-built 8.475). The scorecard note and the schema say so. Mutations M1 (governing = statics only), M2 (floor ignored) and M3 (no friction senses in the envelope) each fail the new tests. What is still missing is a test at the run level: F2 above. |
| F3 R9 not restated | **Partly closed.** The table exists and its arithmetic is right: every row checked, e.g. 4013 × √1.751 = 5310, 1363 × √1.377 = 1600, 9.35 × 1.0681 = 9.987. It is incomplete: F1 above. |
| F4 R8 quoted wrongly | **Closed.** D5 quoted as written in the report and in §6. The lower bound is judged on the smallest model at the lightest finger position. |

## Checked and fine

- **Reproduction (C).** In a `git archive` copy (4 workers, 2 min 20 s), `pull_model_cases.py` gives a JSON **byte-identical** to the committed one: 18 runs, all released, breaks and peaks as in §6. Then `pull_model_r8.py` and `pull_model_r9.py` both give **byte-identical** JSON. Their printed tables match §5 and §6: seat arm 29.4156, upper arm 19.223 at s +9, lower 45.684, peak vs trigger 0 max |diff| 0.0 N. `pull_model_tables.json` and `pull_model_study.py` are unchanged since audit #1 reproduced them. (`%A%\cases.log`, `%A%\r8.log`, `%A%\r9.log`)
- **Convergence (D) of what the rework adds** (envelope, the four models at trigger 0). I halved the latch travel step twice (0.05 → 0.0125) and the release-derivative increment `PULL_DIFF_DEG` twice (2⁻⁹ → 2⁻¹¹).
  - v3, 600 N, μ 0.15 and 0.30: every model's F and both envelope forces are identical to the printed digit (e.g. CAD arm 41.042 / 71.770 N; N_ns 933.66 / 985.35; N_st 343.48 / 379.25). dn moves −0.0797 → −0.0800 with no effect, since only the sign of the slip enters.
  - As-built, 600 N, μ 0.15: the CAD-arm model and the envelope are unchanged; the contact model moves 21.561 → 21.565 N.
  - (`%PY% %A%\conv_env.py trigger_v3_candidate 600 0.15 0.30`, `%A%\conv_env_v3.log`, `%A%\conv_env_ab.log`)
- **Physics.** The friction senses are determinate on both presets (slips above). The as-built pull correctly takes (−,+), its solved sense: 19.97 N at 517 N μ 0.15. With (+,+) it would be 23.72 N, but that is not the motion.
  - The envelope is never below legacy, by construction (legacy is among the governing keys) and by test.
  - Rest-sense N_ns with the CAD arm equals legacy × 9.0831/8.5, as the report says (1.0681–1.0683).
- **R8 table.** Spot-checked against `pull_model_r8.json`:
  - v3 517 N μ 0.15: 35.89 × 1.9768 = 70.95, upper FAIL;
  - v3 517 N μ 0.05 at ×0: 11.7 × 0.8318 = 9.73, FAIL < 10;
  - as-built 600 N μ 0.15: 23.06 × 1.9768 = 45.6, FAIL.

  Nothing got easier than the first submission. The infeasibility note (arm range 2.38 against D5's 2.0) checks: 30 × 19.22 = 577 N.mm < 15 × 45.68 = 685 N.mm.
- **Levers (§7).** Recomputed by hand from the printed stage ratios:
  - −0.321 N per −1 % at μ 0.15 = 0.894 × 35.89 / 100;
  - 1.17 N per mm/rad = 0.15 × 296 / 38;
  - 18.4 % to reach 30 N;
  - 1364 → 741 N.mm for a ±4.5 mm groove.
- **Hold test on the contact arm.** The break is 0.05–0.07° later than TRIG-01 and 0.06–0.08° later than with the CAD arm. That tightens R3, R4 and R6 (larger windows). It eases R7's lower bound (2°, ≥ 1.5° in tolerance) by about 0.06°, against at least 1.29° of margin (the smallest μ 0.05 break in TRIG-01's 22 geometries is 3.287°, `docs/trigger_v3/convergence.md` §6). No verdict can flip.
- **Tests (12, `test_trig12.py`)**: 12 passed, 1 min 31 s (`%A%\test_trig12.log`). The work-balance test fails on the flat arm (+17 %), as audit #1 found.
- **Gaming (F).** Since base, no existing test, threshold, limit or check definition has changed: only `sim.py`, `schema.py`, the new `test_trig12.py` and docs. The `latch_trigger_pull` limits (5–45 / 70) and the Hertz 450 are unchanged. The row now reads 35.9 N on v3 against 27.5 N on main.
- **Springs (05:00 line).** The springs are constant torques: rate 0, preload as torque, line of action given for the trigger (spot face, 8.33 mm), unknown for the sear. Sources are given and labelled `assumed`. R8 is given at ×0 / ×1 / ×2 at both loads.
- **Provenance (H).** Labels are consistent; "validated" does not appear.

## Out of scope (do not change the verdict)

- **The sim's trigger outline is not the CAD blade.** Both presets use `CadSnapshot.latch.trigger_poly_rel`. At trigger 0 its front edge lies 1.52 mm behind the CAD R 26 edge at the finger seat and up to 2.2 mm behind at the bottom. Near z −9 it is 1.4 mm ahead (v3 up to 5.5 mm, the pad). It is a different outline, not a rotation. R8 takes its arms from the CAD edge, as the 02:25 SUP line asks, so R8 is right. What the viewer draws is the old blade. For TRIG-14 / VIS. (`%PY% %A%\trig_outline.py`, log `%A%\trig_outline.log`)
- **The viewer now draws the envelope as each frame's contact force.** `cycle.js` and `latch_xz.js` label `N_ns_N` / `N_st_N` as "N nut-sear (along fn_ns_B)". After this branch they are the envelope over friction senses: 804.5 N at rest sense, where the pulling state is 728.1 (CAD arm). The builder says so in "For the next lane", but no VIS request was filed. A request is due under North Star §6.
- **The scorecard row `latch_trigger_pull` shows PASS on v3** (35.9 N at r 38 against its own 45 N) while R8 per D5 is FAIL everywhere. The row's definition is not this task's to change, and the builder states the discrepancy. The supervisor may want a D5 row; adding one would be a tightening.
- **R9c at 9.987 against 10 is TRIG-03's to settle**, with its own geometry; F1 is only about what TRIG-12 reports.

## Not checked, and why

- **Full suite: not run by me.** At 15:03 Winder was running BAL's and STR's full suites and VIS's mutation runs; the task notes allow one pytest at a time per lane. The builder ran the full suite on fe954f3 (exit 0, 22 min 31 s). Since then:
  - the latch code is unchanged (`git diff fe954f3 HEAD -- px2_twin/sims` is empty);
  - the merge added the 3D viewer, `drift.py` (4 lines) and `mesh_pipeline.py`;
  - the builder ran the viewer, drift and cycle-contract tests after the merge (168).

  The rework must run it anyway.
- **TRIG-14 geometry.** The NutV2 outline about the bore was not run, so `seat_is_cad` has never been true on a real run. The "largest of four" is a bound on the string torque, not on the pull (audit #1, out of scope).
- **The trigger's rest angle against the CAD saved pose.** The trigger is rotationally free in the CAD, and the arms move about 0.43 mm per degree at the seat. Not established.
- **The R9 hand calcs themselves.** Only the load factors are checked; the latched-pose factors are applied to peak-held figures, as the builder declares.
- **The y direction:** the finger force out of the blade plane, and the string on the |y| 1.5 slot edges of the groove (R 2.25 at y ±1.5 against R 2.75 at ±3.4, so a straight string bears first at the slot edges; the line of action is unchanged because the arcs are concentric).
- **`pull_model_study.py` and `pull_model_levers.py` not rerun** (unchanged since audit #1; the levers were checked by hand).
- **SolidWorks:** not opened (TRIG lane; everything was read from the snapshot).
