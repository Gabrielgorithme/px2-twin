# Audit TRIG-12 #3 — REWORK

Branch `task/TRIG-12`, commit `d415203` (base `85814df`), 2026-12-01, auditor AUD-W on WINDER. Re-audit after TRIG-12.1 (AUD-W2) and TRIG-12.2 (AUD-W), both rework.
Commit identity: all 16 commits since base are px2-winder@users.noreply.github.com, author and committer (`git log 85814df..HEAD --format='%ae %ce'`). The branch merges cleanly into origin/main (`git merge-tree`); main has not touched `latch_contact` since.

Scratch: `C:\PX2work\run\AUD-W.scratch\TRIG12r3\`. `repro\` is `git archive HEAD`, `main\` is `git archive 85814df`, and `aud\` holds my scripts and logs. From the clone root `C:\PX2work\wt\AUD-W`:
- `set PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`
- `set A=C:\PX2work\run\AUD-W.scratch\TRIG12r3\aud`

All forces and stresses below are `simulated` (2D latch twin). Friction, springs, finger positions and every R9 hand-calc constant are `assumed`. Nothing is validated.

**Summary.** The pull model, the governing rule, R8 and the code that reports forces are right, reproduce bit for bit and are covered by tests that catch the regressions. Audit #2's F2 and F3 are closed. F1 (the R9 restatement) is closed for N_ns but not for N_st, which leaves one in-scope finding:
- The N_st-driven R9 rows, and the spine Hertz figure that the report hands to TRIG-02, are restated with the latched-pose ratio.
- The run's own frames carry up to 2.2 × the legacy N_st at the pre-break poses. Review B2 computed the spine figure on exactly those poses.
- So the spine figure given to TRIG-02 is 9 % low on stress and 19 % low on load. No verdict flips: the spine already fails.

The second finding is a missing table row. Both are small fixes, but they fall in the acceptance line this task has been sent back on twice (R9 restated with the right forces).

## What it has to do (A.1, my words)

The string (517 / 600 N) pulls forward in the NutV2 groove and turns the nut open about its bore. The nut leans on the sear, the sear on the trigger, and the finger holds the trigger. The pull is the finger force at the start of the release motion. It includes Coulomb friction at both contacts, against the solved slip, and the two springs (not in the CAD, so `assumed`).

The task has to:
- say which evaluator is physically right, with an independent virtual-work check (both equal at μ 0);
- take the string torque from the CAD nut face (concentric groove arcs, arm 9.0831 about the z 16 bore);
- report R8 as D5 writes it, at both loads and three frictions, over a finger band on the real R 26 blade edge, springs ×0 / ×1 / ×2;
- restate N_ns, N_st, R9 and the Hertz figures on the forces the twin now reports;
- make nothing about R8 (or any trigger rule) easier unless the CAD shows it.

## Assumptions: mine vs the builder's

| Item | Mine (primary sources) | Builder | Agree? |
|---|---|---|---|
| String arm | 9.0831 mm about B(-185.9867, 16.0). Groove arcs concentric about B(-184.1053, 25.0831) (snapshot NutV2-1); audits #1 and #2 derived the same | same | yes |
| Finger band, D5, springs, friction senses | as in audit #2 (unchanged since) | same | yes |
| String torque in the hold test (the break) | The CAD arm is the physical one. The flat 8.5 arm is main's and TRIG-01's audited value | flat 8.5 until `seat_is_cad`. The contact arm is a facet artefact (6.329 at k 1, 6.073 converged); the CAD arm breaks 0.009–0.011° earlier | differs, explained: see "Checked and fine" |
| Load basis for a restated R9 figure | The force the twin now reports **at the poses the figure was computed on**. A figure taken as a maximum over frames is restated against the new maximum over the same frames | TRIG-03's figures (frame maxima): run maximum, 983.8 / 956.0. Merged-v3 figures: latched-pose ratio for N_ns **and N_st**, "also where they were peak-held figures" (pull_model.md §8) | **no for N_st: F1** |
| Spine figure basis (05_review B2) | `docs/trigger_v2/viz/review/handcalc_review.py` lines 59–61: the largest frame `N_st_N` where the sear-trigger contact is within 0.05 mm of the corner. B2: "at pre-break the Ø2 dowel sits on the blade spine", 7–9 trigger steps, 172 N at 517 N μ 0.30 | latched ratio 1.7639 / 1.7631 | **no: F1** |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **N_st-driven R9 rows and the TRIG-02 spine figure are restated on the latched-pose ratio, below the N_st the run's frames carry (acceptance line 9; audit #2 F1 closed for N_ns only).** `pull_model_r9.py` scales every merged-v3 N_st figure by envelope/legacy at the **latched** pose (1.7639 at 517 N μ 0.30; "worst over mu" 1.3810). On this branch, from about 3.1° on, the envelope's N_st comes from the easing-off sense (+1,−1) and grows toward the break while legacy falls. The per-pose ratio reaches **2.217 / 2.208** (517 / 600 N, μ 0.30). The builder's own `pull_model_runmax.json` records it (`pose_ratio_N_st_min_max`). The spine figure is a pre-break maximum by construction (B2, `handcalc_review.py`). pull_model.md §8 says the latched ratio is exact for N_ns, which is true, and says nothing about N_st, where it is not. The report then tells TRIG-02 "spine Hertz on the envelope forces is 4947 MPa at 517 N and 5328 MPa at 600 N". A spine radius sized on that load comes out about 19 % too small, since the needed R scales with N at a fixed p0. | Frames at 517 N μ 0.30, last 9 held poses (3.375°–4.297°): N_st 322.3 → 361.2 N, against the 172 N the 3725 MPa was computed on. The builder's factor 1.7639 corresponds to 303 N, which is below every one of those frames. **Spine, restated on the frames: 517 N 3725 → 5398 MPa (builder 4947); 600 N 4013 → 5815 MPa (builder 5328); own 600 N run, 418.3 N: 5809.** Even the lightest pre-break frame (322.3 N) gives 5099 > 4947. "Worst over mu" N_st rows at 600 N: the frames' maximum is 418.3 N against the latched 374.8 N, so the factor is 1.5412, not 1.3810. Tail-dowel tilt 4043 → 4271 MPa; flat land 1602 → 1692; trigger blade bond 6.21 → 6.94 MPa; sear tail 99.4 → 111; hook 60.8 → 67.8; 7075 under trigger blade 51.1 → 57.0. **No verdict flips** (the spine and tilt rows already fail; the rest keep margin). | `cd %A%\..\repro` then `%PY% %A%\r9_nst.py .` (log `%A%\r9_nst.log`); `%PY% %A%\nst_path.py . 600 0.30 0.125` for every pose (log `%A%\nst_600_030.log`); `findstr /n "N_st_on_spine frames_on_spine" docs\trigger_v2\viz\review\handcalc_review.py`; `findstr /n "pose_ratio_N_st" docs\trigger_v3\pull_model_runmax.json` |
| F2 | **The run-maximum table in pull_model.md §4.2 leaves out the 600 N, μ 0.30 row: the one row the A4 / A2 restatement rests on.** The table prints five of six runs. The missing row is creep legacy 949.2 (8.807), creep now 979.0, pull legacy 920.7, envelope **983.8**. It is in the JSON and quoted in the text, so a reader cannot check 983.8 against the table. The table also has no N_st columns, which is how F1 stays out of sight. | 5 rows printed, 6 in `pull_model_runmax.json` | `findstr /n /b /c:"| 600 | 0.15 | 899" /c:"| 600 | 0.3 | 949" docs\trigger_v3\pull_model.md` (first only); `%PY% docs\trigger_v3\pull_model_runmax.py` prints all six |

What closes them (my view; the lane decides):
- **F1.** Restate every merged-v3 N_st figure on the basis it was computed on. Spine rows: the largest frame N_st on the pre-break poses over the N used (172 N, or rerun `handcalc_review.py` on frames from this branch). Latched "worst over mu" rows: either show that the hand calc is a latched-pose figure and say the pull path carries up to ×1.116 more, or restate on the frame maximum. Correct §8 and the TRIG-02 line in the report, and amend the request if one went to TRIG-02.
- **F2.** Print the sixth row and add the N_st run maxima (latched, frame maximum, pose of the maximum) to the table.

## Earlier findings

| Audit | Finding | Status |
|---|---|---|
| #2 F1 | R9 incomplete; "No verdict flips" wrong | **Closed for N_ns, open for N_st (F1 above).** The merged-v3 nut blade rows, TRIG-03.2's F3/F4 rows and A4 are in, and the flip (A2 generated floors 10.20 > 10) is reported. The basis change for TRIG-03's figures (run max 983.8 / 956.0 = 1.0291 instead of 1.0686) is right: TRIG-03's 956.0 is a frame maximum (its report: drag 286.8 N = 0.30 × 956.0; `git show 3d28fca:ops/reports/TRIG-03.md`, lines 71 and 77). The N_ns per-pose ratio is 1.0686 at every pose. The run maximum is converged: 983.84 N at the 1/8° grid and 983.85 N at 1/64° (`%PY% %A%\runmax_fine.py . 600 0.30 0.015625`). A4 at w 6.4 would need 984.55 N to reach 10 MPa. |
| #2 F2 | No run-level test | **Closed.** `test_true_run_*` and `test_last_held_frame_*` run real auto_tests. The six mutations of `pull_model_mutations.py` (M4p = my M4′, M5 = my M5, plus M6–M9) were rerun on HEAD: see "Checked and fine". |
| #2 F3 | CRLF outputs | **Closed.** `git ls-files --eol docs/trigger_v3/` shows only LF text (PNGs are -text). The TRIG-16 file change is only the writer line (`git diff --ignore-cr-at-eol 9bc3ea1 HEAD -- docs/trigger_v3/make_asbuilt_geometry.py docs/trigger_v3/asbuilt_geometry_tables.json`). |
| #1 F1–F4 | | Closed in audit #2, and nothing has reopened them (R8 tables reproduce byte for byte). |

## Checked and fine

- **Reproduction (C).** In a `git archive HEAD` copy:
  - `pull_model_cases.py` (4 workers, 1 min 35 s), `pull_model_runmax.py` (21 s), `pull_model_r8.py` and `pull_model_r9.py` each regenerate a JSON **byte-identical** to the committed one (`cmp`).
  - Logs: `%A%\cases.log`, `runmax.log`, `r8.log`, `r9.log`.
- **Hold test back on the flat arm.** Breaks on the branch and on main (`85814df`) are **bit-identical** for both presets, both loads and all three μ (12 runs; `%PY% %A%\brk.py <copy>`, logs `%A%\brk_main.log`, `%A%\brk_branch.log`). Examples: v3 517 N 3.377686 / 3.759033 / 4.310547°; as-built 600 N μ 0.30 10.501709°.
  - So this branch moves no break against what is merged.
  - The physical CAD arm would break 0.009–0.011° earlier (builder's table). That eases R7's lower bound by 0.01° against ≥ 1.29° of margin (audit #2) and tightens nothing. Not a finding: it is main's audited behaviour, the builder states it, and a decision is logged.
- **Creep frames (`_settling_forces`) and the pre-break frame.** They now carry the governing string torque.
  - 949.2 × 9.0831 / 8.807 = 979.0 N, as reported.
  - Every held frame is ≥ 0.99 × latched N_ns (test).
  - Nothing reported went down: the frames' N_ns rose, and run results are unchanged.
- **Tests.** `test_trig12.py` + `test_trig11.py`: 23 passed in 7 min 49 s (`%A%\tests_trig11_12.log`). TRIG-11's facet test passes with the flat-arm hold test.
- **Mutation check (F, "tests fail when the feature is broken").** `%PY% docs\trigger_v3\pull_model_mutations.py . %A%\..\mut`, log `%A%\mutate.log`: **6/6 caught** on HEAD (M4p, M5, M6, M7, M8, M9, each with exit 1). M4p fails with 27.14 against 35.48 N, M5 with N_ns 748.6 against 724.4.
- **Gaming (F).** Since base, only `sim.py`, `schema.py` and the new `test_trig12.py` changed in code. No existing test, threshold, limit or check definition was touched. The new test sets `latch_convergence_check = False` in its own design copy to save time; that is not an edit to a check. Row limits (`latch_trigger_pull` 5–45 / 70, Hertz 450) are unchanged.
- **R8.** The tables reproduce byte-identical. Nothing is easier than in audit #2: the cells moved 0.4–1.6 % down with TRIG-11's exact contact, which comes from main, and no verdict changed.
- **Provenance (H).** Labels are consistent; "validated" does not appear.

## Out of scope (do not change the verdict)

- **TRIG-03 A4's bond alone at w 6.4 restates to 9.992 MPa against 10 (0.08 %).** This figure belongs to TRIG-03 and its audit, not this task. Under audit standard F, a nominal this close to its limit should be sent back for margin. The restatement itself is right (above).
- **Is the easing-off sense real near the break?** The (+1,−1) envelope near the break gives N_st about 2× the advancing value. Whether a finger can hold the trigger 0.1° short of the break while easing off is a modelling question for TRIG-02 / TRIG-04. I took the envelope as the builder defines it, because that is what the twin reports.
- **No test pins the hold-test arm.** A mutation that put the hold test on the CAD arm (break −0.01°) is probably caught by no test. The contact arm is caught by TRIG-11's facet test. This matters once TRIG-14 switches the arm.
- Earlier out-of-scope points stand: the sim's trigger outline is not the CAD blade, and the scorecard row `latch_trigger_pull` reads PASS against its own 45 N while D5 fails.

## Not checked, and why

- **Full suite: not run by me.** The builder ran it on 02e42c7 (453 tests, exit 0, 27 min 42 s). Since then `px2_twin` gained only the 18-line test (`git diff --stat 02e42c7 HEAD`), and I ran it with TRIG-11's tests. The mutation run used the one pytest slot this audit has, and the result would not change the verdict.
- **`handcalc_review.py` itself, rerun on this branch's frames.** It needs the review's saved run set. I bounded the spine figure from the frames directly instead: the last 9 held frames, which covers B2's 7–9 steps. The exact frames within 0.05 mm of the corner were not identified.
- **Convergence of the N_st growth toward the break.** It was checked at the 1/8° output grid only. The N_ns run maximum was checked at 1/64°.
- **As-built preset:** the N_st per-pose ratio was not examined. No R9 figure is on file for as-built.
- **TRIG-14 geometry**, the y direction (finger tilt, string on the slot edges) and the trigger rest angle against the CAD pose: unchanged since audit #2 and still not checked, for the same reasons.
- **SolidWorks:** not opened (TRIG lane; everything was read from the snapshot and the repository).
