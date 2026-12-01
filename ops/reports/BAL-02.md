# BAL-02 Energy-balance launch model
Branch `task/BAL-02`, rework after audit BAL-02.1, 2026-12-01. First submission: 3 commits at `9a9a16e`; rework commits on top.

## Result

Plugin `shot_energy` v2 (`px2_twin/sims/shot_energy/energy.py`, `elastic.py` new, `sim.py`, `schema.py`, `study.py`, `test_sim.py`; requires `draw_force` and `latch_contact`), doc `docs/ballistics/shot_energy.md`, study output and sweep CSV beside it (first submission's in `docs/ballistics/_archive/*.audit1.*`).

The decoupling rule and its constant κ are removed. The balance is now closed by what the bow still holds when the nock reaches brace on an elastic string: the string must carry 981 N per half at 154 gr to stop the bow in the last 20 mm (262 N static at the latch), it does so only by stretching, and the stretch is a mass on a spring (bow 62 g on 2 × 623 N/mm at brace, period 1.40 ms, against a stop of about 0.3 ms). `elastic.bow_response` integrates that one stretch mode along the rigid path; `elastic.reference_2dof` solves the same elastic system directly (nock + bolt, bow, string springs, slack allowed) as the yardstick.

E 19.497 J (latched, simulated, E 35 assumed), EA 300 kN, string damping ζ 0.05 (both assumed):

| bolt | v m/s (fps) | KE bolt J | eff (closure) | eff (2-DOF reference) | eff band EA 150–600 kN | rigid bound, not a result | peak string N per half |
|---|---|---|---|---|---|---|---|
| 154 gr | 57.5 (189) | 16.48 | 0.846 | 0.870 | 0.747–0.903 | 0.954 | 1147 |
| 250 gr | 47.3 (155) | 18.10 | 0.928 | 0.935 | 0.877–0.952 | 0.971 | 704 |
| 300 gr | 43.6 (143) | 18.45 | 0.946 | not run | 0.909–0.962 | 0.976 | 574 |
| 400 gr | 38.1 (125) | 18.81 | 0.965 | 0.967 | 0.944–0.974 | 0.982 | 423 |

All `simulated` on `assumed` masses, EA, ζ and limb E. **Upper estimates**: limb modes, hysteresis, friction are not in this model; commercial pistols run 60–75 %.

- Where the energy goes at 154 gr: bolt 16.48 J, string stretched at brace 1.96 J, string moving with the nock 0.80 J, string damping 0.17 J, bow kinetic 0.08 J. Left in the bow and strings after the shot: 2.84 / 1.29 / 0.95 / 0.60 J at 154 / 250 / 300 / 400 gr; 19.5 J in a dry fire.
- Energy cases (waiting for STR-09, STR-11, TRIG-14), bolt energy at 154 / 250 / 400 gr: 19.497 J → 16.48 / 18.10 / 18.81; 18.956 J → 16.08 / 17.62 / 18.30; 18.766 J → 15.94 / 17.45 / 18.11.
- **Bolt: 300 gr recommended (was 250), provisional until BAL-03.** No knee any more: 154 → 250 gr +1.6 J, 250 → 300 gr +0.35 J, 300 → 400 gr +0.36 J. The reason to go past 250 gr is the after-shot energy and the string peak (704 → 574 N), at 43.6 m/s. 154 gr is ruled out.
- **Tip mass (SUP 02:25): 0.03–0.045 J at the bolt per gram removed per side at 154 gr, 0.016–0.02 at 250 gr, 0.006 at 400 gr** (EA 300 kN; lower figure from the reference, higher from the closure; about double at 150 kN, half at 600 kN). Titanium-density hardware (−8.39 g/side): +0.27 to +0.36 J at 154 gr, +0.15 J at 250 gr, +0.10 J at 300 gr. Aluminium-density (−12.82 g): +0.41 to +0.54 J at 154 gr.
- Limb E 30 / 35 / 40 GPa: bolt energy at 154 gr 14.39 / 16.48 / 18.50 J, at 250 gr 15.63 / 18.10 / 20.52 J. The largest uncertainty on bolt energy.
- The 27 J aim cannot be reached by efficiency: the shot has at most 19.5 J.
- **Flag for BAL-03/04:** string tension per half about 1000–1150 N at 154 gr on every shot (four times static), 650–700 N at 250 gr; reference dry fire 3237 N (twelve times static). Pointers, EA assumed.

### Answers to audit BAL-02.1

| # | Finding | Answer |
|---|---|---|
| 1 | Nominal = rigid bound from 250 gr; rule does not track a solution; heavier string gives more energy | Fixed. Rule replaced (above). (a) Nominal is 1.7 to 10.8 points under the bound at every bolt (test `nominal_result_is_not_the_rigid_bound`). (b) Recommendation restated on the new curve. (c) Closure against the reference over EA 75–5000 kN and 154 / 250 / 400 gr in doc §3: always below it, by 0.1–2.5 points inside the EA band with damping, 6 points at 154 gr / 150 kN, 10.6 at 154 gr / 75 kN. The reference reproduces the auditor's 2-DOF: EA 300 kN ζ 0.2: 0.874 / 0.935 / 0.966 against 0.870 / 0.934 / 0.966; EA 1200: 0.935 / 0.964 / 0.979 in both. (d) Bolt energy now falls with string mass: 154 gr 16.60 / 16.48 / 16.27 J at 4.0 / 5.0 / 6.9 g/m (test `heavier_string_never_helps`, 154 and 200 gr, four densities). J/g table restated, no zeros. |
| 2 | Two checks that cannot fail | Fixed. Balance check removed. Floor check now 0.65 × E_shot against 11 J (North Star's assumed efficiency, labelled `assumed`): 12.67 J PASS on the frozen preset; WARN when E_shot < 16.9 J (test `floor_check_can_fail`: latch 12 mm short → WARN). This model's upper estimate is in the note only. |
| 3 | Latched position a constant in the engine | Fixed. `requires = ["draw_force", "latch_contact"]`; x is the preset's own first `trigger_pull` frame. On Winder: `frozen_2026_11_29` −183.135, `frozen_cad_nut_z16` −182.073, `cad_baseline` −183.136. Fallbacks are named as such in `latched_source`. Test `takes_the_latched_position_as_an_input`: x −182.058 → 18.956 J. |
| 4 | No sensitivity to limb E or string density | Added: doc §2 (E 30 / 35 / 40) and §3 (4.0 / 5.0 / 6.9 g/m), from `study.py`. |

Changes to tests and checks, so the auditor does not have to find them in the diff (all are this task's own, none belongs to another task; decisions logged in `ops/decisions/BAL.md`): the regression pins in `test_sim.py` moved with the model (154 gr: 60.3 m/s / 0.931 → 57.5 m/s / 0.846; 250 gr 0.928 added); `test_coupling_enters_as_kappa_times_ea` is removed with κ and replaced by `test_stiffer_string_never_loses_more`; the rigid-bound test now asks for strictly below the bound; the plugin test is split in two and the check set is one check instead of two (finding 2). Five tests are new. No threshold of any rule is touched: the 11 J floor is the North Star's.

Noticed and dealt with: string damping had to be introduced. With none, the ringing started by the instant release is still there at brace and the efficiency jumps with bolt mass (0.781 / 0.908 / 0.916 / 0.926 / 0.966 at ζ 0); from ζ 0.02 to 0.2 the result moves by at most 1 point. The auditor's question on loaded or unstretched string lengths is filed with STR (request STR-1796104764). `masses.md` §5 updated to point at the new figure.

## Acceptance

| line | status | number | command |
|---|---|---|---|
| bolt speed and efficiency vs bolt mass | PASS | table above; EA, ζ, string-mass and E tables in doc §2–3 | `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29` |
| limiting cases: massless bow 100 %, zero bolt mass = dry-fire speed | PASS | massless bow with the elastic string: 1.000000 at 154 and 400 gr; rigid path, zero bolt: 283.43 m/s = √(2E/m_0), 1e-4 g → 283.40; stiff string EA 3e5 kN: 0.9535 against the bound 0.9536 | `python -m pytest -q px2_twin/sims/shot_energy/test_sim.py -k limit` |
| SUP 00:45: start from the latched position; energy = latched − brace | PASS | 19.782 − 0.2854 = 19.497 J; full draw 19.762 J shown for comparison; labelled waiting for STR-09 | `-k energy_for_the_shot`; doc §2 |
| SUP 02:25: tip mass cases, J per gram per side, rigid 95 % not quoted as a result | PASS | doc §4; rigid figure appears only as "bound, not a result" | study; `-k tip_cases` |
| SUP 03:50: energy takes latched x and nut-face bend as inputs; lowest and highest of the range | PASS, with one limit | latched x from latch_contact in the plugin; bend only as an energy (18.766 J, auditor's figure, input): draw_force cannot move the bend at the latch alone | doc §2; `-k latched_position`, `-k given_energy` |
| conservation (lane brief) | PASS | reference solution: energy drift 0.2–11 mJ of 19.5 J (5 mJ at nominal), stated; the closure's balance is an identity and is not a check | study §"Closure against…"; `-k closure_follows` |
| convergence: step halved twice (lane brief) | PASS | draw step 0.5/0.25/0.125 mm with closure dt 2/1/0.5 µs: v 57.479 / 57.483 / 57.484 m/s, eff 0.8455 / 0.8456 / 0.8457; reference dt 2/1/0.5 µs: v 58.316 ×3 | `... study frozen_2026_11_29 out.csv --convergence` |
| tests | PASS | own file 14 passed; full suite 276 tests, all dots to 100 %, no F or E, exit 0 (the run printed no `N passed` summary line; the count is the dots) | `python -m pytest -q` |

## Assumptions

| input | value | label | source |
|---|---|---|---|
| masses (tip, cam, limbs, strings) | BAL-01 as merged | assumed | CAD-01 volume × database density; handoff |
| bow mass referred to the nock | 0.485 g at 2.1 mm … 160.6 g at full draw | simulated | BAL-01 `virtual_mass` |
| limb E | 35 GPa (30–40 shown) | assumed | preset |
| latched string x | −183.126 in the study; latch_contact's value in the plugin | simulated | CORE-04 §7; latch_contact |
| string + cable EA | 300 kN (150–600; 75 and 1200 shown) | assumed | 5.13 mm² of fibre × ~110 GPa × 30–100 % cord efficiency; material not chosen |
| string spring length | 481.9 mm per half (Lp + (Ts/Tp)² Ls at brace, held constant; 493 at full draw) | simulated | draw_force |
| string damping ratio ζ | 0.05 (0–0.2) | assumed | order of a cord's loss per cycle; not measured |
| string linear density | 5 g/m (4.0–6.9 shown) | assumed | BAL-01 |
| draw_force string lengths are loaded lengths | — | assumed | not stated by STR; request filed |
| release | instant, from rest | assumed | nut dynamics are TRIG's |
| steel / Al / Ti densities | 7.7 / 2.70 / 4.43 g/cm³ | assumed | CAD database; Ti-6Al-4V |
| 18.766 J (nut face y 3.4) | input | AUD scratch, not audited | audit STR-09.1 via SUP 03:50 |
| 65 % in the floor check | 0.65 | assumed | North Star §3 |

## Alternatives considered

| closure of the balance | 154 / 250 / 400 gr eff | why not / why |
|---|---|---|
| rigid string | 0.954 / 0.971 / 0.982 | upper bound only |
| κ decoupling rule (first submission) | 0.931 / 0.971 / 0.982 | equals the bound from 250 gr; wrong sign in string mass (audit finding 1) |
| stretch mode with the nock motion prescribed (bow alone on the string all the way) | 0.834 / 0.948 / 0.963 at ζ 0 | wrong away from brace: the light bolt, not the bow, takes up the release; kept only as the brace limit of the chosen one |
| **stretch mode with the reduced mass bow-against-bolt, rigid path, first order (chosen)** | 0.846 / 0.928 / 0.965 | follows the reference from the bound down; always below it; converged; no fitted constant |
| the same with the nock speed corrected for the energy held by the stretch | unstable | tried: the correction feeds back on the demand and the nock stalls; dropped |
| use the 2-DOF solution itself as the result | 0.870 / 0.935 / 0.967 | it is a time-domain solution; kept as the yardstick so BAL-03 stays the independent time-domain model. Both are reported |

## What I did not do or check

- No limb modes, hysteresis, friction, string vibration or air: every efficiency is an upper estimate. BAL-03 decides.
- The closure is first order. At 154 gr it is 2.5 points under the reference at nominal and 6 to 10.6 points under on a 150 / 75 kN string; there the reference is the number to read.
- The reference solution's energy drift (up to 11 mJ) does not fall with the time step; its cause (tabulation of G and σ) is a guess, not shown.
- The elastic system takes the nock-side geometry G(s) as independent of the bow's position (second-order term dropped); the auditor's model did not, and the two agree to 0.004 on efficiency at EA ≥ 300 kN, less well at 75 kN (0.703 here at ζ 0.05 against 0.729 there at ζ 0.2).
- The cable is lumped into the string spring through the cam ratio at brace; no separate cable degree of freedom.
- ζ is a guess with a band. No source for the damping of the chosen cord.
- 18.766 J is not reproduced (draw_force moves the brace when the hook pin y changes).
- After-shot loads on limbs, cam clamps and stops: not computed; the string tensions above are pointers only.
- 200, 300 and 350 gr were not run through the reference solution.
- The plugin was run with real `latch_contact` output for three presets in a scratch script (x values above), not in a test (latch_contact takes 60–90 s on Winder); the tests use a stub frame list.
- The viewer was not opened; whether it badges this sim as not audited was not checked.
- Winder: the first full-suite run was stopped by the session's background time limit at 83 % with no failure (about 9 min); the second ran to the end. Logged with the helper.
- `ops/reports/BAL-02.wip.md` named in the task file did not exist; the rework started from the audit report.

## For the next lane

- `launch(path, m_b_g, s_l, ea_n=300e3, zeta=0.05, e_shot_j=None, fields=None)`: the `kappa` argument is gone. Anything on `task/BAL-06` or `task/BAL-07` that calls `launch(..., kappa)` or reads `s_decouple_mm` / `Tp_dyn_at_decouple_N` must be updated when it merges this. New row fields: `E_string_stretch_J`, `E_string_damping_J`, `E_left_in_bow_J`, `T_peak_N`, `time_to_brace_ms`.
- BAL-03: compare bolt speed with both `launch` (57.48 m/s at 154 gr) and `reference_2dof` (58.32 m/s). A BAL-03 speed more than 5 % under these should show up as limb-mode energy, hysteresis or friction. `ElasticFields` gives G(s), σ(s), μ and the string spring if BAL-03 wants the same string model.
- BAL-03/04: after-shot inputs are `E_left_in_bow_J` and `T_peak_N`; dry fire is `reference_2dof(fields, 0.0, s_l, ea)`.
- STR: E_shot is `ShotPath.energy_above_brace(s_L)`; when STR-09 merges with a bend model, `launch(..., e_shot_j=...)` takes the new energy. Request STR-1796104764 asks for the string-length convention.
- TRIG/CORE: `shot_energy` now reads `latch_contact`'s first `trigger_pull` frame, `string_B[0]`. If that frame's meaning changes, this plugin's energy changes.
- Scorecard: one check, `shot_energy_bolt_floor` (`assumed`).
