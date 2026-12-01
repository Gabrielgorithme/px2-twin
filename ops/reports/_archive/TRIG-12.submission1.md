# TRIG-12 Trigger pull: settle the two models (legacy vs contact-constrained statics)
Branch `task/TRIG-12`, 2 commits, 2026-12-01, PC Winder. Identity px2-winder@users.noreply.github.com only.
Details and every table: `docs/trigger_v3/pull_model.md`. All numbers `simulated` unless labelled `CAD` or `assumed`.

## Result
- **Retained model:** contact-constrained statics with the string torque taken from the solved string contact
  (`_LatchSim._string_torque`, mode `contact`). It is the only one whose finger work equals 517 N x string travel +
  spring work + mu N |slip| at both contacts: residual 0.00-0.01 % at mu 0 / 0.05 / 0.15 / 0.30, 0-0.25° and 0-3°.
- **The disagreement, term by term (517 N, trigger 0, v3):** at mu 0 legacy = statics = 13.09 N with the same string
  arm. All of the rest is the **nut-sear friction sense**: the legacy evaluator is the statics with that sense reversed
  (18.37 / 27.53 / 37.32 vs legacy 18.36 / 27.51 / 37.28 N); the solved motion has the sear driving the nut closed
  (dn = -0.0797 deg/deg, slip +0.378 mm/rad), the legacy assumes the nut sliding open. Legacy implies -42.7 N.mm/rad
  of friction work there at mu 0.15, which cannot happen. The sear-trigger sense is the same in both.
- **String arm (audit TRIG-01.1 O1):** the old 517 x 8.5 mm disagrees with the string travel of the same solve
  (6.329 mm/rad) by +15.7 % (0-3°, mu 0). On the simulated v3 nut the string is wedged between a face sloping 38.3°
  and the hard-coded string floor (z 24.5, assumed; 408 N floor reaction): arm 6.329 mm. **The CAD does not show
  that:** NutV2's string groove is a concave R 2.75 / R 2.25 arc about B(-184.1053, 25.0831); the d 3 Load string
  (centre z 25.389, CAD) settles at the groove centre height, force horizontal, clear of the plates: **arm 9.0831 mm
  about the CAD bore z 16** (8.0831 about z 17). The 6.329 comes from the v3 preset placing the baseline nut polygon
  (drawn about z 17) about the z 16 bore, 1 mm low (TRIG-14). So: force balance and hold test use the contact
  torque; **R8, latched N_ns / N_st and Hertz are reported from the largest of the four models**, which is the CAD
  arm. Nothing became easier to pass: every reported pull and N_ns went up.
- **R8 (limits unchanged): FAIL.** v3, CAD arm, at r 38 / worst finger position of the band: 517 N 20.6 / 25.4
  (mu 0.05, PASS), **35.9 / 44.2 (0.15)**, **62.4 / 76.8 (0.30)**; 600 N 23.3 / 28.7, **41.0 / 50.5**, **71.8 /
  88.4**. As-built: **3.3 / 4.1 (0.05, below 15)**, 20.0 / 24.6, **53.8 / 66.2**; 600 N **3.75**, 23.1, **62.3**.
- Restated with the CAD arm (v3, 517 N, mu 0.05 / 0.15 / 0.30): N_ns 752 / 728 / 695 N, N_st 274 / 296 / 327 N,
  hand-formula Hertz 1197 / 1178 / 1151 MPa. All R9 figures from the 8.5 arm scale by 1.0686 (contact stresses by
  1.034).
- Sim output now carries every model: `F_models_N` and `pull_model` per pull sample, `peak_pull_models_N`,
  `latched_pull_models`, `pull_model_governing`, `string_arm_mm`. Scorecard row `latch_trigger_pull` reads the
  governing model (35.9 N at mu 0.15 instead of 27.5) and names it in its note; its limits are unchanged.
- Noticed and recorded (not fixed, belongs to geometry): the string floor N y 7.5 is hard-coded in `_build_latch_cfg`
  and nowhere labelled; the v3 nut seat is 1 mm below the CAD groove; the row `latch_trigger_pull` judges a 5-45 N
  band, not R8's 15-30 N (not edited).

## Acceptance
| Line | Status | Number | Command |
|---|---|---|---|
| disagreement explained term by term, 517 N, trigger 0, mu 0.05/0.15/0.30 | PASS | section 2 of pull_model.md: same at mu 0 (13.09); legacy = statics with ns friction reversed to 0.1 %; string arm 8.5 vs 6.329 vs CAD 9.083 | `python docs/trigger_v3/pull_model_study.py trigger_v3_candidate 517` |
| third derivation by work; agrees within stated tolerance; same at mu 0 | PASS | residual of the retained model <= 0.01 % (tolerance 0.5 %); 8.5 arm +15.7 %, CAD arm +19.2 % on the simulated seat; all models 13.09 N at mu 0 with the same arm | same; `python -m pytest -q px2_twin/sims/latch_contact/test_trig12.py` |
| R8 with the model shown right; larger pull until audit; limits not edited | PASS (R8 itself FAIL) | judged on max(statics, statics CAD arm, statics 8.5, legacy) = CAD arm | `pull_model_cases.py`; `git diff origin/main -- px2_twin/core data tests` empty |
| both loads from true runs | PASS | 18 runs (2 presets x 517/600 x 3 mu, + 6 break-sensitivity runs), all released | `python docs/trigger_v3/pull_model_cases.py` |
| if R8 fails: numbers and levers with sensitivities | PASS | section 7: string share 0.89 at mu 0.15; -0.321 N per -1 % of arm or either stage ratio; -0.353 N per -0.1 mm of arm; sear-trigger slip 18.06 mm/rad, 1.17 N per mm/rad; hold angle -4.50° | `python docs/trigger_v3/pull_model_levers.py` |
| finger radius, direction and source per model; band; R8 at the worst point | PASS | R8 text r 38 (preset, assumed); band r 30.99-45.16 on the CAD R 26 edge (assumed), normal-to-edge arms 30.86-38.47, along-x 30.98-44.98; worst = 1.231 x F_38 | pull_model.md section 5; `pull_model_cases.json` key `band` |
| band taken on the CAD edge from the snapshot table, position labelled assumed | PASS | `trigger_finger.along_the_front_edge`, points 5-8 | same |
| springs: rate, preload, line, source; R8 at x0 and x2 | PASS | trigger 150 N.mm (v3) / 30 (as-built), sear 15, constant torques, preset, assumed; spot-face equivalent 18.0 / 3.6 N at arm 8.33 mm; tables x0/x1/x2 at both loads | pull_model.md section 5 |
| string arm settled from the CAD nut face at both pivots; N_ns, N_st, R8, R9, Hertz restated; energy test fails if the two disagree; row reads the settled model | PASS | 9.0831 (z 16) / 8.0831 (z 17); `test_work_balance_rejects_the_flat_string_arm` (+17 % with the old arm); row now 35.9 / 62.4 N | `python -m pytest -q px2_twin/sims/latch_contact/test_trig12.py` |

## Assumptions
| Input | Value | Label |
|---|---|---|
| string force at the nut | 517 and 600 N (sim input, not from draw_force in the case runs) | assumed (task loads) |
| friction | mu 0, 0.05, 0.15, 0.30, both contacts | assumed |
| springs | constant torques: trigger 150 N.mm (v3) / 30 (as-built), sear 15 N.mm | assumed (presets) |
| finger band | r 30.99-45.16 mm on the CAD front edge; force normal to the edge or along x | assumed |
| R8 radius | 38 mm | assumed (rule text) |
| string floor | N y 7.5 (B z 24.5), frictionless | assumed (hard-coded) |
| string | r 1.5, frictionless at the nut and floor | CAD diameter; friction assumed |
| CAD groove arm | 9.0831 mm about B(-185.9867, 16.0), saved nut pose | CAD |
| string vertical stiffness | 4.5 N/mm (two 115.9 mm legs at about 259 N) | derived from CAD lengths, assumed tension split |

## Alternatives considered
| Option | Work residual (mu 0, 0-3°) | Pull at mu 0.15 / 0.30 (517, r 38) | CAD-shown | Pick |
|---|---|---|---|---|
| a. legacy evaluator | n/a (implies negative friction work at ns) | 27.5 / 37.3 | no | no |
| b. statics, arm 8.5 (TRIG-01 as merged) | +15.7 % | 33.8 / 58.6 | no | no |
| c. statics, contact arm (6.329 on the sim seat) | 0.01 % | 26.2 / 44.6 | no: the seat is 1 mm below the CAD's | force balance and hold test |
| d. statics, CAD groove arm 9.083 | +19.2 % on the sim seat (the sim seat is not the CAD's) | 35.9 / 62.4 | yes | R8, N_ns, N_st, Hertz (largest) |
c and d meet when TRIG-14 runs the CAD NutV2 outline about the bore. Break with c / b / d: 3.808 / 3.757 / 3.748° at
mu 0.15 (all three mu in pull_model.md section 6). Default break now moves TRIG-01's by +0.046 / +0.051 / +0.069°.

## What I did not do or check
- String friction (on the nut face and on the floor) is in no model: about +6 % of finger work on the v3 seat, about 0
  on the CAD groove (estimate, not simulated).
- R3, R4, R7 with the moved break are not re-tabulated here (the break moves by <= 0.069°); the package tests ran
  (`python -m pytest -q px2_twin/sims/latch_contact`: 61 tests, exit 0, about 35 min on a loaded Winder), the
  24-case convergence study of TRIG-01 was not rerun.
- Full suite (`python -m pytest -q`) once: 1 failure, `test_no_existing_module_imports_the_reader` (TRIG-16 isolation:
  my CAD-arm test imported the as-built reader). Fixed in my test only (it now reads the snapshot JSON); that test and
  the isolation test pass. The full suite was not rerun after this one-file change.
- `pull_model_tables.json` holds the 517 N study only; 600 N comes from the case runs.
- R9 a-d not recomputed; only the scale factor 1.0686 is given. The edge-break Hertz is TRIG-06's.
- The CAD arm is a constant (nut rotation in the pull -0.16 to +0.06°: ±0.005 mm).
- No geometry changed: the low v3 seat and the floor are for TRIG-14 / TRIG-04.

## For the next lane
- TRIG-14: with the CAD NutV2 outline about the bore, check that `string_arm_mm.contact` comes out at 9.08 and the
  floor is not touched (`latched_fi["string"]["floor_on"]`). Then c and d coincide and the "largest model" rule can be
  dropped by the supervisor.
- TRIG-04: R8 fails; levers in pull_model.md section 7. Biggest: sear-trigger sliding (18.06 mm per rad of trigger;
  a tail roller), then the stage ratios and the string arm. Lowering the string seat wedges the string on the plates.
- TRIG-10: the handoff must say the trigger needs oil and that R8 fails at mu 0.15 on v3; spring specs per section 5.
- API: `_finger_torque(..., string_mode, fric, spring_scale)`, `_string_torque`, `pull_models`, `governing`,
  `CAD_STRING_SEAT_ARM_MM`.
- Tests: `test_trig12.py` (energy with string travel; flat arm rejected; legacy decomposition; governing = max; CAD
  arm from the snapshot).
