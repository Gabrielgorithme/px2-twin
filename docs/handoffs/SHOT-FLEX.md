# SHOT-FLEX: launch efficiency on p2_sized (study, docs only)

## Verdict (plain)

- **With every loss the twin can simulate, the 154 gr bolt clears the 11 J floor by only 0.28 J at the nominal string
  stiffness.** That is η 0.7835, 11.28 J (`simulated`). The floor needs η ≥ 0.7642.
- **At the soft end of the string's stiffness band it misses: 10.70 J** (η 0.743, `simulated`).
- **Adding the losses nothing simulates yet (`assumed`, about −0.045), the best estimate at 154 gr is η 0.74, 10.64 J,
  0.36 J under the floor.** The band is 0.66–0.80 (9.6–11.4 J). So the floor at 154 gr is more likely missed than met.
  The model cannot settle it: one chronograph shot can (below).
- **250 gr and 400 gr clear the floor:** 12.37 J and 13.03 J simulated, at least 11.6 J and 12.6 J in the best estimate.
  250 gr reaches 10.98 J only if every assumed term is at its worst and the string is at its softest.
- **The limb flexing off its static path costs almost nothing: −0.001 of η** (`simulated`). The model is converged and
  gives BAL-03 back when made rigid. The −0.020 that `efficiency_gap_2026-12-10.md` estimated for this term does not
  happen. The tip assembly's off-path mode (321 Hz) holds only 0.04 J when the bolt leaves. The flex model does not
  belong in the twin.
- **The largest simulated loss is cam-axle friction: −0.018 at μ 0.15** (−0.006 to −0.035 over μ 0.05–0.30). After it
  come the string's own mass (−0.009), hysteresis (−0.004) and limb modes (−0.002).
- Nothing here relaxes 0.77 % or the 11 J floor. Whether a likely 154 gr shortfall is acceptable is Gabriel's call
  (DESIGN_LOCK §2 energy line). The numbers are below.

Labels: `simulated` means run here on the twin's p2_sized shot family, on `assumed` inputs (BAL-01 CAD masses, E 35 GPa
(measured 35.5), string EA, damping ζ 0.05, axle μ, loss factor). `assumed` means a judgement or a value from
literature. Nothing here is measured on PX2.

## What was run

- **Scripts** (`docs/ballistics/shot_flex/`):
  - `flex.py`: the setup and the flex model.
  - `study.py`: the batch, 102 runs.
  - `report.py`: the tables.
  - Results: `shot_flex_results.txt` (tables) and `shot_flex_runs.json` (every run).
- **Setup.** The p2_sized shot family is built exactly as `TwinService.warm` builds it:
  - nock kink: STR-MODEL's sized cord;
  - cam D polylines and the cam mass overrides;
  - length kink from the build definition.
- **Inputs from the cached run_build output** (`scratch/twin_cache/p2_sized_ccae47ac….json`): E_shot 14.394 J
  (nut-held), latched x −183.135, dt 0.5 µs.
  - Seam: BAL-03 re-run on this family gives 48.470 / 39.939 / 32.364 m/s. These are the floor check's own numbers
    (STR-MODEL), to 0.001 m/s.
- **BAL-11 runs.** BAL-11's `simulate_losses`, with its nominal options:
  - 4 fixed-interface modes on 40 elements;
  - 8 string segments;
  - axle μ 0.15;
  - limb_loss (π/4)·η(30 Hz) = 0.0039.
- **Matrix:** each loss alone and all four together, for 154 / 250 / 400 gr at EA 158.9 / 222.5 / 270.2 kN.

## 1. BAL-11's four losses on p2_sized (Δη against BAL-03, `simulated`)

| EA kN | bolt | BAL-03 η | modes | string 8 seg | axle μ 0.15 | hysteresis | all four: η | KE J | v m/s |
|---|---|---|---|---|---|---|---|---|---|
| 158.9 | 154 | 0.7704 | −0.0004 | −0.0088 | −0.0153 | −0.0033 | 0.7434 | **10.70** | 46.31 |
| 158.9 | 250 | 0.8684 | −0.0009 | −0.0082 | −0.0212 | −0.0040 | 0.8349 | 12.02 | 38.52 |
| 158.9 | 400 | 0.9294 | −0.0006 | −0.0054 | −0.0264 | −0.0044 | 0.8931 | 12.86 | 31.49 |
| 222.5 | 154 | 0.8144 | −0.0017 | −0.0085 | −0.0177 | −0.0036 | 0.7835 | **11.28** | 47.54 |
| 222.5 | 250 | 0.8977 | −0.0023 | −0.0100 | −0.0230 | −0.0041 | 0.8592 | 12.37 | 39.07 |
| 222.5 | 400 | 0.9431 | −0.0003 | −0.0052 | −0.0279 | −0.0046 | 0.9053 | 13.03 | 31.71 |
| 270.2 | 154 | 0.8353 | −0.0025 | −0.0075 | −0.0190 | −0.0037 | 0.8035 | 11.57 | 48.14 |
| 270.2 | 250 | 0.9136 | −0.0043 | −0.0122 | −0.0248 | −0.0043 | 0.8710 | 12.54 | 39.34 |
| 270.2 | 400 | 0.9518 | −0.0007 | −0.0045 | −0.0283 | −0.0046 | 0.9150 | 13.17 | 31.88 |

- BAL-11 with every term off gives BAL-03 to Δη 0 in all nine cases.
- Energy residual: at most 7.7 mJ, against the 14.4 mJ tolerance (0.1 % of E).
- The four losses together cost 0.027–0.043 of η. That is close to the sum of the single terms.
- **Sensitivity at 154 gr, EA 222.5, everything else nominal:**

  | case | η | KE |
  |---|---|---|
  | axle μ 0.05 | 0.7951 | 11.44 J |
  | axle μ 0.30 | 0.7663 | 11.03 J |
  | hysteresis at BAL-06's full loop, (π/2)·η(320 Hz) = 0.0324 | 0.7639 | 10.995 J |

  Axle μ and the hysteresis figure each move the result by more than 1 %, and each spans the floor. Limb modes and
  string segments move it by less than 1 %. Those two are negligible, checked.

## 2. Limb flex off the static path: the hand-over loss

**Model** (`flex.py` module doc):
- BAL-03 slaves the tip, cam and limbs to the static family. BAL-11's modes hold the tip clamped.
- What holding β (the string paid out) really constrains: only the axle's motion along the resultant string force n_F.
  At static equilibrium the cam's moments about its axle balance, so turning the cam with the tip does no work on the
  strings to first order.
- So the new modes are those of the limb pair of one side, carrying the rigid tip body (88.7 g: rigid limb tip, tip
  rest, cam), with the root clamped and one constraint: v_axle · n_F = 0.
  - Mode frequencies: 321 / 1016 / 2164 / 3866 Hz.
  - The lowest is the tip body rocking and sliding across the string line. BAL-11 constrains that motion out.
- These modes go into BAL-11's Craig-Bampton equations unchanged:
  - two-way coupled: c = Φᵀ M ψ(β), where M includes the tip body and ψ is the static path's velocity field including
    the tip node;
  - modal damping from the loss factor;
  - geometric stiffness from the clamp load.
- Largest share of the static path's kinetic energy that the modes capture: 0.135. The coupled mass matrix stays
  positive (2c·c/μ ≤ 0.12).

**Result** (`simulated`):

| | flex only Δη | BAL-11 clamped modes Δη | flex + string + axle + hysteresis: η |
|---|---|---|---|
| 154 gr, EA 158.9 / 222.5 / 270.2 | −0.0008 / −0.0012 / −0.0014 | −0.0004 / −0.0017 / −0.0025 | 0.7428 / 0.7840 / 0.8043 |
| 250 gr | −0.0006 / −0.0009 / −0.0012 | −0.0009 / −0.0023 / −0.0043 | 0.8350 / 0.8603 / 0.8720 |
| 400 gr | −0.0009 / −0.0010 / −0.0010 | −0.0006 / −0.0003 / −0.0007 | 0.8927 / 0.9052 / 0.9138 |

- Energy left in the modes when the bolt leaves: 0.044 J at 154 gr, 0.021 J at 250 gr, 0.012 J at 400 gr.
- The energy left in the bow's static-path motion is BAL-03's (tables in `shot_flex_results.txt`).

**Convergence and cross-checks** (154 gr, EA 222.5, flex only; Δη against BAL-03 0.81441):

| check | values | Δη |
|---|---|---|
| modes 2 / 4 / 8 | | −0.00097 / −0.00116 / −0.00126 |
| dt 0.5 / 0.25 / 0.125 µs | | −0.00116 (all three) |
| elements 20 / 40 / 80 | | −0.00117 / −0.00116 / −0.00116 |
| reference β for n_F and the cam angle | 0.3 / 0.5 / 0.8 / 1.0 of the stroke | −0.00134 / −0.00116 / −0.00108 / −0.00106 |
| rigid limit, EI × 10 / 100 / 1000 | | −0.00023 / −0.00006 / −0.00002 |
| clamped interface through the same code | 655 Hz, BAL-11's 655 Hz reproduced | −0.00174 (equals BAL-11's modes run) |
| modal loss factor × 3 | | −0.00133 / −0.00108 / −0.00095 (154 / 250 / 400 gr) |

- The rigid limit → BAL-03.
- The hand-over loss from flex is therefore 0.001 ± 0.0005 of η.
- Why it is small: the tip body's off-path mode is driven only by the part of the static path's acceleration that is not
  along n_F, about 13 % of the moving bow's kinetic energy. Most of that comes back before the bolt leaves.
- Flex and the clamped modes overlap (both are limb vibration), so they are not added. The central figure keeps BAL-11's
  clamped run (0.7835), the more cautious of the two (flex: 0.7840).

## 3. η / KE band against the 11 J floor (E_shot 14.394 J; floor at η 0.7642, 46.95 m/s for a 9.979 g bolt)

**Terms nothing simulates** (`assumed`, from `efficiency_gap_2026-12-10.md` §3c, with its tip term replaced by the
simulated −0.001 above):

| term | central Δη | worst Δη |
|---|---|---|
| full-loop hysteresis instead of (π/4)·η | −0.010 | −0.030 |
| cam off its static angle | −0.005 | −0.020 |
| string on the rail | −0.010 | −0.020 |
| nut release | −0.010 | −0.020 |
| out-of-plane motion | −0.010 | −0.030 |
| **sum at 154 gr** | **−0.045** | **−0.120** |

These are scaled ×0.6 at 250 gr and ×0.35 at 400 gr (`assumed`: less of the energy passes through the bow).

| bolt | EA kN | simulated η (KE) | best estimate η (KE, margin) | worst | v best, m/s |
|---|---|---|---|---|---|
| 154 | 158.9 | 0.743 (10.69 J) | 0.698 (10.04 J, −0.96) | 0.623 (8.96 J) | 44.9 |
| **154** | **222.5** | **0.784 (11.28 J, +0.28)** | **0.739 (10.64 J, −0.36)** | 0.664 (9.56 J) | **46.2** |
| 154 | 270.2 | 0.804 (11.58 J) | 0.759 (10.93 J, −0.07) | 0.684 (9.85 J) | 46.8 |
| 250 | 158.9 / 222.5 / 270.2 | 0.835 / 0.860 / 0.872 | 0.808 / 0.833 / 0.845 (11.63 / 11.99 / 12.16 J) | 10.98 / 11.35 / 11.52 J | 38.5 (nominal) |
| 400 | 158.9 / 222.5 / 270.2 | 0.893 / 0.905 / 0.914 | 0.877 / 0.889 / 0.898 (12.62 / 12.80 / 12.93 J) | 12.24 / 12.42 / 12.55 J | 31.4 (nominal) |

(Simulated η here is the flex + three losses row; the all-four BAL-11 row is within 0.001.)

**154 gr margin.**
- Simulated: +0.28 J (+2.5 %) at nominal EA, −0.30 J at the soft EA.
- Best estimate: −0.36 J. The floor is met only if the unmodelled terms total less than −0.020, or EA is at the
  stiff end.

**Against the evidence band** at this build's 2.16 gr/lbf (`efficiency_gap` §3: 0.55 / 0.70 / 0.86):
- The best estimate, 0.74, sits inside it and 0.04 above the mid.
- The gap §3 left between the twin and the mid is now: 0.814 → 0.784 from BAL-11 (simulated), → 0.783 from flex
  (simulated), → 0.74 from the assumed terms.

## 4. Recommendation

**Which η the twin's floor check should read.**
- Today it reads BAL-03 lumped (0.814, 11.72 J). That leaves out −0.031 that the repo already simulates.
- It should read BAL-11 with the four losses at nominal (`losses_study.NOMINAL`), at the build's nominal EA:
  **0.7835, 11.28 J → PASS by 0.28 J**.
- Its note should also give the soft-EA value (10.70 J) and the axle-μ band (11.03–11.44 J).
- The 11 J limit and the PASS/WARN rule stay as they are.

**Follow-up edit list (not done here: docs only):**
1. `px2_twin/sims/shot_dynamics/sim.py`: an optional losses row per bolt. Reuse `simulate_losses` with
   `losses_study.NOMINAL` on the run's own family, about 10 s per bolt. Bump the version.
2. `px2_twin/core/targets.py` `bolt_energy_floor_target`: read that row's least KE. Note the soft-EA KE and the
   BAL-03 value beside it. Label it `simulated`. Same limit, same status rule.
3. `tests/`: a seam test. The losses row with every option off equals the BAL-03 row; `test_losses.py` already checks
   the equations.
4. Do **not** add the flex model to the twin: −0.001 of η, under the axle-μ uncertainty by a factor of 15.
5. Model terms still missing, by expected size:
   - string on the rail and flight groove: needs the normal force from the bolt-rail geometry;
   - nut release over finite time: string sliding off the claws;
   - cam turning off its static angle: one cam DOF on the string and cable stiffnesses, 950–1640 Hz;
   - out-of-plane string wave.
   Each is −0.005 to −0.03, `assumed`. Only the chronograph result says whether any is worth building.

**What Gabriel's chronograph shot and luggage-scale draw curve settle** (`efficiency_gap` §4):

*Step 1: chronograph only.*
- Weigh a 154 gr bolt and take 5–10 shots.
- **≥ 46.95 m/s (154.0 fps) at 9.979 g, scaled by √(9.979 / m), means the floor is met, whatever η is.**
- Expected speeds:

  | case | v (m/s) |
  |---|---|
  | BAL-03 | 48.47 |
  | BAL-11, all four losses | 47.54 |
  | best estimate | 46.2 |
  | worst | 43.8 |

- Read against these bands:
  - **≥ 47.3 m/s**: BAL-11's model holds; the floor check above is right.
  - **45.5–47.3 m/s**: the unmodelled terms are about as estimated. Below 46.95 m/s the floor is missed, by up to
    0.7 J at 45.5 m/s, and Gabriel decides.
  - **< 45 m/s**: a large loss is missing. Look first at the axle (bushing) and the string on the rail.

*Step 2: draw curve.* Luggage scale every 10 mm to the latched position, through a nut-wide fixture.
- It turns the speed into η ±0.02, and replaces the `assumed` E (measured 35.5 GPa on a blank) with the bow's own
  stored energy.
- A let-down curve on the same session gives PX2's own hysteresis plus static friction. That is the second-largest
  uncertainty after axle μ.
- A second bolt (250 or 400 gr) separates the mass-dependent losses from the others.

## Decisions

1. **Flex model formulation:** tip-free modes with one constraint (v_axle · n_F = 0), fed to BAL-11's existing
   Craig-Bampton code through its `modes=` argument.
   - Alternatives: a new 3-DOF tip and cam integrator; or a one-way base-excitation estimate.
   - Why: it reuses audited equations, including the energy accounting and the guards. It is two-way coupled. It gives
     exact seams: clamped → BAL-11 (655 Hz, Δη −0.00174 reproduced), and rigid → BAL-03. It disturbs no twin code.
   - Its approximations are stated in §2 and in the module doc: straight beam; modes at one reference β, checked
     ±0.0003 over 0.3–1.0 of the stroke; cam held at its static angle relative to the tip.
2. **E_shot and the latched x come from the cached run_build JSON, not a fresh run_build.**
   - The cache key had changed with code since 12-11, and a cold rebuild did not finish in 5 min on the shared PC.
   - The BAL-03 re-run on the freshly built family reproduces the floor check's speeds to 0.001 m/s, so the cached
     inputs are the current ones.
3. **Central simulated η = BAL-11 all four at nominal (0.7835), not flex + three (0.7840).** Both terms model limb
   vibration and overlap, so they are not added. I took the more cautious one; the difference is 0.0005.
4. **The unmodelled terms are EFFICIENCY_GAP §3c's own `assumed` list, minus its tip term (now simulated), scaled down
   for heavier bolts.** No new assumed term was invented.
5. **No floor or strain change proposed, no `needs_human`.** The study's deliverable is the numbers.
   - At nominal EA the simulated floor is met (+0.28 J). The best estimate misses (−0.36 J).
   - The spec and DESIGN_LOCK §2 leave that call to Gabriel, with the chronograph as the deciding test.
