# Trigger pull: the two models settled (TRIG-12)

2026-12-01, rework after audit TRIG-12.1. Every number is `simulated` (2D latch twin, rigid parts, Coulomb friction,
quasi-static) unless it is labelled `CAD` (read from `data/cad_snapshots/2026-12-01_asbuilt.json`) or `assumed`.
Scripts, all from the repository root:

- `python docs/trigger_v3/pull_model_study.py [preset] [loads]`: models side by side at trigger 0, friction-sense
  decomposition, work balance. Output `pull_model_tables.json`.
- `python docs/trigger_v3/pull_model_cases.py`: true runs (latch, pull to the break, release), v3 and as-built,
  517 and 600 N, mu 0.05 / 0.15 / 0.30. At the latched pose it also gives every model at r 38 with the springs
  x0 / x1 / x2, and the contact forces for the four friction senses x three string arms. Output
  `pull_model_cases.json` (4 workers, 2 min 16 s on Winder).
- `python docs/trigger_v3/pull_model_r8.py`: finger band from the CAD blade, R8 as D5 writes it. Output
  `pull_model_r8.json`. No solve.
- `python docs/trigger_v3/pull_model_r9.py`: force envelope and every R9 figure on file, restated. Output
  `pull_model_r9.json`. No solve.
- `python docs/trigger_v3/pull_model_levers.py`: design levers and sensitivities.
- Tests: `python -m pytest -q px2_twin/sims/latch_contact/test_trig12.py` (12 tests).

## 0. What the rework changed (audit TRIG-12.1)

| Finding | Change | Where |
|---|---|---|
| F1: the finger band left out the place where the finger sits | The band now comes from the part. It is centred on the rearmost point of the concave R 26 front edge (vertical tangent, arm 29.42 mm) and spans ±9 mm of edge, one pad 18 mm wide (`assumed`). Upper limits are judged at the smallest arm in the band (19.22 mm, factor 1.977 on F at r 38). Lower limits are judged at the bottom of the front edge (arm 45.68 mm, factor 0.832). Every R8 cell is rejudged, and the sensitivity to the band width is given. | sections 5 and 6; `pull_model_r8.py` |
| F2: the "largest model" rule could lapse on an audit verdict | The rule now depends on the geometry, in code. R8 is the largest pull of every model unless the simulated string seat is the CAD's: contact arm = 9.0831 ± 0.05 mm and string off the floor. That condition is false on both presets today. The docstrings, schema text and scorecard note all say so. | section 1; `sim.py`: `seat_is_cad`, `governing_keys`, `governing`; tests `test_governing_rule_is_on_the_geometry` and `test_governing_is_never_below_the_cad_arm_while_the_seat_is_not_the_cads` |
| F3: R9 not restated | New R9 table: every figure on file × its force factor, against its limit (section 4.2). Building it exposed a defect in the first submission: N_ns was reported from the governing pull model. On v3 at mu 0.15 and 0.30 that value is **below** the legacy N_ns the twin reported before (517 N: 728 vs 753 N at mu 0.15, 695 vs 795 N at mu 0.30). That made the Hertz row, and any R9 figure computed from the samples, easier to pass. Fixed: the reported forces are now the envelope of the held pose over the four friction senses and the governing models, never below any model, legacy included. | section 4; `sim.py`: `force_envelope`; test `test_reported_forces_are_the_envelope_of_senses_and_models` |
| F4: R8 quoted wrongly | D5 as written: 15–30 N at mu 0.15; ≥ 10 N at mu 0.05; ≤ 45 N at mu 0.30; at 517 and 600 N. Lower bounds are judged on the smallest pull: smallest model, lowest point of the edge. | section 6 |

## 1. Answer

| | |
|---|---|
| Retained model (physics) | The contact-constrained statics (`_LatchSim._finger_torque`). Friction acts against the slip of the solved release motion; the string torque comes from the solved string contact (`_string_torque`, mode `contact`). It is the only model whose finger work equals string work (from the string travel) + spring work + friction work, to 0.01 % (section 3). |
| Kept as labelled comparison | `legacy` (the old evaluator, with the nut-sear friction reversed); `statics_flat` (string arm 8.5, TRIG-01 as merged); `statics_cad_seat` (string arm of the CAD NutV2 groove, 9.0831 mm). Every pull sample carries all four (`F_models_N`), and the output carries `peak_pull_models_N` and `latched_pull_models`. |
| What R8 is judged on | `governing`: **the largest pull of every model while the simulated string seat is not the CAD's**. `seat_is_cad` tests that the contact arm is within `SEAT_MATCH_TOL_MM` (0.05) of `CAD_STRING_SEAT_ARM_MM` (9.0831) and that the string is off the floor. Once it holds, R8 uses the larger of `statics` and `statics_cad_seat`. Today `seat_is_cad` is false on both presets (v3: 6.329 mm, string wedged on the floor; as-built: 8.475 mm), so R8 reads the CAD-arm model, which is the largest everywhere. The rule depends on the geometry, not on an audit verdict. It changes only when TRIG-14 puts the CAD NutV2 outline about the CAD bore and the contact arm comes out at the CAD value. |
| Forces reported (`latched_N_ns_N`, `latched_N_st_N`, the Hertz row, and `N_ns_N` / `N_st_N` of every sample) | `force_envelope`: the largest N_ns and N_st over the four friction senses at both contacts and over the governing models (legacy included while it governs). A held pose is static, so its friction sense depends on how it was reached: settling onto the sear, pulling, or easing off. Any of the four senses can be present. v3, 517 N, mu 0.15: N_ns 804.5 N (rest sense, CAD arm) and N_st 295.8 N (pull sense, CAD arm), against 753.1 / 218.2 N reported before TRIG-12 (legacy). `latched_force_envelope` records where each comes from. |
| R8 | **FAIL** on v3 at mu 0.15 and 0.30, at both loads and every spring scale. 517 N, mu 0.15: judged 71.0 N (band top, limit 30). mu 0.30: 123.3 N (limit 45). At mu 0.05 the ≥ 10 N floor passes with the assumed springs (12.9 N at 517 N) and fails with none (9.7 N). The as-built trigger fails at every mu. Section 6. On today's blade, no pull level passes D5 at mu 0.15 unless the finger is located (section 7). |

## 2. Term by term at 517 N, trigger 0, v3 candidate

Same solved pose for every model (latched, trigger at 0). F at r 38 mm, the R8 radius.

| mu | legacy | statics, arm 8.5 (TRIG-01) | statics, contact arm 6.329 (retained) | statics, CAD arm 9.083 |
|---|---|---|---|---|
| 0 | 13.09 | 13.09 | 10.74 | 13.72 |
| 0.05 | 18.36 | 19.53 | 15.53 | 20.61 |
| 0.15 | 27.51 | 33.83 | 26.15 | 35.89 |
| 0.30 | 37.28 | 58.58 | 44.56 | 62.35 |

(The task quotes 19.8 / 34.1 / 58.7 and 18.6 / 27.7 / 37.4 N from an earlier TRIG-01 session; TRIG-01 as merged and
its audit give 19.53 / 33.83 / 58.58 and 18.36 / 27.51 / 37.28, reproduced here.)

**At mu 0 the two models give the same pull (13.09 N) with the same string arm.** Both are the same moment chain
nut -> sear -> trigger; without friction the kinematics do not enter. So the whole legacy/statics difference is
friction, and the whole statics/statics difference is the string arm.

**Friction senses.** The statics take each friction force against the relative slip of the release motion,
computed from the solved kinematics: per radian of trigger, the nut turns dn = -0.0797 (the sear drives the nut
**closed**, the string is pushed back), the sear ds = +0.1368; the slip is +0.378 mm at the nut-sear contact and
+18.06 mm at the sear-trigger contact (the tail dowel slides along the blade). The legacy evaluator fixes the senses
from the lever geometry instead. Imposing each combination of senses on the statics (arm 8.5):

| mu | (ns, st) = slip senses (+,+) = statics | (-,+) | (+,-) | (-,-) | legacy |
|---|---|---|---|---|---|
| 0.05 | 19.53 | **18.37** | 7.40 | 7.14 | **18.36** |
| 0.15 | 33.83 | **27.53** | -5.15 | -3.23 | **27.51** |
| 0.30 | 58.58 | **37.32** | -26.51 | -14.65 | **37.28** |

The legacy evaluator **is** the statics with the nut-sear friction reversed (to 0.1 %; the remainder is its 0.05°
contact probe), with the same sear-trigger sense. Reversed means: friction at the nut-sear contact acts as if the
nut were sliding open on the sear (the sense the string would drive it in if the sear did not hold), while the
solved motion has the sear driving the nut closed (the kinematic term dn = -0.0797 deg/deg; -0.083 in the task text
is the earlier session's value). Only the sense matters, not the size of that slip: the ns friction force has a long
lever about the sear pivot, so reversing it lowers N_st from 277 to 218 N at mu 0.15, and N_st carries the
sear-trigger friction, which is where the pull goes (friction at the two contacts, nearly all of it at the
sear-trigger, is 64 % of the finger work over 0-3° at mu 0.15). Energy says the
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
| 0 | 0-0.25° | 1.106 | 0.646 | 0 | 1.751 | -0.01 % | +17.80 % | +21.55 % | 10.56 | 10.56 |
| 0 | 0-3° | 9.304 | 7.781 | 0 | 17.083 | -0.01 % | +15.73 % | +19.15 % | 8.59 | 8.59 |
| 0.05 | 0-0.25° | 1.106 | 0.646 | 0.793 | 2.544 | -0.01 % | +11.86 % | +14.26 % | 15.34 | 15.34 |
| 0.15 | 0-0.25° | 1.106 | 0.646 | 2.551 | 4.303 | -0.00 % | +6.82 % | +8.15 % | 25.95 | 25.95 |
| 0.15 | 0-3° | 9.304 | 7.781 | 30.021 | 47.105 | -0.00 % | +5.26 % | +6.29 % | 23.68 | 23.67 |
| 0.30 | 0-0.25° | 1.106 | 0.646 | 5.596 | 7.348 | -0.00 % | +3.93 % | +4.68 % | 44.32 | 44.32 |
| 0.30 | 0-3° | 9.304 | 7.781 | 65.709 | 82.793 | -0.00 % | +2.94 % | +3.50 % | 41.61 | 41.61 |

(N.mm. The 0.05 / 0-3° row is in `pull_model_tables.json`: residuals -0.01 / +9.71 / +11.70 %.) Stated tolerance:
0.5 % (test `test_work_balance_with_string_travel`, 0-1°, 1/32°); met by 50x. With the 8.5 arm the same test fails
at mu 0 by +17 % (`test_work_balance_rejects_the_flat_string_arm`), which is audit TRIG-01.1 O1 (auditor: 20.58
against 17.48 N.mm over 0-3.25°; here 20.27 against 17.08 over 0-3°). All four models reduce to one value at mu 0
when they use the same arm (13.09 N at 8.5; legacy = statics to 0.01 N).

The legacy evaluator's finger work over 0-3° at mu 0.15 is 49.63 N.mm; with the true string and spring work that
leaves 32.5 N.mm for friction where its own forces dissipate 40.4: it under-counts friction (section 2).

Not in any model: friction at the string (string on the nut face and on the floor). On the v3 seat the string slides
0.018 mm over 0-3° under 659 N (nut) and 408 N (floor): at mu 0.15 about 0.15 x 1067 x 0.018 = 2.9 N.mm against
47.1 N.mm of finger work, +6 %. On the CAD groove (section 4) the string sits at the bottom of the groove and moves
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
| simulated v3 nut (baseline polygon placed about z 16) | 6.329 mm, string wedged on the assumed floor | simulated |
| simulated as-built nut (baseline polygon about z 17) | 8.475 mm, string in the groove | simulated |

So the CAD does **not** show the lower torque. On the CAD part the arm is 9.083 mm: 7 % above the old 8.5 and 44 %
above the 6.329 of the simulated v3 seat. The 6.329 is an artefact of the v3 preset. It places the baseline nut
polygon (`CadSnapshot.latch.nut_poly_rel`, drawn about z 17, not the CAD NutV2 outline: TRIG-14) about the z 16 bore,
which drops its string seat by 1 mm onto a sloping face.

Hence:
- The hold test uses the contact torque. That is what the simulated geometry does, and the work test holds.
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

| load | mu | N_ns: legacy (on file) / pull, contact arm / pull, CAD arm / rest, CAD arm / **envelope** | N_st: legacy / pull contact / pull CAD / rest CAD / **envelope** | factor N_ns | factor N_st |
|---|---|---|---|---|---|
| 517 | 0.05 | 727.6 / 523.9 / 751.9 / 777.3 / **777.3** | 237.1 / 190.6 / 274.2 / 253.6 / **274.2** | 1.0683 | 1.1564 |
| 517 | 0.15 | 753.1 / 507.3 / 728.1 / 804.5 / **804.5** | 218.2 / 205.6 / 295.8 / 233.4 / **295.8** | 1.0682 | 1.3554 |
| 517 | 0.30 | 794.9 / 484.3 / 695.1 / 849.0 / **849.0** | 186.4 / 227.1 / 326.6 / 199.5 / **326.6** | 1.0681 | 1.7520 |
| 600 | 0.05 | 844.4 / 608.0 / 872.6 / 902.1 / **902.1** | 275.4 / 221.4 / 318.4 / 294.5 / **318.4** | 1.0683 | 1.1562 |
| 600 | 0.15 | 874.0 / 588.8 / 845.0 / 933.7 / **933.7** | 253.5 / 238.9 / 343.5 / 271.2 / **343.5** | 1.0682 | 1.3551 |
| 600 | 0.30 | 922.5 / 562.1 / 806.7 / 985.3 / **985.3** | 216.6 / 263.8 / 379.3 / 231.8 / **379.3** | 1.0681 | 1.7511 |

Forces in N.
- The largest N_ns is the rest state with the CAD arm (= legacy × 9.0831/8.5).
- The largest N_st is the advancing pull with the CAD arm.
- Factor = envelope / legacy. The legacy force is the one every R9 figure on file was computed from.
- Worst over mu: N_ns 1.0681, N_st 1.3775, at both loads.
- As-built envelope, 517 / 600 N (`pull_model_cases.json`, `latched_envelope`): N_ns 1089.8 / 1264.8 N; N_st
  668–1201 / 776–1395 N over mu.

### 4.2 R9 restated

The R9 figures on file are hand calcs (`assumed` constants on `simulated` loads), computed from the legacy N_ns and
N_st.
- Each figure is scaled by the factor of the force that drives it, at its own load and mu. A worst-case figure uses
  the worst factor over mu.
- The scaling is linear for bearing, bond and bending, and square root for Hertz (approximately square root for the
  tilted line contact).
- The factors are taken at the latched pose and applied to figures taken at the peak held pose.
- The hand calcs themselves belong to TRIG-02 (R9a), TRIG-03 (R9b and R9c on the nut insert, in audit) and TRIG-09.

| rule | item | on file | basis | factor on the force | restated | limit | verdict | source |
|---|---|---|---|---|---|---|---|---|
| R9a | nose dowel on nut blade, flat land, Hertz | 1879 | N_ns 600 N mu 0.30 (sqrt) | 1.068 | **1942** | 3000 | PASS | 02_profiles.md R9a, review agrees |
| R9a | nose dowel on nut blade, axis tilt 2–5.6 mrad (upper end) | 4000 | N_ns 600 N worst (sqrt) | 1.068 | **4134** | 3000 | FAIL (was FAIL) | 05_review.md R9a |
| R9a | tail dowel on trigger blade, flat land, Hertz | 1363 | N_st 600 N worst (sqrt) | 1.377 | **1600** | 3000 | PASS | D13, review agrees |
| R9a | tail dowel on trigger blade, axis tilt (upper end) | 3440 | N_st 600 N worst (sqrt) | 1.377 | **4037** | 3000 | FAIL (was FAIL) | 05_review.md R9a |
| R9a | tail dowel on the R0.1 blade spine, 517 N | 3725 | N_st 517 N mu 0.30 (sqrt) | 1.752 | **4930** | 3000 | FAIL (was FAIL) | 05_review.md B2 |
| R9a | tail dowel on the R0.1 blade spine, 600 N | 4013 | N_st 600 N mu 0.30 (sqrt) | 1.751 | **5310** | 3000 | FAIL (was FAIL) | 05_review.md B2 |
| R9b | 7075 under the nut blade, latched contact (TRIG-03 A2) | 69.0 | N_ns 600 N mu 0.30 | 1.068 | **73.7** | 250 | PASS | TRIG-03 report (branch, in audit) |
| R9b | 7075 under the nut blade tip, end of the release slide | 181.3 | N_ns 600 N mu 0.30 | 1.068 | **193.6** | 250 | PASS | TRIG-03 report |
| R9b | nut blade shoulder flat, all the drag, h 0.33 (TRIG-03 A2) | 188.9 | N_ns 600 N mu 0.30 | 1.068 | **201.8** | 250 | PASS | TRIG-03 report |
| R9b | 7075 under the trigger blade | 37 | N_st 600 N worst | 1.377 | **51.0** | 250 | PASS | 02_profiles.md R9b |
| R9b | sear cheek holes (nose dowel) | 88 | N_ns 600 N worst | 1.068 | **94.0** | 250 | PASS | 02_profiles.md R9b |
| R9b | tail dowel seat | 15 | N_st 600 N worst | 1.377 | **20.7** | 250 | PASS | 02_profiles.md R9b |
| R9c | nut blade bond alone, 600 N (TRIG-03 A2) | 9.35 | N_ns 600 N mu 0.30 | 1.068 | **9.987** | 10 | PASS, **0.13 % margin** | TRIG-03 report |
| R9c | nut blade bond alone, 517 N (TRIG-03 A2) | 8.06 | N_ns 517 N mu 0.30 | 1.068 | **8.61** | 10 | PASS | TRIG-03 report |
| R9c | nut blade bond with the walls, gaps 0–0.05 (TRIG-03 A2) | 8.65 | N_ns 600 N mu 0.30 | 1.068 | **9.24** | 10 | PASS | TRIG-03 report |
| R9c | trigger blade bond | 4.5 | N_st 600 N worst | 1.377 | **6.20** | 10 | PASS | 05_review.md R9c |
| R9d | sear cheeks, root bending (SF on 503) | 154 | N_ns 600 N worst | 1.068 | **164.5** (SF 3.06) | 251.5 (SF 2) | PASS | 02_profiles.md R9d (review 149) |
| R9d | sear centre-plate tail, root bending | 72 | N_st 600 N worst | 1.377 | **99.2** (SF 5.07) | 251.5 | PASS | 02_profiles.md R9d (review 65) |
| R9d | trigger hook, root bending | 44 | N_st 600 N worst | 1.377 | **60.6** (SF 8.3) | 251.5 | PASS | 02_profiles.md R9d |
| R9d | nut catch, root bending | 84 | N_ns 600 N worst | 1.068 | **89.7** (SF 5.6) | 251.5 | PASS | 02_profiles.md R9d |
| R9d | sear lock pin (hardened), shear | 215 | N_ns 600 N worst | 1.068 | **229.6** | none in R9 | - | 05_review.md R9d |
| R9d | nose cross-dowel bending (hardened) | 305 | N_ns 600 N worst | 1.068 | **325.8** | none in R9 | - | 02_profiles.md R9d |

What moves:
- Every N_st-driven figure rises by 1.16–1.75. The legacy N_st was low because its nut-sear friction was reversed.
- Every N_ns-driven figure rises by 1.068, the CAD arm.
- No verdict flips. The R9a failures (tilt, spine) were failures already, and they grow: spine 4013 → 5310 MPa at
  600 N (TRIG-02).
- **R9c, nut bond alone at 600 N, comes to 9.987 MPa against 10.** TRIG-03's pass "with no dependence on the wall
  model" holds by 0.013 MPa; with the walls it is 9.24. The bond drags only while the dowel slides. The advancing
  pull alone would give 9.35 × 806.7/922.5 = 8.18 MPa. But easing off the trigger slides the dowel in the rest sense
  (985.3 N), so the envelope stands.
- The scorecard Hertz row (`latch_nut_sear_stress`, assumed-crown hand formula) now reads the envelope N_ns: 804.5 N
  at 517 N, mu 0.15. Main reads 753.1 N.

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
| 517 | 0.05 | 11.7 / 15.5 / 19.4 | 16.8 / 20.6 / 24.5 |
| 517 | 0.15 | 22.4 / 26.2 / 29.9 | 32.1 / 35.9 / 39.7 |
| 517 | 0.30 | 40.9 / 44.6 / 48.2 | 58.7 / 62.4 / 66.0 |
| 600 | 0.05 | 13.5 / 17.4 / 21.3 | 19.4 / 23.3 / 27.2 |
| 600 | 0.15 | 26.0 / 29.7 / 33.5 | 37.3 / 41.0 / 44.8 |
| 600 | 0.30 | 47.4 / 51.1 / 54.8 | 68.1 / 71.8 / 75.5 |

As-built (trigger 30 N.mm): 517 N 2.6 / 3.3 / 4.1 (mu 0.05), 19.2 / 20.0 / 20.7 (0.15), 53.2 / 53.8 / 54.4 (0.30);
600 N 3.0 / 3.7 / 4.5, 22.3 / 23.1 / 23.8, 61.7 / 62.3 / 62.9 (CAD arm). What the release package must specify for
both springs goes to TRIG-10.

## 6. R8 at 517 and 600 N (true runs)

**The runs.** `pull_model_cases.py` latches, pulls on the 1/8° grid with the 2^-6 hold lattice, breaks and releases;
all 18 runs released. The run peaks are identical to the first submission's.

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
| v3 | 517 | 0.05 | ≥ 10 | 15.53 statics / 20.61 statics_cad_seat | **9.7** / 12.9 / 16.1 | 26.6 | 33.1 / 40.7 / 48.4 | **FAIL < 10** / PASS / PASS |
| v3 | 517 | 0.15 | 15–30 | 26.15 statics / 35.89 statics_cad_seat | 18.6 / 21.8 / 24.9 | 46.4 | **63.5 / 71.0 / 78.4** | **FAIL > 30** (all) |
| v3 | 517 | 0.30 | ≤ 45 | 37.28 legacy / 62.35 statics_cad_seat | 27.9 / 31.0 / 34.1 | 80.5 | **116.0 / 123.3 / 130.5** | **FAIL > 45** (all) |
| v3 | 600 | 0.05 | ≥ 10 | 17.40 statics / 23.30 statics_cad_seat | 11.3 / 14.5 / 17.7 | 30.1 | 38.4 / 46.1 / 53.7 | PASS / PASS / PASS |
| v3 | 600 | 0.15 | 15–30 | 29.75 statics / 41.04 statics_cad_seat | 21.6 / 24.7 / 27.9 | 53.0 | **73.6 / 81.1 / 88.6** | **FAIL > 30** (all) |
| v3 | 600 | 0.30 | ≤ 45 | 42.68 legacy / 71.77 statics_cad_seat | 32.4 / 35.5 / 38.6 | 92.7 | **134.6 / 141.9 / 149.2** | **FAIL > 45** (all) |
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
- v3 at mu 0.05, 517 N, fails ≥ 10 with no springs (9.7).
- Nothing got easier: every upper value went up, every lower value went down, and the first submission's only PASS
  cells at mu 0.05 still pass with the assumed springs.

**Dry and oil.** Dry (mu 0.30) is reported in every case, as asked. On v3 at 517 N the sear-trigger contact needs oil
even before R8 (TRIG-01: R4 and R7). R8 adds that v3 fails at mu 0.15 too, so oil alone does not make v3 pass R8.

**Break angle and the string torque.** The hold test uses the retained model, and the break moves with the string
arm. v3, 517 N, arm 6.329 / 8.5 / 9.083 mm:
- mu 0.05: 3.422 / 3.376 / 3.368°;
- mu 0.15: 3.808 / 3.757 / 3.748°;
- mu 0.30: 4.375 / 4.307 / 4.295°.

The retained model moves TRIG-01's audited break by +0.046 / +0.051 / +0.069°; the CAD arm would move it by -0.009 /
-0.010 / -0.011°. Step-independence (TRIG-01) is unaffected, because the arm is a property of the pose. The audit
reproduced the break to 0.0002° at the quarter step.

## 7. Levers (for TRIG-04)

At the latched pose, trigger 0, the finger torque is
tau_f = tau_str x (nut stage) x (sear stage) + spring terms, with the stage ratios of the statics
(`pull_model_levers.py`; v3, 517 N, CAD arm):

| mu | nut stage \|a/ln\| | sear stage | hold angle | F at r 38 | share from the string | dF for -1 % of the string arm, nut stage or sear stage | dF for +1 % r_finger | dF per -0.1 mm string arm |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.582 | 0.137 | -4.50° | 13.72 | 0.716 | -0.098 | -0.137 | -0.108 |
| 0.05 | 0.604 | 0.225 | -4.50° | 20.61 | 0.813 | -0.168 | -0.206 | -0.184 |
| 0.15 | 0.646 | 0.402 | -4.50° | 35.89 | 0.894 | -0.321 | -0.359 | -0.353 |
| 0.30 | 0.704 | 0.674 | -4.50° | 62.35 | 0.941 | -0.587 | -0.624 | -0.646 |

**Sear-trigger sliding is the largest friction lever.** The sear stage grows from 0.137 (= ds, frictionless) to 0.674
dry, about 0.137 + 1.8 mu. That growth is the sear-trigger friction: the tail dowel slides 18.06 mm along the blade
per radian of trigger. At mu 0.15, dF/d(slip) = mu N_st / r = 0.15 × 296 / 38 = 1.17 N per mm/rad. A tail roller
instead of a fixed dowel, or a contact that slides less per degree, removes most of it.

**What it takes to reach the limits at r 38** (CAD arm, mu 0.15):
- To reach 30 N, the string-driven part must fall 18.4 %. Examples: the string arm from 9.083 to 7.42 mm (seat
  1.67 mm lower, but section 4 shows a low seat wedges the string on the plate top), or the product of the two stage
  ratios down 18.4 %.
- To reach 45 N dry: -29.6 % of the string-driven part.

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
- at the present seat (arm 29.42): tau from 1364 (CAD arm, x1) to ≤ 30 × 24.69 = 741 N.mm, -46 %;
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
- The R9 restatement scales the figures on file by the force factor. Two approximations: latched-pose factors are
  applied to peak-held figures, and the tilted line contact is scaled by the square root. The hand calcs are not
  redone. The R9a spine and tilt figures belong to TRIG-02.
- The finger band, the pad width, the force directions, both spring torques and the friction values are `assumed`.
  The arms are taken on the trigger at its CAD saved pose (trigger 0). During the pull the trigger turns up to the break (1.4–10.5°) and the
  arm at the seat grows by about 0.43 mm per degree, so trigger 0 is the worst case for the upper limits.
- The as-built mu 0.30 break, 10.5017° at both loads, looks like a geometric limit (audit TRIG-12.1, out of scope;
  TRIG-01's domain).
