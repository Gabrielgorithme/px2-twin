# PX2 launch: energy-balance model (BAL-02)

Date 2026-12-01, reworked after audit BAL-02.1. Lane BAL. Preset `frozen_2026_11_29` (20 × 5 mm limbs, E 35 GPa assumed), CAD export `2026-11-30_v1` masses through BAL-01.

- Code: `px2_twin/sims/shot_energy/energy.py` (balance), `elastic.py` (elastic-string fields, the closure `bow_response`, the reference solution `reference_2dof`), `sim.py` (plugin `shot_energy`, requires `draw_force` and `latch_contact`), `study.py` (every table below), `test_sim.py`.
- Regenerate: `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29 docs/ballistics/shot_energy_frozen_2026_11_29.csv --convergence` (about 90 s). Printed output as committed: `shot_energy_study_frozen_2026_11_29.txt`; bolt sweep: `shot_energy_frozen_2026_11_29.csv`. The first submission's files are in `_archive/` (`*.audit1.*`).

**Provenance.** No measurement exists. Every result below is `simulated`: draw_force (limb E assumed) and BAL-01 kinematics, on assumed masses (CAD volume × database density), an assumed string stiffness EA and an assumed string damping ratio ζ. The STR-09 energies quoted are an auditor's scratch runs, not audited. Nothing here is validated.

**Status of the energy input: waiting for STR-09** (in rework), STR-11 and TRIG-14. Section 2 gives the results for the range.

**What changed since the first submission** (audit BAL-02.1): the decoupling rule with its constant κ is gone. It returned the rigid-string bound for every bolt from 250 gr up. The balance is now closed by the response of the bow on an elastic string, and that closure is shown beside a direct solution of the same elastic system (section 3). Efficiency at 154 gr went from 0.931 to 0.846, at 250 gr from 0.971 to 0.928.

## 1. Model

Draw s (mm, 0 at brace, + rearward), limb energy U(s) from draw_force, bow mass referred to the nock m(s) from BAL-01 (`virtual_mass`, both sides), bolt m_b.

1. **Energy for the shot.** E = U(s_L) − U(brace), s_L the latched string position: the string sits on the nut there, not at full draw (SUP 00:45, CORE-04). In the plugin s_L is `latch_contact`'s latched string x for the preset in hand.
2. **Rigid-string path.** Strings and cables inextensible, limbs in their static shapes: ½ (m_b + m(s)) v² = U(s_L) − U(s). The nock speed rises all the way to brace (tested), so the bolt leaves at brace and the bow keeps only the string's share m_0 = m(2.1 mm) = 0.485 g: efficiency = m_b / (m_b + m_0). **This is an upper bound, not a result** (95.4 % at 154 gr).
3. **What the bow keeps (the closure).** The bow's mass referred to the nock falls from 160.6 g at the latch to 0.5 g at brace, so the tips and cams are fastest mid-stroke and the string has to stop them in the last 20 mm. On the rigid path that takes 981 N per string half at 154 gr (627 N at 250 gr, 408 N at 400 gr) against 262 N static at the latch. An elastic string gives that tension only by stretching, and the stretch is a mass on a spring:
   - string paid out per half β, string asked for by the nock G(s) = ∫ σ ds, σ = H / (2 Tp) the sine of the string angle at the nock (σ → 0 at brace: σ ≈ s / 121 mm);
   - bow mass on the string μ = (m − m_string) / σ²: 62 g at brace, 165 g at the latch (finite although m and σ both vanish at brace);
   - each string half a spring k = EA / (Lp + (Ts/Tp)² Ls) = EA / 481.9 mm (primary half in series with the cable through the cam ratio at brace): 623 N/mm at EA 300 kN. The bow rings on it with a period of 1.40 ms at brace; the stop lasts about 0.3 ms. The string cannot stop the bow in time;
   - stretch δ: δ̈ + (2c/μ_r) δ̇ + (2k/μ_r)(δ − δ_qs) = 0, with δ_qs = (T_rigid − Tp)/k the stretch the rigid path asks for, μ_r the bow against the bolt-and-nock referred to the string, c = ζ √(2kμ). Integrated along the rigid path from release (fixed-step RK4, 2 µs).
   - At brace the bow holds ½ μ δ̇² (kinetic) and k δ² (string stretch, less the extra limb relaxation), and the damper has taken D. **Balance: ½ (m_b + m_0) v_f² = E − ½ μ δ̇² − k δ² − D.**
   - EA, assumed: 5 g/m of Dyneema at 0.975 g/cm³ is 5.13 mm² of fibre; fibre modulus about 110 GPa; a cord keeps 30–100 % of it. Nominal 300 kN, band 150–600 kN. The final string material is not chosen.
   - ζ, assumed: 0.05, band 0–0.2. It matters little from 0.02 up (section 3). At exactly 0 the ringing started by the release is still there at brace and adds to or subtracts from the stop, so the answer jumps about with bolt mass; any damping removes it.
4. **The closure is first order**: the nock keeps the rigid path while the stretch develops, and the string is not allowed to go slack. Section 3 gives its error against a direct solution of the same elastic system.

**Limiting cases (tests):** massless bow → 100.0000 % and v = √(2E/m_b) at 154 and 400 gr with the elastic string; on the rigid path zero bolt → v = dry-fire nock speed √(2E/m_0) = 283.4 m/s, continuous (1e-4 g: 283.40); rigid string = m_b/(m_b+m_0) exactly; a stiff string tends to that bound (EA 3000 / 30 000 / 300 000 kN: 0.9455 / 0.9529 / 0.9535 against 0.9536); efficiency rises with bolt mass and with EA, and falls with string mass.

**What the model leaves out** (all lower the real efficiency): limb shapes other than the static elastica (limb modes; BAL-03), hysteresis in the glass limbs, friction (cam axle, string on the nock and rail), string transverse vibration, air, the third direction. **Read every efficiency here as an upper estimate.** Commercial pistol crossbows run about 60–75 %.

## 2. Energy for the shot

| case | E above brace, J | source |
|---|---|---|
| latched x −183.126, nut bend y 5.352 (draw_force hook pin) | **19.497** | simulated here; = CORE-04 (19.78 − 0.285); = STR-09 as first submitted (19.497) |
| today's CAD nut, face y 3.4 | **18.766** (lowest) | AUD scratch for STR-09.1, not audited; draw_force cannot place a different bend at the latch only (changing `hook_pin_y_B` moves the brace too: 19.566 J), so taken as an input |
| nut pivot z 16.0, first geometry, latched x −182.058 | 18.956 | AUD scratch; reproduced here from draw_force at x −182.058: 18.9563 J |
| full draw x −183.643 (comparison only, not the shot) | 19.762 | simulated here |

A lower energy at the latch is applied as a start point moved along the draw curve to the draw where U − U_brace equals it (dU/ds ≈ 0.51 J/mm there). Efficiency barely moves with E (±0.3 pt); bolt energy scales with it.

Bolt energy J / efficiency, nominal string (EA 300 kN, ζ 0.05), simulated, E assumed:

| E case | 154 gr | 200 | 250 | 300 | 350 | 400 |
|---|---|---|---|---|---|---|
| 19.497 (highest) | 16.48 / 0.846 | 17.49 / 0.897 | 18.10 / 0.928 | 18.45 / 0.946 | 18.67 / 0.957 | 18.81 / 0.965 |
| 18.956 | 16.08 / 0.848 | 17.05 / 0.899 | 17.62 / 0.930 | 17.95 / 0.947 | 18.16 / 0.958 | 18.30 / 0.965 |
| 18.766 (lowest) | 15.94 / 0.849 | 16.89 / 0.900 | 17.45 / 0.930 | 17.78 / 0.947 | 17.98 / 0.958 | 18.11 / 0.965 |
| full draw 19.762 (not the shot) | 16.68 / 0.844 | 17.71 / 0.896 | 18.33 / 0.928 | 18.69 / 0.946 | 18.91 / 0.957 | 19.06 / 0.964 |

In the plugin the latched x is an input (`latch_contact`, first `trigger_pull` frame). On Winder that gives x −183.135 for `frozen_2026_11_29` and −182.073 for `frozen_cad_nut_z16` (the auditor on MSI: −183.124 and −182.058); the plugin no longer gives every preset the frozen preset's constant. The nut-face bend enters only as an energy (`launch(..., e_shot_j=...)`) until STR-09 gives draw_force a bend at the latch.

**Sensitivity to the assumed limb E** (latched x kept; E_shot scales with E):

| limb E GPa | E_shot J | 154 gr J / eff | 250 gr | 400 gr |
|---|---|---|---|---|
| 30 | 16.711 | 14.39 / 0.861 | 15.63 / 0.935 | 16.17 / 0.967 |
| 35 (preset) | 19.497 | 16.48 / 0.846 | 18.10 / 0.928 | 18.81 / 0.965 |
| 40 | 22.282 | 18.50 / 0.830 | 20.52 / 0.921 | 21.43 / 0.962 |

Bolt energy moves by −13 to −14 % / +12 to +14 % for E 30 / 40 GPa: the limb E is the largest uncertainty on bolt energy, larger than everything in section 3. A stiffer limb is slightly less efficient on the same string (the shot is faster).

## 3. Bolt speed and efficiency against bolt mass

E 19.497 J, nominal string (EA 300 kN, ζ 0.05), simulated on assumed masses, EA, ζ, E:

| bolt gr | g | v m/s | fps | KE bolt J | eff | string moving at exit J | bow kinetic J | string stretch J | string damping J | peak Tp N per half | time to brace ms | rigid bound eff (not a result) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 154 | 9.979 | 57.5 | 189 | 16.48 | 0.846 | 0.80 | 0.08 | 1.96 | 0.17 | 1147 | 8.13 | 0.954 |
| 200 | 12.960 | 52.0 | 170 | 17.49 | 0.897 | 0.66 | 0.01 | 1.21 | 0.13 | 897 | 8.34 | 0.964 |
| 250 | 16.200 | 47.3 | 155 | 18.10 | 0.928 | 0.54 | 0.00 | 0.75 | 0.11 | 704 | 8.55 | 0.971 |
| 300 | 19.440 | 43.6 | 143 | 18.45 | 0.946 | 0.46 | 0.00 | 0.49 | 0.10 | 574 | 8.76 | 0.976 |
| 350 | 22.680 | 40.6 | 133 | 18.67 | 0.957 | 0.40 | 0.00 | 0.34 | 0.09 | 486 | 8.95 | 0.979 |
| 400 | 25.920 | 38.1 | 125 | 18.81 | 0.965 | 0.35 | 0.00 | 0.25 | 0.09 | 423 | 9.14 | 0.982 |

No row sits on the bound (tested: every bolt at least 1 point below it).

**Where the energy goes** (154 gr): bolt 16.48 J; string stretched at brace 1.96 J (the largest loss: the string is at 1147 N per half when the bolt leaves, and that energy then throws the tips back and forth); string moving with the nock 0.80 J; string damping 0.17 J; bow kinetic 0.08 J. What stays in the bow and strings after the shot is 2.84 J at 154 gr, 1.29 J at 250 gr, 0.60 J at 400 gr, and the whole 19.5 J in a dry fire.

**String stiffness** (ζ 0.05), efficiency:

| EA kN | 154 gr | 200 | 250 | 300 | 350 | 400 |
|---|---|---|---|---|---|---|
| 75 (outside the band) | 0.597 | 0.704 | 0.780 | 0.833 | 0.869 | 0.894 |
| 150 | 0.747 | 0.825 | 0.877 | 0.909 | 0.930 | 0.944 |
| 300 (nominal) | 0.846 | 0.897 | 0.928 | 0.946 | 0.957 | 0.965 |
| 600 | 0.903 | 0.934 | 0.952 | 0.962 | 0.969 | 0.974 |
| 1200 (outside the band) | 0.931 | 0.951 | 0.962 | 0.969 | 0.974 | 0.978 |
| rigid (bound, not a result) | 0.954 | 0.964 | 0.971 | 0.976 | 0.979 | 0.982 |

**String damping** (EA 300 kN), efficiency:

| ζ | 154 gr | 200 | 250 | 300 | 350 | 400 |
|---|---|---|---|---|---|---|
| 0 | 0.781 | 0.908 | 0.916 | 0.926 | 0.966 | 0.968 |
| 0.02 | 0.844 | 0.897 | 0.928 | 0.946 | 0.958 | 0.965 |
| 0.05 (nominal) | 0.846 | 0.897 | 0.928 | 0.946 | 0.957 | 0.965 |
| 0.1 | 0.848 | 0.898 | 0.928 | 0.946 | 0.957 | 0.964 |
| 0.2 | 0.854 | 0.900 | 0.928 | 0.945 | 0.956 | 0.964 |

The ζ = 0 row is uneven because of the release ringing (section 1); from 0.02 to 0.2 the result moves by at most 1 point.

**String linear density** (BAL-01 band, primary and cable together):

| g/m | m_0 g | 154 gr J / eff [rigid bound] | 250 gr | 400 gr |
|---|---|---|---|---|
| 4.0 | 0.394 | 16.60 / 0.851 [0.962] | 18.19 / 0.933 [0.976] | 18.87 / 0.968 [0.985] |
| 5.0 (nominal) | 0.485 | 16.48 / 0.846 [0.954] | 18.10 / 0.928 [0.971] | 18.81 / 0.965 [0.982] |
| 6.9 | 0.659 | 16.27 / 0.835 [0.938] | 17.93 / 0.920 [0.961] | 18.69 / 0.959 [0.975] |

A heavier string always costs bolt energy (tested at 4.0, 5.0, 6.0, 6.9 g/m, 154 and 200 gr).

### The closure against a direct solution of the same elastic system

`reference_2dof` integrates the idealised system of `elastic.py` directly: nock (carrying the bolt while the string pushes it) and bow, joined by the two string springs, instant release from rest at the latch, the string free to go slack, the bolt free to leave. It is the yardstick for the closure, not the BAL-02 result and not BAL-03 (no limb modes). Efficiency, closure / reference / difference in points:

| EA kN | ζ | 154 gr | 250 gr | 400 gr | reference energy drift, max |
|---|---|---|---|---|---|
| 75 | 0.05 | 0.597 / 0.703 / −10.6 | 0.780 / 0.821 / −4.1 | 0.894 / 0.920 / −2.6 | 11 mJ |
| 150 | 0.05 | 0.747 / 0.808 / −6.1 | 0.877 / 0.894 / −1.7 | 0.944 / 0.948 / −0.4 | 8 mJ |
| **300** | **0.05** | **0.846 / 0.870 / −2.5** | **0.928 / 0.935 / −0.7** | **0.965 / 0.967 / −0.2** | 5 mJ |
| 600 | 0.05 | 0.903 / 0.912 / −0.9 | 0.952 / 0.955 / −0.3 | 0.974 / 0.975 / −0.1 | 1 mJ |
| 1200 | 0.05 | 0.931 / 0.935 / −0.4 | 0.962 / 0.964 / −0.2 | 0.978 / 0.979 / −0.1 | 0.4 mJ |
| 5000 | 0.05 | 0.949 / 0.952 / −0.3 | 0.969 / 0.971 / −0.2 | 0.981 / 0.982 / −0.1 | 0.2 mJ |
| 300 | 0.2 | 0.854 / 0.874 / −2.1 | 0.928 / 0.935 / −0.6 | 0.964 / 0.966 / −0.2 | 2 mJ |
| 300 | 0 | 0.781 / 0.843 / −6.2 | 0.916 / 0.933 / −1.8 | 0.968 / 0.981 / −1.3 | 8 mJ |

- The closure follows the reference from the bound down, in bolt mass and in EA, and is **always below it**: being first order, it over-states the loss when the loss is large. Within the assumed EA band and with damping it is 0.1 to 2.5 points low, except the light bolt on the softest string (154 gr, 150 kN: 6 points). At 75 kN and at ζ = 0 it is not a good estimate for 154 gr.
- Bolt speed at nominal: closure 57.48 / 47.27 / 38.10 m/s, reference 58.32 / 47.44 / 38.13 m/s (−1.4 / −0.4 / −0.1 %).
- The reference agrees with the auditor's own two-degree-of-freedom check (audit BAL-02.1, ζ 0.2): EA 300 kN 0.870 / 0.934 / 0.966 there, 0.874 / 0.935 / 0.966 here; EA 600 kN 0.911 / 0.954 / 0.975 there, 0.912 / 0.955 / 0.975 here (ζ 0.05); EA 1200 kN 0.935 / 0.964 / 0.979 in both. Two codes written separately on the same masses.
- Reference time step 2 / 1 / 0.5 µs at 154 gr: v 58.316 m/s three times. Its energy drift (5 mJ of 19.5 J at nominal) does not shrink with the step, so it is not a time-integration error; the likely source is that G(s) and σ(s) are tabulated separately (not chased further).
- **The number to carry forward for this idealised elastic system is the band between the two: 0.85–0.87 at 154 gr, 0.93–0.935 at 250 gr, 0.965 at 400 gr (EA 300 kN).** BAL-03 has to explain any further loss by limb modes, hysteresis and friction.

**Dynamic string tension (pointer for BAL-03/04, not a load case).** Per primary half, EA 300 kN: closure 1147 / 704 / 423 N at 154 / 250 / 400 gr; reference 1019 / 653 / 408 N before the bolt leaves; static at the latch 262 N. At 154 gr the string sees about four times its static load on every shot, and a 250 gr bolt cuts that to 2.5 times. Reference dry fire: the nock crosses brace at 147 m/s after 7.4 ms and the string reaches **3237 N per half**, twelve times static. `simulated`, EA assumed; a stiffer string raises these peaks.

### Bolt mass: recommendation

**300 gr (19.4 g), provisional until BAL-03; 250 gr is the lightest worth considering.** There is no knee in the curve any more (the one in the first submission was the rule switching off). Each step buys less:

| step | Δ bolt energy, closure (EA 150 / 300 / 600 kN) | speed at 300 kN |
|---|---|---|
| 154 → 250 gr | +2.5 / +1.6 / +1.0 J | 57.5 → 47.3 m/s |
| 250 → 300 gr | +0.6 / +0.35 / +0.2 J | 47.3 → 43.6 m/s |
| 300 → 400 gr | +0.7 / +0.36 / +0.2 J | 43.6 → 38.1 m/s |

The case for going past 250 gr is the string and the bow, not the bolt energy: the energy left in the bow after the shot is 2.84 J at 154 gr, 1.29 J at 250 gr, 0.95 J at 300 gr, and the peak string tension falls 1147 → 704 → 574 N per half. After-shot loads are what break things (lane brief), every loss this model leaves out grows with speed, and 43.6 m/s (143 fps) at 18.4 J is still a pistol-class shot. 154 gr is ruled out on all three counts. If speed is wanted for its own sake, 250 gr costs 0.35 J and 130 N of string tension against 300 gr. The aim of about 27 J at the bolt (North Star §3) cannot be reached at any bolt mass: the shot has at most 19.5 J; that is the draw curve's business (STR), not efficiency.

## 4. Efficiency and bolt energy against tip mass (SUP 02:25)

Masses are BAL-01's as merged (tip assembly 63.06 g per side, of which 19.74 g steel: pin 5.43, M4 set 12.43, M3 1.89; all `assumed`). What-ifs, labelled `assumed`, no part redesigned: steel hardware at the density of aluminium (2.70) or titanium (4.43) with the same volumes (tip rest mass, CoM and inertia recomputed part by part from the CAD-01 export), and the whole tip assembly −10 / −20 / −30 % (cam and rest scaled, CoMs and radii of gyration kept). Simulated on assumed masses.

Bolt energy J (efficiency) at the nominal string; the rigid bound does not change with tip mass (0.954 / 0.964 / 0.971 / 0.982):

| case | tip g/side | removed g/side | 154 gr | 200 gr | 250 gr | 400 gr |
|---|---|---|---|---|---|---|
| CAD-01 as drawn | 63.06 | 0 | 16.48 (0.846) | 17.49 (0.897) | 18.10 (0.928) | 18.81 (0.965) |
| steel → aluminium density | 50.24 | 12.82 | 17.02 (0.873) | 17.84 (0.915) | 18.33 (0.940) | 18.89 (0.969) |
| steel → titanium density | 54.68 | 8.39 | 16.84 (0.864) | 17.73 (0.909) | 18.25 (0.936) | 18.86 (0.967) |
| tip −10 % | 56.75 | 6.31 | 16.78 (0.860) | 17.69 (0.907) | 18.23 (0.935) | 18.85 (0.967) |
| tip −20 % | 50.45 | 12.61 | 17.06 (0.875) | 17.87 (0.917) | 18.34 (0.941) | 18.89 (0.969) |
| tip −30 % | 44.14 | 18.92 | 17.32 (0.888) | 18.04 (0.925) | 18.45 (0.946) | 18.93 (0.971) |

(300 and 350 gr are in the study output.)

**J at the bolt per gram removed per side** (154 gr / 250 gr / 400 gr), by string stiffness:

| case | EA 150 kN | 300 kN (nominal) | 600 kN |
|---|---|---|---|
| steel → aluminium density | 0.067 / 0.036 / 0.015 | 0.041 / 0.018 / 0.006 | 0.022 / 0.008 / 0.003 |
| steel → titanium density | 0.067 / 0.037 / 0.015 | 0.042 / 0.018 / 0.006 | 0.022 / 0.008 / 0.003 |
| tip −10 % | 0.073 / 0.041 / 0.017 | 0.046 / 0.020 / 0.007 | 0.025 / 0.009 / 0.003 |
| tip −20 % | 0.073 / 0.040 / 0.016 | 0.045 / 0.019 / 0.007 | 0.024 / 0.008 / 0.003 |
| tip −30 % | 0.073 / 0.038 / 0.015 | 0.044 / 0.018 / 0.006 | 0.023 / 0.008 / 0.003 |
| reference solution, tip −20 %, 300 kN | | 0.032 / 0.016 / 0.006 | |

What it says, simulated on assumed masses: **about 0.03–0.045 J at the bolt per gram removed per side at 154 gr, 0.016–0.02 J/g at 250 gr, 0.006 J/g at 400 gr** (EA 300 kN; the lower figure is the reference solution, the higher the closure; twice that on a 150 kN string, half on a 600 kN one). Titanium-density hardware (−8.4 g per side) is worth +0.27 to +0.36 J at 154 gr and about +0.15 J at 250 gr; aluminium-density hardware (−12.8 g) +0.4 to +0.54 J at 154 gr and +0.2 J at 250 gr. With the 300 gr bolt recommended above the whole steel-to-titanium swap buys 0.1 J. The bolt mass is the bigger lever: 154 → 250 gr is worth +1.6 J, more than taking 30 % off the tip at 154 gr (+0.84 J). Where the mass comes off the tip barely matters (steel swaps and uniform scaling agree within 0.005 J/g): all of it moves at almost the axle's speed. A lighter tip also lowers the string peak and what the bow must absorb, which this table does not count.

## 5. Convergence

draw_force step halved twice, elastica steps doubled twice, closure time step halved twice together (BAL-01 virtual mass window kept at ±2 mm):

| step mm / elastica steps / dt µs | E J | 154 gr v m/s | eff | peak Tp N | time to brace ms | 400 gr v m/s | eff | rigid 154 gr v |
|---|---|---|---|---|---|---|---|---|
| 0.5 / 60 / 2 | 19.4966 | 57.479 | 0.8455 | 1147 | 8.130 | 38.096 | 0.9647 | 61.043 |
| 0.25 / 120 / 1 | 19.4966 | 57.483 | 0.8456 | 1148 | 8.126 | 38.097 | 0.9648 | 61.046 |
| 0.125 / 240 / 0.5 | 19.4965 | 57.484 | 0.8457 | 1148 | 8.126 | 38.097 | 0.9648 | 61.048 |

Bolt speed changes by 0.01 %, efficiency by 0.02 pt. Closure time step alone, 4 / 2 / 1 / 0.5 µs at 154 gr: v 57.4792 / 57.4792 / 57.4791 / 57.4791 m/s. The balance E = bolt + string + bow kinetic + stretch + damping closes to rounding because v_f is computed from it; that is bookkeeping and is no longer a scorecard check. The conservation that means something is the reference solution's: 0.2 to 11 mJ of 19.5 J over the table of section 3.

## 6. What one chronograph reading calibrates

One speed v at a known bolt mass, with the draw curve trusted, gives the energy the bow keeps, E − ½ (m_b + m_0) v². This model predicts 2.2 J at 154 gr (57.5 m/s) and 0.86 J at 250 gr (47.3 m/s) at EA 300 kN. Read against the EA table of section 3, a measured speed gives an effective EA: 54.0 m/s at 154 gr would mean 150 kN, 59.4 m/s would mean 600 kN. A speed below the 75 kN line (48 m/s at 154 gr, 60 %) says the losses are outside this model (limb modes, hysteresis, friction), and BAL-03 is the model to trust. Two bolts of different mass separate the two: string stretch loss falls fast with bolt mass (2.0 → 0.25 J from 154 to 400 gr), friction and hysteresis do not. One static measurement goes with it: the hook force at the latch (a spring scale), which calibrates the limb E and so E itself (section 2: ±13 % on bolt energy). Without it, a chronograph reading confuses a weaker limb with a lossy shot. A static pull on a length of the chosen string gives EA directly.

## 7. Scorecard

One check, `shot_energy_bolt_floor`, labelled `assumed`: the energy for the shot × 0.65 (the efficiency the North Star assumes) against the 11 J floor: 12.67 J on the frozen preset, PASS; WARN below 16.9 J of shot energy. It does not use this model's efficiency, because an upper estimate above a floor proves nothing (audit BAL-02.1 finding 2). The floor needs 56 % efficiency at 19.497 J and 59 % at 18.766 J; whether PX2 gets there is for BAL-03 and a chronograph. The balance-closure check of the first submission is removed (zero by construction).

## 8. Open points

- STR-09 (latched energy and nut-face bend), STR-11, TRIG-14: until they pass audit, results are given at 19.497, 18.956 and 18.766 J.
- Whether draw_force's string lengths are loaded or unstretched lengths (raised by the audit). Here they are loaded lengths: the elastic system is built so that its static positions are draw_force's and the energy at the latch is draw_force's 19.497 J. If they are unstretched lengths the shot has 0.1 to 0.4 J less (auditor's figure: 19.39 J at EA 300 kN). STR's convention to state.
- Plan view and static limb shapes, like draw_force. The string at the nock is on draw_force's hook pin (y 5.352) through the whole shot; in reality it bears on the nut until release and on the bolt nock after. The release is instant.
- The closure is first order (section 3); the reference solution is the better number for the idealised system and the two are given side by side.
- The 18.766 J case cannot be reproduced with draw_force today (section 2).
