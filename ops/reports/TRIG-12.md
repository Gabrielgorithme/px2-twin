# TRIG-12 Trigger pull: settle the two models (legacy vs contact-constrained statics)

- Branch `task/TRIG-12`, rework 3 after audit TRIG-12.3 (and TRIG-12.1, TRIG-12.2), on Gabriel's one unpark
  (request SUP-1796145630). 2026-12-01, PC Winder.
- Commit identity: px2-winder@users.noreply.github.com only.
- Details and every table: `docs/trigger_v3/pull_model.md`. Section 0c lists what this rework changed, 0b the previous one.
- Earlier reports: `ops/reports/_archive/TRIG-12.submission1.md`, `TRIG-12.submission2.md`, `TRIG-12.submission3.md`.
- All numbers are `simulated` unless labelled `CAD` or `assumed`. Every number is on the code as merged with main
  after TRIG-11 (exact nut-sear contact). Against the last submission, v3 pulls are 0.4-1.6 % lower; as-built pulls
  are unchanged. No verdict moved.

## Result

**Retained model (physics): unchanged.** The contact-constrained statics, with friction against the slip of the
solved release motion and the string torque from the solved string contact.
- Its finger work equals string work (from the string travel) + spring work + friction work. Residual ≤ 0.002 % at
  mu 0 / 0.05 / 0.15 / 0.30.
- R8 and the reported forces read the largest model while `seat_is_cad` is false, which is true on both presets today
  (CAD-arm model, 9.0831 mm). The break (hold test) uses the flat arm, as on main, until then (below).

**Audit TRIG-12.3, by finding (this rework; scope as SUP-1796145630: nothing else changes).** No file under
`px2_twin/` changed except one new test; the model, the break, R8 and the reported forces are as audited.

- **F1, N_st-driven R9 rows restated on the basis they were computed on.** On v3 the reported N_st grows toward the
  break (easing-off sense (+1,-1) from about 3.1° at mu 0.30) while legacy falls. `pull_model_runmax.py` now records
  N_st frame by frame up to the break, with the review's B2 spine criterion (sear-trigger contact < 0.05 mm from a
  convex corner, `sim.contact_corner_distances` on the sim's own corner geometry).

  | load | mu | N_st latched: legacy / reported | pre-break frame max (deg; corner mm) | / latched | spine frames | largest per-pose ratio |
  |---|---|---|---|---|---|---|
  | 517 | 0.30 | 183.0 / 322.8 | **361.2** (4.297; 0.001) | 1.119 | 13 (2.875–4.297°) | 2.217 |
  | 600 | 0.30 | 212.6 / 374.8 | **418.3** (4.281; 0.000) | 1.116 | 13 (2.875–4.281°) | 2.208 |

  (all six runs in `pull_model.md` §4.2.)
  - Spine rows (B2: 172 N on the spine, 517 N, mu 0.30): three readings printed, largest applied: direct 361.2 / 172
    = 2.100, ratio of maxima 1.966, per-pose **2.217**. **Spine 3725 → 5546 MPa at 517 N, 4013 → 5962 MPa at
    600 N** (was 4947 / 5328; the auditor's direct reading 5398 / 5815, mine is the larger).
  - Worst-over-mu N_st rows on the pre-break frame maximum: 418.3 / 271.4 = **1.5411** at 600 N (latched-only 1.3810,
    no longer applied). Tilt 3440 → **4270**, flat land 1363 → 1692 MPa, trigger blade bond 4.5 → 6.94 MPa, sear
    tail 72 → 111, hook 44 → 67.8, 7075 under the trigger blade 37 → 57.0, tail dowel seat 15 → 23.1 MPa.
  - **No verdict flips** (spine and tilt failed already; the rest keep margin, the closest is the sear tail at 111
    against 251.5).
  - `pull_model.md` §4.1, §4.2 and §8 corrected (§8 no longer says the latched ratio was used for N_st). The TRIG-02
    line below is corrected. No request had carried the old spine figure (searched `ops/requests`, open and done), so
    none needed amending.
  - New test `test_r9_n_st_restatement_is_not_below_what_the_frames_carry`: every v3 N_st row's factor ≥ the frame
    maximum over mu / the latched legacy maximum, and every spine row's ≥ the largest per-pose ratio on the spine.
    With the submission-3 JSON it fails (factor 1.3810 < 1.5411; the old run-max JSON has no N_st frames at all).
- **F2, run-maximum table.** §4.2 prints all six runs, including 600 N, mu 0.30 (creep legacy 949.2 (8.807), creep
  now 979.0, pull legacy 920.7, envelope **983.8**), and a second table with the N_st run maxima: latched, frame
  maximum, pose and source of the maximum, corner distance, spine frames, per-pose ratio. Both are printed by
  `pull_model_r9.py` from the JSON.

**Audit TRIG-12.2, by finding (previous rework, unchanged):**

- **F1, R9 restatement: complete, and the headline corrected.** `pull_model_r9.py` now lists every figure on file for
  three designs:
  - the merged v3, including the nut blade rows the first rework had dropped: R9b 103 → 110.1 MPa; B3 bond
    13.8 → 14.75 MPa, which was a FAIL already;
  - TRIG-03 A2, with audit TRIG-03.2's F3 and F4 figures;
  - TRIG-03 A4, its third submission, in audit now.

  The results:
  - **One flip:** A2's bond alone on its generated floors, **9.91 → 10.20 MPa > 10**.
  - **A4's bond alone at width 6.4: 9.71 → 9.99 MPa against 10 (0.08 % margin).** At 6.5 / 6.6 wide: 9.84 / 9.69 MPa;
    at 517 N: 8.61 MPa.
  - Every other A4 figure keeps a clear margin.
- **F1, a correction found while doing it.** TRIG-03's figures were computed from 956.0 / 823.8 N. Those values are
  not the latched force. They are a creep transient of the flat formula: its arm is 8.807 mm when the latch first
  takes the load and 8.500 mm once the simulated string has slid down the v3 nut's slope.
  - The CAD groove's arcs are concentric, so its arm is 9.0831 wherever the string sits.
  - With the governing string torque, the largest N_ns a run reports is 983.8 N (600 N) and 847.7 N (517 N), at a
    pull pose near 3°.
  - TRIG-03's figures are restated × 1.0291 / 1.0290, not × 1.0686.
  - My first rework had applied 1.068 to the transient and told SUP "9.987 MPa" for A2's nominal footprint. That
    figure is 9.62. This correction eases nothing that is judged: A2's governing figure now fails, and A4 is at 0.08 %.
  - Amended in request SUP-1796138230.
- **Found and fixed (sim): two kinds of frame still read the legacy evaluator.**
  - The frames of the latch taking the load read 949.2 → 916.2 N at 600 N, mu 0.30 (flat arm). They now read 979.0 N:
    `_settling_forces`, the legacy settling sense with the string torque of the governing models.
  - The last held frame before the break read the legacy evaluator: 915.0 N, where the envelope at that pose is
    977.8 N (600 N, mu 0.30, at the contact-arm break). It now reads the same envelope as every pull sample.
  - Run results are unchanged: `pull_model_cases.json` is bit-identical before and after this change.
- **Found by the full suite and fixed: the break depended on the export's facet resolution.** The full suite on
  60c023f failed one test, TRIG-11's `test_exact_contact_does_not_depend_on_the_facets`. It came in with the merge
  of main, not with this rework.
  - The hold test used the contact arm of the simulated seat. That arm is 6.329 mm at the export's k 1 (the
    mechanics' resolution) and 6.073 mm converged.
  - The break moved 0.0012° (mu 0.30) to 0.0076° (mu 0.05) between k 1 and k 4, against TRIG-11's 0.001°.
  - The hold test now uses the flat arm, as main does, until `seat_is_cad` (TRIG-14). The break is exactly main's and
    TRIG-01's audited one (517 N: 3.378 / 3.759 / 4.311°), and facet-free.
  - Peaks, forces, R8 and R9 are unchanged: the R8 and R9 tables print identically.
  - The CAD arm would break 0.01° earlier than main, which shrinks the R4 / R6 windows. That is not mine to decide.
    Decision logged (TRIG, reversible).
- **F2, run-level test.** `test_true_run_reports_the_governing_pull_and_the_force_envelope` runs v3 at 517 N, mu 0.15
  through TwinEngine. It checks:
  - the output fields, both scorecard rows, every pull sample and every held frame;
  - the reported peak = largest model = 35.48 N, not legacy 27.14 N;
  - N_ns / N_st = envelope, 800.0 / 292.0 N (legacy 748.6 / 214.8);
  - every held frame ≥ 0.99 × the latched N_ns.

  A second test, `test_last_held_frame_before_the_break_carries_the_envelope` (v3, 517 N, mu 0.30), checks the frame
  of the last held pose before the break. At mu 0.15 on the final break that pose falls on the output grid, so no
  separate frame is written there; mutation M7 went uncaught until this test was added.

  The six mutations are each caught (`docs/trigger_v3/pull_model_mutations.py`, log below):
  - M4p and M5: the audit's M4′ and M5;
  - M6: the creep frames on the legacy evaluator;
  - M7: the pre-break frame on the legacy evaluator;
  - M8: `_settling_forces` on the flat arm only;
  - M9: the samples' pull on legacy.
- **F3, CRLF.** Every writer passes `newline="\n"`, and every JSON is regenerated as LF.
  - Also fixed in my lane: TRIG-16's `make_asbuilt_geometry.py` and `asbuilt_geometry_tables.json` were CRLF. They are
    now LF; `git diff --ignore-cr-at-eol` shows only the writer line.

**R8 (limits unchanged): FAIL.** Upper limits are judged at the band top (arm 19.22, ×1.977); lower limits at the
bottom of the edge (arm 45.68, ×0.832).

| case | mu 0.05 (≥ 10) | mu 0.15 (15–30) | mu 0.30 (≤ 45) |
|---|---|---|---|
| v3 | PASS with the assumed springs at both loads (517 N: lower 12.8); **FAIL at x0, 517 N (9.6)** | **FAIL at every load and spring scale** (517 N: 70.1 judged, 45.8 at the seat) | **FAIL at every load and spring scale** (517 N: 121.9) |
| as-built | **FAIL** (2.5) | **FAIL** (39.5 > 30 and 14.6 < 15) | **FAIL** (106.3) |

**Still true: today's blade cannot pass D5 at mu 0.15 for an unlocated finger.** Across the band and the edge the arm
varies by a factor of 2.38; D5 allows 2.0. R8 needs a finger-locating feature as well as a lower pull (section 7, for
TRIG-04 / CAD-05).

## Acceptance

| Line | Status | Number | Command |
|---|---|---|---|
| Disagreement explained term by term at 517 N, trigger 0, mu 0.05 / 0.15 / 0.30 | PASS | §2. At mu 0, legacy = statics = 12.96 N with the same arm. Legacy = statics with the nut-sear friction reversed, exactly (27.1443 N both at mu 0.15). Kinematic term: dn = -0.0784 deg/deg (the sear drives the nut closed). String arm: 8.5 vs 6.329 (simulated seat) vs 9.083 (CAD) | `python docs/trigger_v3/pull_model_study.py trigger_v3_candidate 517` |
| Third derivation by work agrees within a stated tolerance; same value at mu 0 | PASS | Retained-model residual ≤ 0.002 % against a tolerance of 0.5 %. The 8.5 arm gives +15.66 to +17.73 %. All models give 12.96 N at mu 0 with the same arm | same; `python -m pytest -q px2_twin/sims/latch_contact/test_trig12.py` |
| R8 with the model shown right; larger pull until audit; limits not edited | PASS (R8 itself FAIL) | Upper limits on the largest governing model, lower limits on the smallest. Governing = all four while `seat_is_cad` is false (today). Limits untouched. The run-level test pins the reported pull to the largest model | `python docs/trigger_v3/pull_model_r8.py`; tests `test_governing_*`, `test_true_run_*` |
| Both loads, 517 and 600 N, from true runs | PASS | 18 runs, all released. Peak = trigger-0 value in all 12 base runs (0.0 N) | `python docs/trigger_v3/pull_model_cases.py` (4 workers, 2 min 12 s) |
| If R8 fails: numbers and levers with sensitivities | PASS | §7. Stage ratios and string arm: -0.317 N per -1 % at mu 0.15. Sear-trigger slip 18.06 mm/rad, 1.15 N per mm/rad. Hold angle -4.50° (not to spend). Finger position: arm factor 2.38 vs D5's 2.0. At the seat the torque must fall 1348 → 741 N.mm | `python docs/trigger_v3/pull_model_levers.py`; `pull_model_r8.py` |
| Finger radius, direction and source per model; band; R8 at the worst point | PASS | All models report at r 38 (preset, `assumed`) and are converted by arm. Band: s ±9 mm about the rearmost point of the CAD R 26 edge (`assumed`). Directions: normal to the edge and along -x; the smaller arm is taken | `pull_model_r8.json` keys `band`, `seat`, `edge_bottom` |
| Band taken on the CAD edge from the snapshot, position labelled `assumed` | PASS | `trigger_finger.front_edge.segment` (arc c, R 26, p0, p1). The CAD has no pad feature | `pull_model_r8.py` |
| Springs: rate, preload, line of action and source; R8 at x0 and x2 | PASS | Constant torques: trigger 150 N.mm (v3) / 30 N.mm (as-built), sear 15 N.mm; preset values, `assumed`. Spot-face equivalent: 18.0 / 3.6 N at an 8.33 mm arm. R8 at x0 / x1 / x2 at both loads | §5, §6 |
| String arm settled from the CAD nut face; N_ns, N_st, R8, R9 and Hertz restated; energy test fails if the two disagree; row reads the settled model | PASS | Arm 9.0831 about the z 16 bore (CAD). Forces: envelope at every held pose and frame (§4.1). R9: every figure on file for three designs (§4.2); N_ns on the latched ratio (exact), N_st on the frames it was computed on (pre-break frame max 418.3 N, spine per-pose 2.217 / 2.208), no verdict flip from N_st. `test_work_balance_rejects_the_flat_string_arm` fails at +17 %. Row `latch_trigger_pull` reads 35.5 N (governing model), limits unchanged. Hertz row 1234.3 MPa (N_ns 800.0) | `pull_model_r9.py`, `pull_model_runmax.py`; test file |

## Assumptions

| Input | Value | Label |
|---|---|---|
| String force at the nut | 517 and 600 N | assumed (task loads) |
| Friction | mu 0, 0.05, 0.15, 0.30, both contacts | assumed |
| Springs | constant torques: trigger 150 N.mm (v3) / 30 N.mm (as-built), sear 15 N.mm | assumed (presets) |
| Finger band | ±9 mm of edge about the rearmost point of the R 26 front edge (pad 18 mm); force normal to the edge or along -x; lower limits at the bottom of the edge | assumed |
| R8 radius | 38 mm, used only as the reporting radius | assumed (rule text) |
| Seat match tolerance | 0.05 mm on the string arm (`SEAT_MATCH_TOL_MM`) | assumed |
| String floor | N y 7.5 (B z 24.5), frictionless | assumed (hard-coded) |
| CAD groove arm | 9.0831 mm about B(-185.9867, 16.0), saved pose, concentric R 2.75 / R 2.25 arcs | CAD |
| Blade front edge | R 26 about B(-190.9867, -23.4156), pivot B(-215.8867, 6.0) | CAD |
| Frames of the latch taking the load | legacy settling sense, string torque of the governing models (not the four-sense envelope: nobody pulls the trigger then). Their N_ns, 979.0 N, is below the latched 979.4 N and the run maximum 983.8 N | modelling choice |
| R9 figures on file | hand calcs from 02_profiles, 05_review, the TRIG-03 reports and audit TRIG-03.2 | assumed constants on simulated loads |

## Alternatives considered

String-torque models (v3, 517 N, r 38; unchanged in kind, numbers on merged code):

| Option | Work residual (mu 0, 0–3°) | Pull at mu 0.15 / 0.30 | CAD-shown | Use |
|---|---|---|---|---|
| a. legacy | n/a (feeds energy at the nut-sear contact, -42.7 N.mm/rad) | 27.14 / 36.67 | no | comparison; in the envelope while the seat is not the CAD's |
| b. statics, arm 8.5 | +15.66 % | 33.45 / 57.95 | no | comparison; hold test (the break) until `seat_is_cad`, as on main |
| c. statics, contact arm (6.329 at k 1) | -0.002 % | 25.87 / 44.09 | no (seat 1 mm low) | work balance; hold test and governing once `seat_is_cad` |
| d. statics, CAD arm 9.083 | +19.07 % on the simulated seat | 35.48 / 61.67 | yes | R8 today (largest) |

Basis for restating figures computed from a run's largest N_ns (TRIG-03's):

| Option | A4 bond alone w 6.4, 600 N | Picked | Reason |
|---|---|---|---|
| Latched ratio 1.0686 on the figure (first rework) | 10.38 (FAIL) | no | Applies the CAD arm on top of a transient that exists only because the flat formula's arm moves with the simulated string (8.807 mm). It counts the arm twice |
| **Run maximum the twin now reports / N used (983.8 / 956.0)** | **9.99 (PASS, 0.08 %)** | **yes** | The largest N_ns any frame of the run carries with the governing string torque. TRIG-03's own script reads that value once this merges |

Hold-test string arm (the break; v3, 517 N, mu 0.05 / 0.15 / 0.30; facet test = TRIG-11's, k 1 vs k 4):

| Option | Break ° | Facet-free | Against main | Picked |
|---|---|---|---|---|
| contact 6.329 (first two submissions) | 3.424 / 3.811 / 4.381 | no: +0.0076 / - / +0.0012 | +0.046 to +0.070 | no: TRIG-11's test fails, and the arm is a k 1 artefact of a seat that is not the CAD's |
| CAD 9.0831 | 3.369 / 3.750 / 4.299 | yes | -0.009 to -0.011 | no: smaller R4 / R6 windows than merged, not mine to decide |
| **flat 8.5 (main)** | **3.378 / 3.759 / 4.311** | **yes** | **0** | **yes, until `seat_is_cad`** |

Creep frames: (1) legacy evaluator, flat arm (as before): 949.2 N, the wrong arm. (2) Full statics at each creep pose:
those poses are not on the pull path, and the statics' derivative pose could jump. (3) **Legacy settling sense with the
governing string torque (picked):** exact where the legacy structure applies, because N_ns is proportional to the
string torque.

## What I did not do or check

- **Convergence** on the final code (my run, `C:\PX2work\run\TRIG.scratch\r12\conv2.log`). v3, 600 N, mu 0.15 /
  0.30, travel and trigger steps halved twice together:
  - break (3.7383 / 4.2856°), peaks of all four models, latched N_ns / N_st and the creep frames are identical;
  - the frames' maximum N_ns moves 983.8 → 983.9 N, because the finer trigger grid samples nearer the maximum near 3°.
- **Facet resolution.** Hold-test arms at k 1 / 2 / 4 / 8 / 16, mu 0.05 and 0.30, on TRIG-11's nominal instance. The
  facet study is not committed: `C:\PX2work\run\TRIG.scratch\r12\facet_arm.py`, log `facet_arm2.log`. The first
  pass, `facet_arm.log`, is void: pool workers kept the mode of an earlier job.
- Convergence and facet studies were not repeated for the as-built preset.
- **TRIG-14 not run.** The low v3 seat and the floor stay for TRIG-14 / TRIG-04. `seat_is_cad` has never been true on a
  real run.
- **R9 figures scaled, not recomputed.**
  - N_ns rows use the latched ratio, 1.0686 at every recorded pose of every run, so it is exact. N_st rows use the
    run's frames (above), on the 1/8° output grid only; N_st growth toward the break was not checked on a finer grid.
  - `handcalc_review.py` was not rerun (it needs the review's saved run set); its spine criterion was applied to this
    branch's frames instead.
  - The tilted line contact is scaled by the square root.
  - The hand calcs stay with TRIG-02 / 03 / 09.
- **String friction** (nut face, floor) is in no model.
- **Open request to TRIG from CAD (TRIG-1796154892, CAD-12 rework):** the as-built snapshot predates CAD-03; the
  trigger spring seat line after CAD-03 is 11.474 mm (derived, not read) against the 11.32 mm this task quotes from
  CAD-09. The spring here is a constant torque (`assumed`, ×0 / ×1 / ×2 bracket), so R8's verdicts do not hang on
  it; left for the TRIG task that specifies the spring (TRIG-10), outside this rework's scope (SUP-1796145630).
- **The trigger's pose during the pull** is not used for the arms. They are taken at the CAD saved pose (trigger 0),
  which is the worst case for the upper limits.
- **The y direction.** Tilt of the finger force out of the blade plane was not checked.
- **The scorecard row `latch_trigger_pull` still reads PASS** (35.5 N at r 38 against its own 45 N). D5 over the
  finger band fails (§6). The row's definition and limits are not edited, as the task requires.
- **Pre-existing CRLF files of other lanes** (docs/strings, docs/ballistics, docs/cad, docs/show; 29 files by
  `git ls-files --eol docs/`): not touched; CORE-29's test will list them. In my lane, TRIG-16's
  `px2_twin/sims/latch_contact/asbuilt_geometry.py` and `test_asbuilt_geometry.py` are CRLF too. I left them: a
  byte change to a test file has no place in this diff. It is a one-line `newline` job for TRIG-16's next touch.
- **Mutation check.** On 60c023f all six were caught. On 02e42c7, after the hold-test change, M7 was not caught: the
  mu 0.15 run no longer writes a pre-break frame. With the new test (f3a3fbf), M7 and M4p were rerun and both are
  caught. Logs: `C:\PX2work\run\TRIG.scratch\r12\mutate.log`, `mutate2.log`; the f3a3fbf rerun was printed only.
- **TRIG-12 tests, rework 3** (commit ac62cd1): `test_trig12.py`, 15 passed, 1 min 43 s.
- **Full suite, rework 3:** `python -m pytest -q` on commit 0afa626, which has the same code and tests as the
  submitted head (the commits after it change only this report). 536 tests, no F or E, exit code 0, about 15 min on
  Winder (log `C:\PX2work\run\TRIG.scratch\fullsuite3.log`). The repository's pytest configuration prints no
  "N passed" line, so the count comes from the progress lines.
- The mutation check (`pull_model_mutations.py`) was not rerun in rework 3. No simulation code changed, and audit
  TRIG-12.3 found 6/6 caught on d415203.
- Earlier, submission 3: full suite on 02e42c7, 453 tests, exit 0 (`fullsuite2.log`).

## For the next lane

- **TRIG-03 (in audit).** Request SUP-1796138230 amends SUP-1796130560. On this branch's forces:
  - A4's bond alone at width 6.4, 600 N, mu 0.30 is 9.99 MPa against 10: a 0.08 % margin, on the largest N_ns a run
    reports (983.8 N).
  - A2's generated-floor figure fails at 10.20 MPa.
  - Once this merges, `r9c_runs.py` reads frames that carry the governing string torque. Its loads become 983.8 /
    847.7 N, from the current 949.2 / 817.9 N.
- **TRIG-14.** With the CAD NutV2 outline about the bore, `string_seat_is_cad` should come out true:
  - `string_arm_mm.contact` within 0.05 of 9.0831 and `floor_on` false. Only then does the contact statics govern,
    and never below the CAD-arm model.
  - The creep transient (flat arm 8.807 → 8.500 mm) should vanish with that outline. Check it in
    `pull_model_runmax.py`'s `creep` block.
  - Once `seat_is_cad` holds, the hold test (the break) switches from the flat arm to the contact arm by itself
    (`_hold_string_mode`). TRIG-11's facet test must then pass on the CAD outline: today's seat moved the break
    0.0076° between k 1 and k 4.
  - The sim's trigger outline is not the CAD blade (audit TRIG-12.2, out of scope). Its front edge lies 1.5–2.2 mm
    behind the CAD R 26 edge. R8 takes its arms from the CAD edge, so R8 is right; the viewer draws the old blade.
- **TRIG-04 / CAD-05.** R8 needs a finger-locating feature (groove or pad) and a lower pull. At the present seat with a
  ±4.5 mm groove, the finger torque must fall from 1348 to ≤ 741 N.mm (-45 %).
  - A lower seat on the blade is the cheapest lever (F ∝ 1/arm).
  - After that, in order: sear-trigger sliding (1.15 N per mm/rad), the stage ratios, the string arm.
- **TRIG-10.** The handoff must say:
  - the trigger needs oil, and R8 fails at mu 0.15 on v3;
  - the spring specs (§5);
  - that a finger feature is required.
- **TRIG-02.** On the forces the twin now reports (pre-break frames on the spine, mu 0.30): spine Hertz **5546 MPa
  at 517 N and 5962 MPa at 600 N** (R0.1, 5.4 mm), on N_st **361.2 / 418.3 N** (not the 172 N of review B2; the
  per-pose ratio 2.217 / 2.208 is applied, which is the larger reading). Tail-dowel tilt 4270 MPa. Size any spine
  radius on these loads: at fixed p0 the needed R scales with N. The earlier 4947 / 5328 MPa of submission 3 was low.
- **VIS (record only, deferred under the 16:10 wrap-up).** Request VIS-1796138234. The frames' `N_ns_N` / `N_st_N` are
  the envelope, not the advancing-pull forces; the arrows should say so.
- **API.**
  - `_LatchSim.seat_is_cad`, `governing_keys`, `governing`, `force_envelope`, and new: `_settling_forces`,
    `_hold_string_mode` (class attribute `hold_string_mode` forces a mode for studies).
  - `_eval_trigger_forces(..., tau_str=None)`: None keeps the legacy formula.
  - Constants `SEAT_MATCH_TOL_MM`, `CAD_STRING_SEAT_ARM_MM`.
  - Output fields `string_seat_is_cad`, `latched_force_envelope`.
  - Every held frame and sample carries the envelope, or the settling force with the governing torque while the latch
    takes the load.
- **Mutation check** (6/6 caught with the 14 tests): `python docs/trigger_v3/pull_model_mutations.py . <workdir>
  [names]`. Logs in `C:\PX2work\run\TRIG.scratch\r12\`.
