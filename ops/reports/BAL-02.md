# BAL-02 Energy-balance launch model
Branch `task/BAL-02`, 3 commits, 2026-12-01.

## Result

New plugin `shot_energy` (`px2_twin/sims/shot_energy/energy.py`, `sim.py`, `schema.py`, `study.py`, `test_sim.py`; requires `draw_force`), doc `docs/ballistics/shot_energy.md`, study output and sweep CSV beside it. The shot starts from the latched string position (x −183.126, CORE-04), energy above brace **19.497 J** (simulated, E 35 assumed; = CORE-04's 19.78 − 0.285 and STR-09 as first submitted). Results waiting for STR-09/STR-11/TRIG-14 are also given at 18.956 and 18.766 J.

Model: rigid-string energy path on the draw_force curve with BAL-01's virtual masses (upper bound), plus a string-compliance decoupling rule: the bow keeps the kinetic energy it has where the string would have to store more than κ × that energy to keep the rigid path. EA and κ (both assumed) enter only as κ·EA, nominal 300 kN, band 75–1200 kN.

| bolt | v m/s (fps) | KE bolt J | eff nominal | eff band (75 kN … rigid bound) |
|---|---|---|---|---|
| 154 gr | 60.3 (198) | 18.15 | 0.931 | 0.809 … 0.954 |
| 250 gr | 48.3 (159) | 18.93 | 0.971 | 0.893 … 0.971 |
| 400 gr | 38.4 (126) | 19.14 | 0.982 | 0.949 … 0.982 |

All simulated on assumed masses, EA, κ and limb E. **Upper estimates**: limb modes, hysteresis, friction are not in this model; commercial pistols run 60–75 %. Where the energy goes at 154 gr: string moving with the nock at exit 0.88 J, bow kept 0.47 J (tip rest 0.23, cam 0.13, limb tip straight 0.08, free limbs 0.03). Launch 8.0 ms (154 gr) to 9.1 ms (400 gr).

- **Bolt: 250 gr recommended, provisional until BAL-03.** +0.78 J over 154 gr and the energy left in the bow after the shot falls from 1.35 to 0.57 J; 250 → 400 gr adds only 0.21 J at 10 m/s less. 300 gr if BAL-03 finds more loss.
- **Tip mass (SUP 02:25): 0.02–0.05 J at the bolt per gram removed per side at 154 gr; 0–0.04 J/g at 250 gr.** Titanium-density hardware (−8.39 g/side) +0.18 to +0.39 J at 154 gr; aluminium-density (−12.82 g) +0.29 to +0.58 J; −30 % tip +0.45 J nominal. The bolt mass is the bigger lever in this model.
- The 27 J aim cannot be reached by efficiency: the shot has at most 19.5 J.
- **Flag for BAL-03/04:** on the rigid path the primary string carries about 915 N per half at 8–9 mm from brace at 154 gr (264 N static peak), because Tp/H ≈ 7 there. Model-dependent estimate, not a load case.

Noticed and fixed: BAL-01's `masses.md` §5 now points to this model (its 95 % now has a generator and is labelled an upper bound). The first launch-time quadrature drifted 1.3 % with the draw step (interpolated v² near release); fixed before submitting (section 5 of the doc).

## Acceptance

| line | status | number | command |
|---|---|---|---|
| bolt speed and efficiency vs bolt mass | PASS | table above, 154–400 gr, plus coupling band and rigid bound | `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29` (doc §3) |
| limiting cases: massless bow 100 %, zero bolt mass = dry-fire speed | PASS | massless: 1.000000 at 154 and 400 gr, v = √(2E/m_b) to 1e-12; zero bolt: 283.43 m/s = √(2E/m_0), 1e-4 g → 283.40 | `python -m pytest -q px2_twin/sims/shot_energy/test_sim.py -k limit` |
| SUP 00:45: start from the latched position; energy = latched − brace; show both until STR-09 | PASS | latched 19.782 − 0.2854 = 19.497 J (CORE-04 19.78, 0.285); full draw 19.762 J shown for comparison; labelled waiting for STR-09 | `-k energy_for_the_shot`; doc §2 |
| SUP 02:25: efficiency and bolt energy vs tip mass, 154 gr and bolt grid; CAD, steel at Al and Ti density, −10/−20/−30 %; J per gram per side; rigid 95 % not quoted as a result | PASS | doc §4 tables; J/g 0.022–0.025 (nominal) to 0.045–0.051 (75 kN) at 154 gr; rigid shown only as a bound in brackets | `python -m px2_twin.sims.shot_energy.study`; `-k tip_cases` |
| SUP 03:50: energy takes latched x and nut-face bend as inputs; results for STR-09 as merged (not merged) and the lowest and highest of the range | PASS, with one limit | 19.497 (highest, reproduced), 18.956 (reproduced from draw_force at x −182.058: 18.9563), 18.766 (lowest, auditor's figure used as input: draw_force cannot change the bend at the latch only) | doc §2; `-k energy_for_the_shot`, `-k given_energy` |
| conservation (lane brief) | PASS | balance residual < 1e-9 J (bookkeeping identity; physical losses listed as not modelled) | `-k balance_closes` |
| convergence: step halved twice (lane brief) | PASS | draw step 0.5/0.25/0.125 mm: v 60.307/60.297/60.299 m/s, eff 0.9307/0.9304/0.9305, time 8.031/8.030/8.030 ms | `python -m px2_twin.sims.shot_energy.study frozen_2026_11_29 out.csv --convergence` |
| tests | PASS | full suite 214 passed; own file 9 passed | `python -m pytest -q` |

## Assumptions

| input | value | label | source |
|---|---|---|---|
| masses (tip, cam, limbs, strings) | BAL-01 as merged | assumed | CAD-01 volume × database density; handoff |
| bow mass referred to the nock | 0.485 g at 2.1 mm … 160.6 g at full draw | simulated | BAL-01 `virtual_mass` |
| limb E | 35 GPa | assumed | preset |
| latched string x | −183.126 | simulated | latch_contact via CORE-04 §7 |
| string + cable EA | 300 kN (150–600) | assumed | 5.13 mm² of fibre × ~110 GPa × 30–100 % cord efficiency; material not chosen |
| decoupling constant κ | 1 (0.5–2) | assumed | order-one; only κ·EA matters |
| steel / Al / Ti densities | 7.7 / 2.70 / 4.43 g/cm³ | assumed | CAD database; Ti-6Al-4V |
| 18.766 J (nut face y 3.4) | input | AUD scratch, not audited | audit STR-09.1 via SUP 03:50 |

## Alternatives considered

| model for the bow's kinetic energy at exit | 154 gr eff | why not / why |
|---|---|---|
| rigid string, bolt leaves at max nock speed | 0.954 | upper bound only: the cam ratio → 0 at brace hands all tip energy back (BAL-01 §5) |
| constant virtual mass (Hickman/Klopsteg) | needs a measured m_v | no measurement; reported instead as what a chronograph calibrates (doc §6) |
| first-order string energy subtracted along the rigid path | diverges near brace | E_s → ∞ as Tp/H → ∞; not a bounded model |
| **rigid path + decoupling at E_s ≥ κ KE_bow (chosen)** | 0.809–0.954 | bounded by the rigid case, meets both limits, one combined assumed parameter whose band is shown |
| 2-DOF time integration with string spring | — | that is BAL-03; doing it here would remove the independent check |

## What I did not do or check

- No dynamic solution: limb modes, hysteresis, friction, string vibration and air are left out, so every efficiency is an upper estimate. BAL-03 decides.
- The decoupling rule is an order-one estimate; its constant is not derived. The band in doc §3 is the honest uncertainty.
- The string is on draw_force's hook pin (y 5.352) through the whole shot; the nut-to-nock change at release is not modelled.
- 18.766 J is not reproduced (draw_force moves the brace when the hook pin y changes: 19.566 J).
- After-shot loads (limb, cam clamp, stops): not computed; the 915 N string tension is a pointer only.
- `sim.py` reads latch_contact's latched x only if a caller passes it (not in `requires`, to keep the brief's DAG); in the engine it uses the CORE-04 value, or full draw for a preset whose curve does not reach it (the output says which).
- Full test suite run once before submitting (SUP note): 214 passed, 0 failed, exit 0 (`python -m pytest -q`). The new plugin runs in every engine run (about 1 s more).

## For the next lane

- BAL-03: compare bolt speed with `launch(path, m_b, s_l)` at the same E; the terms to compare one by one are `KE_string_exit_J`, `KE_bow_retained_by_term_J`, `s_decouple_mm`. The rigid bound is `launch(..., ea_n=None)`. Expect BAL-03 lower; if it is lower by more than 5 % the difference should show up as limb-mode energy and string energy, which this model does not carry.
- BAL-03/04: dynamic string tension near brace (≈ 915 N per half at 154 gr on the rigid path) and the energy left in the bow (1.35 J at 154 gr, 0.57 J at 250 gr, 19.5 J dry fire) are the after-shot inputs to check.
- STR: E_shot is `ShotPath.energy_above_brace(s_L)`; when STR-09 merges with a latched x and a bend model, `launch(..., e_shot_j=...)` takes the new energy directly.
- Plugin output `shot_energy`: `E_shot_J`, `rows` (nominal), `rigid_upper_bound`, `dry_fire_nock_mps`, `latched_source`, `waiting_for`. Checks: `shot_energy_balance_closed` (PASS), `shot_energy_bolt_floor` (PASS at 18.15 J > 11 J; WARN if below, a target not a rule).
