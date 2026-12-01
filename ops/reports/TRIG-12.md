# TRIG-12 Trigger pull: settle the two models (legacy vs contact-constrained statics)

- Branch `task/TRIG-12`, rework 1 after audit TRIG-12.1. 2026-12-01, PC Winder.
- Commit identity: px2-winder@users.noreply.github.com only.
- Details and every table: `docs/trigger_v3/pull_model.md` (section 0 lists what changed).
- All numbers are `simulated` unless labelled `CAD` or `assumed`.

## Result

**Retained model (physics): unchanged.** The contact-constrained statics, with friction against the slip of the solved
release motion and the string torque from the solved string contact. It is the only model whose finger work equals
string work (from the string travel) + spring work + friction work: residual ≤ 0.01 % at mu 0 / 0.05 / 0.15 / 0.30.
The audit reproduced this.

**Rework, by audit finding:**

- **F2, the governing rule, is now on the geometry, in code.** R8 reads the largest pull of every model unless
  `seat_is_cad` holds: the contact arm is within 0.05 mm of the CAD groove arm 9.0831 and the string is off the floor.
  Once it holds, R8 reads the larger of the retained and CAD-arm statics. It is false on both presets today:
  - v3: 6.329 mm, string on the floor;
  - as-built: 8.475 mm.

  So R8 reads the CAD-arm model. An audit verdict cannot lift the rule; only TRIG-14 can. Two tests cover it, one of
  which checks that the governing string torque is ≥ F × 9.0831 while the contact arm is below it.

- **F3, plus a defect of my first submission, corrected.** The first submission reported N_ns, N_st and Hertz from
  the governing pull model. On v3 at mu 0.15 / 0.30 that N_ns is **below** what main reports (the legacy value):
  728 vs 753 N and 695 vs 795 N at 517 N. Its claim "every reported N_ns went up" was wrong.
  - Now the reported forces (`latched_N_ns_N`, `latched_N_st_N`, the Hertz row, and every sample's `N_ns_N` /
    `N_st_N`) are `force_envelope`. That is the largest over the four friction senses at both contacts and over the
    governing models. A held pose is static, and its friction sense depends on how it was reached: settling, pulling
    or easing off.
  - Largest N_ns: the rest (settling) sense with the CAD arm. Largest N_st: the advancing pull with the CAD arm.
  - v3, 517 N, mu 0.15: N_ns 804.5 N, N_st 295.8 N. Main reports 753.1 / 218.2 N.
  - Factor on everything computed from the legacy forces: N_ns 1.068 at every mu; N_st 1.156 / 1.355 / 1.752 at
    mu 0.05 / 0.15 / 0.30.

- **R9 restated** (pull_model.md §4.2, 22 figures on file × force factor):
  - No verdict flips.
  - The R9a failures grow: spine 4013 → **5310 MPa** at 600 N; tilt 4000 → 4134 and 3440 → 4037 MPa.
  - **TRIG-03's R9c nut bond alone at 600 N goes 9.35 → 9.987 MPa against 10** (0.13 % margin); 9.24 MPa with the
    walls.
  - R9d cheeks 154 → 164.5 MPa (SF 3.06).
  - All other figures stay well within their limits.

- **F1, the finger band, now comes from the part.**
  - It is centred on the rearmost point of the concave R 26 front edge, where a finger pulling rearward settles:
    B(-216.9867, -23.4156), arm 29.42 mm.
  - It spans ±9 mm of edge, one 18 mm pad (`assumed`).
  - Upper limits are judged at the smallest arm in the band: 19.22 mm, a factor 1.977 on F at r 38.
  - Lower limits are judged at the largest arm on the whole edge, its bottom: 45.68 mm, factor 0.832.
  - The sensitivity to the band width is tabulated.

- **F4, D5 as written.** 15–30 N at mu 0.15; ≥ 10 N at mu 0.05; ≤ 45 N at mu 0.30. Upper limits are judged on the
  largest model, lower limits on the smallest.

**R8 (limits unchanged): FAIL.**

| case | mu 0.05 (≥ 10) | mu 0.15 (15–30) | mu 0.30 (≤ 45) |
|---|---|---|---|
| v3 | PASS with the assumed springs at both loads (517 N: lower 12.9); **FAIL at x0, 517 N (9.7)** | **FAIL at every load and spring scale** (517 N: 71.0 judged, 46.4 at the seat) | **FAIL at every load and spring scale** (517 N: 123.3) |
| as-built | **FAIL** (2.5) | **FAIL** (39.5 > 30 and 14.6 < 15) | **FAIL** (106.3) |

One cell changed verdict against the first submission: as-built, 600 N, mu 0.15 was PASS 28.4 and is now FAIL, 45.6
at the band top (29.8 even at the seat).

**Noticed: today's blade cannot pass D5 at mu 0.15 for an unlocated finger.** The arm over the band and edge spans a
factor 2.38, against D5's 2.0. With any single model, no finger torque meets both 15 and 30 N. R8 therefore needs a
finger-locating feature on the blade (groove or pad) as well as a lower pull. Numbers are in §7, for TRIG-04 and
CAD-05.

## Acceptance

| Line | Status | Number | Command |
|---|---|---|---|
| Disagreement explained term by term at 517 N, trigger 0, mu 0.05 / 0.15 / 0.30 | PASS | §2. At mu 0 legacy = statics = 13.09 N with the same arm. Legacy = statics with the nut-sear friction reversed, to 0.1 %. Kinematic term: dn = -0.0797 deg/deg (the sear drives the nut closed). String arm: 8.5 vs 6.329 (simulated seat) vs 9.083 (CAD) | `python docs/trigger_v3/pull_model_study.py trigger_v3_candidate 517` |
| Third derivation by work agrees within a stated tolerance; same value at mu 0 | PASS | Retained-model residual ≤ 0.01 % (tolerance 0.5 %). 8.5 arm: +15.7 to +17.8 %. All models 13.09 N at mu 0 with the same arm | same; `python -m pytest -q px2_twin/sims/latch_contact/test_trig12.py` |
| R8 with the model shown right; larger pull until audit; limits not edited | PASS (R8 itself FAIL) | Upper limits on the largest of the governing models, lower limits on the smallest. Governing = all four while `seat_is_cad` is false, which is today. Limits untouched | `python docs/trigger_v3/pull_model_r8.py`; tests `test_governing_*` |
| Both loads, 517 and 600 N, from true runs | PASS | 18 runs, all released; peaks identical to the audited first submission; peak = trigger-0 value in all 12 base runs (0.0 N difference) | `python docs/trigger_v3/pull_model_cases.py` (4 workers, 2 min 16 s) |
| If R8 fails: numbers and levers with sensitivities | PASS | §7: stage ratios and string arm, -0.321 N per -1 % at mu 0.15; sear-trigger slip 18.06 mm/rad, 1.17 N per mm/rad; hold angle -4.50° (not to spend); finger position: arm factor 2.38 across the blade vs D5's 2.0 | `python docs/trigger_v3/pull_model_levers.py`; `pull_model_r8.py` |
| Finger radius, direction and source per model; band; R8 at the worst point | PASS | All models report at r 38 (preset, `assumed`) and are converted by arm. Band: s ±9 mm about the rearmost point of the CAD R 26 edge (`assumed`). Directions: normal to the edge and along -x; the smaller arm is taken. Upper limits at arm 19.22, lower at 45.68 | `pull_model_r8.json` keys `band`, `seat`, `edge_bottom` |
| Band taken on the CAD edge from the snapshot, position labelled `assumed` | PASS | `trigger_finger.front_edge.segment` (arc c, R 26, p0, p1); the CAD has no pad feature | `pull_model_r8.py` |
| Springs: rate, preload, line of action and source; R8 at x0 and x2 | PASS | Constant torques: trigger 150 N.mm (v3) / 30 N.mm (as-built), sear 15 N.mm; preset values, `assumed`; spot-face equivalent 18.0 / 3.6 N at an 8.33 mm arm. R8 at x0 / x1 / x2 at both loads. Legacy at x0 / x2 now computed too (was missing) | §5, §6 |
| String arm settled from the CAD nut face; N_ns, N_st, R8, R9 and Hertz restated; energy test fails if the two disagree; row reads the settled model | PASS | Arm 9.0831 about the z 16 bore (CAD). Forces: envelope (§4.1). R9 table (§4.2). `test_work_balance_rejects_the_flat_string_arm` fails at +17 %. Row `latch_trigger_pull` reads the governing model, limits unchanged | `pull_model_r9.py`; test file |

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
| CAD groove arm | 9.0831 mm about B(-185.9867, 16.0), saved pose | CAD |
| Blade front edge | R 26 about B(-190.9867, -23.4156), pivot B(-215.8867, 6.0) | CAD |
| R9 figures on file | hand calcs from 02_profiles, 05_review, TRIG-03 | assumed constants on simulated loads |

## Alternatives considered

String-torque models (unchanged from the first submission, reproduced by the audit):

| Option | Work residual (mu 0, 0–3°) | Pull at r 38, mu 0.15 / 0.30, 517 N | CAD-shown | Use |
|---|---|---|---|---|
| a. legacy | n/a (negative friction work at ns) | 27.5 / 37.3 | no | comparison, and in the envelope while seat ≠ CAD |
| b. statics, arm 8.5 | +15.7 % | 33.8 / 58.6 | no | comparison |
| c. statics, contact arm (6.329) | 0.01 % | 26.2 / 44.6 | no (seat 1 mm low) | hold test; governs once `seat_is_cad` |
| d. statics, CAD arm 9.083 | +19.2 % on the simulated seat | 35.9 / 62.4 | yes | R8 today (largest) |

Reported forces:

| Option | Picked | Reason |
|---|---|---|
| Forces of the governing pull model (first submission) | no | Below legacy at mu ≥ 0.15: an easier Hertz row and R9 |
| Largest over models, at the pull sense | no | Misses the rest state (settling sense with the CAD arm), which sets N_ns |
| **Envelope over the four friction senses × governing models** | **yes** | Never below any model; covers settling, pulling and easing off |

Finger band: half-widths 0, 5, 7.5, 9, 12 and 15 mm, and the whole edge, were compared (§5). I picked 9 mm: at least
the audit's 15 mm pad. The whole edge is unusable, because near the top the normal passes 0.17 mm from the pivot.

## What I did not do or check

- **Full suite.** `python -m pytest -q` was run once on the final code (commit fe954f3; later commits change only docs
  and this report): 420 tests, no F or E, exit code 0, 22 min 31 s on Winder. The package tests ran inside it. The
  repository's pytest configuration prints no "N passed" line; the count is from the progress lines.
- **TRIG-14 not run.** No geometry was changed: the low v3 seat and the floor are for TRIG-14 / TRIG-04. `seat_is_cad`
  has never been true on a real run; it is tested on synthetic inputs only.
- **R9 figures scaled, not recomputed.** Latched-pose factors are applied to peak-held figures, and the tilted line
  contact is scaled by the square root. The hand calcs stay with TRIG-02 / 03 / 09.
- **String friction** (nut face, floor) is in no model.
- **The trigger's pose during the pull** is not used for the arms: they are taken at the CAD saved pose (trigger 0,
  the worst case for the upper limits).
- **Convergence** of the envelope was not rerun. It is computed on the same poses the audit halved twice, and the
  break and pull were stable there.
- **The y direction.** Tilt of the finger force out of the blade plane was not checked.
- **The scorecard row `latch_trigger_pull` still reads PASS.** It judges the governing pull at r 38 (35.9 N on v3,
  517 N, mu 0.15) against its own 45 N limit, not D5 over the finger band (FAIL, §6). The row's definition and
  limits are not edited, as the task requires; the discrepancy is stated here and in pull_model.md.
- **Twin run on v3** (engine, `latch_contact`, mu 0.15, 22 s): latched N_ns 804.5 N, N_st 295.8 N, Hertz row
  1237.8 MPa (was 1177.5 in the first submission, about 1198 on main), `string_seat_is_cad` False,
  `pull_model_governing` statics_cad_seat.

## For the next lane

- **TRIG-03 (in audit now).** The R9c nut bond alone at 600 N, mu 0.30, is 9.987 MPa on the forces this branch
  reports: 9.35 × 1.0681, where the rest-sense CAD-arm N_ns is 985.3 N against 922.5 legacy. That leaves 0.13 %
  margin; the walls give 9.24. `r9c_runs.py` on main reads legacy N_ns; after this merges, the samples carry the
  envelope.
- **TRIG-14.** With the CAD NutV2 outline about the bore, check that `string_seat_is_cad` comes out true:
  `string_arm_mm.contact` within 0.05 of 9.0831 and `floor_on` false. Only then does the contact statics govern, and
  never below the CAD-arm model.
- **TRIG-04 / CAD-05.** R8 needs a finger-locating feature (groove or pad) plus a lower pull. At the present seat with
  a ±4.5 mm groove, the finger torque must fall from 1364 to ≤ 741 N.mm (-46 %); a lower seat on the blade is the
  cheapest lever (F ∝ 1/arm). Then sear-trigger sliding (1.17 N per mm/rad), the stage ratios and the string arm.
- **TRIG-10.** The handoff must say:
  - the trigger needs oil, and R8 fails at mu 0.15 on v3;
  - the spring specs (§5);
  - that a finger feature is required.
- **TRIG-02.** The spine Hertz on the envelope forces is 4930 / 5310 MPa (517 / 600 N).
- **Viewer (VIS).** `px2_twin/web/3d/cycle.js` draws the frames' `N_ns_N` / `N_st_N` as contact forces. After this
  merges they are the force envelope (the largest any held state can carry), not the advancing-pull forces. Those
  are in `latched_pull_models` and per model in the output. A label "envelope" next to the arrows would say so.
  After merging main into this branch (e770aec), the viewer, drift and cycle-contract tests pass: 168, exit 0.
- **API.**
  - `_LatchSim.seat_is_cad(sinfo)`, `governing_keys(models, sinfo)`, `governing(models, sinfo)`,
    `force_envelope(info, models, sinfo)`; `info["lin_senses"]` from `_finger_torque`.
  - Constants `SEAT_MATCH_TOL_MM`, `CAD_STRING_SEAT_ARM_MM`.
  - Output fields `string_seat_is_cad`, `latched_force_envelope`.
  - The sample fields `N_ns_N` / `N_st_N` are now the envelope (schema comment).
