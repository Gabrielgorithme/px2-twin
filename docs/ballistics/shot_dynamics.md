# PX2 launch: time-domain model (BAL-03)

Date 2026-12-01. Lane BAL, task BAL-03. Preset `frozen_2026_11_29` (20 × 5 mm limbs, E 35 GPa assumed), CAD export `2026-11-30_v1` masses through BAL-01. Frame B (mm, N, J, g; speeds in m/s).

- Code: `px2_twin/sims/shot_dynamics/model.py` (the model), `build.py` (its inputs from draw_force and BAL-01), `sim.py` (plugin `shot_dynamics`, requires `draw_force`, `latch_contact`, `shot_energy`), `schema.py`, `study.py` (every table below), `test_sim.py` (7 tests).
- Regenerate: `python -m px2_twin.sims.shot_dynamics.study docs/ballistics/shot_dynamics_study_frozen_2026_11_29.txt docs/ballistics/shot_dynamics_sweep_frozen_2026_11_29.csv` (single process, 3 min on Winder this session). The printed output is committed as `shot_dynamics_study_frozen_2026_11_29.txt`; the bolt × EA sweep as `shot_dynamics_sweep_frozen_2026_11_29.csv`.

**Provenance.** No measurement exists. Every result is `simulated`, on `assumed` inputs: BAL-01 masses (CAD volume × database density), string EA, string damping ratio ζ, rail friction μ_r, limb E (preset), the nock width. The energies 19.567 / 19.458 J and the build string are STR-11's as merged (`docs/strings/cad_string_path.md` §9, `cad_string_path_metrics.json`; simulated, E assumed). Nothing here is validated.

## Result (EA 300 kN, ζ 0.05, rail μ 0.2, nock half-width 1.25, build string, E 19.567 J rigid)

| bolt | v m/s (fps) | KE J | eff | t exit ms | Tp launch peak N/half @ draw mm | Tp run peak N/half @ draw mm | Ts peak N/cable | axle peak N (launch) | left in bow at exit J | damping J | free recoil m/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 154 gr (9.98 g) | 58.375 (191.5) | 17.003 | 0.869 | 8.189 | 1028 @ 0.51 | 1120 @ −3.87 | 1494 | 2460 (2258) | 2.309 | 0.148 | 0.310 |
| 250 gr (16.20 g) | 47.446 (155.7) | 18.233 | 0.932 | 8.618 | 661 @ 0.42 | 706 @ −3.05 | 941 | 1549 (1451) | 1.077 | 0.149 | 0.409 |
| 400 gr (25.92 g) | 38.082 (124.9) | 18.795 | 0.961 | 9.225 | 402 @ 8.06 | 440 @ −3.24 | 587 | 967 (886) | 0.481 | 0.178 | 0.525 |
| dry fire | 149.80 (nock at brace) | – | – | 7.311 | 1598 @ 0.04 | 1598 (run stops at brace) | 2131 | 3510 | 18.857 | 0.604 | – |

Static at the latch on the same string: Tp 259.8 N per half, Ts 353.4 N per cable, axle 607 N (simulated). Time zero is sear release. "Draw" is the nock's draw s: 0 at brace, negative past brace. Every row also loses 0.1075 J at t = 0 (string strain at the latch, section 1). All `simulated`.

## 1. Model

Two degrees of freedom, both sides symmetric, plan view. The `model.py` docstring has the equations.

- **Bow**: β = string paid out by the cam. Limbs and cams move through draw_force's static family solved **with the string bent at the nock** (`DRAW_SIM.solve_at_string_x(..., kink_y=<nock half width>)`, SUP 05:50). Cam pose, tangent points, limb shape, Tp and Ts are the family's at β. Kinetic energy ½ μ(β) β̇², μ = BAL-01's bow mass referred to the nock / (dβ/ds)².
- **Nock** at draw s. Mass = BAL-01's primary-string term (0.42 g), plus the bolt while the string pushes it.
- **String**: exact plan-view length of each primary half (nock arc → span → cam wrap) from draw_force's own wrap routine, tabulated on (β, s) and splined. Stretch δ = L(s, β) − L on the family. T = Tp(β) + k(β) δ + c δ̇ ≥ 0, with k = EA / (Lp + (Ts/Tp)² Ls): the primary half in series with its cable through the cam ratio of the state. Cable Ts = T·(Ts/Tp)(β).
- Forces derive from one potential V = U_c(β) + 2 Tp δ + k δ². U_c is rebuilt from the family's equilibrium and matches draw_force's U within 0.30 mJ (`Uc_residual_J`).
- Losses: string damper c = ζ √(2kμ) (as BAL-02); rail friction μ_r m_b g on the bolt; optional limb hysteresis (0 nominal).
- **Release**: instant at t = 0. The bow starts at rest where U_c − U_brace = E (the nut-held latched energy, an input); the nock starts at the latched x −183.135. The bolt leaves when the string would pull it back. A re-contact is inelastic. The run ends when the bolt is gone for good. A dry fire ends at the nock's brace crossing; the after-brace peak is BAL-04's.
- RK4, fixed step 0.5 µs.

**The release.** The build string's length is defined on the nut (kink y 3.5236, Lp 184.810, STR-11). The nock is narrower (half-width 1.25), so the string goes slack when the nut lets go: at the latched x the nock-path family holds 18.685 J, not 19.567 J. The bow runs free for **0.909 ms** (EA 300 kN) before the string comes taut. The string strain stored at the latch, **0.1075 J**, leaves the model at t = 0 (term `released_at_release_J`; in reality it goes into string motion, which is not modelled). This is what the SUP 05:50 line asks for, and it costs heavy bolts most (section 6).

**Not modelled**: limb vibration modes, the cam turning relative to the tip, nut and sear dynamics, string transverse waves, string friction on the nock and axle, air, motion in y and z.

**Session-1 numbers are void.** The first build put a cubic spline through the one 6 mm table interval past brace, next to 0.02 mm intervals at brace. Past brace k reached 7400 N/mm and Tp −244 N. Every number from the first session (59.20 m/s at 154 gr, 1504 N, and so on) came from that. The fix: shape-preserving PCHIP on β ≥ 0; past brace Tp continues linearly with its slope over the first 3 mm of draw, and k and μ are held. Regression test: `test_past_brace_table_is_bounded`.

## 2. Energy for the shot and the string-length convention

draw_force treats Lp and Ls as fixed lengths in every state, and the CAD does not say whether they are loaded or unstretched lengths (STR-11, `docs/strings/cad_string_path.md` §9, merged). Both conventions are carried:

| convention (limb E 35 GPa) | E J | 154 gr v / eff | 250 gr | 400 gr | dry fire |
|---|---|---|---|---|---|
| rigid = loaded lengths (nominal) | 19.567 | 58.375 / 0.869 | 47.446 / 0.932 | 38.082 / 0.961 | 149.80 |
| unstretched, EA 300 kN | 19.458 | 58.237 / 0.870 | 47.333 / 0.933 | 37.988 / 0.961 | 149.51 |
| unstretched, EA 600 / 150 / 75 kN | 19.512 / 19.351 / 19.140 | sweep CSV | | | |

The convention moves bolt speed by 0.2–0.3 % at EA 300 kN and 0.9 % at 75 kN; efficiency barely moves. Each CSV row names its convention (`E_conv`).

Limb E 30 / 40 GPa (16.771 / 22.362 J, STR-11) gives 54.40 / 62.02 m/s at 154 gr, 44.06 / 50.56 at 250 gr and 35.29 / 40.67 at 400 gr (study file, section 5).

## 3. Against BAL-02, term by term

BAL-02 (merged) is an energy balance with a first-order closure for what the bow keeps, plus a direct 2-DOF solution of its own idealised system (`reference_2dof`). Both models are run on the same E (19.501 J, draw_force's path: handoff string bent at 5.352), EA 300 kN, ζ 0.05. Bolt speed, m/s:

| step | 154 gr | 250 gr | 400 gr | dry fire |
|---|---|---|---|---|
| BAL-02 reference_2dof (its own code) | 58.32 | 47.44 | 38.13 | 147.36 |
| a. BAL-02's system in this code (demand G(s) − β, k held at brace, no rail friction) | 58.321 | 47.446 | 38.138 | 147.37 |
| b. + k(β), the cam ratio of the state | 58.297 | 47.435 | 38.136 | 147.30 |
| c. + exact string length from draw_force's wrap routine | 58.164 | 47.391 | 38.126 | 145.98 |
| d. + rail friction μ 0.2 = this model on BAL-02's path | 58.159 | 47.385 | 38.113 | 145.98 |
| BAL-02 result (closure, as merged) | 57.48 | 47.27 | 38.10 | – |
| **d against BAL-02's result** | **+1.18 %** | **+0.24 %** | **+0.03 %** | – |
| this model, build case (Result table), against BAL-02's result | +1.56 % | +0.37 % | −0.05 % | – |

Row (a) reproduces an independently written code to 0.002 % (test `test_reproduces_bal02_reference_system`). The terms at 154 gr:

- k(β): −0.02 m/s.
- Exact geometry: −0.13 m/s. The launch Tp peak moves later and higher (1017 → 1043 N).
- Rail friction: −0.005 m/s.
- The rest of the 1.2 % is BAL-02's closure against its own reference (−1.4 %, `docs/ballistics/shot_energy.md` §3).

The build case adds the STR-11 string (19.567 against 19.501 J) and the nock path (+0.04 m/s: kink 1.25 against 3.5236 on the same string).

**The two models agree within 1.6 % everywhere; nothing exceeds 5 %.** Audit BAL-02.1's scratch model gave efficiency 0.82–0.87 at 154 gr and 0.93–0.94 at 250 gr. This model gives 0.869 and 0.932.

**Force path: nock width.** Same build string and E, nock half-width 1.25 / 3.5236 (the nut) / 5.352:

- 154 gr: 58.375 / 58.337 / 59.95 m/s
- 250 gr: 47.446 / 47.503 / 43.74 m/s
- 400 gr: 38.082 / 38.194 / 37.22 m/s

Between 1.25 and 3.5236, bolt speed moves under 0.3 %.

On the build string, 5.352 means a nock wider than the nut. The string would start stretched to 2663 N per half against 260 N static, which cannot happen, and the results are erratic (154 gr unstretched: eff 0.60). It is printed because SUP 05:50 asks for it. It is a bound, not a result. The physical 5.352 case is the handoff string (row d).

The nock width is `assumed`: half of `latch.bolt_nock_tang_width_mm`. The frozen preset carries the schema default 6.0, so the engine run of `frozen_2026_11_29` uses kink 3.0. The as-built presets carry 2.5 (kink 1.25, the study's value). No bolt or nock part exists in the CAD; CAD-11 or Gabriel gives the width.

## 4. Peak loads against static

Per primary half (Tp), per cable (Ts), per axle. "Launch" means the bolt is on the string. "Run" goes to the end of the run, after the bolt has left. The run peak comes 0.08 ms after exit, 3–4 mm past brace: the string stopping the limbs and cams.

Static values for comparison: string at the latch 259.8 N per half, cable 353.4 N, axle 607 N (this model's static start on the nut path). Fix list #14 sized the cam clamp screws for an axle force of about 1.2 kN × 0.49 ≈ 590 N (handoff §8).

| bolt | Tp run / static | Ts run / static | axle run / 590 N (#14) |
|---|---|---|---|
| 154 gr | 1120 N, 4.3× | 1494 N, 4.2× | 2460 N, 4.2× |
| 250 gr | 706 N, 2.7× | 941 N, 2.7× | 1549 N, 2.6× |
| 400 gr | 440 N, 1.7× | 587 N, 1.7× | 967 N, 1.6× |
| dry fire (to brace only) | 1598 N, 6.2× | 2131 N, 6.0× | 3510 N, 5.9× |

Against bolt mass and EA (sweep CSV, rigid E; columns `Tp_run_N`, `Tp_run_draw_mm`, `Ts_run_N`, `axle_run_N`), Tp run peak in N per half:

| | 75 kN | 150 kN | 300 kN | 600 kN |
|---|---|---|---|---|
| 154 gr | 889 | 1032 | 1120 | 1155 |
| 250 gr | 670 | 706 | 706 | 714 |
| 400 gr | 450 | 434 | 440 | 471 |
| dry fire | 693 | 1058 | 1598 | 2396 |

At 1200 kN: 1184 N at 154 gr; the CSV has every bolt from 154 to 400 gr in 50 gr steps. Audit BAL-02.1's scratch model found 1034–1338 N per half, 2–3 mm past brace, at 154 gr and 650–700 N at 250 gr. This model gives 889–1184 N at 3–6 mm past brace, and 670–714 N.

**The cam clamp screws (#14) and the limb pockets carry the axle load. With a 154 gr bolt they see 4.2 times the load they were sized for; 2.6 times at 250 gr; 6 times in a dry fire, and more after brace (BAL-04).** The limb pocket load is the limb tip reaction, so it follows the axle load. Neither part is re-checked here. BAL-04 gets the time histories (`timeline` and `history`).

## 5. Where the energy goes (for BAL-04)

At bolt exit, in J, EA 300 kN, E 19.567 (sweep CSV). Columns:

- bolt KE;
- what is left in the bow: limb and cam kinetic energy, limb potential above brace, string stretch, nock string KE;
- damping: the string damper plus rail friction while the bolt is in contact.

Every row also loses 0.1075 J at t = 0.

| bolt | bolt KE | bow KE | bow PE | stretch | left total | damping + friction |
|---|---|---|---|---|---|---|
| 154 gr | 17.003 | 0.950 | −0.044 | 1.403 | 2.309 | 0.148 |
| 200 gr | 17.759 | 0.940 | −0.026 | 0.646 | 1.560 | 0.140 |
| 250 gr | 18.233 | 0.842 | −0.010 | 0.245 | 1.077 | 0.149 |
| 300 gr | 18.509 | 0.721 | 0.004 | 0.058 | 0.784 | 0.167 |
| 350 gr | 18.679 | 0.130 | 0.463 | −0.002 | 0.591 | 0.184 |
| 400 gr | 18.795 | 0.087 | 0.395 | −0.002 | 0.481 | 0.178 |
| dry fire | – | 11.465 | −0.074 | 2.701 | 18.857 (incl. 4.764 nock KE) | 0.604 |

Each row's sum plus 0.1075 J equals E, to within the energy residual (section 7). From 350 gr up, the bolt leaves before brace (bow PE > 0).

## 6. Bolt mass

Gabriel (2026-12-01): 154, 250 and about 400 gr side by side. BAL-08 designs the bolts.

| | 154 gr | 250 gr | 400 gr |
|---|---|---|---|
| bolt energy J | 17.00 | 18.23 | 18.80 |
| speed m/s | 58.4 | 47.4 | 38.1 |
| Tp run N/half | 1120 | 706 | 440 |
| axle run N | 2460 | 1549 | 967 |
| left in the bow J | 2.31 | 1.08 | 0.48 |

**Recommendation: at least 250 gr.**

- From 154 to 250 gr the bolt gains 1.23 J (+7 %) and every after-shot load falls by 37 %.
- 400 gr gains another 0.56 J and brings the string down to 1.7× static. It is the better choice for the bow if a trajectory at 38 m/s is acceptable (external flight is out of scope).
- 154 gr is the worst case for the string, cams and clamp screws short of a dry fire.

**Heavy-bolt limit.** On the nut path (string taut at release), efficiency goes to 1 as the bolt mass grows: 0.9966 / 0.9989 / 0.9997 at 3000 / 10000 / 30000 gr, lossless. On the nock 1.25 path it does not. The string snaps taut after 0.91 ms of slack and rings. At 3000 gr the damper takes 0.475 J (0.081 J on the nut path), on top of the 0.1075 J lost at release, so efficiency stays at 0.968. A nock as wide as the nut would recover about 2 % at heavy bolts and nothing at 154 gr (58.337 against 58.375 m/s). Decision BAL 2026-12-01 records this and moves the 0.98 heavy-bolt test onto the taut-release path; the threshold is unchanged.

## 7. Conservation and time step

The energy residual is kinetic + potential + losses at every recorded instant, minus the start energy. Stated tolerance: 0.1 % of E (19.6 mJ). The plugin check `shot_dynamics_energy_conserved` FAILs above it.

- Nominal runs: at most 0.12 mJ with a bolt, 0.97 mJ in dry fire.
- Whole sweep: at most 5.1 mJ (dry fire, EA 150 kN).
- The exit partition sums to E within the same residual (test `test_energy_conserved_154_and_dry_fire`, 2 mJ).

Fixed this session:

- The slope of the nock string mass had been set to zero over the first family interval (0 to 2.28 mm) while the mass table still varied there. That gave 0.11 mg × ½ × (150 m/s)² = 1.2 mJ of dry-fire residual. The slope is now taken from the tabulated mass; dry fire went from 2.2 to 1.0 mJ.
- The β table now has a node exactly at brace, so the kink of k and Tp there is not smeared over a cell.

Time step 1 / 0.5 / 0.25 µs (study section 4):

| | v m/s | Tp run N | axle N | residual mJ |
|---|---|---|---|---|
| 154 gr | 58.375 ×3 | 1120 ×3 | 2460 ×3 | 0.09 / 0.12 / 0.12 |
| 250 gr | 47.446 ×3 | 706 ×3 | 1549 ×3 | 0.08 ×3 |
| 400 gr | 38.082 ×3 | 440 ×3 | 967 ×3 | 0.06 / 0.04 / 0.04 |
| dry fire | 149.794 / 149.801 / 149.801 | 1586 / 1598 / 1605 | 3482 / 3510 / 3523 | 9.9 / 1.0 / 2.2 |

The bolt cases do not change in value. The dry-fire peak is sampled at the brace crossing, where the run stops. It moves 0.4 % from 0.5 to 0.25 µs because the last step lands at a different point of a steep rise: quote it as 1600 N ± 0.5 %. The dry-fire residual of 1–2 mJ at 0.25–0.5 µs builds up at the bow's brace crossing, where the referred bow mass changes fast (μ 63.0 → 62.4 g over 0.05 mm of β).

## 8. Sensitivities

Study section 5. Bolt KE in J at 154 / 250 / 400 gr; nominal 17.003 / 18.233 / 18.795.

| change | 154 gr | 250 gr | 400 gr |
|---|---|---|---|
| rail μ 0 / 0.4 | 17.005 / 17.000 | 18.238 / 18.229 | 18.808 / 18.782 |
| ζ 0.02 / 0.2 | 16.996 / 17.092 | 18.221 / 18.225 | 18.895 / 18.775 |
| limb hysteresis 0.02 / 0.05 | 16.689 / 16.217 | 17.882 / 17.352 | 18.420 / 17.857 |
| tip +5 g per side (63.06 → 68.06 g) | 16.856 | 18.160 | 18.768 |
| EA 75 / 150 / 600 kN | 14.011 / 15.723 / 17.836 | 16.149 / 17.452 / 18.624 | 17.657 / 18.442 / 18.954 |

EA and limb hysteresis are the two inputs that matter; rail friction and damping do not. ζ 0.02 at 400 gr shows ringing from the release: Tp peaks at 458 N at 26 mm of draw, before exit.

**Tip mass.** Every run uses BAL-01's tip assembly, 63.06 g per side: the CAD's limb clamp hardware for a **25 mm** limb. The frozen preset has 20 mm limbs. A 20 mm build needs a LimbClampSpacer 5 mm deeper (SUP 06:55, `limb_tip_clamp` of `2026-12-01_asbuilt_2.json`), and that spacer's mass is not in the CAD. The +5 g per side row brackets it: −0.15 J at 154 gr (−0.9 %) and Tp run +4.5 % (1170 N).

## 9. What one chronograph reading calibrates

- At 154 gr, bolt speed is mostly EA: 52.99 / 56.14 / 58.38 / 59.79 / 60.55 m/s at 75 / 150 / 300 / 600 / 1200 kN. 2 % limb hysteresis costs 0.54 m/s.
- At 400 gr, EA hardly matters above 150 kN (37.72 / 38.08 / 38.24 m/s at 150 / 300 / 600 kN) and hysteresis dominates (−0.38 m/s for 2 %).
- Limb E moves both readings through the stored energy.

So the order is:

1. A draw-force reading at the latch (spring scale on the nut; 506.6 N simulated) pins limb E first.
2. One chronograph reading at 154 gr then calibrates EA: +2.2 m/s from 150 to 300 kN, +1.4 m/s from 300 to 600 kN.
3. A second reading at 400 gr calibrates limb hysteresis.

One reading alone cannot separate EA from hysteresis. Measured values enter through calibration (section 11).

## 10. Recoil and crossbow mass

Free recoil of the whole crossbow (bolt momentum / crossbow mass): 0.310 / 0.409 / 0.525 m/s at 154 / 250 / 400 gr. Free recoil energy: 0.090 / 0.157 / 0.259 J.

Crossbow mass **1880.79 g, assumed** (CAD volume × database density). Export 2026-11-30_v1 gives 1889.32 g, but that counts the stray part A. Riser-1/TopCylLimbRetainer-2 (8.535 g, a duplicate confirmed by audit CAD-09.1; SUP 05:00). With 1889.32 g the recoil would be 0.45 % lower. The stray part is not in BAL-01's moving masses.

## 11. Plugin and interfaces

- **Plugin** `shot_dynamics` (requires `draw_force`, `latch_contact`, `shot_energy`). Latched x comes from latch_contact's first trigger_pull frame; E from `shot_energy.E_shot_J`. Rows: 154 / 250 / 400 gr and a dry fire, at EA 300 kN.
- **Checks**: `shot_dynamics_energy_conserved` (≤ 0.1 % of E: PASS, else FAIL); `shot_dynamics_vs_energy_balance` (≤ 5 %: PASS, else WARN, because a disagreement is a finding, not a failure of either model).
- **Calibration**: `calibration_namespace = "shot_energy"`. `run(..., calibration=items)` passes the items to BAL-01's `load_mass_model(overrides=items)` before the solve. An unknown item name or a negative mass raises `ValueError` (test `test_plugin_runs_and_refuses_unknown_calibration_item`). `calibration_applied` lists the items used.
- **Timeline** for the cycle contract (CORE-04 §8): `timeline`, 50 µs samples of the 250 gr shot, physical time `time_s` from sear release. Each sample has the nock position (frame B), bolt x, contact, Tp, Ts, axle force and position, cam φ, tip angle, β, and one limb's plan-view shape. Request CORE-1796129490 asks CORE for the adapter and the launch segment. Tp is 0 for the first 0.91 ms (slack string): that is the model, not a missing value.
- **Engine cost**: about 14 s per run of the frozen preset on Winder (wrap table about 5 s, then four shots).
