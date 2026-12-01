# PX2 launch: energy-balance model (BAL-02)

Date 2026-12-01. Lane BAL. Preset `frozen_2026_11_29` (20 × 5 mm limbs, E 35 GPa assumed), CAD export `2026-11-30_v1` masses through BAL-01.

- Code: `px2_twin/sims/shot_energy/energy.py` (model), `sim.py` (plugin `shot_energy`, requires `draw_force`), `study.py` (every table below), `test_sim.py`.
- Regenerate: `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29 docs/ballistics/shot_energy_frozen_2026_11_29.csv --convergence`. Printed output as committed: `shot_energy_study_frozen_2026_11_29.txt`; bolt sweep: `shot_energy_frozen_2026_11_29.csv`.

**Provenance.** No measurement exists. Every result below is `simulated`: draw_force (limb E assumed) and BAL-01 kinematics, on assumed masses (CAD volume × database density), an assumed string stiffness EA and an assumed order-one decoupling constant κ. The STR-09 energies quoted are an auditor's scratch runs, not audited. Nothing here is validated.

**Status of the energy input: waiting for STR-09** (in rework), STR-11 and TRIG-14. Section 2 gives the results for the range.

## 1. Model

Draw s (mm, 0 at brace, + rearward), limb energy U(s) from draw_force, bow mass referred to the nock m(s) from BAL-01 (`virtual_mass`, both sides), bolt m_b.

1. **Energy for the shot.** E = U(s_L) − U(brace), s_L the latched string position: the string sits on the nut there, not at full draw (SUP 00:45, CORE-04).
2. **Rigid-string path.** Strings and cables inextensible, limbs in their static shapes: ½ (m_b + m(s)) v² = U(s_L) − U(s). The nock speed rises all the way to brace (tested), so the bolt leaves at brace and the bow keeps only the string's share m_0 = m(2.1 mm) = 0.485 g: efficiency = m_b / (m_b + m_0). **This is an upper bound, not a result** (95.4 % at 154 gr). It is the BAL-01 §5 figure, now with a generator.
3. **String compliance (the result).** The bolt is pushed by H_dyn = m_b a(s), a = −½ d(v²)/ds. The string and cables carry H_dyn × (Tp/H, Ts/H), the static tension ratios of draw_force, and store E_s = ½ C H_dyn², with C = [2 (Tp/H)² Lp + 2 (Ts/H)² Ls] / EA (limbs held, cam free, both halves; Lp 186.5, Ls 165.0 mm). Near brace Tp/H → ∞ (H → 0, Tp → 18.7 N preload), so the rigid path asks the string to store more energy than the bow is handing back. Decoupling point s_d: first point of the return phase (H_dyn > H static: the bow is giving its kinetic energy back) where E_s ≥ κ · KE_bow, linear between solved points. From s_d the bow keeps L = ½ [m(s_d) − m_0] v(s_d)² and the rest reaches the nock: ½ (m_b + m_0) v_f² = E − L.
   - EA and κ enter only as the product κ·EA (tested). Nominal 300 kN (EA 300 kN, κ 1). Band 75 to 1200 kN (EA 150–600 kN × κ 0.5–2).
   - EA, assumed: 5 g/m of Dyneema at 0.975 g/cm³ is 5.13 mm² of fibre; fibre modulus about 110 GPa; a cord keeps 30–100 % of it. The final string material is not chosen.
4. **Balance.** E = KE_bolt + KE_string at exit (½ m_0 v_f²) + KE kept by the bow (L, split by BAL-01 term). It closes to < 1e-9 J by construction; that is bookkeeping, not physics.

**Limiting cases (tests):** massless bow → 100.0000 % and v = √(2E/m_b) at 154 and 400 gr; zero bolt → v = dry-fire nock speed √(2E/m_0) = 283.4 m/s, continuous (1e-4 g: 283.40). Rigid string = m_b/(m_b+m_0) exactly; any finite coupling ≤ rigid; efficiency monotonic in bolt mass and in κ·EA.

**What the model leaves out** (all lower the real efficiency): limb shapes other than the static elastica (limb modes; BAL-03), hysteresis in the glass limbs, friction (cam axle, string on the nock and rail), string transverse vibration, air. The decoupling rule is an order-one estimate of what a compliant string can return, not a dynamic solution. **Read every efficiency here as an upper estimate.** Commercial pistol crossbows run about 60–75 %.

## 2. Energy for the shot

| case | E above brace, J | source |
|---|---|---|
| latched x −183.126, nut bend y 5.352 (draw_force hook pin) | **19.497** | simulated here; = CORE-04 (19.78 − 0.285); = STR-09 as first submitted (19.497) |
| today's CAD nut, face y 3.4 | **18.766** (lowest) | AUD scratch for STR-09.1, not audited; draw_force cannot place a different bend at the latch only (changing `hook_pin_y_B` moves the brace too: 19.566 J), so taken as an input |
| nut pivot z 16.0, first geometry, latched x −182.058 | 18.956 | AUD scratch; reproduced here from draw_force at x −182.058: 18.9563 J |
| full draw x −183.643 (comparison only, not the shot) | 19.762 | simulated here |

A lower energy at the latch is applied as a start point moved along the draw curve to the draw where U − U_brace equals it (dU/ds ≈ 0.51 J/mm there). Efficiency barely moves with E (±0.1 pt); bolt energy scales with it.

Bolt energy J / efficiency, nominal coupling:

| E case | 154 gr | 200 | 250 | 300 | 350 | 400 |
|---|---|---|---|---|---|---|
| 19.497 (highest) | 18.15 / 0.931 | 18.62 / 0.955 | 18.93 / 0.971 | 19.02 / 0.976 | 19.09 / 0.979 | 19.14 / 0.982 |
| 18.956 | 17.67 / 0.932 | 18.12 / 0.956 | 18.40 / 0.971 | 18.49 / 0.976 | 18.56 / 0.979 | 18.61 / 0.982 |
| 18.766 (lowest) | 17.50 / 0.932 | 17.94 / 0.956 | 18.22 / 0.971 | 18.31 / 0.976 | 18.37 / 0.979 | 18.42 / 0.982 |
| full draw 19.762 (not the shot) | 18.38 / 0.930 | 18.87 / 0.955 | 19.19 / 0.971 | 19.28 / 0.976 | 19.35 / 0.979 | 19.40 / 0.982 |

## 3. Bolt speed and efficiency against bolt mass

E 19.497 J, nominal coupling (κ·EA 300 kN), simulated:

| bolt gr | g | v m/s | fps | KE bolt J | eff | KE string at exit J | KE kept by bow J | s_d mm | launch time ms | rigid bound eff |
|---|---|---|---|---|---|---|---|---|---|---|
| 154 | 9.979 | 60.3 | 198 | 18.15 | 0.931 | 0.88 | 0.47 | 8.1 | 8.03 | 0.954 |
| 200 | 12.960 | 53.6 | 176 | 18.62 | 0.955 | 0.70 | 0.18 | 6.0 | 8.27 | 0.964 |
| 250 | 16.200 | 48.3 | 159 | 18.93 | 0.971 | 0.57 | 0.00 | brace | 8.55 | 0.971 |
| 300 | 19.440 | 44.2 | 145 | 19.02 | 0.976 | 0.47 | 0.00 | brace | 8.76 | 0.976 |
| 350 | 22.680 | 41.0 | 135 | 19.09 | 0.979 | 0.41 | 0.00 | brace | 8.95 | 0.979 |
| 400 | 25.920 | 38.4 | 126 | 19.14 | 0.982 | 0.36 | 0.00 | brace | 9.14 | 0.982 |

Launch time: release to s_d along the rigid path (to brace where there is no decoupling).

Efficiency over the coupling band (the main uncertainty of this model):

| κ·EA kN | 154 gr | 200 | 250 | 300 | 350 | 400 |
|---|---|---|---|---|---|---|
| 75 | 0.809 | 0.859 | 0.893 | 0.918 | 0.935 | 0.949 |
| 150 | 0.881 | 0.916 | 0.939 | 0.958 | 0.968 | 0.974 |
| 300 (nominal) | 0.931 | 0.955 | 0.971 | 0.976 | 0.979 | 0.982 |
| 600 and stiffer | 0.954 | 0.964 | 0.971 | 0.976 | 0.979 | 0.982 |
| rigid (bound) | 0.954 | 0.964 | 0.971 | 0.976 | 0.979 | 0.982 |

**Where the energy goes** (154 gr, nominal): bolt 18.15 J, string moving with the nock at exit 0.88 J (the largest single loss; it is the primary string's share m_0 = 0.485 g), bow kinetic energy at decoupling 0.47 J: tip rest 0.23, cam 0.13, limb tip straight 0.08, free limbs 0.03, strings ≈ 0. At the low end of the band (75 kN) the bow keeps 2.95 J at 154 gr (decoupling at 20.3 mm). Everything the bow and string keep is absorbed after the shot by the limbs, cams, string and stops: 1.35 J per shot at 154 gr against 0.57 J at 250 gr (nominal), and the whole 19.5 J in a dry fire.

**Dynamic string tension (flag for BAL-03/04, an estimate of this model only).** On the rigid path the primary string carries H_dyn × Tp/H. At 154 gr it reaches about **915 N per string half at s ≈ 8–9 mm** (737 N at 200 gr, ≈ 610 N at 250 gr), against 264 N static at full draw. The rise comes from the vanishing cam ratio near brace (Tp/H ≈ 7 at 8 mm). Its value depends on the decoupling rule, so it is a pointer, not a load case; BAL-03 has to compute it.

### Bolt mass: recommendation

**250 gr (16.2 g), provisional until BAL-03.** In this model 250 gr is where the curve flattens: 154 → 250 gr gains +0.78 J at the bolt (+4.3 %) and halves what the bow must absorb after the shot (1.35 → 0.57 J); 250 → 400 gr gains only +0.21 J while speed falls 48.3 → 38.4 m/s. Over the coupling band the gain from 154 to 250 gr is +0.8 to +1.6 J. If BAL-03 shows larger losses than this model (likely, section 1), heavier bolts gain more and 300 gr becomes the better pick: at κ·EA 75 kN, 250 → 300 gr still adds +0.48 J. The aim of about 27 J at the bolt (North Star §3) cannot be reached at any bolt mass: the shot has at most 19.5 J; that is the draw curve's business (STR), not efficiency.

## 4. Efficiency and bolt energy against tip mass (SUP 02:25)

Masses are BAL-01's as merged (tip assembly 63.06 g per side, of which 19.74 g steel: pin 5.43, M4 set 12.43, M3 1.89; all `assumed`). What-ifs, labelled `assumed`, no part redesigned: steel hardware at the density of aluminium (2.70) or titanium (4.43) with the same volumes (tip rest mass, CoM and inertia recomputed part by part from the CAD-01 export), and the whole tip assembly −10 / −20 / −30 % (cam and rest scaled, CoMs and radii of gyration kept). Simulated on assumed masses.

Bolt energy J (efficiency) at nominal coupling, [rigid bound efficiency]:

| case | tip g/side | removed g/side | 154 gr | 200 gr | 250 gr | 400 gr |
|---|---|---|---|---|---|---|
| CAD-01 as drawn | 63.06 | 0 | 18.15 (0.931) [0.954] | 18.62 (0.955) [0.964] | 18.93 (0.971) | 19.14 (0.982) |
| steel → aluminium density | 50.24 | 12.82 | 18.44 (0.946) [0.954] | 18.80 (0.964) | 18.93 (0.971) | 19.14 (0.982) |
| steel → titanium density | 54.68 | 8.39 | 18.33 (0.940) [0.954] | 18.80 (0.964) | 18.93 (0.971) | 19.14 (0.982) |
| tip −10 % | 56.75 | 6.31 | 18.29 (0.938) [0.954] | 18.79 (0.964) | 18.93 (0.971) | 19.14 (0.982) |
| tip −20 % | 50.45 | 12.61 | 18.46 (0.947) [0.954] | 18.80 (0.964) | 18.93 (0.971) | 19.14 (0.982) |
| tip −30 % | 44.14 | 18.92 | 18.60 (0.954) [0.954] | 18.80 (0.964) | 18.93 (0.971) | 19.14 (0.982) |

(300 and 350 gr in the study output; they do not change with tip mass at nominal coupling.)

**J at the bolt per gram removed per side** (154 gr / 250 gr / 400 gr), by coupling:

| case | κ·EA 75 kN | 150 kN | 300 kN (nominal) |
|---|---|---|---|
| steel → aluminium density | 0.045 / 0.030 / 0.016 | 0.032 / 0.024 / 0.012 | 0.023 / 0 / 0 |
| steel → titanium density | 0.047 / 0.032 / 0.016 | 0.032 / 0.027 / 0.010 | 0.022 / 0 / 0 |
| tip −10 % | 0.051 / 0.036 / 0.018 | 0.034 / 0.032 / 0.012 | 0.023 / 0 / 0 |
| tip −20 % | 0.050 / 0.033 / 0.018 | 0.035 / 0.027 / 0.012 | 0.025 / 0 / 0 |
| tip −30 % | 0.049 / 0.037 / 0.017 | 0.035 / 0.023 / 0.008 | 0.024 / 0 / 0 |

What it says: **about 0.02–0.05 J per gram per side at 154 gr, nothing to 0.04 J at 250 gr.** Titanium hardware (−8.4 g per side) is worth +0.2 to +0.4 J at 154 gr, aluminium hardware (−12.8 g) +0.3 to +0.6 J. A zero means the bolt already leaves at brace at that coupling, so the tips' energy is returned in full and removing mass changes nothing in this model. With the 250 gr bolt recommended above, lightening the tip buys almost nothing here; it buys more if BAL-03 finds lower coupling. In this model the cheaper lever is the bolt mass: going 154 → 250 gr is worth +0.78 J, more than taking 30 % off the tip at 154 gr (+0.45 J). The per-gram values of the steel swaps and of the uniform scaling agree within 0.006 J/g: where the mass comes off the tip barely matters, because all of it moves at almost the axle's speed.

## 5. Convergence

draw_force step halved twice, elastica steps doubled twice (BAL-01 virtual mass window kept at ±2 mm):

| step mm / elastica steps | E J | 154 gr v m/s | eff | s_d mm | time ms | 400 gr v m/s | eff | rigid 154 gr v |
|---|---|---|---|---|---|---|---|---|
| 0.5 / 60 | 19.4966 | 60.307 | 0.9307 | 8.13 | 8.031 | 38.428 | 0.9816 | 61.043 |
| 0.25 / 120 | 19.4966 | 60.297 | 0.9304 | 8.19 | 8.030 | 38.429 | 0.9817 | 61.046 |
| 0.125 / 240 | 19.4965 | 60.299 | 0.9305 | 8.19 | 8.030 | 38.429 | 0.9817 | 61.048 |

Bolt speed changes by 0.02 %, efficiency by 0.03 pt, in both directions. The first version of the launch-time integral interpolated v² against √(s_L − s) and drifted 7.84 → 7.94 ms as the step shrank; it now interpolates v (v ∝ √(s_L − s) at release), and the time holds to 0.01 ms.

## 6. What one chronograph reading calibrates

One speed v at a known bolt mass, with the draw curve trusted, gives the bow's effective mass at exit m_v = 2E/v² − m_b. This model predicts m_v = 0.74 g at 154 gr (rigid: 0.49 g; κ·EA 75 kN: 2.35 g). A measured m_v inside that band calibrates κ·EA. A larger one (a measured 70 % at 154 gr means m_v ≈ 4.3 g) says the losses are outside this model (limb modes, hysteresis, friction), and BAL-03 is the model to trust. One static measurement goes with it: the hook force at the latch (a spring scale), which calibrates the limb E and so E itself. Without it, a chronograph reading confuses a weaker limb with a lossy shot.

## 7. Open points

- STR-09 (latched energy and nut-face bend), STR-11, TRIG-14: until they pass audit, results are given at 19.497, 18.956 and 18.766 J.
- The model is plan-view and quasi-static like draw_force. The string at the nock is modelled on draw_force's hook pin (y 5.352) through the whole shot; in reality it bears on the nut until release and on the bolt nock after.
- The rule E_s ≥ κ KE_bow is an order-one estimate. BAL-03 replaces it with a dynamic solution; BAL-03 must agree with section 3 within 5 % on bolt speed or explain the difference term by term (BAL-03 acceptance).
- The 18.766 J case cannot be reproduced with draw_force today (section 2).
