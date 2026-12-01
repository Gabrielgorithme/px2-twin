# Trigger pull: the two models settled (TRIG-12)

2026-12-01. Every number is `simulated` (2D latch twin, rigid parts, Coulomb friction, quasi-static) unless it is
labelled `CAD` (read from `data/cad_snapshots/2026-12-01_asbuilt.json`) or `assumed`. Scripts, all from the
repository root:

- `python docs/trigger_v3/pull_model_study.py [preset] [loads]`: models side by side at trigger 0, friction-sense
  decomposition, work balance. Output `pull_model_tables.json`.
- `python docs/trigger_v3/pull_model_cases.py`: true runs (latch, pull to the break, release), v3 and as-built,
  517 and 600 N, mu 0.05 / 0.15 / 0.30, finger band, springs x0 / x1 / x2. Output `pull_model_cases.json`.
- `python docs/trigger_v3/pull_model_levers.py`: design levers and sensitivities.
- Tests: `python -m pytest -q px2_twin/sims/latch_contact/test_trig12.py`.

## 1. Answer

| | |
|---|---|
| Retained model | the contact-constrained statics (`_LatchSim._finger_torque`), with the string torque taken from the solved string contact (`_string_torque`, mode `contact`) |
| Why | it is the only model whose finger work equals string work (from the string travel) + spring work + friction work (mu N \|slip\|), to 0.01 % at mu 0 / 0.05 / 0.15 / 0.30 (section 3). The legacy evaluator puts the nut-sear friction the wrong way round (it does negative work there), and the old string torque 517 x 8.5 is 15.7 to 21 % off the string's own travel |
| Kept as labelled comparison | `legacy` (old evaluator), `statics_flat` (TRIG-01 as merged, string arm 8.5), `statics_cad_seat` (string arm of the CAD NutV2 groove, 9.0831 mm). Every pull sample and the output carry all four (`F_models_N`, `peak_pull_models_N`, `latched_pull_models`) |
| What R8 is judged on | **the largest of the four**, until this task has passed audit and while the simulated v3 nut seat is not the CAD's (section 4). On v3 that is `statics_cad_seat`. `peak_trigger_pull_N`, the scorecard row `latch_trigger_pull`, the latched N_ns / N_st and the Hertz figure all read that model now (`pull_model_governing` says which). The row's limits are unchanged |
| R8 | **FAIL** on v3 at mu 0.15 (35.9 N at r 38, 44.2 N at the worst finger position of the band; limit 30) and dry (62.4 / 76.8 N; never-exceed 45); 600 N worse. As-built: FAIL low at mu 0.05 (3.3 N, limit 15) and dry (53.8 N). Section 6 |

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

So the CAD does **not** show the lower torque: on the CAD part the arm is 9.083 mm, 7 % above the old 8.5 and 44 %
above the 6.329 of the simulated v3 seat. The 6.329 is an artefact of the v3 preset placing the baseline nut polygon
(`CadSnapshot.latch.nut_poly_rel`, drawn about z 17, not the CAD NutV2 outline: TRIG-14) about the z 16 bore, which
drops its string seat by 1 mm onto a sloping face. Hence the rule of section 1: the force balance uses the contact
torque (it is what the simulated geometry does, and the work test holds), but R8, N_ns, N_st and Hertz are reported
from the largest model, which is the CAD arm. When TRIG-14 runs the CAD NutV2 outline about the bore, the contact arm
will be the CAD arm (the as-built row shows the contact arm follows the groove when the seat is where the outline was
drawn), and the two coincide.

Restated with the arm that is right (CAD, 9.083), latched, trigger 0, v3, simulated:

| load | mu | N_ns N | N_st N | Hertz nut-sear (assumed crown, hand formula) | the same with arm 8.5 (TRIG-01) |
|---|---|---|---|---|---|
| 517 | 0.05 | 752 | 274 | 1196.6 MPa | 704 / 256 |
| 517 | 0.15 | 728 | 296 | 1177.5 MPa | 681 / 277 |
| 517 | 0.30 | 695 | 327 | 1150.5 MPa | 650 / 306 |
| 600 | 0.05 | 873 | 318 | | 817 / 298 |
| 600 | 0.15 | 845 | 343 | | 791 / 321 |
| 600 | 0.30 | 807 | 379 | | 755 / 355 |

N_ns, N_st and everything proportional to them (R9 a-d) scale by 9.0831 / 8.5 = 1.0686 against the TRIG-01 values
with the same kinematics: R9 figures computed from the 8.5 arm must be multiplied by 1.069 (stresses under a line or
Hertz contact by sqrt(1.069) = 1.034). The scorecard Hertz row above uses the assumed-crown hand formula
(`latch_nut_sear_stress`, `assumed`); the edge-break Hertz of R9a is TRIG-06's and is not recomputed here.

## 5. Finger position and springs

**Finger.** R8's text: pull force at r_finger 38 mm (preset `trigger_finger_radius_mm` 38.0, rule `assumed`). The
models above give F = finger torque / 38, i.e. a force perpendicular to the radius at 38 mm. The real blade (CAD,
`trigger_finger`): TriggerLeft/Right y 0 face, front edge an R 26 arc (D2@Sketch1@TriggerLeft) about
B(-190.99, -23.42), 12.54 to 45.92 mm from the trigger pivot B(-215.8867, 6.0); tip at z -42.94, R 49.03; no finger
pad feature. v3 keeps today's blade and pivot (`trigger_v3.py`: "finger lever, boss, spring seat unchanged"), so both
cases use this edge. Band of finger positions (**assumed**): the lower half of the blade, radius 30.99 to 45.16 mm
(z -25.0 to -39.0, the snapshot's table points 5 to 8), centred on R8's 38. Direction: normal to the edge (a
frictionless finger pad; moment arms 30.86 / 34.78 / 37.43 / 38.47 mm) or along x (a finger pulling straight back;
30.98 / 36.02 / 41.01 / 44.98 mm). The larger pull in the band is at its top point, force normal to the edge, arm
30.86 mm: F_band = F_38 x 38 / 30.86 = 1.231 F_38. Values in section 6.

**Springs.** Both springs are constant torques in every model (no rate, no line of action), preset values,
`assumed`. The CAD models neither (CAD-09).

| spring | v3 candidate | as-built preset | CAD | equivalent |
|---|---|---|---|---|
| trigger return | 150 N.mm, constant, opposes the pull | 30 N.mm | dia 4.2 spot face on the trigger facing a dia 4.2 x 1.0 seat on TriggerSpringSupport-1, 11.32 mm away; no spring modelled | at the spot face (floor centre B(-224.27, 6.24), 8.39 mm from the pivot, axis along the floor normal (0.147, 0, 0.989)): arm 8.33 mm, so 150 N.mm = 18.0 N, 30 N.mm = 3.6 N of spring force |
| sear | 15 N.mm, constant, closes the sear | 15 N.mm | dia 1.6 blind hole in the sear, empty | line of action unknown |

F at r 38, trigger 0, v3, springs x0 / x1 / x2 (both springs scaled):

| load | mu | retained (contact arm) | CAD arm (judged) |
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

`pull_model_cases.py`: each run latches, pulls on the 1/8° grid with the 2^-6 hold lattice, breaks and releases
(released in 18 of 18). Peak over the pull; the peak sits at trigger 0 in every case. R8: 15-30 N for mu 0.05-0.30,
never over 45 N (limits not edited). Judged value = largest model (CAD arm), at r 38 and at the worst band position.

| case | load | mu | break ° | retained (contact) | legacy | CAD arm, r 38 | CAD arm, band worst | R8 |
|---|---|---|---|---|---|---|---|---|
| v3 | 517 | 0.05 | 3.422 | 15.53 | 18.36 | **20.61** | **25.4** | PASS |
| v3 | 517 | 0.15 | 3.808 | 26.15 | 27.51 | **35.89** | **44.2** | FAIL (> 30) |
| v3 | 517 | 0.30 | 4.375 | 44.56 | 37.28 | **62.35** | **76.8** | FAIL (> 45) |
| v3 | 600 | 0.05 | 3.397 | 17.40 | 20.68 | **23.30** | **28.7** | PASS |
| v3 | 600 | 0.15 | 3.780 | 29.75 | 31.32 | **41.04** | **50.5** | FAIL (> 30; band > 45) |
| v3 | 600 | 0.30 | 4.342 | 51.12 | 42.68 | **71.77** | **88.4** | FAIL (> 45) |
| as-built | 517 | 0.05 | 1.400 | 3.17 | 3.13 | **3.34** | **4.1** | FAIL (< 15) |
| as-built | 517 | 0.15 | 7.982 | 18.68 | 17.63 | **19.97** | **24.6** | PASS |
| as-built | 517 | 0.30 | 10.502 | 50.23 | 47.10 | **53.79** | **66.2** | FAIL (> 45) |
| as-built | 600 | 0.05 | 1.349 | 3.55 | 3.51 | **3.75** | **4.6** | FAIL (< 15) |
| as-built | 600 | 0.15 | 7.915 | 21.56 | 20.35 | **23.06** | **28.4** | PASS |
| as-built | 600 | 0.30 | 10.502 | 58.19 | 54.56 | **62.33** | **76.8** | FAIL (> 45) |

Dry (mu 0.30) is reported in every case as asked; the sear-trigger contact needs oil on v3 at 517 N even before R8
(TRIG-01: R4 and R7), and R8 adds that v3 fails at mu 0.15 too, so oil alone does not make v3 pass R8.

**Break angle and the string torque.** The hold test uses the retained model. The break moves with the string arm:
v3 517 N, arm 6.329 / 8.5 / 9.083: 3.422 / 3.376 / 3.368° (mu 0.05), 3.808 / 3.757 / 3.748° (0.15), 4.375 / 4.307 /
4.295° (0.30). The retained model moves TRIG-01's audited break by +0.046 / +0.051 / +0.069°; with the CAD arm it
would move by -0.009 / -0.010 / -0.011°. Step-independence (TRIG-01) is unaffected: the arm is a property of the pose.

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

- The sear stage grows from 0.137 (= ds, frictionless) to 0.674 dry: 0.137 + about 1.8 mu. It is the sear-trigger
  friction: the tail dowel slides 18.06 mm along the blade per radian of trigger. That sliding is the largest lever:
  at mu 0.15, dF/d(slip) = mu N_st / r = 0.15 x 296 / 38 = 1.17 N per mm/rad. A tail roller instead of a fixed dowel,
  or a contact that slides less per degree, removes most of it.
- To reach 30 N at mu 0.15 (CAD arm, r 38) the string-driven part must fall 18.4 %: e.g. string arm 9.083 -> 7.42 mm
  (seat 1.67 mm lower: but section 4 shows a low seat wedges the string on the plate top), or the product of the two
  stage ratios down 18.4 %, or r_finger up 19.6 % (only within the blade: the band already reaches its tip).
- To reach 45 N dry: -29.6 % of the string-driven part.
- The hold angle (-4.50° at the latched pose, unchanged by mu) sets the frictionless sear stage; it is also the
  safety margin (R6), so it is not a lever to spend.
The design change itself is TRIG-04.

## 8. Not done, open

- String friction (nut face and floor) is in no model; +6 % of finger work on the v3 seat, about 0 on the CAD groove.
- The CAD arm is applied as a constant (9.0831 mm, saved nut pose); the nut turns -0.16 to +0.06° in the pull,
  ±0.005 mm.
- The as-built and v3 runs still use the baseline nut polygon, not the CAD NutV2 outline (TRIG-14). Until then the
  CAD arm bounds the string torque; the contact arm of the simulated seat does not.
- The finger band, both spring torques and the friction values are assumed.
