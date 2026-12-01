# BAL-03 Time-domain shot model
Branch `task/BAL-03`, 19 commits ahead of `origin/main`, 2026-12-01, WINDER, lane BAL. Rework after audit BAL-03.1 (four sessions in all).

## Result
Plugin `px2_twin/sims/shot_dynamics/` (model, build, schema, sim, study, 9 tests) and `docs/ballistics/shot_dynamics.md`. A 2-DOF time-domain model: nock with the bolt, and the bow on draw_force's static family solved with the string bent at the nock; exact plan-view string length; elastic string and cable in series; RK4 in physical time. All figures `simulated` on `assumed` inputs; every efficiency is an upper estimate (no limb modes, hysteresis 0, no bore friction in the dynamics).

Build case (STR-11 string, E 19.567 J, nock half-width 1.25, EA 300 kN). Loads per side; "stop" = largest value while the bow is at or past brace:

| bolt | v m/s | η (upper est.) | exit ms | Tp stop N/half | Ts N/cable | axle (cam on pin) N | clamp (tip on limb) N | left at exit J |
|---|---|---|---|---|---|---|---|---|
| 154 gr | 58.375 | 0.869 | 8.19 | 1120 | 1313 | 1969 | 1430 | 2.35 |
| 250 gr | 47.446 | 0.932 | 8.62 | 706 | 828 | 1243 | 906 | 1.13 |
| 400 gr | 38.082 | 0.961 | 9.23 | 440 | 518 | 779 | 570 | 0.54 |
| dry fire at brace | 149.83 | – | 7.31 | 1605 (1600–1650) | 1880 | 2816 | 2042 | 18.86 |

Engine run of the frozen preset (its own handoff string, nut-held 18.712 J, nock 3.0): 57.187 / 46.494 / 37.346 m/s.

What the rework changed (audit BAL-03.1):
- **F1**: the plugin starts from the nut-held energy of the preset's own string. Nut kink = preset nut half-width + the CAD's kink-arc offset (0.1236, `2026-12-01_asbuilt.json`): 3.3736 on the frozen preset → **18.712 J** (STR-11: 18.712), 3.5236 → 18.770 J. It was 19.501 J (+4.2 %, +1.8 % on speed). Comments and schema fields corrected; `E_shot_nut_held`, `nut_kink_source` added.
- **F2**: cable tension from the cam's moment balance (I_A α + m_c r_c × a_A = Tp dp + Ts ds) and the axle load as the cam's load on its pin (string + cable − m_c a_CoM), the clamp load (− tip rest inertia) and limb-end load as their own quantities, on the slaved kinematics. At 154 gr: Ts 1494 → 1313 N (−12 %), axle 2460 → 1969 N (−20 %; the auditor's 2166 N kept the static cable), clamp 1430 N. Against fix list #14 (590 N): **3.3× / 2.1× / 1.3× at 154 / 250 / 400 gr, 4.8× in a dry fire at brace**, not 4.2× / 2.6× / 1.6× / 5.9×. At the nominal draw step the cable never goes below 1.0 N with a bolt (12 N dry fire): the cam-slaved kinematics hold.
- **F3**: "upper estimate" on every efficiency; BAL-03 is above BAL-06's ceiling 0.86 at 154 gr (0.869) and at 250 gr (0.932); the chronograph recipe has branches for in-band, below-band (the evidence's 46 m/s at 154 gr: losses outside the model, do not fit EA) and above-band readings; the shared bow model is stated, limb modes go to BAL-04 (decision logged). BAL-06's loss table now says what BAL-03 computes; BAL-02's doc no longer says "BAL-03 is the model to trust". New: a first-order bore-friction estimate on the axle-load history, **0.07 / 0.22 / 0.43 J at μ 0.05 / 0.15 / 0.30 (0.4–2.2 % of E) at 154 gr**.
- **F4**: draw step and wrap grid halved twice (new `--convergence` study). Bolt speeds hold to 0.01 m/s. Stop peaks converge upward by +0.6 % (Tp), +0.9 % (axle), +1.3 % (clamp): add 1 % for design, 1.5 % on the clamp load. Dry fire at brace sits on a geometric slope kink of the string length and drifts +1.3 % with the grid: quoted as a band, 1600–1650 N. The dry-fire values are now interpolated to the exact brace crossing.

Found and fixed while doing it (in the model, no test touched):
- The exit energy partition was taken at the end of the run, not at exit. Left in the bow at exit at 154 gr is 2.35 J, not 2.31 J; dry fire unchanged.
- The pose's second derivative near brace from finite differences amplified solver noise into kilonewtons of tip inertia: now a local quadratic fit over ±1 mm of β.
- With no latch_contact upstream, the fallback start was the over-travel end (rear stop), where the nut-held energy exceeds what the nock path holds: now draw_force's full-draw point.
- Bolt runs ended when the nock turned, whatever the bow did: now also when the bow has turned back (peaks unchanged at 154/250/400 gr).

Found and not fixed (request BAL-1796137735): the bow mass held below 3.5 mm of draw meets BAL-01's steep μ(s) between 3.5 and 5 mm and gives the bow a jolt before brace. It is energy-consistent (speeds, residuals hold) but shows in the pre-brace maxima of the cable, axle and clamp loads and grows as draw_force's step shrinks (dry-fire clamp 3989 → 8325 → 9375 N, cable to −538 N). These maxima are not loads; the stop peaks, which converge, are what the doc quotes.

Requests filed: CORE-1796137333 (timeline field `axle_force_xy_N` replaced by `pin_load_xy_N`, `strings_on_cam_xy_N`, `clamp_load_xy_N`; Ts dynamic; engine +8 s), BAL-1796137735 (smooth referred bow mass near brace). Earlier: CORE-1796129490 (now CORE-31).

## Acceptance
| line | verdict | number | command |
|---|---|---|---|
| 1. Sear release to bolt departure: speed, time, string and cable tension, axle load | PASS | Result table; cable from the cam's moment balance; axle load = cam on its pin; `timeline` 181 samples of the 250 gr shot | `python -m px2_twin.sims.shot_dynamics.study a.txt b.csv` (§2); engine: `TwinEngine().run(load_preset("frozen_2026_11_29")).sims["shot_dynamics"]` |
| 2. Energy conserved within a stated tolerance; time step halved twice | PASS | Tolerance 0.1 % of E (19.6 mJ). Residual ≤ 0.12 mJ with a bolt, 0.97 mJ dry fire, 5.1 mJ over the sweep. dt 1 / 0.5 / 0.25 µs: bolt runs identical to 0.001 m/s and 0.1 N; dry fire at brace Tp 1604.5 / 1604.9 / 1604.9 N (now interpolated to s = 0; it was 1586 / 1598 / 1605). Draw step and wrap grid halved twice too (doc §7): speeds hold, stop peaks +0.6 / +0.9 %, dry fire at brace +1.3 % (band stated) | study §4; `python -m px2_twin.sims.shot_dynamics.study --convergence c.txt`; tests `test_energy_conserved_154_and_dry_fire`, `test_time_step_halved_twice` |
| 3. Bolt speed within 5 % of BAL-02, or explained term by term | PASS | On BAL-02's path +1.18 / +0.24 / +0.03 %; build case +1.56 / +0.37 / −0.05 %; terms k(β) −0.02, geometry −0.13, rail −0.005 m/s, BAL-02's closure −1.4 %. Engine: −0.52 / −1.65 / −1.98 %, of which −2.04 % is the start energy (18.712 against 19.501 J) and +1.56 / +0.40 / +0.07 % the models. The two share the bow model: the agreement checks the code, not the physics (doc §3) | study §1, §0; check `shot_dynamics_vs_energy_balance` |
| 4. Crossbow mass 1880.79 g, not 1889.32 g | PASS | `CROSSBOW_MASS_G = 1880.79`, assumed, with 1889.32 g and the reason; recoil 0.310 / 0.409 / 0.525 m/s | `grep CROSSBOW_MASS px2_twin/sims/shot_dynamics/sim.py` |
| 5. Start from the nut-held latched energy; force path at the nock via `solve_at_string_x(kink_y=nock)`; show the nock value, 3.52 and 5.35 | PASS | Study and **plugin** both nut-held (F1): plugin 18.712 J on the frozen preset (STR-11 18.712), test `test_plugin_starts_from_nut_held_energy`. Nock 1.25 / 3.5236 / 5.352 at 154 gr: 58.375 / 58.337 / 59.95 m/s; 5.352 on the build string called non-physical | study §0, §2; doc §2–3 |
| 6. String as an input; 18.7–19.6 J until STR-11 merged | PASS (superseded by line 11) | Build string 19.567 J; handoff string on the nut 18.712 / 18.770 J (engine) | study §0 |
| 7. Calibration namespace, `run(..., calibration=items)`, validator | PASS | `calibration_namespace = "shot_energy"`; unknown or negative item raises before the solve | `test_plugin_runs_and_refuses_unknown_calibration_item` |
| 8. Tip mass: which one each run uses | PASS | BAL-01's 63.06 g per side (25 mm hardware) in every run; +5 g per side: −0.15 J at 154 gr | study §5; doc §8 |
| 9. BAL-02.1 items: (1) merged BAL-02; (2) peak string tension per half and per cable vs bolt and EA with location; (3) loaded vs unstretched; (4) energy left in the bow per bolt | PASS | (1) doc §3. (2) CSV `Tp_stop_N`, `Ts_stop_N`, `pin_stop_N`, `clamp_stop_N`, `Tp_run_draw_mm`: 889–1184 N at 154 gr, 670–772 N at 250 gr over EA 75–1200 kN. (3) both conventions. (4) doc §5, now at exit | `docs/ballistics/shot_dynamics_sweep_frozen_2026_11_29.csv` |
| 10. Gabriel: 154 / 250 / ~400 gr side by side; 65 % stays a placeholder | PASS | Doc §6, recommendation at least 250 gr; 65 % not used | – |
| 11. STR-11 build string: Lp 184.810, 19.567 J rigid; 19.512 / 19.458 / 19.351 / 19.140 J | PASS | `E_RIGID`, `E_UNSTRETCHED` in study.py | study §2–3 |

Full suite: 477 tests, all passed (see Tests).

## Assumptions
- **Masses** (assumed): BAL-01 (CAD volume × database density, export 2026-11-30_v1): tip assembly 63.06 g per side, of which cam 19.168 g (I about the axle 7 710 g·mm², CoM (−2.39, 0.43) mm) and tip rest 43.893 g (CoM 5.18 mm from the axle); rigid limb tip 18.18 g.
- **Crossbow** (assumed): 1880.79 g.
- **String EA** (assumed): 300 kN nominal, swept 75–1200 kN. **Damping** ζ 0.05, **rail** μ 0.2 on the bolt's weight, **hysteresis** 0 nominal (assumed).
- **Bore friction** (assumed): Ø6 pin, μ 0.05 / 0.15 / 0.30, estimate only.
- **Limb E** (assumed, preset): 35 GPa; 30 and 40 shown.
- **Nock half-width** (assumed): 1.25 in the study, 3.0 in the engine on the frozen preset.
- **Nut kink**: CAD offset 0.1236 (kink arc over the NutV2 face, as-built snapshot) on the preset's nut width (frozen: latch_contact legacy rule, 6.5 mm, as given).
- **Release** instantaneous; **latched x** −183.135 (simulated, latch_contact); **E** 19.567 J and the build string (simulated, STR-11, E assumed).

## Alternatives considered
- **Dry fire past brace** (decision BAL 2026-12-01). Run on to the bow's first stop, the dry fire reaches Tp 3187 N at 12.5 mm of nock past brace (study §6), far outside the β −1.6 mm over which the extrapolated pose was checked. Kept: stop at the brace crossing, values interpolated there; the after-brace peak is BAL-04's. The number is printed as an indication, not a result.
- **The pre-brace jolt.** (a) Quote run maxima: they include the jolt and do not converge (154 gr clamp 1430 / 1843 / 2064 N with the draw step). (b) Hold μ below 5.0 mm instead of 3.5: removes the steep stretch but moves μ at brace from 63.0 to 62.346 g, which lowers the stop peaks (the unsafe direction) on no better evidence (study §5: Tp −0.4 %, axle −0.7 % at 154 gr, speeds +0.01 %). (c) Quote the stop peaks (bow at or past brace) and report the pre-brace maxima as an artefact: chosen; they converge and are where every bolt run peaks. The real fix is a smooth μ(β) from BAL-01 (request).
- **Heavy-bolt test** (first submission, unchanged): the 0.98 test runs on the taut-release path; threshold unchanged (decision BAL 2026-12-01, 13:49).

## What I did not do or check
- **Limb modes**: not modelled; BAL-04. The efficiencies stay upper estimates, above BAL-06's ceiling at 154 and 250 gr.
- **Bore friction in the dynamics**: estimated after the fact only; not fed back. The string-on-rail normal force is not modelled.
- **Limb pockets (root) and #14 screws**: loads given, not stress-checked. The root force (clamp load less the free limb's inertia) is not computed.
- **Cable stretch split**: the series spring keeps the static cam ratio; with the dynamic cable 12 % lower at the stop peak, the cable's share of the stretch energy is slightly overstated. Not quantified.
- **The μ jolt** before brace: reported, not removed (request BAL-1796137735).
- **Dry fire after brace**: BAL-04.
- **20 mm-limb tip mass**: bracketed with +5 g, not computed.
- **cad_baseline**: not run through the plugin. The as-built preset `asbuilt_2026_12_01` was (engine, 56 s): 18.770 J on its 6.8 mm nut, 57.288 / 46.512 / 37.307 m/s, checks PASS; it still carries the handoff string (no preset string field, CORE-26).
- **Viewer**: the timeline is not played; CORE-31.
- **y/z motion**: plan view only.

## For the next lane
- **Outputs**: `ShotDynamicsOutput.rows` (154 / 250 / 400 gr), `dry_fire`, `timeline` (250 gr, 50 µs). Per row: `stop_peaks` / `stop_peaks_t_ms` (keys Tp, Ts, cam, pin, clamp, limb_end) are the after-shot loads to quote; `axle_peak_N` etc. are run maxima including the pre-brace jolt; `at_brace`, `release_loads`, `exit_partition_J` (at exit), `end_partition_J`. `history` of `simulate()` at 10 µs: Tp, Ts (dynamic), Ts_static_ratio, cam/pin/clamp vectors, limb end, β, s.
- **BAL-04**: energy left at exit per bolt in doc §5; dry fire stops at the nock's brace crossing with 18.86 J in the bow. Limb modes are yours (decision). The pre-brace jolt is a model artefact, not a load.
- **BAL-08**: bolt recommendation doc §6.
- **CORE (CORE-31)**: timeline fields changed (request CORE-1796137333).
- **Engine**: frozen run now ~25 s for shot_dynamics on Winder under load (one more draw_force probe). Checks PASS: energy 2.8 mJ against 18.7 mJ; vs BAL-02 −1.98 %.

## Tests
`python -m pytest -q -p no:cacheprovider` on WINDER, 2026-12-01, at commit 990a4e1 (code final): **477 tests, 477 passed**, no F, E or s in the progress output, no failure summary; warnings only (starlette deprecation, scipy quad roundoff in draw_force section tests). The log has no final count line because pyproject's `addopts = "-q"` plus `-q` is `-qq`, which drops it; the count is the 477 progress marks. Took about 37 min under load (four other lanes' pytest runs; event logged). Package: `python -m pytest -q -p no:cacheprovider -rA px2_twin/sims/shot_dynamics/test_sim.py`: 9 PASSED, exit code 0. Branch merges clean with origin/main (66 commits behind, none in draw_force, shot_energy, latch_contact, the engine or the core schema).
