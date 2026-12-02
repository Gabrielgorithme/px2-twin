# BAL-03 Time-domain shot model
Branch `task/BAL-03`, 24 commits ahead of `origin/main`, 2026-12-01, WINDER, lane BAL. Rework 3, after audit BAL-03.2 (BAL-03.1 answered in rework 2, unchanged below where not restated).

## Result
Plugin `px2_twin/sims/shot_dynamics/` (model, build, schema, sim, study, 11 tests) and `docs/ballistics/shot_dynamics.md`. A 2-DOF time-domain model: nock with the bolt, and the bow on draw_force's static family solved with the string bent at the nock; exact plan-view string length; elastic string and cable in series; RK4 in physical time; cable tension and pin / clamp loads from Newton–Euler on the cam and tip. All figures `simulated` on `assumed` inputs; every efficiency is an upper estimate (no limb modes, hysteresis 0, no bore friction in the dynamics: BAL-11).

Build case (STR-11 string, E 19.567 J, nock half-width 1.25, EA 300 kN). Loads per side, run maxima (the larger of the stroke peak and the stop peak; all stop peaks except where marked):

| bolt | v m/s | η (upper est.) | exit ms | Tp N/half | Ts N/cable | axle (cam on pin) N | clamp (tip on limb) N | left at exit J |
|---|---|---|---|---|---|---|---|---|
| 154 gr | 58.388 | 0.869 | 8.19 | 1114 | 1303 | 1951 | 1411 | 2.34 |
| 250 gr | 47.451 | 0.932 | 8.62 | 700 | 820 | 1229 | 892 | 1.13 |
| 400 gr | 38.084 | 0.961 | 9.23 | 436 | 512 | 768 | **591, release snap** at 1.10 ms, nock 145 mm (stop 560) | 0.53 |
| dry fire at brace | 149.96 | – | 7.31 | 1612 (1600–1650) | 1884 | 2818 | 2036 | 18.85 |

Release snap, where it beats the stop (sweep): 400 gr at 1200 kN: pin **1173 N (2.0× #14's 590 N)**, clamp 1114 N, Ts 689 N, against stop 937 / 682 / 624 N; clamp also at 300 kN 400 gr, 600 kN 350–400 gr, 1200 kN 300–400 gr (doc §4 table). Engine, frozen preset (18.712 J nut-held, nock 3.0): 57.191 / 46.496 / 37.347 m/s, dry fire 145.86; checks PASS (energy 0.16 mJ against 18.7 mJ; −1.98 % against BAL-02).

What rework 3 changed (audit BAL-03.2):
- **F2, the jolt removed at its source.** The bow mass μ(β) is now Σ m |dx/dβ|² over BAL-01's bodies with β-derivatives of the family's poses (`model.referred_bow_mass_beta`, local quadratic ±1 mm of β; computed in `build.solve_family`), instead of BAL-01's m_bow / (dβ/ds)², a 0/0 at brace that was held below 3.5 mm. μ at brace 62.094 g (held: 63.035 g); within 0.30 % of BAL-01's quotient from 5 mm of draw on (median 0.013 %). Dry-fire clamp run maximum 2036.3 / 2036.0 / 2036.0 N at draw step 0.5 / 0.25 / 0.125 (was 3989 / 8325 / 9375 N). Cable minimum over the whole EA × bolt sweep +3.3 N (was −303 N). The run maxima are loads again and are what the doc and the report quote. Stop peaks −0.5 to −1.3 % against the held mass; speeds +0.02 % (+0.08 % dry fire). The old "+1 % for design" allowance is withdrawn: the stop peaks now hold to 0.1 % over the draw step (154 gr Tp 1114.2 / 1114.7 / 1114.7, pin 1950.6 / 1951.8 / 1951.7); that drift was the held mass.
- **F1, the snap reported.** `ShotResult` / `ShotRow` carry `stroke_peaks` (bow before its first arrival at brace: release, snap, power stroke) and `stop_peaks` (bow at or past brace), each with `_t_ms` and `_draw_mm`, and `peak_phase`; the run maximum is the larger. Doc §4 has the snap table, the corrected #14 figure at 400 gr, and the caveat that the snap's height rests on instant release and a lumped string mass (BAL-11, TRIG). The "every bolt run peaks at the stop" and "not loads" sentences are gone. The sweep CSV gains `<load>_stroke_N / _t_ms / _draw_mm`.
- **F3.** BAL-11 named for limb modes, string mass and axle friction in doc §1/§3/§9/§12, `efficiency_evidence.md` §3 table, `shot_energy.md` §9, the plugin's `not_modelled`, and here; decision BAL (rework 3) supersedes 16:02:29.
- Regenerated: study, sweep CSV, convergence and axle-friction files; frozen and as-built engine runs (scratch).

Found and done in passing: the heavy-bolt figures (§6) rerun on the new μ (unchanged: 0.9966 / 0.9989 / 0.9997; damper 0.472 J nock path, 0.077 J nut path). The as-built preset's 400 gr clamp load is also the snap (581 N at 1.11 ms against 534 N at the stop). Request BAL-1796137735 (smooth μ near brace), which I had filed in rework 2, is answered by this change.

## Acceptance
| line | verdict | number | command |
|---|---|---|---|
| 1. Sear release to bolt departure: speed, time, string and cable tension, axle load | PASS | Result table; cable from the cam's moment balance; axle = cam on its pin; peaks with where (stroke / stop, t, draw); `timeline` 181 samples of the 250 gr shot | `python -m px2_twin.sims.shot_dynamics.study a.txt b.csv`; engine `TwinEngine().run(load_preset("frozen_2026_11_29")).sims["shot_dynamics"]` |
| 2. Energy conserved within a stated tolerance; time step halved twice | PASS | Tolerance 0.1 % of E (19.6 mJ). Residual ≤ 0.02 mJ nominal with a bolt, 0.01 mJ dry fire, 0.93 mJ over the sweep, 2.98 mJ dry fire at dt 1 µs. dt 1 / 0.5 / 0.25 µs: 154 gr v 58.388 ×3, Tp 1114.2 ×3; dry fire 149.954 / 149.958 / 149.959 m/s. Draw step and wrap grid halved twice too: speeds hold, run maxima within 0.1 %; dry fire at brace +1.3 % with the wrap grid (geometric kink, band 1600–1650 N) | study §4; `python -m px2_twin.sims.shot_dynamics.study --convergence c.txt`; tests `test_energy_conserved_154_and_dry_fire`, `test_time_step_halved_twice` |
| 3. Bolt speed within 5 % of BAL-02, or explained term by term | PASS | On BAL-02's path +1.19 / +0.25 / +0.04 %; build case +1.58 / +0.38 / −0.04 %; terms k(β) −0.02, geometry −0.13, rail −0.004 m/s, BAL-02's closure −1.4 %. Engine −0.50 / −1.64 / −1.98 %, of which −2.04 % is the start energy. Shared bow model: the agreement checks the code, not the physics (doc §3) | study §1; check `shot_dynamics_vs_energy_balance` |
| 4. Crossbow mass 1880.79 g, not 1889.32 g | PASS | `CROSSBOW_MASS_G = 1880.79`, assumed, with 1889.32 g and the reason; recoil 0.310 / 0.409 / 0.525 m/s | `grep CROSSBOW_MASS px2_twin/sims/shot_dynamics/sim.py` |
| 5. Nut-held start; force path at the nock via `solve_at_string_x(kink_y=nock)`; nock value, 3.52 and 5.35 shown | PASS | Plugin 18.712 J on the frozen preset (STR-11 18.712); nock 1.25 / 3.5236 / 5.352 at 154 gr: 58.388 / 58.351 / 59.95 m/s; 5.352 on the build string called non-physical | study §0, §2; test `test_plugin_starts_from_nut_held_energy` |
| 6. String as an input; 18.7–19.6 J until STR-11 merged | PASS (superseded by line 11) | Build string 19.567 J; handoff string on the nut 18.712 / 18.770 J | study §0 |
| 7. Calibration namespace, `run(..., calibration=items)`, validator | PASS | `calibration_namespace = "shot_energy"`; unknown or negative item raises before the solve; the items also reach the kinematic μ (same mass model) | `test_plugin_runs_and_refuses_unknown_calibration_item` |
| 8. Tip mass: which one each run uses | PASS | BAL-01's 63.06 g per side (25 mm hardware) in every run; +5 g per side: −0.15 J at 154 gr, stop peaks +4.5 % | study §5; doc §8 |
| 9. BAL-02.1 items: (1) merged BAL-02; (2) peak tension per half and per cable vs bolt and EA, with where; (3) loaded vs unstretched; (4) energy left per bolt | PASS | (2) CSV `Tp_stop_N`, `Ts_stop_N`, `*_stroke_N` with `_t_ms`, `_draw_mm`: Tp 887–1170 N at 154 gr, 668–762 N at 250 gr over 75–1200 kN, always at the stop (3–4 mm past brace); Ts at the snap only at 1200 kN 400 gr (689 N, nock 145 mm). (3) both conventions. (4) doc §5, at exit | `docs/ballistics/shot_dynamics_sweep_frozen_2026_11_29.csv` |
| 10. Gabriel: 154 / 250 / ~400 gr side by side; 65 % stays a placeholder | PASS | Doc §6, recommendation at least 250 gr, with 400 gr's snap loads; 65 % not used | – |
| 11. STR-11 build string: Lp 184.810, 19.567 J rigid; 19.512 / 19.458 / 19.351 / 19.140 J | PASS | `E_RIGID`, `E_UNSTRETCHED` in study.py | study §2–3 |

Full suite: see Tests.

## Assumptions
- **Masses** (assumed): BAL-01 (CAD volume × database density, export 2026-11-30_v1): tip assembly 63.06 g per side, of which cam 19.168 g (I about the axle 7 710 g·mm², CoM (−2.39, 0.43) mm) and tip rest 43.893 g; rigid limb tip 18.18 g; limb and string densities as BAL-01. Referred to β by the model (simulated kinematics).
- **Crossbow** (assumed): 1880.79 g.
- **String EA** (assumed): 300 kN nominal, swept 75–1200 kN. **Damping** ζ 0.05, **rail** μ 0.2 on the bolt's weight, **hysteresis** 0 nominal (assumed).
- **Bore friction** (assumed): Ø6 pin, μ 0.05 / 0.15 / 0.30, estimate only.
- **Limb E** (assumed, preset): 35 GPa; 30 and 40 shown.
- **Nock half-width** (assumed): 1.25 in the study, 3.0 in the engine on the frozen preset.
- **Release** instantaneous and the string's mass lumped at the nock: the snap height rests on both. **Latched x** −183.135 (simulated, latch_contact); **E** 19.567 J and the build string (simulated, STR-11, E assumed).

## Alternatives considered
- **F2, how to remove the jolt.** (a) Flag the run maxima as non-loads and keep the held mass: leaves a non-converging quantity in the output and the cable negative at 75 kN. (b) Hold the quotient further out (5.0 mm): moves the jolt, does not remove it (audit: snap identical, jolt moved). (c) Refer the bow mass to β from the kinematics: no division, smooth through brace, same quantity as BAL-01's away from brace (0.30 %). **Chosen (c)**: the run maxima converge (dry clamp 2036 N at three draw steps), the cable stays taut over the sweep, and the stop peaks no longer drift with the draw step. Cost: the stop peaks fall 0.5–1.3 % against the held mass, which was 1.5 % heavy at brace; this is the better-founded number, not a relaxation.
- **F1, how to report the snap.** (a) Whole-run maximum only; (b) separate stroke and stop peaks with location, run maximum = the larger. **Chosen (b)**: the part owners see both events and where each happens; the run maximum is still one number per load.
- **Dry fire past brace** (decision BAL 2026-12-01, unchanged): stop at the brace crossing; Tp 3192 N at 12.5 mm past brace (study §6) is an indication for BAL-04.
- **Heavy-bolt test** (unchanged): the 0.98 test runs on the taut-release path; threshold unchanged.

## What I did not do or check
- **Limb modes, string mass, axle friction in the dynamics**: BAL-11. Efficiencies stay upper estimates, above BAL-06's ceiling at 154 and 250 gr.
- **The snap's true height**: needs string mass (BAL-11) and nut dynamics (TRIG). Reported with that caveat, not discounted.
- **BAL-08's R1.25 nock (equivalent kink 0.585)**: not merged, not run; more slack means a later, harder snap. Rerun the snap rows when it lands.
- **Stroke peaks within 1 mm of brace** still move with the draw step (dry-fire pin 1239 / 1100 / 1071 N); they are never the run maximum (≤ 44 % of the stop value).
- **Limb pockets (root) and #14 screws**: loads given, not stress-checked; which of pin or clamp load reaches the screws is the part owner's call.
- **Cable stretch split**: static cam ratio kept; not quantified.
- **20 mm-limb tip mass**: bracketed with +5 g, not computed.
- **cad_baseline**: not run through the plugin. **Viewer**: timeline not played (CORE-31). **y/z motion**: plan view only.

## For the next lane
- **Outputs**: `ShotDynamicsOutput.rows` (154 / 250 / 400 gr), `dry_fire`, `timeline` (250 gr, 50 µs; fields unchanged since rework 2). Per row the after-shot loads to quote are the run maxima `Tp_peak_N`, `Ts_peak_N`, `axle_peak_N`, `clamp_peak_N`, `limb_end_peak_N`, `cam_load_peak_N`; `peak_phase` says stroke or stop; `stroke_peaks*` and `stop_peaks*` (keys Tp, Ts, cam, pin, clamp, limb_end) give both events with `_t_ms` and `_draw_mm`. `Fields.mu_source` names the bow-mass basis; `Fields(..., mu_source="held")` reproduces the first two builds.
- **BAL-04**: energy left at exit per bolt in doc §5 (dry fire 18.85 J at brace, 11.41 J kinetic). The snap is a load on the clamp and pin at 1.1 ms; heavy bolts with stiff strings see it above the stop.
- **BAL-11**: limb modes, string mass, axle friction (SUP 15:47); the snap's height and the efficiency gap to BAL-06 are its questions.
- **BAL-08**: bolt recommendation doc §6; rerun the snap at its nock (kink 0.585).
- **BAL-01**: `virtual_mass` is unchanged; `referred_bow_mass_beta` in shot_dynamics uses the same bodies and items with β-derivatives.

## Tests
Package: `python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_dynamics/test_sim.py`: 11 passed on WINDER (two new: `test_bow_mass_referred_to_beta_has_no_jolt`, `test_release_snap_is_a_reported_peak`; no existing test, threshold or tolerance changed). Full suite: `python -m pytest -q -p no:cacheprovider` on WINDER, 2026-12-01, at commit c66564e (code and doc final; the report commit after it changes nothing tested): **494 tests, 494 passed**, exit code 0, no F, E or s in the progress output; warnings only (starlette deprecation, scipy quad roundoff in draw_force section tests). The count is the progress marks (pyproject addopts -q plus -q drops the final count line). About 60 min under load (about 18 python processes on Winder; event logged). Run once, as lane.md now asks. Branch merges clean with origin/main (git merge-tree).
