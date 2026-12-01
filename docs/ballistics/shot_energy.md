# PX2 launch: energy-balance model (BAL-02)

Date 2026-12-01, reworked after audits BAL-02.1, BAL-02.2 and BAL-02.3. Lane BAL. Preset `frozen_2026_11_29` (20 × 5 mm limbs, E 35 GPa assumed), CAD export `2026-11-30_v1` masses through BAL-01.

- Code: `px2_twin/sims/shot_energy/energy.py` (balance), `elastic.py` (elastic-string fields, the closure `bow_response`, the reference solution `reference_2dof`), `sim.py` (plugin `shot_energy`, requires `draw_force` and `latch_contact`), `study.py` (every table below), `test_sim.py`.
- Regenerate: `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29 docs/ballistics/shot_energy_frozen_2026_11_29.csv --convergence` (2 min on Winder). Printed output as committed: `shot_energy_study_frozen_2026_11_29.txt`; bolt sweep: `shot_energy_frozen_2026_11_29.csv`. The first, second and third submissions' files are in `_archive/` (`*.audit1.*`, `*.audit2.*`, `*.audit3.*`). Domain scan of the closure (section 1 item 5): `python -m px2_twin.sims.shot_energy.domain_scan frozen_2026_11_29 <json>` (6 min on Winder, 4 workers), printed output `closure_domain_frozen_2026_11_29.txt`; the same on `cad_baseline` (`--x -183.136`): `closure_domain_cad_baseline.txt`.

**Provenance.** No measurement exists. Every result below is `simulated`: draw_force (limb E assumed) and BAL-01 kinematics, on assumed masses (CAD volume × database density), an assumed string stiffness EA and an assumed string damping ratio ζ. The 18.708 and 18.766 J energies are STR-09's as merged (`docs/strings/baseline.md` §8, simulated, E assumed); 19.562 J is an auditor's run (audit STR-09.2 O1), not audited. Nothing here is validated.

**Status of the energy input.** STR-09 is merged. The string (STR-11) and the nut pivot (TRIG-14) are open, so **the shot is shown over 18.7 to 19.6 J at E 35 and no single figure is called as-built** (section 2). The detailed tables of sections 3 to 5 are on draw_force's path, 19.497 J, which lies inside that range; efficiency moves by less than 0.5 point across it.

**What changed since the first submission** (audit BAL-02.1): the decoupling rule with its constant κ is gone. It returned the rigid-string bound for every bolt from 250 gr up. The balance is now closed by the response of the bow on an elastic string, and that closure is shown beside a direct solution of the same elastic system (section 3). Efficiency at 154 gr went from 0.931 to 0.846, at 250 gr from 0.971 to 0.928.

**What changed after audit BAL-02.2**: the zero-bolt limit is now met by the elastic model, not by a bypass. The closure has a stated domain (section 1, item 5); outside it, and at zero bolt mass, `launch` returns the direct solution of the same elastic system and says so in the row's `method`. Nothing is rescaled any more. The dry fire is **147.4 m/s** at brace (EA 300 kN), not 283.4 m/s; 283.4 m/s is kept as the rigid-string bound under its own name. No result at nominal moved (all six bolts are inside the domain); the EA 75 and 150 kN cells for light bolts and the ζ = 0 row now come from the reference solution. The energy is now shown over the as-built range (SUP 06:55).

**What changed after audit BAL-02.3**: (1) the closure's band is now read off a dense scan (2280 points: EA 100–1200 kN, ζ 0.02–0.2, bolts 2–30 g). The band stated before (−3.7 / +0.2 points with ζ ≥ 0.02) did not hold: at ζ 0.02–0.04 the closure was up to 5.7 points low and 0.7 points high. The damping limit of the domain is raised from 0.02 to **0.05**, where the band is **−3.5 to −0.1 points, never above the reference** (frozen build). Rows below ζ 0.05 now come from the reference: the ζ 0.02 rows of section 3 changed; nominal (ζ 0.05) did not. (2) The bolt-mass steps are now taken from one method on both sides, with the reference beside them (section 3), and the bolt-versus-tip comparison of section 4 is given on both methods.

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
   - ζ, assumed: 0.05, band 0–0.2. On the reference solution it moves efficiency by under 1 point from 0.02 to 0.2 (section 3). At exactly 0 the ringing started by the release is still there at brace and adds to or subtracts from the stop, so the answer jumps about with bolt mass; any damping removes it.
4. **The closure is first order**: the nock keeps the rigid path while the stretch develops, and the string is not allowed to go slack. Section 3 gives its error against a direct solution of the same elastic system.
5. **Domain of the closure** (audit BAL-02.2; limit and band reset after audit BAL-02.3). Being first order, it is only good while the bow keeps a small part of E. Dense scan against the reference (`domain_scan.py`, frozen build, latched x −183.126, E 19.497 J): EA 100 / 125 / 150 / 200 / 250 / 300 / 400 / 500 / 600 / 800 / 1000 / 1200 kN × ζ 0.02 / 0.025 / 0.03 / 0.04 / 0.05 / 0.06 / 0.075 / 0.1 / 0.15 / 0.2 × bolts 2–14 g by 1 g, 16, 18, 20, 23, 26, 30 g: 2280 points, reference energy drift at most 27 mJ. With **ζ ≥ 0.05 and (bow kinetic + stretch + damping) ≤ 0.15 E** (873 points) the closure is **between 3.50 and 0.10 points of efficiency below the reference, never above it** (bolt speed 2.1 % to 0.05 % low). Worst points: −3.50 at 100 kN, ζ 0.075, 16 g; −3.38 at 200 kN, ζ 0.05, 11 g. With the old limit ζ ≥ 0.02 the same scan gives −5.67 to +0.71 points (ζ 0.02: −5.67 / +0.71; 0.025: −4.88 / +0.28; 0.03: −4.75 / +0.06; 0.04: −4.09 / −0.01): below 0.05 the release ringing is not settled at brace and the error no longer follows the kept fraction (−3.9 points at a kept fraction of 0.07, 100 kN, ζ 0.02, 401 gr, audit BAL-02.3). So the limit is 0.05; the rows below it are the reference's. Past the kept limit the error grows to tens of points, and for a light bolt the closure "keeps" more than E (2.2 E at 1e-4 g, 1.1 E at 1 g): it has no answer there. **Outside the domain, and at zero bolt mass, the row is the reference solution** (`method` = `reference_2dof`; `closure_kept_fraction` gives the closure's own figure). `launch(..., use="closure")` raises instead; `use="reference"` always takes the reference. The two constants (0.15, 0.05) are limits of this model, set from the scan, not design rules; the test `closure_band_holds_across_its_domain` checks the band at nine points over EA 100–1200 kN and ζ 0.05–0.2 and that ζ 0.02–0.04 is refused. At nominal (EA 300 kN, ζ 0.05) the edge is at 8.5 g (131 gr): every bolt of the study is inside. The switch is a step: at the edge the closure is 2.4 to 3.5 points below the reference (8.0 g reference 0.829, 8.5 g closure 0.805), so efficiency against bolt mass is not monotonic across that one step.
   **Other builds.** The band and the step position above are for the frozen build. The same scan on `cad_baseline` (E 43.88 J, latched x −183.136, nominal string length) gives −3.81 to −0.11 points with ζ ≥ 0.05 (516 points; never above), so the band there is 0.3 point wider at its low end. **On `cad_baseline` the step falls inside the bolt grid**: at nominal the lightest in-domain bolt is 16 g (247 gr), so 154–230 gr are reference rows and 250 gr up closure rows; bolt energy 230 gr 37.46 J (reference), 250 gr 36.74 J (closure, 3.2 points below the reference's 38.14 J): it falls by 0.7 J as the bolt gets heavier (audit BAL-02.3's figures, through the plugin). On that build compare bolts with `use="reference"`. Other presets were not scanned.

**Limiting cases (tests):**

- **Zero bolt mass → the dry fire of the elastic system**, continuously: the nock crosses brace at **147.36 m/s** (EA 300 kN, ζ 0.05; 7.38 ms after release). The model's bolt speed at 1e-6 / 1e-4 / 0.01 / 0.1 / 0.5 / 2 / 5 g: 147.36 / 147.36 / 146.66 / 140.98 / 124.20 / 96.79 / 74.94 m/s, falling monotonically (test `limit_zero_bolt`, which fails if the closure is used near zero or the rigid value is returned). Those rows' energy terms add up to E within the reference's drift (−7 to −32 mJ of 19.5 J). The rigid string's √(2E/m_0) = 283.4 m/s is a bound: it assumes the bow hands every joule back to a 0.49 g string.
- Massless bow → 100.0000 % and v = √(2E/m_b) at 154 and 400 gr with the elastic string.
- Rigid string = m_b/(m_b+m_0) exactly; a stiff string tends to that bound (EA 3000 / 30 000 / 300 000 kN: 0.9455 / 0.9529 / 0.9535 against 0.9536).
- Efficiency rises with bolt mass over the study's bolts and with EA, and falls with string mass.

**What the model leaves out** (all lower the real efficiency): limb shapes other than the static elastica (limb modes; BAL-03), hysteresis in the glass limbs, friction (cam axle, string on the nock and rail), string transverse vibration, air, the third direction. **Read every efficiency here as an upper estimate.** Commercial pistol crossbows run about 60–75 %.

## 2. Energy for the shot

The energy for the shot is the limb energy above brace with the string on the nut. It takes the latched string x, the nut-face bend and the string length as inputs (SUP 03:50 and 06:55). STR-09 is merged (`docs/strings/baseline.md` §8); STR-11 (the string) and TRIG-14 (the nut pivot) are open. At E 35:

| case | E above brace, J | source |
|---|---|---|
| frozen nut (face 3.25), handoff string 166.50 + 20 | **18.708** (lowest) | STR-09 §8, merged; simulated, E assumed |
| today's CAD nut (face 3.4), handoff string 166.50 + 20 | **18.766** | STR-09 §8, merged; simulated, E assumed |
| today's CAD nut (face 3.4), today's CAD string 164.81 + 20 | **19.562** (highest) | auditor's run for audit STR-09.2 O1 (SUP 06:55); simulated, E assumed, not audited; STR-11 owns the string |
| draw_force path: latched x −183.126 on the 2026-11-29 CAD Load kink (y 5.352) | 19.497 | simulated here; = CORE-04 (19.78 − 0.285). Comparison only: no part bends the string there (STR-09 §8.0). The path of sections 3–5 |
| nut pivot z 16.0, latched x −182.058, CAD Load kink | 18.956 | simulated here (TRIG-14); comparison only |
| full draw x −183.643, CAD Load kink | 19.762 | simulated here; comparison only, not the shot |

**No single figure is the as-built one.** Each energy is applied as a start point moved along draw_force's curve to the draw where U − U_brace equals it (dU/ds ≈ 0.51 J/mm there): draw_force cannot place a bend at the latch alone or take today's string on the same path. Efficiency moves by less than 0.5 point over the range; bolt energy scales with E.

Bolt speed, bolt energy and efficiency over the range, nominal string (EA 300 kN, ζ 0.05), simulated, E assumed. 154, 250 and about 400 gr side by side (Gabriel 2026-12-01; BAL-08 designs the bolts):

| E above brace | 154 gr: m/s, J, eff | 250 gr | 400 gr |
|---|---|---|---|
| 18.708 J (lowest) | 56.4, 15.90, 0.850 | 46.4, 17.40, 0.930 | 37.3, 18.06, 0.965 |
| 18.766 J | 56.5, 15.94, 0.849 | 46.4, 17.45, 0.930 | 37.4, 18.11, 0.965 |
| 19.562 J (highest) | 57.6, 16.53, 0.845 | 47.3, 18.16, 0.928 | 38.2, 18.87, 0.965 |
| 19.497 J (draw_force path, comparison) | 57.5, 16.48, 0.846 | 47.3, 18.10, 0.928 | 38.1, 18.81, 0.965 |

All six bolts (200, 300, 350 gr too) are in the study output, section "Energy cases". These are upper estimates (section 1); the North Star's 65 % stays an assumed placeholder and is not replaced by them.

In the plugin the latched x is an input (`latch_contact`, first `trigger_pull` frame). On Winder that gives x −183.135 for `frozen_2026_11_29` and −182.073 for `frozen_cad_nut_z16` (the auditor on MSI: −183.124 and −182.058); the plugin no longer gives every preset the frozen preset's constant. The nut-face bend and the string enter only as an energy (`launch(..., e_shot_j=...)`). The plugin's `E_shot_J` is draw_force's value at the latched x (19.50 J on the frozen preset) and its `E_shot_basis` says so; on the frozen build at E 35 it also gives `E_shot_range_J` [18.708, 19.562] and `energy_cases` (the three range cases at 154 / 250 / 400 gr).

**Sensitivity to the assumed limb E** (latched x kept; E_shot scales with E):

| limb E GPa | E_shot J | 154 gr J / eff | 250 gr | 400 gr |
|---|---|---|---|---|
| 30 | 16.711 | 14.39 / 0.861 | 15.63 / 0.935 | 16.17 / 0.967 |
| 35 (preset) | 19.497 | 16.48 / 0.846 | 18.10 / 0.928 | 18.81 / 0.965 |
| 40 | 22.282 | 18.50 / 0.830 | 20.52 / 0.921 | 21.43 / 0.962 |

Bolt energy moves by −13 to −14 % / +12 to +14 % for E 30 / 40 GPa: the limb E is the largest uncertainty on bolt energy, larger than everything in section 3. Efficiency moves by ±1.5 points with limb E (0.861 / 0.846 / 0.830 at 154 gr): a stiffer limb is slightly less efficient on the same string (the shot is faster). Across the energy cases above, at one limb E, it moves by less than 0.5 point.

## 3. Bolt speed and efficiency against bolt mass

E 19.497 J (draw_force path, inside the range of section 2), nominal string (EA 300 kN, ζ 0.05), simulated on assumed masses, EA, ζ, E. Every row is the closure, inside its domain (kept fraction 0.113 at 154 gr to 0.017 at 400 gr):

| bolt gr | g | v m/s | fps | KE bolt J | eff | string moving at exit J | bow kinetic J | string stretch J | string damping J | peak Tp N per half | time to brace ms | rigid bound eff (not a result) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 154 | 9.979 | 57.5 | 189 | 16.48 | 0.846 | 0.80 | 0.08 | 1.96 | 0.17 | 1147 | 8.13 | 0.954 |
| 200 | 12.960 | 52.0 | 170 | 17.49 | 0.897 | 0.66 | 0.01 | 1.21 | 0.13 | 897 | 8.34 | 0.964 |
| 250 | 16.200 | 47.3 | 155 | 18.10 | 0.928 | 0.54 | 0.00 | 0.75 | 0.11 | 704 | 8.55 | 0.971 |
| 300 | 19.440 | 43.6 | 143 | 18.45 | 0.946 | 0.46 | 0.00 | 0.49 | 0.10 | 574 | 8.76 | 0.976 |
| 350 | 22.680 | 40.6 | 133 | 18.67 | 0.957 | 0.40 | 0.00 | 0.34 | 0.09 | 486 | 8.95 | 0.979 |
| 400 | 25.920 | 38.1 | 125 | 18.81 | 0.965 | 0.35 | 0.00 | 0.25 | 0.09 | 423 | 9.14 | 0.982 |

No row sits on the bound (tested: every bolt at least 1 point below it). Dry fire (no bolt): the nock crosses brace at 147.4 m/s and the whole 19.5 J stays in the bow and strings (section 1).

**Where the energy goes** (154 gr): bolt 16.48 J; string stretched at brace 1.96 J (the largest loss: the string is at 1147 N per half when the bolt leaves, and that energy then throws the tips back and forth); string moving with the nock 0.80 J; string damping 0.17 J; bow kinetic 0.08 J. What stays in the bow and strings after the shot is 2.84 J at 154 gr, 1.29 J at 250 gr, 0.60 J at 400 gr, and the whole 19.5 J in a dry fire.

**String stiffness** (ζ 0.05), efficiency; * = outside the closure's domain, value of the reference solution:

| EA kN | 154 gr | 200 | 250 | 300 | 350 | 400 |
|---|---|---|---|---|---|---|
| 75 (outside the band) | 0.703* | 0.764* | 0.821* | 0.833 | 0.869 | 0.894 |
| 150 | 0.808* | 0.825 | 0.877 | 0.909 | 0.930 | 0.944 |
| 300 (nominal) | 0.846 | 0.897 | 0.928 | 0.946 | 0.957 | 0.965 |
| 600 | 0.903 | 0.934 | 0.952 | 0.962 | 0.969 | 0.974 |
| 1200 (outside the band) | 0.931 | 0.951 | 0.962 | 0.969 | 0.974 | 0.978 |
| rigid (bound, not a result) | 0.954 | 0.964 | 0.971 | 0.976 | 0.979 | 0.982 |

**String damping** (EA 300 kN), efficiency; * = reference solution (ζ below 0.05 is outside the closure's domain):

| ζ | 154 gr | 200 | 250 | 300 | 350 | 400 |
|---|---|---|---|---|---|---|
| 0 | 0.843* | 0.942* | 0.933* | 0.929* | 0.961* | 0.981* |
| 0.02 | 0.876* | 0.914* | 0.929* | 0.948* | 0.964* | 0.970* |
| 0.05 (nominal) | 0.846 | 0.897 | 0.928 | 0.946 | 0.957 | 0.965 |
| 0.1 | 0.848 | 0.898 | 0.928 | 0.946 | 0.957 | 0.964 |
| 0.2 | 0.854 | 0.900 | 0.928 | 0.945 | 0.956 | 0.964 |

The ζ = 0 row is uneven even on the reference solution: undamped, the release ringing is still there when the bolt leaves and adds to or subtracts from it. The ζ 0.02 row is the reference, so read it against the reference at 0.05 (0.870 / 0.935 / 0.967 at 154 / 250 / 400 gr, table below), not against the closure: the reference moves by under 1 point from 0.02 to 0.2 (0.876 / 0.874 at 154 gr for 0.02 / 0.2). From 0.05 to 0.2 the closure moves by under 1 point.

**String linear density** (BAL-01 band, primary and cable together):

| g/m | m_0 g | 154 gr J / eff [rigid bound] | 250 gr | 400 gr |
|---|---|---|---|---|
| 4.0 | 0.394 | 16.60 / 0.851 [0.962] | 18.19 / 0.933 [0.976] | 18.87 / 0.968 [0.985] |
| 5.0 (nominal) | 0.485 | 16.48 / 0.846 [0.954] | 18.10 / 0.928 [0.971] | 18.81 / 0.965 [0.982] |
| 6.9 | 0.659 | 16.27 / 0.835 [0.938] | 17.93 / 0.920 [0.961] | 18.69 / 0.959 [0.975] |

A heavier string always costs bolt energy (tested at 4.0, 5.0, 6.0, 6.9 g/m, 154 and 200 gr).

### The closure against a direct solution of the same elastic system

`reference_2dof` integrates the idealised system of `elastic.py` directly: nock (carrying the bolt while the string pushes it) and bow, joined by the two string springs, instant release from rest at the latch, the string free to go slack, the bolt free to leave. It is the yardstick for the closure, and the result outside the closure's domain; it is not BAL-03 (no limb modes). Efficiency, closure / reference / difference in points; "out (kept fraction)" = the closure is outside its domain and the reference is the result:

| EA kN | ζ | 154 gr | 250 gr | 400 gr | reference energy drift, max |
|---|---|---|---|---|---|
| 75 | 0.05 | out (0.37) / 0.703 | out (0.20) / 0.821 | 0.894 / 0.920 / −2.6 | 11 mJ |
| 150 | 0.05 | out (0.22) / 0.808 | 0.877 / 0.894 / −1.7 | 0.944 / 0.948 / −0.4 | 8 mJ |
| **300** | **0.05** | **0.846 / 0.870 / −2.5** | **0.928 / 0.935 / −0.7** | **0.965 / 0.967 / −0.2** | 5 mJ |
| 600 | 0.05 | 0.903 / 0.912 / −0.9 | 0.952 / 0.955 / −0.3 | 0.974 / 0.975 / −0.1 | 1 mJ |
| 1200 | 0.05 | 0.931 / 0.935 / −0.4 | 0.962 / 0.964 / −0.2 | 0.978 / 0.979 / −0.1 | 0.4 mJ |
| 5000 | 0.05 | 0.949 / 0.952 / −0.3 | 0.969 / 0.971 / −0.2 | 0.981 / 0.982 / −0.1 | 0.2 mJ |
| 300 | 0.2 | 0.854 / 0.874 / −2.1 | 0.928 / 0.935 / −0.6 | 0.964 / 0.966 / −0.2 | 2 mJ |
| 300 | 0 | out (0.18) / 0.843 | out (0.06) / 0.933 | out (0.01) / 0.981 | 8 mJ |
| 150 | 0.02 | out (0.22) / 0.836 | out (0.10) / 0.875 | out (0.04) / 0.959 | 7 mJ |
| 300 | 0.02 | out (0.12) / 0.876 | out (0.04) / 0.929 | out (0.02) / 0.970 | 5 mJ |

- Inside its domain the closure follows the reference from the bound down, in bolt mass and in EA, and stays below it: being first order, it over-states the loss when the loss is large. In this table it is 0.1 to 2.6 points low. (In the third submission the ζ 0.02 rows were the closure's, −3.3 to +0.1; ζ 0.02 is now outside the domain, section 1 item 5.) Where it would be far off (154 gr on 75 or 150 kN: 10.6 and 6.1 points in the second submission) it is now out of its domain and the reference gives the row.
- Bolt speed at nominal: closure 57.48 / 47.27 / 38.10 m/s, reference 58.32 / 47.44 / 38.13 m/s (−1.4 / −0.4 / −0.1 %).
- The reference agrees with the auditor's own two-degree-of-freedom check (audit BAL-02.1, ζ 0.2): EA 300 kN 0.870 / 0.934 / 0.966 there, 0.874 / 0.935 / 0.966 here; EA 600 kN 0.911 / 0.954 / 0.975 there, 0.912 / 0.955 / 0.975 here (ζ 0.05); EA 1200 kN 0.935 / 0.964 / 0.979 in both. Two codes written separately on the same masses.
- Reference time step 2 / 1 / 0.5 µs at 154 gr: v 58.316 m/s three times. Its energy drift (5 mJ of 19.5 J at nominal) does not shrink with the step, so it is not a time-integration error; the likely source is that G(s) and σ(s) are tabulated separately (not chased further).
- **The number to carry forward for this idealised elastic system is the band between the two: 0.85–0.87 at 154 gr, 0.93–0.935 at 250 gr, 0.965 at 400 gr (EA 300 kN).** BAL-03 has to explain any further loss by limb modes, hysteresis and friction.

**The domain along the bolt mass** (study section "Domain of the closure"; cells: closure kept fraction: closure / reference efficiency; * outside the domain):

| EA kN, ζ | 2 g | 5 g | 8 g | 8.5 g | 10 g (154 gr) | 16.2 g (250 gr) |
|---|---|---|---|---|---|---|
| 150, 0.05 | 1.02: 0.000* / 0.404 | 0.50: 0.455* / 0.639 | 0.29: 0.666* / 0.759 | 0.27: 0.689* / 0.773 | 0.22: 0.748* / 0.809 | 0.10: 0.877 / 0.894 |
| 300, 0.05 | 0.76: 0.195* / 0.481 | 0.32: 0.621* / 0.720 | 0.16: 0.787* / 0.829 | 0.15: 0.805 / 0.841 | 0.11: 0.846 / 0.871 | 0.04: 0.928 / 0.935 |
| 600, 0.05 | 0.53: 0.377* / 0.555 | 0.18: 0.743* / 0.791 | 0.08: 0.864 / 0.881 | 0.07: 0.876 / 0.890 | 0.05: 0.903 / 0.912 | 0.02: 0.952 / 0.955 |

With ζ ≥ 0.05 the closure's error grows with its own kept fraction: about 2.5 points at 0.11, up to 3.5 near 0.15 (the dense scan's worst in the domain), 10 at 0.32, then it collapses. Below ζ 0.05 it does not follow the kept fraction (section 1 item 5), which is why those rows go to the reference. The 0.15 limit keeps every published nominal row on the closure and hands the light-bolt, soft-string and undamped cases to the reference.

**Dynamic string tension (pointer for BAL-03/04, not a load case).** Per primary half, EA 300 kN: closure 1147 / 704 / 423 N at 154 / 250 / 400 gr; reference 1019 / 653 / 408 N before the bolt leaves; static at the latch 262 N. At 154 gr the string sees about four times its static load on every shot, and a 250 gr bolt cuts that to 2.5 times. Dry fire (reference solution, the zero-bolt limit of the model): the nock crosses brace at 147 m/s after 7.4 ms and the string reaches **3237 N per half**, twelve times static. `simulated`, EA assumed; a stiffer string raises these peaks.

### Bolt mass: 154, 250 and about 400 gr side by side

Gabriel has asked for the three side by side (2026-12-01; BAL-08 designs the bolts); section 2 gives them over the energy range. What separates them, EA 300 kN, ζ 0.05, at 19.497 J:

| | 154 gr | 250 gr | 400 gr |
|---|---|---|---|
| bolt speed m/s (fps) | 57.5 (189) | 47.3 (155) | 38.1 (125) |
| bolt energy J | 16.48 | 18.10 | 18.81 |
| left in the bow and strings after the shot J | 2.84 | 1.29 | 0.60 |
| peak string tension per half N (closure / reference) | 1147 / 1019 | 704 / 653 | 423 / 408 |
| efficiency band EA 150–600 kN | 0.808*–0.903 | 0.877–0.952 | 0.944–0.974 |

Steps in bolt energy, J (study section "Steps in bolt energy"; each step from one method on both sides, the rule of the J/g table; reference solution in brackets; "ref": the two bolts fall on different methods, so both are the reference):

| EA kN | 154 → 250 gr | 250 → 300 gr | 300 → 400 gr |
|---|---|---|---|
| 150 | +1.67 [+1.67] ref | +0.62 [+0.48] | +0.68 [+0.58] |
| 300 (nominal) | +1.61 [+1.26] | +0.35 [+0.30] | +0.36 [+0.32] |
| 600 | +0.97 [+0.84] | +0.20 [+0.19] | +0.22 [+0.20] |

The closure overstates the gain from the light bolt (+1.61 against +1.26 J at nominal) because its error grows toward the light bolt; the reference figure is the one to carry. There is no knee: per 100 gr each step buys less.

**My reading, provisional until BAL-03 gives the after-shot loads: 250 to 300 gr.** From 154 to 250 gr the bow keeps less than half as much after the shot (2.84 → 1.29 J) and the string peak falls by 36 to 39 %; after-shot loads are what break things (lane brief), and every loss this model leaves out grows with speed. Past 250 gr the gains are small in energy and the bolt slows (300 gr: 43.6 m/s, 18.45 J, 574 N). 154 gr is the benchmark's weight (Cobra R9, 155 gr, North Star): the model says it costs about 1.3 J (reference; 1.6 J on the closure) and raises the string peak by about 60 % against 250 gr, not that it cannot be used. The choice is Gabriel's. The aim of about 27 J at the bolt (North Star §3) cannot be reached at any bolt mass: the shot has at most 19.6 J; that is the draw curve's business (STR), not efficiency.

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
| steel → aluminium density | 0.038* / 0.036 / 0.015 | 0.041 / 0.018 / 0.006 | 0.022 / 0.008 / 0.003 |
| steel → titanium density | 0.038* / 0.037 / 0.015 | 0.042 / 0.018 / 0.006 | 0.022 / 0.008 / 0.003 |
| tip −10 % | 0.042* / 0.041 / 0.017 | 0.046 / 0.020 / 0.007 | 0.025 / 0.009 / 0.003 |
| tip −20 % | 0.042* / 0.040 / 0.016 | 0.045 / 0.019 / 0.007 | 0.024 / 0.008 / 0.003 |
| tip −30 % | 0.043* / 0.038 / 0.015 | 0.044 / 0.018 / 0.006 | 0.023 / 0.008 / 0.003 |
| reference solution, tip −20 %, 300 kN | | 0.032 / 0.016 / 0.006 | |

\* 154 gr on a 150 kN string is outside the closure's domain: both sides of the difference are the reference solution there (the study takes one method for both sides of every J/g cell). In the second submission these cells were the closure's, 0.067–0.073.

What it says, simulated on assumed masses: **about 0.03–0.045 J at the bolt per gram removed per side at 154 gr, 0.016–0.02 J/g at 250 gr, 0.006 J/g at 400 gr** (EA 300 kN; the lower figure is the reference solution, the higher the closure; about twice that at 250 and 400 gr on a 150 kN string, half on a 600 kN one). Titanium-density hardware (−8.4 g per side) is worth +0.27 to +0.36 J at 154 gr and about +0.15 J at 250 gr; aluminium-density hardware (−12.8 g) +0.4 to +0.54 J at 154 gr and +0.2 J at 250 gr. With a 300 gr bolt the whole steel-to-titanium swap buys 0.1 J. The bolt mass is the bigger lever: 154 → 250 gr is worth +1.26 J on the reference solution (+1.61 J on the closure), against +0.60 J (reference; +0.84 J closure) for taking 30 % off the tip at 154 gr. Each comparison is within one method. The reference's tip figures, J at the bolt at 154 / 250 gr: aluminium-density steel +0.37 / +0.18, titanium-density +0.25 / +0.12, tip −10 / −20 / −30 % +0.20 / +0.40 / +0.60 at 154 gr (my run of `launch(..., use="reference")` on `study.tip_mass_cases`, EA 300 kN, ζ 0.05; not in the study output). Where the mass comes off the tip barely matters (steel swaps and uniform scaling agree within 0.005 J/g): all of it moves at almost the axle's speed. A lighter tip also lowers the string peak and what the bow must absorb, which this table does not count.

## 5. Convergence

draw_force step halved twice, elastica steps doubled twice, closure time step halved twice together (BAL-01 virtual mass window kept at ±2 mm):

| step mm / elastica steps / dt µs | E J | 154 gr v m/s | eff | peak Tp N | time to brace ms | 400 gr v m/s | eff | rigid 154 gr v |
|---|---|---|---|---|---|---|---|---|
| 0.5 / 60 / 2 | 19.4966 | 57.479 | 0.8455 | 1147 | 8.130 | 38.096 | 0.9647 | 61.043 |
| 0.25 / 120 / 1 | 19.4966 | 57.483 | 0.8456 | 1148 | 8.126 | 38.097 | 0.9648 | 61.046 |
| 0.125 / 240 / 0.5 | 19.4965 | 57.484 | 0.8457 | 1148 | 8.126 | 38.097 | 0.9648 | 61.048 |

Bolt speed changes by 0.01 %, efficiency by 0.02 pt. Closure time step alone, 4 / 2 / 1 / 0.5 µs at 154 gr: v 57.4792 / 57.4792 / 57.4791 / 57.4791 m/s. The balance E = bolt + string + bow kinetic + stretch + damping closes to rounding because v_f is computed from it; that is bookkeeping and is no longer a scorecard check. The conservation that means something is the reference solution's: 0.2 to 11 mJ of 19.5 J over the table of section 3, up to 32 mJ for bolts under 1 g (section 1); it is the `balance_residual_J` of every reference row.

## 6. What one chronograph reading calibrates

One speed v at a known bolt mass, with the draw curve trusted, gives the energy the bow keeps, E − ½ (m_b + m_0) v². This model predicts 2.2 J at 154 gr (57.5 m/s) and 0.86 J at 250 gr (47.3 m/s) at EA 300 kN. Read against the EA table of section 3, a measured speed gives an effective EA: 56.2 m/s at 154 gr would mean 150 kN, 59.4 m/s would mean 600 kN. A speed below the 75 kN line (52.4 m/s at 154 gr, 70 %) says the losses are outside this model (limb modes, hysteresis, friction). (Corrected 2026-12-01, BAL-03 rework, audit BAL-03.1 F3: this used to end "and BAL-03 is the model to trust". BAL-03 keeps the same static-shape bow, without limb modes and with hysteresis 0 in its nominal, so it cannot answer that either; it adds a first-order axle-friction estimate only. See `docs/ballistics/shot_dynamics.md` section 9. Limb modes, string mass and axle friction go to BAL-11, SUP 2026-12-01 15:47.) Two bolts of different mass separate the two: string stretch loss falls fast with bolt mass (2.0 → 0.25 J from 154 to 400 gr), friction and hysteresis do not. One static measurement goes with it: the hook force at the latch (a spring scale), which calibrates the limb E and so E itself (section 2: ±13 % on bolt energy); the as-built string length (STR-11) is the other input of E (18.7 to 19.6 J). Without it, a chronograph reading confuses a weaker limb with a lossy shot. A static pull on a length of the chosen string gives EA directly.

## 7. Scorecard

One check, `shot_energy_bolt_floor`, labelled `assumed`: the energy for the shot × 0.65 (the efficiency the North Star assumes) against the 11 J floor: 12.67 J on the frozen preset's draw_force path (12.16 to 12.72 J over the as-built range, the note says so), PASS; WARN below 16.9 J of shot energy. It does not use this model's efficiency, because an upper estimate above a floor proves nothing (audit BAL-02.1 finding 2). The floor needs 59 % efficiency at 18.708 J and 56 % at 19.562 J; whether PX2 gets there is for BAL-03 and a chronograph. The balance-closure check of the first submission is removed (zero by construction).

## 8. Open points

- STR-11 (the string length) and TRIG-14 (the nut pivot): until they pass audit, results are given over 18.708 to 19.562 J (section 2). STR-09 is merged.
- Whether draw_force's string lengths are loaded or unstretched lengths (raised by the audit). Here they are loaded lengths: the elastic system is built so that its static positions are draw_force's and the energy at the latch is draw_force's 19.497 J. If they are unstretched lengths the shot has 0.1 to 0.4 J less (auditor's figure: 19.39 J at EA 300 kN). STR's convention to state.
- Plan view and static limb shapes, like draw_force. The string at the nock is on draw_force's hook pin (y 5.352) through the whole shot; in reality it bears on the nut until release and on the bolt nock after. The release is instant.
- The closure is first order (section 3); the reference solution is the better number for the idealised system, the two are given side by side, and the reference gives the rows outside the closure's domain (section 1, item 5).
- The range cases are applied as energies on draw_force's path; draw_force cannot carry the nut bend or today's string along the whole shot (section 2).
