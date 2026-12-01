# Trigger pull: the two models settled (TRIG-12)

2026-12-01, rework 3 after audits TRIG-12.1, TRIG-12.2 and TRIG-12.3. Every number is `simulated` (2D latch twin, rigid parts,
Coulomb friction, quasi-static) unless it is labelled `CAD` (read from `data/cad_snapshots/2026-12-01_asbuilt.json`)
or `assumed`. Every number is on the code as merged with main after TRIG-11 (exact nut-sear contact): the v3 pulls
are 0.4-1.6 % below the first two submissions, the as-built ones are unchanged (section 0b). Scripts, all from the
repository root:

- `python docs/trigger_v3/pull_model_study.py [preset] [loads]`: models side by side at trigger 0, friction-sense
  decomposition, work balance. Output `pull_model_tables.json`.
- `python docs/trigger_v3/pull_model_cases.py`: true runs (latch, pull to the break, release), v3 and as-built,
  517 and 600 N, mu 0.05 / 0.15 / 0.30. At the latched pose it also gives every model at r 38 with the springs
  x0 / x1 / x2, and the contact forces for the four friction senses x three string arms. Output
  `pull_model_cases.json` (4 workers, 2 min 12 s on Winder). Runs `hold_flat` / `hold_contact` / `hold_cad_seat`
  force the hold test (the break) onto one string arm, for comparison.
- `python docs/trigger_v3/pull_model_runmax.py`: N_ns and N_st over whole true runs (the latch taking the load, the
  latched pose, every pull pose), legacy against what the run reports, and N_st frame by frame up to the break with
  the review's spine criterion (sear-trigger contact within 0.05 mm of a corner). Output `pull_model_runmax.json`
  (3 workers, 45 s).
- `python docs/trigger_v3/pull_model_r8.py`: finger band from the CAD blade, R8 as D5 writes it. Output
  `pull_model_r8.json`. No solve.
- `python docs/trigger_v3/pull_model_r9.py`: force envelope and every R9 figure on file, restated. Output
  `pull_model_r9.json`. No solve (reads the two JSON above).
- `python docs/trigger_v3/pull_model_levers.py`: design levers and sensitivities.
- Tests: `python -m pytest -q px2_twin/sims/latch_contact/test_trig12.py` (14 tests).
- Every JSON writer uses LF (`newline="\n"`).

## 0c. What rework 3 changed (audit TRIG-12.3)

The pull model, the governing rule, R8 and the code are unchanged (no file under `px2_twin/` changed in this rework).
Only the R9 restatement of N_st-driven figures and its tables.

| Finding | Change | Where |
|---|---|---|
| F1: N_st-driven R9 rows restated on the latched-pose ratio, below the N_st the run's frames carry | On v3 the reported N_st grows toward the break: from about 3.1° (mu 0.30) it comes from the easing-off sense (+1,-1) while legacy falls. The pre-break frame maximum is **361.2 N at 517 N and 418.3 N at 600 N** (mu 0.30, at 4.297° / 4.281°, 0.001 / 0.000 mm from the trigger corner, i.e. on the spine), against latched 322.8 / 374.8 N (×1.119 / ×1.116). Each N_st figure is now restated on the basis it was computed on. (a) The spine rows (review B2: largest frame N_st on the spine, 172 N at 517 N, mu 0.30) on the spine frames of this branch's runs, by the review's own criterion (13 frames, 2.875–4.297°). Three readings are printed: direct 361.2 / 172 = 2.100, ratio of maxima 361.2 / 183.8 = 1.966, largest per-pose ratio 2.217. The largest is applied: **spine 3725 → 5546 MPa at 517 N, 4013 → 5962 MPa at 600 N** (was 4947 / 5328; the auditor's direct reading gives 5398 / 5815). (b) The "worst over mu" N_st rows on the frame maximum, not the latched pose: 418.3 / 271.4 = **1.5411** at 600 N (was 1.3810). Tail-dowel tilt 4043 → **4270** MPa, flat land 1602 → 1692, trigger blade bond 6.21 → 6.94 MPa, sear tail 99.4 → 111, hook 60.8 → 67.8, 7075 under the trigger blade 51.1 → 57.0, tail dowel seat 20.7 → 23.1. No verdict flips: spine and tilt already failed, the rest keep margin. Section 8 corrected. No request carried the old spine figure; it was in the report's TRIG-02 line, now corrected. | section 4.2; `pull_model_r9.py`, `pull_model_runmax.py` |
| F2: run-maximum table missed the 600 N, mu 0.30 row; no N_st columns | The table prints all six runs (600 N, mu 0.30: creep legacy 949.2 (8.807), creep now 979.0, pull legacy 920.7, envelope **983.8**). A second table gives N_st per run: latched legacy / reported, pre-break frame maximum with its pose, source and corner distance, frame max / latched, spine frames, and the largest per-pose ratio. Both tables are printed by `pull_model_r9.py` from the JSON. | section 4.2 |

## 0b. What rework 2 changed (audit TRIG-12.2)

| Finding | Change | Where |
|---|---|---|
| F1: R9 restatement incomplete; "no verdict flips" wrong | The table now has every figure on file for three designs: the merged v3 (02_profiles, 05_review, now with the nut blade rows 103 MPa and B3's 13.8 MPa), TRIG-03 A2 (its second submission and audit TRIG-03.2's F3 and F4 figures) and TRIG-03 A4 (its third submission, in audit). Figures computed from a run's largest N_ns (all TRIG-03's) are restated against the largest N_ns the run now reports, not with the latched ratio (section 4.2). One flip: A2's bond alone on its generated floors, 9.91 → **10.20 MPa > 10**. A4's bond alone at width 6.4 comes to **9.99 MPa against 10** (0.08 % margin). My first rework told TRIG-03 "9.987" for A2's nominal footprint; that applied the latched ratio 1.068 to a creep transient and is corrected to 9.62 (section 4.2). | section 4.2; `pull_model_r9.py`, `pull_model_runmax.py` |
| F2: no test on what a run reports | `test_true_run_reports_the_governing_pull_and_the_force_envelope`: a true run (TwinEngine, v3, 517 N, mu 0.15) must report the largest pull of every model (35.48 N, not legacy 27.14) in the output, the scorecard row and every pull sample, the force envelope in `latched_N_ns_N` / `latched_N_st_N`, the Hertz row and the frames, and every held frame at ≥ 0.99 × the latched N_ns. `test_last_held_frame_before_the_break_carries_the_envelope` (mu 0.30) checks the last held frame before the break. Mutation check (`pull_model_mutations.py`): the audit's M4′ and M5 and four more are each caught. | `test_trig12.py` |
| F3: CRLF outputs | The four writers pass `newline="\n"`; the JSON are LF and regenerated. | the scripts |
| Found while doing F1 | Two kinds of frame still read the legacy evaluator. (1) The frames of the latch taking the load (pull_away, before the last): flat formula, whose arm is 8.807 mm when the latch first takes the load and 8.500 once the simulated string has slid down the v3 slope. That transient is TRIG-03's 949.2 / 956.0 N. (2) The last held pose before the break: 915.0 N where the envelope is 977.8 N (600 N, mu 0.30, at the contact-arm break). Both now carry the governing string torque: `_settling_forces` for (1), the same envelope as every pull sample for (2). No run result changes: `pull_model_cases.json` is bit-identical before and after this change. | `sim.py`: `_settling_forces`, `_static_pull`; `_eval_trigger_forces(tau_str=)` |
| The hold test (the break) on the contact arm is facet-dependent | The contact arm of the simulated seat is 6.329 mm at the export's k 1 and 6.073 converged. With it the break moved by 0.0012° (mu 0.30) to 0.0076° (mu 0.05) between k 1 and k 4, against TRIG-11's 0.001°. TRIG-11's test failed on the merged code (full suite, commit 60c023f). The hold test now uses the flat formula, as main does, until `seat_is_cad` (TRIG-14). The break is main's (517 N: 3.378 / 3.759 / 4.311°). Peaks, forces, R8 and R9 are unchanged. Decision logged (TRIG, reversible). | section 6; `sim.py`: `_hold_string_mode`, `hold_string_mode` |
| Merged main (TRIG-11, exact nut-sear contact) | Every JSON regenerated. The v3 legacy pull is now the flat-arm statics with the nut-sear friction reversed **exactly** (27.1443 N both, at mu 0.15): the 0.05° probe that made the 0.1 % difference is gone. | sections 2-7 |

## 0. What the first rework changed (audit TRIG-12.1)

Numbers in this table are that submission's, on the code before TRIG-11.

| Finding | Change | Where |
|---|---|---|
| F1: the finger band left out the place where the finger sits | The band now comes from the part. It is centred on the rearmost point of the concave R 26 front edge (vertical tangent, arm 29.42 mm) and spans ±9 mm of edge, one pad 18 mm wide (`assumed`). Upper limits are judged at the smallest arm in the band (19.22 mm, factor 1.977 on F at r 38). Lower limits are judged at the bottom of the front edge (arm 45.68 mm, factor 0.832). Every R8 cell is rejudged, and the sensitivity to the band width is given. | sections 5 and 6; `pull_model_r8.py` |
| F2: the "largest model" rule could lapse on an audit verdict | The rule now depends on the geometry, in code. R8 is the largest pull of every model unless the simulated string seat is the CAD's: contact arm = 9.0831 ± 0.05 mm and string off the floor. That condition is false on both presets today. The docstrings, schema text and scorecard note all say so. | section 1; `sim.py`: `seat_is_cad`, `governing_keys`, `governing`; tests `test_governing_rule_is_on_the_geometry` and `test_governing_is_never_below_the_cad_arm_while_the_seat_is_not_the_cads` |
| F3: R9 not restated | New R9 table: every figure on file × its force factor, against its limit (section 4.2). Building it exposed a defect in the first submission: N_ns was reported from the governing pull model. On v3 at mu 0.15 and 0.30 that value is **below** the legacy N_ns the twin reported before (517 N: 728 vs 753 N at mu 0.15, 695 vs 795 N at mu 0.30). That made the Hertz row, and any R9 figure computed from the samples, easier to pass. Fixed: the reported forces are now the envelope of the held pose over the four friction senses and the governing models, never below any model, legacy included. | section 4; `sim.py`: `force_envelope`; test `test_reported_forces_are_the_envelope_of_senses_and_models` |
| F4: R8 quoted wrongly | D5 as written: 15–30 N at mu 0.15; ≥ 10 N at mu 0.05; ≤ 45 N at mu 0.30; at 517 and 600 N. Lower bounds are judged on the smallest pull: smallest model, lowest point of the edge. | section 6 |

## 1. Answer

| | |
|---|---|
| Retained model (physics) | The contact-constrained statics (`_LatchSim._finger_torque`). Friction acts against the slip of the solved release motion; the string torque comes from the solved string contact (`_string_torque`, mode `contact`). It is the only model whose finger work equals string work (from the string travel) + spring work + friction work, to 0.002 % (section 3). The break (hold test) uses the flat formula, as on main, until the seat is the CAD's: today's contact arm depends on the export's facet resolution (section 6). |
| Kept as labelled comparison | `legacy` (the old evaluator, with the nut-sear friction reversed); `statics_flat` (string arm 8.5, TRIG-01 as merged); `statics_cad_seat` (string arm of the CAD NutV2 groove, 9.0831 mm). Every pull sample carries all four (`F_models_N`), and the output carries `peak_pull_models_N` and `latched_pull_models`. |
| What R8 is judged on | `governing`: **the largest pull of every model while the simulated string seat is not the CAD's**. `seat_is_cad` tests that the contact arm is within `SEAT_MATCH_TOL_MM` (0.05) of `CAD_STRING_SEAT_ARM_MM` (9.0831) and that the string is off the floor. Once it holds, R8 uses the larger of `statics` and `statics_cad_seat`. Today `seat_is_cad` is false on both presets (v3: 6.329 mm, string wedged on the floor; as-built: 8.475 mm), so R8 reads the CAD-arm model, which is the largest everywhere. The rule depends on the geometry, not on an audit verdict. It changes only when TRIG-14 puts the CAD NutV2 outline about the CAD bore and the contact arm comes out at the CAD value. |
| Forces reported (`latched_N_ns_N`, `latched_N_st_N`, the Hertz row, and `N_ns_N` / `N_st_N` of every sample) | `force_envelope`: the largest N_ns and N_st over the four friction senses at both contacts and over the governing models (legacy included while it governs). A held pose is static, so its friction sense depends on how it was reached: settling onto the sear, pulling, or easing off. Any of the four senses can be present. v3, 517 N, mu 0.15: N_ns 799.9 N (rest sense, CAD arm) and N_st 292.0 N (pull sense, CAD arm), against 748.6 / 214.8 N from the legacy evaluator. `latched_force_envelope` records where each comes from. The frames of the latch taking the load carry the legacy evaluator with the string torque of the governing models (`_settling_forces`, section 0b). |
| R8 | **FAIL** on v3 at mu 0.15 and 0.30, at both loads and every spring scale. 517 N, mu 0.15: judged 70.1 N (band top, limit 30). mu 0.30: 121.9 N (limit 45). At mu 0.05 the ≥ 10 N floor passes with the assumed springs (12.8 N at 517 N) and fails with none (9.6 N). The as-built trigger fails at every mu. Section 6. On today's blade, no pull level passes D5 at mu 0.15 unless the finger is located (section 7). |

## 2. Term by term at 517 N, trigger 0, v3 candidate

Same solved pose for every model (latched, trigger at 0). F at r 38 mm, the R8 radius.

| mu | legacy | statics, arm 8.5 (TRIG-01) | statics, contact arm 6.329 (retained) | statics, CAD arm 9.083 |
|---|---|---|---|---|
| 0 | 12.96 | 12.96 | 10.64 | 13.58 |
| 0.05 | 18.15 | 19.32 | 15.37 | 20.38 |
| 0.15 | 27.14 | 33.45 | 25.87 | 35.48 |
| 0.30 | 36.67 | 57.95 | 44.09 | 61.67 |

(The task quotes 19.8 / 34.1 / 58.7 and 18.6 / 27.7 / 37.4 N from an earlier TRIG-01 session. TRIG-01 as merged and
its audit gave 19.53 / 33.83 / 58.58 and 18.36 / 27.51 / 37.28; on the code after TRIG-11 (exact nut-sear contact)
the same models give 19.32 / 33.45 / 57.95 and 18.15 / 27.14 / 36.67.)

**At mu 0 the two models give the same pull (12.96 N) with the same string arm.** Both are the same moment chain
nut -> sear -> trigger; without friction the kinematics do not enter. So the whole legacy/statics difference is
friction, and the whole statics/statics difference is the string arm.

**Friction senses.** The statics take each friction force against the relative slip of the release motion,
computed from the solved kinematics: per radian of trigger, the nut turns dn = -0.0784 (the sear drives the nut
**closed**, the string is pushed back), the sear ds = +0.1368; the slip is +0.380 mm at the nut-sear contact and
+18.06 mm at the sear-trigger contact (the tail dowel slides along the blade). The legacy evaluator fixes the senses
from the lever geometry instead. Imposing each combination of senses on the statics (arm 8.5):

| mu | (ns, st) = slip senses (+,+) = statics | (-,+) | (+,-) | (-,-) | legacy |
|---|---|---|---|---|---|
| 0.05 | 19.32 | **18.15** | 7.35 | 7.09 | **18.15** |
| 0.15 | 33.45 | **27.14** | -5.03 | -3.12 | **27.14** |
| 0.30 | 57.95 | **36.67** | -26.15 | -14.29 | **36.67** |

The legacy evaluator **is** the statics with the nut-sear friction reversed (exactly since TRIG-11: 27.1443 N both
at mu 0.15; before, its 0.05° contact probe left 0.1 %), with the same sear-trigger sense. Reversed means: friction at the nut-sear contact acts as if the
nut were sliding open on the sear (the sense the string would drive it in if the sear did not hold), while the
solved motion has the sear driving the nut closed (the kinematic term dn = -0.0784 deg/deg; -0.0797 before TRIG-11,
-0.083 in the task text from an earlier session). Only the sense matters, not the size of that slip: the ns friction force has a long
lever about the sear pivot, so reversing it lowers N_st from 273.1 to 214.8 N at mu 0.15, and N_st carries the
sear-trigger friction, which is where the pull goes (friction at the two contacts, nearly all of it at the
sear-trigger, is 64 % of the finger work over 0-3° at mu 0.15: 29.73 of 46.70 N.mm). Energy says the
same (section 3): the legacy pull implies -42.7 N.mm/rad of friction work at the nut-sear contact at mu 0.15, i.e.
friction feeding energy in. That is impossible, so the legacy evaluator is wrong, not merely different.

**String arm.** The old formula takes the string torque as F x (string height - nut pivot height) = 517 x 8.5. That
is right only if the nut face under the string is vertical. On the simulated v3 nut it is not: the string (r 1.5,
centre B(-183.240, 24.500)) touches the nut on a face whose normal is (0.785, -0.620) in N (38.3° below horizontal,
pointing rearward and down); the string is wedged between that face and the string floor (N y 7.5 = B z 24.5, string
bottom on the plate top z 23.0; the floor is hard-coded in `_build_latch_cfg`, `assumed`), which carries 408 N
upward. Nut-string normal force 658.7 N; torque on the nut 3272 N.mm = 517 x **6.329 mm**. The pose solve moves the
string 6.329 mm per radian of nut rotation (6.3288 to 6.3300 over 0-3°), the same number: the force balance and the
travel agree once the torque is read from the contact. On the as-built preset (legacy nut about its own z 17 pivot)
the string sits in the groove clear of the floor and the contact arm is 8.475 mm, next to the flat 8.5: the formula
was right for the nut it was written for and became wrong when the v3 preset moved the same outline to the z 16 pivot
(section 4).

## 3. Third derivation: work

Over a trigger rotation [a, b], from the solved poses only: finger work = 517 N x string travel (read from the
string position, not from any torque) + spring work + mu N |slip| summed over both contacts. 1/64° spacing,
trapezoid. v3, 517 N. "Residual" = (finger work of the model - right-hand side) / finger work.

| mu | range | string work | springs | friction (retained model's N) | finger work, retained | residual retained | residual arm 8.5 | residual CAD arm | F from work, at r 38 | F retained (mean) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0-0.25° | 1.090 | 0.646 | 0 | 1.736 | -0.00 % | +17.73 % | +21.46 % | 10.47 | 10.47 |
| 0 | 0-3° | 9.194 | 7.781 | 0 | 16.974 | -0.00 % | +15.66 % | +19.07 % | 8.53 | 8.53 |
| 0.05 | 0-0.25° | 1.090 | 0.646 | 0.783 | 2.519 | +0.00 % | +11.83 % | +14.22 % | 15.19 | 15.19 |
| 0.15 | 0-0.25° | 1.090 | 0.646 | 2.521 | 4.257 | +0.00 % | +6.80 % | +8.13 % | 25.67 | 25.67 |
| 0.15 | 0-3° | 9.194 | 7.781 | 29.726 | 46.701 | +0.00 % | +5.24 % | +6.28 % | 23.47 | 23.47 |
| 0.30 | 0-0.25° | 1.090 | 0.646 | 5.535 | 7.271 | +0.00 % | +3.91 % | +4.67 % | 43.85 | 43.85 |
| 0.30 | 0-3° | 9.194 | 7.781 | 65.119 | 82.095 | +0.00 % | +2.93 % | +3.49 % | 41.26 | 41.26 |

(N.mm. The 0.05 / 0-3° row is in `pull_model_tables.json`: residuals -0.00 / +9.68 / +11.67 %.) Stated tolerance:
0.5 % (test `test_work_balance_with_string_travel`, 0-1°, 1/32°); met by 50x. With the 8.5 arm the same test fails
at mu 0 by +17 % (`test_work_balance_rejects_the_flat_string_arm`), which is audit TRIG-01.1 O1 (auditor: 20.58
against 17.48 N.mm over 0-3.25°; here 20.13 against 16.97 over 0-3°). All four models reduce to one value at mu 0
when they use the same arm (12.96 N at 8.5; legacy = statics to 0.0001 N).

The legacy evaluator's finger work over 0-3° at mu 0.15 is 49.11 N.mm. It cannot be balanced term by term against
the right-hand side, because it carries two errors that partly cancel: the 8.5 arm (517 x 8.5 x 0.161° of nut
rotation = 12.35 N.mm of string work, where the string travel gives 9.19) and the reversed nut-sear friction, which
feeds energy in at the nut-sear contact (-42.7 N.mm/rad at trigger 0, section 2).

Not in any model: friction at the string (string on the nut face and on the floor). On the v3 seat the string slides
0.018 mm over 0-3° under 659 N (nut) and 408 N (floor): at mu 0.15 about 0.15 x 1067 x 0.018 = 2.9 N.mm against
46.7 N.mm of finger work, +6 %. On the CAD groove (section 4) the string sits at the bottom of the groove and moves
with it; that term is about zero.

## 4. The string arm from the CAD (audit TRIG-01.1 O1)

CAD NutV2 (TRIG-16 reader, `load_asbuilt()["NutV2-1"]`): the string groove is a concave arc, R 2.75 on the y ±3.4
faces and R 2.25 on the slot walls (y ±1.5), both about **B(-184.1053, 25.0831)**. The Load string is d 3 (z band
23.889-26.889), centreline B(-183.643, 0, 25.389) at the nut, and runs to the cams at z 25.389 (CAD, `strings`,
`cam_and_string_z`). Pulled forward, a d 3 string in an R 2.25-2.75 groove settles where the groove is deepest in the
pull direction: at the height of the groove centre, force horizontal. The string must come down 0.31 mm from its
plane to get there; with two legs of 115.9 mm at about 259 N each the string's vertical stiffness is about
2 x 259 / 115.9 = 4.5 N/mm, so 1.4 N, a 0.15° tilt of the force. Its bottom is then at z 23.58, clear of the plate
top at 23.0: no floor contact, no wedge.

| nut pivot | string arm (CAD groove centre height above the pivot) | source |
|---|---|---|
| CAD bore B(-185.9867, 16.0) | **9.0831 mm** (±0.033 mm per degree of nut rotation from the saved pose) | CAD; `CAD_STRING_SEAT_ARM_MM`, recomputed in `test_cad_string_seat_arm_from_the_snapshot` |
| z 17.0 (the simulator's old pivot, TRIG-14 open) | 8.0831 mm | CAD outline about the wrong pivot |
| simulated v3 nut (baseline polygon placed about z 16) | 6.329 mm, string wedged on the assumed floor (export k 1, the mechanics' resolution; 6.073 mm converged, k ≥ 8) | simulated |
| simulated as-built nut (baseline polygon about z 17) | 8.475 mm, string in the groove | simulated |

So the CAD does **not** show the lower torque. On the CAD part the arm is 9.083 mm: 7 % above the old 8.5 and 44 %
above the 6.329 of the simulated v3 seat. The 6.329 is an artefact of the v3 preset. It places the baseline nut
polygon (`CadSnapshot.latch.nut_poly_rel`, drawn about z 17, not the CAD NutV2 outline: TRIG-14) about the z 16 bore,
which drops its string seat by 1 mm onto a sloping face.

Hence:
- The hold test (the break) uses the flat formula, as on main, until the seat is the CAD's (section 6, rework 2).
  The contact torque is the retained model for the pull comparison and the work balance.
- R8 reads the largest model, and the forces read the envelope (section 1), until the simulated seat is the CAD's
  (`seat_is_cad`).

When TRIG-14 runs the CAD NutV2 outline about the bore, the contact arm should come out at the CAD arm. The as-built
row shows that the contact arm follows the groove when the seat is where the outline was drawn. The code then lets the
contact statics govern, never below the CAD-arm model.

### 4.1 Forces at the latched pose: models, friction senses, envelope

v3 candidate, trigger 0 (`pull_model_r9.py`, from `pull_model_cases.json`).
- "Pull" (+,+): friction against the slip of an advancing pull.
- "Rest" (-,+): nut-sear friction in the settling sense. When the latch takes the load, the string drives the nut open
  onto the sear. This is the same sense the legacy evaluator uses.
- The envelope also covers (+,-) and (-,-), easing off. Neither sets the envelope here.

| load | mu | N_ns: legacy / pull, contact arm / pull, CAD arm / rest, CAD arm / **envelope** | N_st: legacy / pull contact / pull CAD / rest CAD / **envelope** | factor N_ns | factor N_st |
|---|---|---|---|---|---|
| 517 | 0.05 | 723.4 / 521.1 / 748.0 / 773.1 / **773.1** | 233.7 / 188.0 / 270.4 / 249.8 / **270.4** | 1.0686 | 1.1571 |
| 517 | 0.15 | 748.6 / 504.7 / 724.4 / 799.9 / **799.9** | 214.8 / 203.0 / 292.0 / 229.6 / **292.0** | 1.0686 | 1.3593 |
| 517 | 0.3 | 789.8 / 482.0 / 691.8 / 843.9 / **843.9** | 183.0 / 224.4 / 322.8 / 195.6 / **322.8** | 1.0686 | 1.7639 |
| 600 | 0.05 | 839.6 / 604.8 / 868.0 / 897.2 / **897.2** | 271.4 / 218.4 / 314.0 / 290.2 / **314.0** | 1.0686 | 1.1569 |
| 600 | 0.15 | 868.8 / 585.8 / 840.7 / 928.4 / **928.4** | 249.5 / 235.8 / 339.1 / 266.7 / **339.1** | 1.0686 | 1.3590 |
| 600 | 0.3 | 916.6 / 559.4 / 802.8 / 979.4 / **979.4** | 212.6 / 260.7 / 374.8 / 227.3 / **374.8** | 1.0686 | 1.7631 |

Forces in N.
- The largest N_ns is the rest state with the CAD arm (= legacy × 9.0831/8.5).
- The largest N_st is the advancing pull with the CAD arm.
- Factor = envelope / legacy. The legacy force is the one every R9 figure on file was computed from.
- Worst over mu at the latched pose: N_ns 1.0686, N_st 1.3810 (600 N) / 1.3813 (517 N). These are latched-pose
  factors only. N_st grows along the pull (up to ×1.119 the latched envelope before the break, section 4.2), so the
  N_st-driven R9 figures are restated on the pre-break frame maximum (1.5411 at 600 N), not on these.
- Over a whole run the largest N_ns is the envelope at a pull pose near 3° (600 N, mu 0.30: 983.8 N); the frames of the
  latch taking the load now read 979.0 N (`pull_model_runmax.py`, section 4.2).
- As-built envelope, 517 / 600 N (`pull_model_cases.json`, `latched_envelope`): N_ns 1089.8 / 1264.8 N; N_st
  668–1201 / 776–1395 N over mu (unchanged by TRIG-11).

### 4.2 R9 restated

The R9 figures on file are hand calcs (`assumed` constants on `simulated` loads), computed from the legacy N_ns and
N_st. `pull_model_r9.py` restates each as figure x (force the twin now reports, on the figure's own basis) / (force
the figure was computed from): linear for bearing, bond and bending, square root for Hertz (approximately square root
for the tilted line contact). Nothing but the load is recomputed; the hand calcs belong to TRIG-02 (R9a), TRIG-03 (the
nut insert, R9b / R9c) and TRIG-09.

Three designs are listed, because their figures are all on file:
- **v3 merged**: the trigger v3 candidate on main (`02_profiles.md`, `05_review.md`), including the nut blade rows
  (R9b 103 MPa, B3's bond 13.8 MPa) that the first rework had replaced by TRIG-03's.
- **TRIG-03 A2**: TRIG-03's second submission, set aside by audit TRIG-03.2. Its F3 and F4 figures are included.
- **TRIG-03 A4**: TRIG-03's third submission, in audit now (branch `task/TRIG-03`, commit 3d28fca).

**Bases.** Each figure is restated against the force the twin now reports on the poses the figure was computed on.
- v3 merged, N_ns: latched pose (or worst over mu). Factor = envelope / legacy at that pose, same code (section 4.1):
  1.0686 = 9.0831 / 8.5. It is 1.0686 at every recorded pose of every run, so the latched ratio is exact for N_ns.
- v3 merged, N_st, worst over mu (D13, 02_profiles, review R9a/R9c): restated on the largest N_st any held frame
  reports up to the break, over mu: 418.3 / 271.4 = **1.5411** at 600 N (audit TRIG-12.3 F1). The latched-only
  ratio 1.3810 would leave out up to ×1.116 that the pull path carries before the break (N_st table below).
- v3 merged, N_st on the spine (review B2, `handcalc_review.py`: the largest frame N_st where the sear-trigger
  contact is within 0.05 mm of a corner; 172 N at 517 N, mu 0.30; its 600 N figure is ×600/517): restated on the
  spine frames of this branch's runs, picked by the same criterion. Three readings are printed in the basis column;
  the largest is applied, so nothing gets easier: direct (spine max now / N used), ratio of maxima (spine max now /
  legacy spine max now) and the largest per-pose ratio (now / legacy at the same pose). The per-pose ratio governs:
  2.217 / 2.208.
- TRIG-03's figures were computed from the largest N_ns of a whole run: 956.0 N at 600 N and 823.8 N at 517 N, mu
  0.30, read from the frames before TRIG-11 was merged. Those maxima are not at the latched pose. They are a transient
  of the flat formula while the latch takes the load: the formula's arm, the string height above the nut pivot, is
  8.807 mm when the latch first takes the load and 8.500 mm once the simulated string has slid down the v3 nut's
  sloped face (table below, column 3; 949.2 /
  817.9 N on today's code, the values TRIG-03 quotes for the merged code). The CAD groove's arcs are concentric, so its
  arm is 9.0831 mm wherever the string sits. With the governing string torque those frames read 979.0 N, and the
  largest N_ns of the run is a pull pose near 3°: **983.8 N** at 600 N, **847.7 N** at 517 N. TRIG-03's figures are
  restated with that run maximum: factor 983.8 / 956.0 = 1.0291 and 847.7 / 823.8 = 1.0290. Applying the latched
  ratio 1.0686 to 956.0 would count the arm twice; the first rework did that (below).

Largest N_ns over a whole true run, v3, from `pull_model_runmax.json` (N; the creep columns are the frames of the
latch taking the load):


| load | mu | creep: legacy max N_ns (flat arm there) | creep: now | pull poses: legacy max | pull poses: envelope max | reported max over the run |
|---|---|---|---|---|---|---|
| 517 | 0.05 | 749.3 (8.807) | 772.8 | 726.4 | 776.3 | **776.3** |
| 517 | 0.15 | 775.3 (8.807) | 799.6 | 751.8 | 803.4 | **803.4** |
| 517 | 0.3 | 817.9 (8.807) | 843.6 | 793.3 | 847.7 | **847.7** |
| 600 | 0.05 | 869.5 (8.807) | 896.9 | 843.0 | 900.9 | **900.9** |
| 600 | 0.15 | 899.8 (8.807) | 928.0 | 872.5 | 932.3 | **932.3** |
| 600 | 0.3 | 949.2 (8.807) | 979.0 | 920.7 | 983.8 | **983.8** |

N_st over the same runs (`pull_model_runmax.json`, `N_st_pre_break`; N). "Pre-break frame max" is the largest N_st_N of the trigger_pull frames up to the break, with the pose, the friction sense / model it comes from, and the distance of the sear-trigger contact from the nearest convex corner (`sim.contact_corner_distances`, on the corner geometry the sim's own corner check uses). "Spine frames" are the frames within 0.05 mm of a corner, the review's B2 criterion (`handcalc_review.py`). "Largest per-pose ratio" is reported / legacy at the same pose.

| load | mu | N_st latched: legacy / reported | N_st pre-break frame max (trigger deg; from; st corner mm) | frame max / latched reported | spine frames (deg) | spine max: reported / legacy | largest per-pose ratio |
|---|---|---|---|---|---|---|---|
| 517 | 0.05 | 233.7 / 270.4 | **271.8** (2.2500; statics_cad_seat; 0.207) | 1.0052 | 5 (2.875-3.375) | 271.8 / 235.4 | 1.1651 |
| 517 | 0.15 | 214.8 / 292.0 | **296.9** (3.7500; statics_cad_seat senses (+1,-1); 0.001) | 1.0169 | 8 (2.875-3.750) | 296.9 / 216.0 | 1.4375 |
| 517 | 0.3 | 183.0 / 322.8 | **361.2** (4.2970; statics_cad_seat senses (+1,-1); 0.001) | 1.1190 | 13 (2.875-4.297) | 361.2 / 183.8 | 2.2169 |
| 600 | 0.05 | 271.4 / 314.0 | **315.7** (2.3750; statics_cad_seat; 0.170) | 1.0053 | 5 (2.875-3.344) | 315.7 / 273.5 | 1.1640 |
| 600 | 0.15 | 249.5 / 339.1 | **344.5** (3.7340; statics_cad_seat senses (+1,-1); 0.001) | 1.0160 | 8 (2.875-3.734) | 344.5 / 250.9 | 1.4351 |
| 600 | 0.3 | 212.6 / 374.8 | **418.3** (4.2810; statics_cad_seat senses (+1,-1); 0.000) | 1.1159 | 13 (2.875-4.281) | 418.3 / 213.5 | 2.2075 |

| design | rule | item | on file | basis | factor | restated | limit | verdict | source |
|---|---|---|---|---|---|---|---|---|---|
| v3 merged | R9a | nose dowel on nut blade, flat land, Hertz | 1879 | N_ns 600 N mu 0.3, latched (sqrt) | 1.0686 | **1942** | 3000 | PASS | 02_profiles.md R9a (designer), review agrees |
| v3 merged | R9a | nose dowel on nut blade, axis tilt 2-5.6 mrad (upper end) | 4000 | N_ns 600 N, worst over mu, latched (sqrt) | 1.0686 | **4135** | 3000 | FAIL (was FAIL) | 05_review.md R9a (handcalc_review.py misalignment) |
| v3 merged | R9a | tail dowel on trigger blade, flat land, Hertz | 1363 | N_st 600 N, worst over mu: pre-break frame max 418.3 / legacy latched 271.4 (latched-only ratio 1.3810, not applied) (sqrt) | 1.5411 | **1692** | 3000 | PASS | D13 (00_constraints.md), review agrees |
| v3 merged | R9a | tail dowel on trigger blade, axis tilt (upper end) | 3440 | N_st 600 N, worst over mu: pre-break frame max 418.3 / legacy latched 271.4 (latched-only ratio 1.3810, not applied) (sqrt) | 1.5411 | **4270** | 3000 | FAIL (was FAIL) | 05_review.md R9a |
| v3 merged | R9a | tail dowel on the R0.1 blade spine, 517 N | 3725 | N_st 517 N mu 0.3, 13 spine frames 2.875-4.297 deg: direct 361.2 / 172.0 used = 2.1000; ratio of maxima 361.2 / 183.8 = 1.9655; largest per-pose ratio 2.2169; applied: per-pose (sqrt) | 2.2169 | **5546** | 3000 | FAIL (was FAIL) | 05_review.md B2 (N_st on the spine at mu 0.30) |
| v3 merged | R9a | tail dowel on the R0.1 blade spine, 600 N | 4013 | N_st 600 N mu 0.3, 13 spine frames 2.875-4.281 deg: direct 418.3 / 199.6 used = 2.0956; ratio of maxima 418.3 / 213.5 = 1.9592; largest per-pose ratio 2.2075; applied: per-pose (sqrt) | 2.2075 | **5962** | 3000 | FAIL (was FAIL) | 05_review.md B2 |
| v3 merged | R9b | 7075 under the nut blade | 103 | N_ns 600 N, worst over mu, latched | 1.0686 | **110.1** | 250 | PASS | 02_profiles.md R9b; 05_review.md R9b agrees |
| v3 merged | R9b | nut blade pocket, square end wall, all the drag | 67 | N_ns 600 N mu 0.3, latched | 1.0686 | **71.6** | 250 | PASS | 02_profiles.md R9c line (277 N at mu 0.30) |
| v3 merged | R9b | 7075 under the trigger blade | 37 | N_st 600 N, worst over mu: pre-break frame max 418.3 / legacy latched 271.4 (latched-only ratio 1.3810, not applied) | 1.5411 | **57.02** | 250 | PASS | 02_profiles.md R9b |
| v3 merged | R9b | sear cheek holes (nose dowel) | 88 | N_ns 600 N, worst over mu, latched | 1.0686 | **94.04** | 250 | PASS | 02_profiles.md R9b |
| v3 merged | R9b | tail dowel seat | 15 | N_st 600 N, worst over mu: pre-break frame max 418.3 / legacy latched 271.4 (latched-only ratio 1.3810, not applied) | 1.5411 | **23.12** | 250 | PASS | 02_profiles.md R9b |
| v3 merged | R9c | nut blade bond alone at release, open outboard end (B3) | 13.8 | N_ns 600 N mu 0.3, latched | 1.0686 | **14.75** | 10 | FAIL (was FAIL) | 05_review.md B3 (0.30 x 922.7 / 20.1 mm2) |
| v3 merged | R9c | trigger blade bond | 4.5 | N_st 600 N, worst over mu: pre-break frame max 418.3 / legacy latched 271.4 (latched-only ratio 1.3810, not applied) | 1.5411 | **6.935** | 10 | PASS | 05_review.md R9c |
| v3 merged | R9d | sear cheeks, root bending | 154 | N_ns 600 N, worst over mu, latched | 1.0686 | **164.6** | 251.5 | PASS | 02_profiles.md R9d (review: 149) |
| v3 merged | R9d | sear centre-plate tail, root bending | 72 | N_st 600 N, worst over mu: pre-break frame max 418.3 / legacy latched 271.4 (latched-only ratio 1.3810, not applied) | 1.5411 | **111** | 251.5 | PASS | 02_profiles.md R9d (review: 65) |
| v3 merged | R9d | trigger hook, root bending | 44 | N_st 600 N, worst over mu: pre-break frame max 418.3 / legacy latched 271.4 (latched-only ratio 1.3810, not applied) | 1.5411 | **67.81** | 251.5 | PASS | 02_profiles.md R9d |
| v3 merged | R9d | nut catch, root bending | 84 | N_ns 600 N, worst over mu, latched | 1.0686 | **89.76** | 251.5 | PASS | 02_profiles.md R9d |
| v3 merged | R9d | sear lock pin (hardened), shear | 215 | N_ns 600 N, worst over mu, latched | 1.0686 | **229.7** |  | no limit in R9 | 05_review.md R9d (no limit in R9d: hardened pin) |
| v3 merged | R9d | nose cross-dowel bending (hardened) | 305 | N_ns 600 N, worst over mu, latched | 1.0686 | **325.9** |  | no limit in R9 | 02_profiles.md R9d (no limit in R9d: hardened) |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9b | 7075 under the nut blade, latched contact | 69 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **71.01** | 250 | PASS | TRIG-03 submission 2 (task/TRIG-03: ops/reports/_archive/TRIG-03.submission2.md) |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9b | 7075 under the nut blade tip, end of the release slide | 181.3 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **186.6** | 250 | PASS | TRIG-03 submission 2 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9b | shoulder flat, all the drag, h 0.33, build-spec breaks <= 0.07 | 188.9 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **194.4** | 250 | PASS | TRIG-03 submission 2 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9b | shoulder flat, all the drag, h 0.35, brief's 0.1 breaks | 290 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **298.4** | 250 | FAIL (was FAIL) | audit TRIG-03.2 F3 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9b | shoulder flat, all the drag, h 0.33, brief's 0.1 breaks | 334 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **343.7** | 250 | FAIL (was FAIL) | audit TRIG-03.2 F3 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9b | shoulder flat, all the drag, h 0.30, D12 0.10 breaks | 435 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **447.6** | 250 | FAIL (was FAIL) | audit TRIG-03.2 F3 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9c | bond alone, nominal footprint 4.645 x 6.6, 600 N | 9.35 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **9.622** | 10 | PASS | TRIG-03 submission 2 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9c | bond alone, nominal footprint, 517 N | 8.06 | N_ns 517 N mu 0.3: run max 847.7 / 823.8 used (latched ratio 1.0686, not applied) | 1.0290 | **8.294** | 10 | PASS | TRIG-03 submission 2 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9c | bond alone, generated flat floors 4.385 x 6.6, 600 N | 9.91 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **10.2** | 10 | FAIL (FLIP: was PASS) | audit TRIG-03.2 F4 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9c | bond alone, nominal length x 6.4 (brief's stoned edges), 600 N | 10.22 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **10.52** | 10 | FAIL (was FAIL) | audit TRIG-03.2 F4 |
| TRIG-03 A2 (set aside, audit TRIG-03.2) | R9c | bond with the walls, gaps 0-0.05, 600 N | 8.65 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **8.902** | 10 | PASS | TRIG-03 submission 2 |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9c | bond alone, generated floors 4.615 x 6.6, 600 N | 9.42 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **9.694** | 10 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9c | bond alone, generated floors 4.615 x 6.5, 600 N | 9.56 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **9.838** | 10 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9c | bond alone, generated floors 4.615 x 6.4, 600 N | 9.71 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **9.992** | 10 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9c | bond alone, generated floors 4.615 x 6.4, 517 N | 8.37 | N_ns 517 N mu 0.3: run max 847.7 / 823.8 used (latched ratio 1.0686, not applied) | 1.0290 | **8.613** | 10 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9b | shoulder flat, all the drag, h 0.31 (stacked low) | 206.9 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **212.9** | 250 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9b | shoulder flat, all the drag, h 0.35 | 173.8 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **178.9** | 250 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9b | inboard end wall, all the drag | 57.9 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **59.58** | 250 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9b | 7075 under the latched contact | 103.6 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **106.6** | 250 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | R9b | 7075 under the tip, end of the release slide | 181.3 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **186.6** | 250 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | insert | tip-root peak, sharp-notch bound Kt 12.8, 600 N (static, Sut/2) | 533 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **548.5** | 1000 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca); allowables are TRIG-03's (assumed) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | insert | tip-root peak, sharp-notch bound, 517 N (fatigue, R 0) | 459 | N_ns 517 N mu 0.3: run max 847.7 / 823.8 used (latched ratio 1.0686, not applied) | 1.0290 | **472.3** | 764 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | insert | unnotched bending, largest on the path, 600 N (static) | 751 | N_ns 600 N mu 0.3: run max 983.8 / 956 used (latched ratio 1.0686, not applied) | 1.0291 | **772.8** | 1000 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |
| TRIG-03 A4 (in audit, task/TRIG-03 3d28fca) | insert | unnotched bending, largest on the path, 517 N (fatigue) | 647 | N_ns 517 N mu 0.3: run max 847.7 / 823.8 used (latched ratio 1.0686, not applied) | 1.0290 | **665.8** | 764 | PASS | ops/reports/TRIG-03.md on task/TRIG-03 (3d28fca) |

What moves:
- Every N_st-driven figure of the merged v3 rises by 1.54 (worst over mu, frame maximum) to 2.22 (spine, per-pose):
  the legacy N_st was low because its nut-sear friction was reversed, and the easing-off sense raises N_st toward
  the break. Every N_ns-driven figure rises by 1.0686, the CAD arm.
- **One verdict flips: TRIG-03 A2's bond alone on its generated flat floors, 9.91 → 10.20 MPa > 10** (audit TRIG-03.2
  F4's figure). A2 is already set aside by that audit.
- **TRIG-03 A4 (in audit): bond alone at width 6.4 (the brief's stoned edges), 600 N, mu 0.30: 9.71 → 9.99 MPa against
  10, a margin of 0.008 MPa (0.08 %).** At 6.5 / 6.6 wide: 9.84 / 9.69. At 517 N: 8.61. Every other A4 figure keeps a
  clear margin: shoulder flat 212.9 MPa (h 0.31) against 250; tip-root peak 548.5 / 472.3 against TRIG-03's 1000 /
  764; unnotched bending 772.8 / 665.8 against the same.
- The R9a failures of the merged v3 (tilt, spine) were failures already, and they grow: spine 3725 → **5546** MPa at
  517 N and 4013 → **5962** MPa at 600 N on 361.2 / 418.3 N on the spine; tail-dowel tilt 3440 → 4270 MPa
  (TRIG-02). A spine radius sized for 3000 MPa must carry those loads (R scales with N at fixed p0).
- The merged v3 bond at release (review B3, open outboard end) grows 13.8 → 14.75 MPa (was a failure; TRIG-03's
  closed pocket is the fix in progress).
- **Correction to the first rework.** It restated A2's nominal-footprint bond as 9.35 x 1.0681 = 9.987 MPa and said
  so to the supervisor (request SUP-1796130560). That applied the latched ratio to a figure computed from the creep
  transient above. With the run maximum it is 9.62 MPa. The correction does not ease anything that is judged: on
  A2 the figure that governs is the generated-floor one, which now fails, and A4's own figure has 0.08 % margin.
- The scorecard Hertz row (`latch_nut_sear_stress`, assumed-crown hand formula) reads the envelope N_ns: 799.9 N at
  517 N, mu 0.15 (legacy 748.6).

## 5. Finger position and springs

**What the models give.** Every model gives the finger torque about the trigger pivot. `F_r38` = torque / 38 mm is
the force at R8's text radius (preset `trigger_finger_radius_mm` 38.0, `assumed`). At any other point the force is
torque / moment arm. Every model peaks at trigger 0 in all 12 true runs (largest difference between the run's peak and
the trigger-0 value: 0.0 N), so the factors below apply to the peak.

**The blade (CAD, `trigger_finger`).** TriggerLeft/Right, y 0 face, pivot B(-215.8867, 6.0).
- The front edge is a concave R 26 arc (D2@Sketch1@TriggerLeft) about c = B(-190.9867, -23.4156), running from
  B(-204.2575, -1.0575) at the top to B(-211.2685, -39.6836) at the bottom.
- The tip is an R 2 arc; there is no finger-pad feature.
- The body plates end at z 0 above the blade (trigger-zone envelope), so the whole edge is reachable.
- v3 keeps this blade and pivot (`trigger_v3.py`: "finger lever, boss, spring seat unchanged"), so both cases use it.

**Where the finger sits (from the part).** A finger pulling rearward on a concave edge settles where the edge is
vertical: its rearmost point, c - (26, 0) = B(-216.9867, -23.4156). There the edge normal is horizontal and the
moment arm is 29.4156 mm for a force normal to the edge or along -x. s is the arc length from that point, + upward
toward the pivot; the edge spans s -17.58 to +26.91 mm.

**Band (`assumed`).** All finger placements whose pad covers the rearmost point: centre of pressure within half a pad
of it, s in [-9, +9] mm. That is a pad 18 mm wide; the audit's 15 mm pad is inside it.

**Force direction.** Two cases:
- normal to the edge: a frictionless pad;
- along -x: a finger pulling straight back, held on the edge by skin friction.

The smaller arm of the two sets the larger pull.

| s mm | point B | r from pivot | arm, normal | arm, along x | factor on F_r38 (smaller arm) |
|---|---|---|---|---|---|
| -9.0 | (-215.4445, -32.2369) | 38.239 | 36.119 | 38.237 | 1.052 |
| -6.0 | (-216.2975, -29.3625) | 35.365 | 34.331 | 35.363 | 1.107 |
| -3.0 | (-216.8138, -26.4089) | 32.422 | 32.087 | 32.409 | 1.184 |
| 0 (seat) | (-216.9867, -23.4156) | 29.436 | 29.416 | 29.416 | 1.292 |
| +3.0 | (-216.8138, -20.4223) | 26.439 | 26.353 | 26.422 | 1.442 |
| +6.0 | (-216.2975, -17.4687) | 23.472 | 22.941 | 23.469 | 1.656 |
| **+9.0 (upper limits)** | (-215.4445, -14.5943) | 20.599 | **19.223** | 20.594 | **1.977** |
| **bottom of the edge (lower limits)** | (-211.2685, -39.6836) | 45.916 | 38.526 | **45.684** | **0.832** (larger arm) |

Every 1.5 mm in `pull_model_r8.json`.
- **Upper limits** (≤ 30 at mu 0.15, ≤ 45 at mu 0.30) are judged at the largest pull: the largest model at the
  smallest arm in the band, 19.223 mm (s +9, force normal to the edge).
- **Lower limits** (≥ 15 at mu 0.15, ≥ 10 at mu 0.05) are judged at the smallest pull: the smallest model at the
  largest arm anywhere on the front edge. That is the bottom of the edge with the force along x, arm 45.684 mm. Below
  it the R 2 tip turns the surface more than 39° away from the pull.
- If the lower limits were taken at the band's own lower end (arm 38.237), the factor would be 0.994 instead of 0.832.

**Sensitivity to the band width** (smallest arm, factor on F_r38 for the upper limits):

| half-width (mm of edge) | 0 | 5 | 7.5 (audit's 15 mm pad) | 9 (used) | 12 | 15 | whole edge |
|---|---|---|---|---|---|---|---|
| smallest arm mm | 29.416 | 24.114 | 21.117 | 19.223 | 15.249 | 11.073 | 0.17 |
| factor | 1.292 | 1.576 | 1.800 | 1.977 | 2.492 | 3.432 | 228 |

Near the top of the edge the normal passes 0.17 mm from the pivot. So "the whole edge" is not a usable band for the
upper limits: a finger there pushes on the pivot.

**Springs.** Both springs are constant torques in every model (no rate, no line of action), preset values,
`assumed`. The CAD models neither (CAD-09).

| spring | v3 candidate | as-built preset | CAD | equivalent |
|---|---|---|---|---|
| trigger return | 150 N.mm, constant, opposes the pull | 30 N.mm | dia 4.2 spot face on the trigger facing a dia 4.2 x 1.0 seat on TriggerSpringSupport-1, 11.32 mm away; no spring modelled | at the spot face (floor centre B(-224.27, 6.24), 8.39 mm from the pivot, axis along the floor normal (0.147, 0, 0.989)): arm 8.33 mm, so 150 N.mm = 18.0 N, 30 N.mm = 3.6 N of spring force |
| sear | 15 N.mm, constant, closes the sear | 15 N.mm | dia 1.6 blind hole in the sear, empty | line of action unknown |

F at r 38 (R8 is judged with the band factors of section 6), trigger 0, v3, springs x0 / x1 / x2 (both springs scaled):

| load | mu | retained (contact arm) | CAD arm (largest model) |
|---|---|---|---|
| 517 | 0.05 | 11.5 / 15.4 / 19.2 | 16.5 / 20.4 / 24.2 |
| 517 | 0.15 | 22.1 / 25.9 / 29.7 | 31.7 / 35.5 / 39.3 |
| 517 | 0.30 | 40.4 / 44.1 / 47.8 | 58.0 / 61.7 / 65.4 |
| 600 | 0.05 | 13.4 / 17.2 / 21.1 | 19.2 / 23.0 / 26.9 |
| 600 | 0.15 | 25.6 / 29.4 / 33.2 | 36.8 / 40.6 / 44.4 |
| 600 | 0.30 | 46.9 / 50.6 / 54.3 | 67.3 / 71.0 / 74.7 |

As-built (trigger 30 N.mm): 517 N 2.6 / 3.3 / 4.1 (mu 0.05), 19.2 / 20.0 / 20.7 (0.15), 53.2 / 53.8 / 54.4 (0.30);
600 N 3.0 / 3.7 / 4.5, 22.3 / 23.1 / 23.8, 61.7 / 62.3 / 62.9 (CAD arm). What the release package must specify for
both springs goes to TRIG-10.

## 6. R8 at 517 and 600 N (true runs)

**The runs.** `pull_model_cases.py` latches, pulls on the 1/8° grid with the 2^-6 hold lattice, breaks and releases;
all 18 runs released. On the code after TRIG-11 the v3 peaks are 0.4-1.6 % below the first two submissions' (517 N,
mu 0.15: 35.48 against 35.89 N); the as-built peaks are identical.

**The rule.** D5 (`docs/trigger_v2/00_constraints.md`), at 517 and 600 N; the limits are not edited:
- 15–30 N at mu 0.15;
- ≥ 10 N at mu 0.05;
- ≤ 45 N at mu 0.30.

**What is judged.**
- Upper limits: the largest of the governing models (all four today) at the band's smallest arm. Factor 1.977 on
  F_r38.
- Lower limits: the smallest of the governing models at the bottom of the edge. Factor 0.832.
- Springs: x0 / x1 / x2 is both springs at zero, as assumed, and twice the assumed torque.
- "At the seat" is the largest model at the rearmost point (arm 29.42), for reference.

| case | load | mu | D5 | F_r38, x1: smallest / largest model | lower judged x0 / x1 / x2 | at the seat, x1 | upper judged x0 / x1 / x2 | R8 x0 / x1 / x2 |
|---|---|---|---|---|---|---|---|---|
| v3 | 517 | 0.05 | ≥ 10 | 15.37 statics / 20.38 statics_cad_seat | **9.6** / 12.8 / 16.0 | 26.3 | 32.7 / 40.3 / 47.9 | **FAIL < 10** / PASS / PASS |
| v3 | 517 | 0.15 | 15–30 | 25.87 statics / 35.48 statics_cad_seat | 18.4 / 21.5 / 24.7 | 45.8 | **62.6 / 70.1 / 77.6** | **FAIL > 30** (all) |
| v3 | 517 | 0.30 | ≤ 45 | 36.67 legacy / 61.67 statics_cad_seat | 27.4 / 30.5 / 33.6 | 79.7 | **114.6 / 121.9 / 129.2** | **FAIL > 45** (all) |
| v3 | 600 | 0.05 | ≥ 10 | 17.22 statics / 23.03 statics_cad_seat | 11.1 / 14.3 / 17.5 | 29.8 | 37.9 / 45.5 / 53.2 | PASS / PASS / PASS |
| v3 | 600 | 0.15 | 15–30 | 29.41 statics / 40.57 statics_cad_seat | 21.3 / 24.5 / 27.6 | 52.4 | **72.7 / 80.2 / 87.7** | **FAIL > 30** (all) |
| v3 | 600 | 0.30 | ≤ 45 | 41.97 legacy / 70.98 statics_cad_seat | 31.9 / 34.9 / 38.0 | 91.7 | **133.0 / 140.3 / 147.6** | **FAIL > 45** (all) |
| as-built | 517 | 0.05 | ≥ 10 | 3.01 statics_flat / 3.34 statics_cad_seat | **1.9 / 2.5 / 3.2** | 4.3 | 5.0 / 6.6 / 8.1 | **FAIL < 10** (all) |
| as-built | 517 | 0.15 | 15–30 | 17.52 statics_flat / 19.97 statics_cad_seat | **14.0 / 14.6** / 15.2 | 25.8 | **38.0 / 39.5 / 40.9** | **FAIL < 15 and > 30 / FAIL < 15 and > 30 / FAIL > 30** |
| as-built | 517 | 0.30 | ≤ 45 | 47.02 statics_flat / 53.79 statics_cad_seat | 38.6 / 39.1 / 39.6 | 69.5 | **105.1 / 106.3 / 107.5** | **FAIL > 45** (all) |
| as-built | 600 | 0.05 | ≥ 10 | 3.37 statics_flat / 3.75 statics_cad_seat | **2.1 / 2.8 / 3.5** | 4.8 | 5.9 / 7.4 / 8.9 | **FAIL < 10** (all) |
| as-built | 600 | 0.15 | 15–30 | 20.22 statics_flat / 23.06 statics_cad_seat | 16.2 / 16.8 / 17.4 | 29.8 | **44.1 / 45.6 / 47.0** | **FAIL > 30** (all) |
| as-built | 600 | 0.30 | ≤ 45 | 54.47 statics_flat / 62.33 statics_cad_seat | 44.8 / 45.3 / 45.8 | 80.5 | **122.0 / 123.2 / 124.4** | **FAIL > 45** (all) |

All forces in N, from `pull_model_r8.json` (`rows`).

**What changed against the first submission.**
- As-built, 600 N, mu 0.15 was reported PASS at 28.4 N. It now fails: 45.6 N at the band top, 29.8 N even at the seat.
- As-built at mu 0.15 also fails the lower limit at 517 N (14.6 < 15).
- v3 at mu 0.05, 517 N, fails ≥ 10 with no springs (9.6).
- Against the first rework, the merge of TRIG-11 moved every v3 cell by 0.4-1.6 % (upper values down, lower values
  down); no verdict changed. Against the first submission nothing got easier: the only PASS cells are still the mu
  0.05 lower limits with springs.

**Dry and oil.** Dry (mu 0.30) is reported in every case, as asked. On v3 at 517 N the sear-trigger contact needs oil
even before R8 (TRIG-01: R4 and R7). R8 adds that v3 fails at mu 0.15 too, so oil alone does not make v3 pass R8.

**Break angle and the string torque (rework 2).** The break is where the hold test, the sign of the finger torque,
first fails. Its string torque is `_hold_string_mode`: the flat formula (8.5 mm) while the simulated seat is not the
CAD's, as on main, and the solved string contact once it is (TRIG-14). v3, 517 N, breaks with the hold test on each
arm (`pull_model_cases.json`, runs `hold_flat` / `hold_contact` / `hold_cad_seat`; the base runs are `hold_flat`):

| mu | flat 8.5 (used; main, TRIG-01 / TRIG-11 as audited) | contact 6.329 (the first two submissions) | CAD 9.083 |
|---|---|---|---|
| 0.05 | **3.378** | 3.424 | 3.369 |
| 0.15 | **3.759** | 3.811 | 3.750 |
| 0.30 | **4.311** | 4.381 | 4.299 |

Facet resolution of the exported outlines (TRIG-11's test `test_exact_contact_does_not_depend_on_the_facets`, nominal
instance; my runs, k = export facets per arc; the mechanics run at k 1):

| hold-test arm | contact arm k 1 / 2 / 4 / 16 | break mu 0.30, k 1 → k ≥ 4 | break mu 0.05, k 1 → k ≥ 4 |
|---|---|---|---|
| contact | 6.3287 / 6.0826 / 6.0744 / 6.0734 mm | 4.38086 → 4.38208° (+0.00122) | 3.42407 → 3.43164° (+0.00757) |
| flat 8.5 | - | 4.31055° at every k | 3.37769° at every k |
| CAD 9.0831 | - | 4.29907° at every k | 3.36890° at every k |

Why the flat arm, until TRIG-14:
- The contact arm of today's seat is a discretization result. The string sits on a faceted arc of the baseline nut
  polygon: 6.329 mm at k 1, converged 6.073 mm, 4.2 % apart. The break moves with it beyond TRIG-11's stated 0.001°.
  On the merged code with the contact-arm hold test, TRIG-11's test fails (+0.00122° at mu 0.30); the full suite on
  commit 60c023f showed it.
- The CAD arm is facet-free, but on the simulated kinematics it breaks 0.009-0.011° earlier than main. That shrinks
  the R4 / R6 windows (50 % of the break) against what is merged, a relaxation on the trigger that is not mine to
  decide.
- The flat arm is facet-free and leaves the break exactly where main and TRIG-01's audit have it. Nothing in force
  moves. Its string torque is not the CAD's, but only the break uses it: R8 and every reported force read the
  governing models.
- Against my first two submissions the break is 0.046-0.070° earlier. Those submissions were never merged, and their
  later break rested on the facet-dependent arm.
- When TRIG-14 puts the CAD NutV2 outline about the CAD bore and `seat_is_cad` holds, the hold test switches to the
  contact arm by itself. TRIG-11's facet test must then pass on that outline.

Step-independence (TRIG-01) is unaffected, because the arm is a property of the pose. The peaks, the latched forces
and the run maxima do not depend on the hold-test arm. R8 and R9 come out identical with the contact-arm and flat-arm
hold tests: `pull_model_r8.py` and `pull_model_r9.py` print the same tables.

## 7. Levers (for TRIG-04)

At the latched pose, trigger 0, the finger torque is
tau_f = tau_str x (nut stage) x (sear stage) + spring terms, with the stage ratios of the statics
(`pull_model_levers.py`; v3, 517 N, CAD arm):

| mu | nut stage \|a/ln\| | sear stage | hold angle | F at r 38 | share from the string | dF for -1 % of the string arm, nut stage or sear stage | dF for +1 % r_finger | dF per -0.1 mm string arm |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.573 | 0.137 | -4.50° | 13.58 | 0.713 | -0.097 | -0.136 | -0.107 |
| 0.05 | 0.595 | 0.225 | -4.50° | 20.38 | 0.811 | -0.165 | -0.204 | -0.182 |
| 0.15 | 0.638 | 0.402 | -4.50° | 35.48 | 0.893 | -0.317 | -0.355 | -0.349 |
| 0.30 | 0.696 | 0.674 | -4.50° | 61.67 | 0.940 | -0.580 | -0.617 | -0.638 |

**Sear-trigger sliding is the largest friction lever.** The sear stage grows from 0.137 (= ds, frictionless) to 0.674
dry, about 0.137 + 1.8 mu. That growth is the sear-trigger friction: the tail dowel slides 18.06 mm along the blade
per radian of trigger. At mu 0.15, dF/d(slip) = mu N_st / r = 0.15 × 292 / 38 = 1.15 N per mm/rad. A tail roller
instead of a fixed dowel, or a contact that slides less per degree, removes most of it.

**What it takes to reach the limits at r 38** (CAD arm, mu 0.15):
- To reach 30 N, the string-driven part must fall 17.3 %. Examples: the string arm from 9.083 to 7.51 mm (seat
  1.57 mm lower, but section 4 shows a low seat wedges the string on the plate top), or the product of the two stage
  ratios down 17.3 %.
- To reach 45 N dry: -28.8 % of the string-driven part.

**The hold angle is not a lever to spend.** It is -4.50° at the latched pose, unchanged by mu. It sets the
frictionless sear stage, and it is also the R6 safety margin.

**The finger position is the governing lever, and today's blade cannot pass D5 at mu 0.15 for an unlocated finger.**
- D5 allows a factor 2.0 between the lightest and the heaviest pull at mu 0.15 (15 to 30 N).
- On today's blade the arm runs from 19.22 mm (band top) to 45.68 mm (bottom of the edge), a factor 2.38, before any
  difference between models.
- With one model and finger torque tau, the upper limit needs tau ≤ 30 × 19.22 = 577 N.mm, and the lower limit needs
  tau ≥ 15 × 45.68 = 685 N.mm. No tau satisfies both.
- With the lower limit taken at the band's lower end (arm 38.24 mm), the window is 574–577 N.mm (0.5 %).

So R8 needs a feature that locates the finger: a finger groove or pad on the blade. For example, a groove centred on
an arm A that holds the pad within ±4.5 mm gives arms of about 0.84 A to 1.15 A (ratio 1.37 on this R 26 edge). It
also needs the pull brought down:
- at the present seat (arm 29.42): tau from 1348 (CAD arm, x1) to ≤ 30 × 24.69 = 741 N.mm, -45 %;
- or the seat moved lower on the blade (a larger arm), which is the cheapest lever: F falls as 1/arm.

The design change itself is TRIG-04, the blade shape CAD-05.

## 8. Not done, open

- String friction (on the nut face and on the floor) is in no model: +6 % of finger work on the v3 seat, about 0 on
  the CAD groove.
- The CAD arm is applied as a constant: 9.0831 mm at the saved nut pose. The nut turns -0.16 to +0.06° in the pull,
  which moves the arm by ±0.005 mm.
- The as-built and v3 runs still use the baseline nut polygon, not the CAD NutV2 outline (TRIG-14). Until then:
  - `seat_is_cad` is false;
  - the CAD arm bounds the string torque, and the contact arm of the simulated seat does not;
  - "largest of four" is not a proven upper bound on the true pull, because with the CAD outline the nut-sear contact
    moves too (audit TRIG-12.1, out of scope).
- The R9 restatement scales the figures on file by the force factor; the hand calcs are not redone. Bases: N_ns
  figures take the latched-pose ratio, which is exact (1.0686 at every recorded pose of every run,
  `pull_model_runmax.json`). N_st figures do **not** take the latched ratio: the per-pose N_st ratio runs from 1.16
  (mu 0.05) to 2.22 (mu 0.30, last pre-break frame), so worst-over-mu N_st figures take the pre-break frame maximum
  and the spine figures the spine frames (section 4.2, audit TRIG-12.3 F1). The tilted line contact is scaled by
  the square root. `handcalc_review.py` itself was not rerun (it reads the review's saved run set); its spine
  criterion was applied to this branch's frames instead. N_st growth toward the break is checked on the 1/8° grid
  only. The R9a spine and tilt figures belong to TRIG-02, the insert figures to TRIG-03.
- For information, not applied (N_ns closed in audit TRIG-12.3): the largest N_ns over a run is 1.004 × the latched
  envelope (983.8 / 979.4 N at 600 N, mu 0.30), at a pull pose near 3°.
- The frames of the latch taking the load carry the legacy evaluator's settling sense with the governing string
  torque, not the envelope over four friction senses: nobody is pulling the trigger while the latch takes the load.
  Their N_ns (979.0 N at 600 N, mu 0.30) is below the latched envelope (979.4 N) and the run's largest (983.8 N), so
  no maximum depends on that choice.
- After the frame change (section 0b) the 18 true runs were rerun and `pull_model_cases.json` came out bit-identical.
  On the final code (flat-arm hold test), v3 at 600 N, mu 0.15 / 0.30, with the travel and trigger steps halved twice:
  the break, every model's peak, the latched forces and the creep frames are identical, and the frames' largest N_ns
  moves 983.8 → 983.9 N (finer trigger grid near the maximum). Not repeated for the as-built preset.
- The finger band, the pad width, the force directions, both spring torques and the friction values are `assumed`.
  The arms are taken on the trigger at its CAD saved pose (trigger 0). During the pull the trigger turns up to the break (1.4–10.5°) and the
  arm at the seat grows by about 0.43 mm per degree, so trigger 0 is the worst case for the upper limits.
- The as-built mu 0.30 break, 10.5017° at both loads, looks like a geometric limit (audit TRIG-12.1, out of scope;
  TRIG-01's domain).
