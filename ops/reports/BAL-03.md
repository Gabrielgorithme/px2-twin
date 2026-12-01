# BAL-03 Time-domain shot model
Branch `task/BAL-03`, 13 commits ahead of `origin/main`, 2026-12-01, WINDER, lane BAL (three sessions).

## Result
Plugin `px2_twin/sims/shot_dynamics/` (model, build, schema, sim, study, 7 tests) and `docs/ballistics/shot_dynamics.md`. It is a 2-DOF time-domain model: the nock with the bolt, and the bow on draw_force's static family solved with the string bent at the nock. String length is the exact plan-view length from draw_force's wrap routine; the elastic string and cable act in series through the cam ratio; integration is RK4 in physical time. All figures are simulated on assumed inputs.

Build case (STR-11 string, E 19.567 J, nock half-width 1.25, EA 300 kN):

| bolt | v m/s | KE J | eff | exit ms | Tp run peak N/half | Ts N/cable | axle N | left in bow J |
|---|---|---|---|---|---|---|---|---|
| 154 gr | 58.375 | 17.003 | 0.869 | 8.19 | 1120 (3.9 mm past brace) | 1494 | 2460 | 2.31 |
| 250 gr | 47.446 | 18.233 | 0.932 | 8.62 | 706 | 941 | 1549 | 1.08 |
| 400 gr | 38.082 | 18.795 | 0.961 | 9.23 | 440 | 587 | 967 | 0.48 |
| dry fire | 149.80 (nock at brace) | – | – | 7.31 | 1598 | 2131 | 3510 | 18.86 |

Static at the latch: 259.8 N per half, 353.4 N per cable, 607 N axle.

**Findings:**
1. The cam clamp screws (fix list #14, sized for about 590 N of axle force) see 4.2× that with a 154 gr bolt, 2.6× at 250 gr, and 5.9× in a dry fire up to brace.
2. The nock (2.5 mm) is narrower than the nut (kink 3.52). The string is slack for 0.91 ms after release and snaps taut: 0.1075 J is lost at release, and at heavy bolts about 2 % of efficiency.
3. Recommended bolt: at least 250 gr. From 154 to 250 gr it gains +1.23 J and every after-shot load falls 37 %. 400 gr is better still for the bow.
4. The two models agree within 1.6 % (largest gap at 154 gr), explained term by term.

**Fixed this session, in the model (not in the tests):**
- The nock string-mass slope had been zeroed near brace while the mass still varied there: 1.2 mJ of dry-fire residual.
- The β table now has a node exactly at brace.
- The heavy-bolt limit test now runs on the taut-release path (decision BAL, below).

**Requests filed:** CORE-1796129490 (cycle adapter and launch segment; calibration namespace).

Session-1 numbers (59.20 m/s and others) are void: a spline bug past brace, documented in the doc, §1.

## Acceptance
| line | verdict | number | command |
|---|---|---|---|
| 1. Sear release to bolt departure: speed, time, string and cable tension, axle load | PASS | Result table; `timeline` holds 181 samples of the 250 gr shot | `python -m px2_twin.sims.shot_dynamics.study a.txt b.csv`; engine: `TwinEngine().run(load_preset("frozen_2026_11_29"))["shot_dynamics"]` |
| 2. Energy conserved within a stated tolerance; time step halved twice | PASS | Tolerance 0.1 % of E = 19.6 mJ. Max residual 0.12 mJ with a bolt, 0.97 mJ dry fire, 5.1 mJ over the whole sweep. At 1 / 0.5 / 0.25 µs: v 58.375 ×3, 47.446 ×3, 38.082 ×3; dry fire 149.794 / 149.801 / 149.801 m/s. Dry-fire Tp peak 1586 / 1598 / 1605 N (0.4 % between the two finest steps; doc §7 says why) | study §4; `pytest px2_twin/sims/shot_dynamics/test_sim.py` (`test_energy_conserved_154_and_dry_fire`, `test_time_step_halved_twice`) |
| 3. Bolt speed within 5 % of BAL-02, or explained term by term | PASS | On BAL-02's path +1.18 / +0.24 / +0.03 % at 154 / 250 / 400 gr; build case +1.56 / +0.37 / −0.05 %. Term by term: k(β) −0.02, exact geometry −0.13, rail friction −0.005 m/s, BAL-02's closure −1.4 %. This model reproduces BAL-02's reference_2dof to 0.002 % | study §1; `test_reproduces_bal02_reference_system`; doc §3 |
| 4. Crossbow mass 1880.79 g, not 1889.32 g | PASS | `CROSSBOW_MASS_G = 1880.79`, labelled assumed, with 1889.32 g and the reason beside it (sim.py, doc §10). Recoil 0.310 / 0.409 / 0.525 m/s | `grep CROSSBOW_MASS px2_twin/sims/shot_dynamics/sim.py` |
| 5. Start from the nut-held latched energy; force path at the nock via `solve_at_string_x(kink_y=nock)`; show the nock value, 3.52 and 5.35 | PASS | Nock 1.25 / 3.5236 / 5.352: 58.375 / 58.337 / 59.95 m/s at 154 gr. 5.352 on the build string is an impossible start (2663 N per half) and is shown as a bound only. The nock width is an input with its provenance (`nock_kink_source`) | study §2; doc §3 |
| 6. String as an input; show 18.7–19.6 J until STR-11 is merged | PASS (superseded by line 10) | STR-11 is merged; its build string and 19.567 J are used. The handoff string (19.501 J) is in study §1 | – |
| 7. Calibration namespace and `run(..., calibration=items)`; validator for mass items | PASS | `calibration_namespace = "shot_energy"`; an unknown or negative item raises ValueError before the solve; request to CORE filed. `px2_twin.core.calibration` is not on main yet (CORE-03) | `test_plugin_runs_and_refuses_unknown_calibration_item` |
| 8. Tip mass: say which one each run uses (20 mm build needs a deeper spacer) | PASS | Every run uses BAL-01's 63.06 g per side (the CAD's 25 mm limb hardware). +5 g per side: −0.15 J at 154 gr, Tp +4.5 % | study §5; doc §8 |
| 9. BAL-02.1 rework items: (1) compare with merged BAL-02; (2) peak string tension per half and per cable vs bolt 154–400 gr and EA 75–1200 kN, with location; (3) loaded vs unstretched lengths; (4) energy left in the bow per bolt for BAL-04 | PASS | (1) doc §3. (2) Sweep CSV `Tp_run_N`, `Tp_run_draw_mm`, `Ts_run_N`, `axle_run_N`: 889–1184 N at 154 gr, 670–714 N at 250 gr. (3) Both conventions, from STR-11 §9 as merged. (4) Doc §5 table, 154–400 gr in 50 gr steps | `docs/ballistics/shot_dynamics_sweep_frozen_2026_11_29.csv` |
| 10. Gabriel: 154 / 250 / ~400 gr side by side; 65 % stays an assumed placeholder | PASS | Doc §6, with a recommendation. 65 % is not used anywhere in this model | – |
| 11. STR-11 build string: Lp 184.810, 19.567 J rigid; 19.512 / 19.458 / 19.351 / 19.140 J at EA 600 / 300 / 150 / 75 kN | PASS | Used as given: `E_RIGID`, `E_UNSTRETCHED` in study.py | study §2–3 |

Full suite: 415 passed (last section).

## Assumptions
- **Masses** (assumed): BAL-01 masses (CAD volume × database density, export 2026-11-30_v1), including the tip assembly at 63.06 g per side.
- **Crossbow** (assumed): 1880.79 g.
- **String EA** (assumed): 300 kN nominal, swept 75–1200 kN.
- **String damping** (assumed): ζ 0.05.
- **Rail friction** (assumed): μ 0.2.
- **Limb hysteresis** (assumed): 0 in the nominal (upper bound), 0.02 and 0.05 shown.
- **Limb E** (assumed, preset): 35 GPa; 30 and 40 shown.
- **Nock half-width** (assumed): 1.25 in the study (as-built tang 2.5); 3.0 in the engine on the frozen preset (schema default 6.0).
- **Release** (assumed): instantaneous.
- **Latched x −183.135** (simulated): latch_contact.
- **E 19.567 J and the build string** (simulated): STR-11, E assumed.

## Alternatives considered
The heavy-bolt test (`eff > 0.98` at 3000 gr) failed at 0.9677. Results by path:

| path | 3000 gr nominal | lossless 3000 / 10000 / 30000 gr |
|---|---|---|
| nock 1.25 (slack 0.91 ms) | 0.9677 (damping 0.475 J + 0.1075 J at release) | 0.982 / 0.981 / 0.978 |
| nut kink 3.5236 (taut) | 0.9930 (damping 0.081 J) | 0.9966 / 0.9989 / 0.9997 |

The known answer (efficiency → 1) applies only when the string is taut at release.

Decision logged (BAL, 2026-12-01): the 0.98 threshold is unchanged and now runs on the nut path. Added to the same test: lossless nut path at 10000 gr > 0.998; on the nock path, 1 − eff equals the itemized terms within 1 mJ.

This is a change to a test written on this task and never merged. The decision line gives its reason.

The other two failing tests were fixed in the model:
- Dry-fire partition 19.5692 → 19.5680 J, from the string-mass slope fix.
- Past-brace k, from putting a table node at brace.

## What I did not do or check
- **Limb pockets and cam clamp screws**: the peak axle loads are given, but neither part is stress-checked. BAL-04 or the part owner should do it.
- **After brace in dry fire**: the run stops at brace, so the dry-fire peak after brace is BAL-04's.
- **Limb modes, cam-relative DOF, release dynamics**: none modelled. The efficiencies are upper estimates (hysteresis 0).
- **y/z motion**: no bolt or string motion in y/z; the third direction is not covered.
- **Dry-fire peak convergence**: it holds to 0.4 % only, not to the bolt cases' 4 digits (doc §7).
- **20 mm-limb tip mass**: not computed (the spacer is not in the CAD); bracketed with +5 g.
- **cad_baseline**: not run with this model.
- **Sweep runtime**: single process, about 3 min this session.
- **Viewer timeline**: not checked in the viewer. It waits for CORE's adapter.

## For the next lane
- **Outputs**: `ShotDynamicsOutput.rows` (154 / 250 / 400 gr), `dry_fire`, `timeline` (250 gr, 50 µs, `time_s` from release), and `exit_partition_J` per row. The `history` of `simulate()` has 10 µs samples: Tp, Ts, axle force, β, s.
- **BAL-04**: the energy left at exit per bolt is in doc §5. The dry-fire run stops at the nock's brace crossing, with 18.86 J still in the bow (11.46 J bow kinetic energy, 4.76 J nock/string, 2.70 J stretch).
- **BAL-08**: bolt mass recommendation, doc §6.
- **CORE**: request CORE-1796129490 (adapter `adapt_shot_dynamics`, launch segment on `time_s`; drop `shot_energy` from `calibration.OUTSIDE_ENGINE_CONSUMERS` once CORE-03 merges).
- **Engine**: adds 12.5 s per frozen run on Winder. On the frozen preset it runs on the preset's own string (handoff, E 19.501 J from shot_energy) with nock kink 3.0: 58.198 / 47.325 / 37.999 m/s, checks PASS, engine FAIL set unchanged (latch_corner_contact, latch_hold_angle, lever_rear_stop_angle, all pre-existing).
- **CAD-11 / Gabriel**: the nock width is wanted; it sets the slack time and the heavy-bolt loss.

## Tests
`python -m pytest -q` on WINDER, 2026-12-01, at commit 17a1bd8 + doc/report: **415 passed**, 0 failed (warnings only: starlette deprecation, scipy quad roundoff in draw_force section tests). It took about 30 min (slow PC; event logged). `pytest px2_twin/sims/shot_dynamics/test_sim.py`: 7 passed, 37 s.
