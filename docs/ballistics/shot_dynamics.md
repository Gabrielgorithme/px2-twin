# PX2 launch: time-domain model (BAL-03)

Date 2026-12-01. Lane BAL, task BAL-03. Preset `frozen_2026_11_29` (20 × 5 mm limbs, E 35 GPa assumed), CAD export `2026-11-30_v1` masses through BAL-01. Frame B (mm, N, J, g; speeds in m/s).

- Code: `px2_twin/sims/shot_dynamics/model.py` (the model), `build.py` (its inputs from draw_force and BAL-01), `sim.py` (plugin `shot_dynamics`, requires `draw_force`, `latch_contact`, `shot_energy`), `schema.py`, `study.py` (every table below), `test_sim.py` (9 tests).
- Regenerate, single process each, they can run side by side (Winder this session: about 8, 6 and 1 min):
  - `python -m px2_twin.sims.shot_dynamics.study docs/ballistics/shot_dynamics_study_frozen_2026_11_29.txt docs/ballistics/shot_dynamics_sweep_frozen_2026_11_29.csv`
  - `python -m px2_twin.sims.shot_dynamics.study --convergence docs/ballistics/shot_dynamics_convergence_frozen_2026_11_29.txt`
  - `python -m px2_twin.sims.shot_dynamics.study --axle-friction docs/ballistics/shot_dynamics_axle_friction_frozen_2026_11_29.txt`

**Provenance.** No measurement exists. Every result is `simulated`, on `assumed` inputs: BAL-01 masses (CAD volume × database density), string EA, string damping ratio ζ, rail friction μ_r, limb E (preset), the nock width, the pin friction μ. The energies 19.567 / 19.458 J and the build string are STR-11's as merged (`docs/strings/cad_string_path.md` §9, `cad_string_path_metrics.json`; simulated, E assumed). Nothing here is validated.

**Revised after audit BAL-03.1 (rework).**
- F1: the plugin (engine, scorecard, timeline) now starts from the nut-held energy of the preset's own string, not from shot_energy's 5.352-kink figure (section 2).
- F2: the cable tension and the axle load now include the cam's inertia, from Newton–Euler on the cam; the load on the limb at the clamp is its own quantity. The first build's "axle load" was the string force on the cam (section 4).
- F3: every efficiency is an upper estimate and is set against BAL-06's evidence band; the chronograph recipe has a branch for readings below the model's band; BAL-02 and BAL-03 share the bow model (sections 3, 9).
- F4: draw_force's step and the stretch table's grid are halved twice as well as dt; the dry fire is read at the exact brace crossing (section 7).
- Found while doing it: the exit partition was taken at the end of the run, not at exit (fixed, section 5); the second derivative of the pose near brace needed a fit (section 1); the bow mass held near brace makes a jolt before brace that the convergence study exposes (section 7).

## Result (EA 300 kN, ζ 0.05, rail μ 0.2, nock half-width 1.25, build string, E 19.567 J rigid)

Upper estimates: no limb modes, no hysteresis, no bore friction in the dynamics (section 9).

| bolt | v m/s (fps) | KE J | η (upper est.) | t exit ms | Tp stop peak N/half @ draw mm | Ts N/cable | axle (cam on pin) N | clamp (tip on limb) N | left in bow at exit J |
|---|---|---|---|---|---|---|---|---|---|
| 154 gr (9.98 g) | 58.375 (191.5) | 17.003 | 0.869 | 8.189 | 1120 @ −3.87 | 1313 | 1969 | 1430 | 2.348 |
| 250 gr (16.20 g) | 47.446 (155.7) | 18.233 | 0.932 | 8.618 | 706 @ −3.05 | 828 | 1243 | 906 | 1.129 |
| 400 gr (25.92 g) | 38.082 (124.9) | 18.795 | 0.961 | 9.225 | 440 @ −3.24 | 518 | 779 | 570 | 0.536 |
| dry fire, at the nock's brace crossing | 149.83 | – | – | 7.311 | 1605 (band 1600–1650, section 7) | 1880 | 2816 | 2042 | 18.857 |

Static at the latch on the same string: Tp 259.8 N per half, Ts 353.4 N per cable, axle 607 N (no inertia at rest). Time zero is sear release. "Draw" is the nock's draw s: 0 at brace, negative past brace. The stop peak is the largest value while the bow is at or past brace, where the string stops the limbs and cams (section 4). Every row also loses 0.1075 J at t = 0 (section 1). All `simulated`.

**The engine run of the frozen preset** (the preset's own handoff string, nut-held 18.712 J on its 6.5 mm nut, nock kink 3.0): 57.187 / 46.494 / 37.346 m/s at 154 / 250 / 400 gr (section 2).

## 1. Model

Two degrees of freedom, both sides symmetric, plan view. The `model.py` docstring has the equations.

- **Bow**: β = string paid out by the cam. Limbs and cams move through draw_force's static family solved **with the string bent at the nock** (`DRAW_SIM.solve_at_string_x(..., kink_y=<nock half width>)`, SUP 05:50). Cam pose, tangent points, limb shape, Tp and Ts are the family's at β. Kinetic energy ½ μ(β) β̇², μ = BAL-01's bow mass referred to the nock / (dβ/ds)².
- **Nock** at draw s. Mass = BAL-01's primary-string term (0.42 g), plus the bolt while the string pushes it.
- **String**: exact plan-view length of each primary half (nock arc → span → cam wrap) from draw_force's own wrap routine, tabulated on (β, s) and splined. Stretch δ = L(s, β) − L on the family. T = Tp(β) + k(β) δ + c δ̇ ≥ 0, with k = EA / (Lp + (Ts/Tp)² Ls): the primary half in series with its cable through the cam ratio of the state.
- Forces derive from one potential V = U_c(β) + 2 Tp δ + k δ². U_c is rebuilt from the family's equilibrium and matches draw_force's U within 0.30 mJ (`Uc_residual_J`).
- **Internal loads (audit BAL-03.1 F2).** The cam and the limb tip are slaved to β, so their accelerations are known at every step: a = x′(β) β̈ + x″(β) β̇², with x′, x″ from a local quadratic fit over ±1 mm of β on the family (finite differences over the 0.005 mm spacing near brace turned solver noise into kilonewtons; found while building this). Newton–Euler on the cam (BAL-01: 19.168 g, 7 710 g·mm² about the axle, CoM (−2.39, 0.43) mm in the cam frame):
  - cable tension from the moment about the axle: I_A α + m_c (r_c × a_A) = Tp·dp + Ts·ds (dp, ds draw_force's signed lever arms);
  - **axle load** = load of the cam on its axle pin = string + cable force on the cam − m_c a_CoM;
  - **clamp load** = load of the tip assembly on the limb = axle load − m_rest a_rest (tip rest 43.893 g: clamps, spacer, 6X25 pin, screws; CoM 5.18 mm from the axle in the tip frame);
  - limb-end load = clamp load − the inertia of the rigid 50 mm limb tip (18.18 g), at the end of draw_force's free limb.
  These are outputs: the dynamics already carry the cam's inertia in μ, and the stretch split between string and cable stays at the static cam ratio. At the nominal draw step the cable tension never goes below 1.0 N in the bolt runs and 12 N in the dry fire: the cable stays taut, so the cam-slaved kinematics hold. (At finer draw steps the pre-brace jolt of section 7 drives the dry fire's cable negative for a few microseconds: an artefact, not a slack cable.)
- Losses: string damper c = ζ √(2kμ) (as BAL-02); rail friction μ_r m_b g on the bolt; optional limb hysteresis (0 nominal). Bore friction on the axle pin is estimated after the fact (section 8), not fed back.
- **Release**: instant at t = 0. The bow starts at rest where U_c − U_brace = E (the nut-held latched energy, an input); the nock starts at the latched x −183.135. The bolt leaves when the string would pull it back. A re-contact is inelastic. The run ends when the bolt is gone for good, the nock is past brace moving rearward and the bow has turned back (β rising), or 3 ms after the last separation. A dry fire stops at the nock's brace crossing, every value interpolated to s = 0 exactly; past brace is BAL-04's (decision BAL 2026-12-01).
- RK4, fixed step 0.5 µs.

**The release.** The build string's length is defined on the nut (kink y 3.5236, Lp 184.810, STR-11). The nock is narrower (half-width 1.25), so the string goes slack when the nut lets go: at the latched x the nock-path family holds 18.685 J, not 19.567 J. The bow runs free for **0.909 ms** (EA 300 kN) before the string comes taut. The model's potential puts the string strain Tp²/k inside U_c, so **0.1075 J** leaves the model at t = 0 (term `released_at_release_J`; in reality it goes into string motion, not modelled). Under the unstretched-length convention that is the string's strain energy at the latch (19.458 − 0.1075 = 19.35 J, STR-11's limb energy). Under the loaded convention the limbs hold the full 19.567 J and the strain sits on top, so the model takes the 0.1075 J out of the limbs: about −0.28 % on bolt speed for the rigid rows (audit BAL-03.1 observation 1).

**Not modelled**: limb vibration modes, the cam turning relative to the tip, nut and sear dynamics, string transverse waves, string friction on the nock, bore friction in the dynamics, the string-on-rail normal force (rail friction acts on the bolt's weight only, about 0.02 N; audit observation 3), air, motion in y and z.

**Session-1 numbers are void** (a spline bug past brace; regression test `test_past_brace_table_is_bounded`).

## 2. Energy for the shot

**Build case (the study).** draw_force treats Lp and Ls as fixed lengths in every state, and the CAD does not say whether they are loaded or unstretched lengths (STR-11 §9, merged). Both conventions are carried:

| convention (limb E 35 GPa) | E J | 154 gr v / η | 250 gr | 400 gr | dry fire at brace |
|---|---|---|---|---|---|
| rigid = loaded lengths (nominal) | 19.567 | 58.375 / 0.869 | 47.446 / 0.932 | 38.082 / 0.961 | 149.83 |
| unstretched, EA 300 kN | 19.458 | 58.237 / 0.870 | 47.333 / 0.933 | 37.988 / 0.961 | 149.54 |
| unstretched, EA 600 / 150 / 75 kN | 19.512 / 19.351 / 19.140 | sweep CSV | | | |

The convention moves bolt speed by 0.2–0.3 % at EA 300 kN and 0.9 % at 75 kN; efficiency barely moves. Limb E 30 / 40 GPa (16.771 / 22.362 J, STR-11): 54.40 / 62.02 m/s at 154 gr, 44.06 / 50.56 at 250 gr, 35.29 / 40.67 at 400 gr (study §5).

**Engine case: the plugin (audit BAL-03.1 F1).** The plugin starts from the nut-held state of the preset's own string: one `DRAW_SIM.solve_at_string_x(design, cad, [x_latched], kink_y=<nut>, length_kink_y=<the preset's>)`, limb energy above brace. The nut kink is an input with its provenance (`nut_kink_source`): the preset's nut half-width plus the CAD's offset of the kink-arc centre above the NutV2 side face (`2026-12-01_asbuilt.json`: arc 3.5236 on a face at 3.4, offset 0.1236; STR-11's construction). The frozen preset leaves `latch.nut_thickness_mm` None, so latch_contact's legacy rule gives 6.5 mm and kink 3.3736 (the frozen-design nut); the as-built presets carry 6.8 mm, kink 3.5236. A caller can give `nut_kink` or `e_shot_j`; if the probe failed, `E_shot_nut_held` is False and the basis says what was used.

Frozen preset, handoff string (Lp 186.496), latched x −183.135, study §0:

| holder | kink | E J | nut force N | 154 gr | 250 gr | 400 gr | dry fire |
|---|---|---|---|---|---|---|---|
| frozen-design nut (the engine) | 3.3736 | **18.712** | 489.0 | 57.187 | 46.494 | 37.346 | 145.82 |
| today's NutV2 | 3.5236 | 18.770 | 490.6 | 57.262 | 46.556 | 37.394 | 145.98 |
| draw_force's 5.352 kink (BAL-02's path; the first build) | 5.352 | 19.501 | 511.7 | 58.198 | 47.325 | 37.999 | 147.95 |

The as-built preset `asbuilt_2026_12_01` (nut 6.8 mm → kink 3.5236, tang 2.5 → nock 1.25, still the handoff string: no string field in a preset yet, CORE-26) runs through the engine at 18.770 J: 57.288 / 46.512 / 37.307 m/s, dry fire 147.43 m/s at brace, both checks PASS (scratch engine run, 56 s).

STR-11 §0 gives 18.712 / 18.770 / 19.501 J for the same three: the plugin reproduces them (test `test_plugin_starts_from_nut_held_energy`). The first build's engine figures were 1.8 % fast in speed (1.6 % against today's nut) and 0.79 J (4.2 %) high in energy. Nock kink 3.0 is half the frozen preset's 6.0 mm tang (schema default); against a 3.3736 nut the string starts only partly unloaded, not slack.

## 3. Against BAL-02, term by term

BAL-02 (merged) is an energy balance with a first-order closure for what the bow keeps, plus a direct 2-DOF solution of its own idealised system (`reference_2dof`). Both models on the same E (19.501 J, draw_force's path: handoff string bent at 5.352), EA 300 kN, ζ 0.05. Bolt speed, m/s:

| step | 154 gr | 250 gr | 400 gr | dry fire |
|---|---|---|---|---|
| BAL-02 reference_2dof (its own code) | 58.32 | 47.44 | 38.13 | 147.36 |
| a. BAL-02's system in this code (demand G(s) − β, k held at brace, no rail friction) | 58.321 | 47.446 | 38.138 | 147.37 |
| b. + k(β), the cam ratio of the state | 58.297 | 47.435 | 38.136 | 147.30 |
| c. + exact string length from draw_force's wrap routine | 58.164 | 47.391 | 38.126 | 146.01 |
| d. + rail friction μ 0.2 = this model on BAL-02's path | 58.159 | 47.385 | 38.113 | 146.01 |
| BAL-02 result (closure, as merged) | 57.48 | 47.27 | 38.10 | – |
| **d against BAL-02's result** | **+1.18 %** | **+0.24 %** | **+0.03 %** | – |
| build case (Result table) against BAL-02's result | +1.56 % | +0.37 % | −0.05 % | – |

Row (a) reproduces an independently written code to 0.002 % (test `test_reproduces_bal02_reference_system`). The terms at 154 gr: k(β) −0.02 m/s; exact geometry −0.13 m/s (the launch Tp peak moves later and higher, 1017 → 1043 N); rail friction −0.005 m/s; the rest of the 1.2 % is BAL-02's closure against its own reference (−1.4 %, `docs/ballistics/shot_energy.md` §3). The build case adds the STR-11 string (19.567 against 19.501 J) and the nock path (+0.04 m/s).

**What the agreement means.** BAL-02 and BAL-03 share the bow model: the same static family, the same BAL-01 masses, the same string springs. Their agreement within 1.6 % checks the code (closure against an exact integration, idealised against exact geometry), not the physics both leave out. Neither has limb vibration modes, hysteresis (0 in both nominals) or bore friction in the dynamics, so neither can answer BAL-06's question of how much of the bow's kinetic energy goes into limb vibration (`docs/ballistics/efficiency_evidence.md` §3, finding 2). That goes to BAL-04, whose acceptance already asks for the limb strain during the ringing after departure (decision BAL 2026-12-01).

**In the engine** the check `shot_dynamics_vs_energy_balance` compares the plugin with shot_energy at the same bolt. They now start from different energies (18.712 J nut-held against BAL-02's 19.501 J), so its note splits the difference: −1.98 % at 400 gr, of which −2.04 % is the start energy and +0.07 % the models (+1.56 % at 154 gr). PASS (≤ 5 %).

**Force path: nock width.** Same build string and E, nock half-width 1.25 / 3.5236 (the nut) / 5.352:

- 154 gr: 58.375 / 58.337 / 59.95 m/s
- 250 gr: 47.446 / 47.503 / 43.73 m/s
- 400 gr: 38.082 / 38.194 / 37.22 m/s

Between 1.25 and 3.5236, bolt speed moves under 0.3 %. **The 5.352 rows on the build string are non-physical** (audit observation 2): a nock wider than the nut would start the string stretched to 2663 N per half against 260 N static. They bound nothing (η 0.60–0.94 at random; a dry fire that reaches brace in 3.8 ms) and are printed only because SUP 05:50 asks for the value. The physical 5.352 case is the handoff string (row d).

The nock width is `assumed`: half of `latch.bolt_nock_tang_width_mm`. No bolt or nock part exists in the CAD; BAL-08 designs it, CAD-11 or Gabriel gives the width.

## 4. Peak loads against static

Per primary half (Tp), per cable (Ts), per side for the forces. **Stop peak**: the largest value while the bow is at or past brace, i.e. while the string stops the limbs and cams. That is where every bolt run peaks, 0.08 ms after exit and 3–4 mm of nock past brace, and it is what these tables quote. Before brace the loads that carry the bow's acceleration also see a numerical jolt from the held bow mass (section 7); those pre-brace maxima are in the study file and are not loads.

Four forces, from the outside in:

| quantity | what it is | for which part |
|---|---|---|
| cam load | string + cable force on the cam (the first build's "axle load") | – |
| **axle load** | cam on its axle pin = cam load − m_cam a_CoM | the 6X25 pin and the cam clamp screws, fix list #14 (sized for about 1.2 kN × 0.49 ≈ 590 N of axle force, handoff §8) |
| **clamp load** | tip assembly on the limb = axle load − tip-rest inertia | the limb where the clamp grips it |
| limb-end load | clamp load − rigid limb tip inertia | the free limb (draw_force's tip) |

Build case, stop peaks, against the static values (string at the latch 259.8 N per half, cable 353.4 N, axle 607 N):

| bolt | Tp / static | Ts / static (static ratio would give) | cam load | axle load / 590 N (#14) | clamp load / 607 N | limb end |
|---|---|---|---|---|---|---|
| 154 gr | 1120 N, 4.3× | 1313 N, 3.7× (1494) | 2288 | **1969 N, 3.3×** | 1430 N, 2.4× | 1324 |
| 250 gr | 706 N, 2.7× | 828 N, 2.3× (941) | 1442 | **1243 N, 2.1×** | 906 N, 1.5× | 838 |
| 400 gr | 440 N, 1.7× | 518 N, 1.5× (587) | 901 | **779 N, 1.3×** | 570 N, 0.94× | 526 |
| dry fire, at the nock's brace crossing | 1605 N, 6.2× | 1880 N, 5.3× | 3276 | **2816 N, 4.8×** | 2042 N, 3.4× | 1893 |

The cam's inertia takes 12 % off the cable tension (I α 144 N and the CoM term 37 N at 154 gr) and 20 % off the axle load against the first build at 154 gr (2460 → 1969 N): the lower cable takes the cam load from 2460 to 2288 N (−7 %), the cam's own inertia takes it to 1969 N (−14 %). The auditor's 2166 N kept the static cable. The tip rest takes another 27 % between the pin and the limb. The first build's "4.2× at #14" is 3.3× (pin) at 154 gr; add the draw-step drift of section 7 (+0.9 % on the axle load) for a design figure. **The cam clamp screws (#14) see 3.3× the axle force they were sized for with a 154 gr bolt, 2.1× at 250 gr, 1.3× at 400 gr, and 4.8× in a dry fire before the bow is even stopped (after brace: BAL-04).** The limb pockets at the root carry the limb-end load less the free limb's own inertia, not computed here; the clamp load bounds the force at the tip (all accelerations at the stop point along the string force: audit BAL-03.1 sign check). Neither part is re-checked here.

Tp stop peak against bolt mass and EA (sweep CSV, rigid E, column `Tp_stop_N`; `pin_stop_N`, `clamp_stop_N`, `Ts_stop_N` beside it), N per half:

| Tp stop N/half (axle, clamp N) | 75 kN | 150 kN | 300 kN | 600 kN | 1200 kN |
|---|---|---|---|---|---|
| 154 gr | 889 (1562, 1135) | 1032 (1813, 1317) | 1120 (1969, 1430) | 1155 (2029, 1474) | 1184 (2079, 1510) |
| 200 gr | 775 (1364, 992) | 855 (1504, 1093) | 884 (1555, 1131) | 891 (1567, 1139) | 932 (1640, 1192) |
| 250 gr | 670 (1180, 860) | 706 (1244, 906) | 706 (1243, 906) | 714 (1258, 916) | 772 (1360, 990) |
| 300 gr | 582 (1027, 749) | 590 (1040, 759) | 586 (1035, 755) | 605 (1067, 778) | 668 (1178, 858) |
| 350 gr | 510 (901, 658) | 500 (884, 646) | 503 (889, 649) | 529 (935, 682) | 593 (1047, 764) |
| 400 gr | 450 (796, 582) | 434 (768, 562) | 440 (779, 570) | 471 (833, 609) | 539 (952, 696) |
| dry fire at brace | 695 (1223, 890) | 1062 (1865, 1354) | 1605 (2816, 2042) | 2400 (4207, 3048) | 3545 (6211, 4498) |

The Tp range over EA 75–1200 kN is 889–1184 N at 154 gr, 670–772 N at 250 gr, 434–539 N at 400 gr (audit observation 5: the first report gave 250 gr to 600 kN only). A stiffer string raises every stop peak; from 600 to 1200 kN the dry fire at brace goes from 2400 to 3545 N per half.

Audit BAL-02.1's scratch model found 1034–1338 N per half, 2–3 mm past brace, at 154 gr and 650–700 N at 250 gr.

## 5. Where the energy goes at exit (for BAL-04)

At the instant the bolt leaves (dry fire: at the nock's brace crossing), J, EA 300 kN, E 19.567 (sweep CSV `left_at_exit_J` and its parts). The first build took this partition at the end of the run (0.1–3 ms later), after the string had already handed some of it back; fixed. The end-of-run partition is in `end_partition_J`.

| bolt | bolt KE | bow KE | bow PE | stretch | nock KE | left total | damping + friction |
|---|---|---|---|---|---|---|---|
| 154 gr | 17.003 | 0.061 | -0.059 | 1.622 | 0.724 | 2.348 | 0.109 |
| 200 gr | 17.759 | 0.012 | -0.049 | 1.060 | 0.582 | 1.605 | 0.096 |
| 250 gr | 18.233 | 0.001 | -0.040 | 0.689 | 0.478 | 1.129 | 0.097 |
| 300 gr | 18.509 | 0.000 | -0.033 | 0.475 | 0.404 | 0.847 | 0.103 |
| 350 gr | 18.679 | 0.000 | -0.028 | 0.341 | 0.350 | 0.663 | 0.113 |
| 400 gr | 18.795 | 0.000 | -0.024 | 0.252 | 0.308 | 0.536 | 0.123 |
| dry fire | 0.000 | 11.465 | -0.074 | 2.701 | 4.764 | 18.857 | 0.604 |

**At exit the bow is already almost stopped** (bow KE 0.06 J at 154 gr, nil from 250 gr up; bow PE slightly negative, i.e. just past brace). What the bolt did not take sits in the string: stretch (1.62 J at 154 gr) and the string's own motion with the nock (0.72 J). In the next 0.1–0.3 ms the string hands it back to the limbs and cams (end of run at 154 gr: bow KE 0.95 J, stretch 1.40 J), which is the stop peak of section 4. For BAL-04 the after-shot energy to absorb is the "left total" column; the dry fire reaches brace with 18.86 J still in the bow, 11.47 J of it bow kinetic energy.

Each row's sum plus losses plus 0.1075 J equals E, to within the energy residual (section 7). "Damping" is the string damper plus rail friction to exit.

## 6. Bolt mass

Gabriel (2026-12-01): 154, 250 and about 400 gr side by side. BAL-08 designs the bolts. Upper estimates (section 9).

| | 154 gr | 250 gr | 400 gr |
|---|---|---|---|
| bolt energy J (upper est.) | 17.00 | 18.23 | 18.80 |
| speed m/s (upper est.) | 58.4 | 47.4 | 38.1 |
| Tp stop peak N/half | 1120 | 706 | 440 |
| axle load N (#14 at 590) | 1969 | 1243 | 779 |
| left in the bow at exit J | 2.35 | 1.13 | 0.54 |

**Recommendation: at least 250 gr.**

- From 154 to 250 gr the bolt gains 1.23 J (+7 %) and every after-shot load falls by about 37 %.
- 400 gr gains another 0.56 J and brings the string down to 1.7× static. It is the better choice for the bow if a trajectory at 38 m/s is acceptable (external flight is out of scope).
- 154 gr is the worst case for the string, cams and clamp screws short of a dry fire.
- The losses this model leaves out (limb modes, hysteresis, friction) grow with speed, so the real gap between 154 and 250 gr is larger, not smaller.

**Heavy-bolt limit.** On the nut path (string taut at release), efficiency goes to 1 as the bolt mass grows: 0.9966 / 0.9989 / 0.9997 at 3000 / 10000 / 30000 gr, lossless. On the nock 1.25 path it does not: the string snaps taut after 0.91 ms of slack and rings; at 3000 gr the damper takes 0.475 J (0.081 J on the nut path) on top of the 0.1075 J at release, η 0.968. A nock as wide as the nut recovers about 2 % at heavy bolts and nothing at 154 gr. Decision BAL 2026-12-01 moved the 0.98 heavy-bolt test onto the taut-release path; the threshold is unchanged.

## 7. Conservation and convergence

**Energy.** The residual is kinetic + potential + losses at every recorded instant, minus the start energy. Stated tolerance 0.1 % of E (19.6 mJ); the plugin check `shot_dynamics_energy_conserved` FAILs above it. Nominal runs: at most 0.12 mJ with a bolt, 0.97 mJ in dry fire; whole sweep at most 5.1 mJ. The exit partition sums to E within the same residual (test `test_energy_conserved_154_and_dry_fire`, 2 mJ).

**Every solver step halved twice** (audit BAL-03.1 F4; study §4 and the convergence file):

- **dt 1 / 0.5 / 0.25 µs** (study §4): bolt runs identical to 0.001 m/s and 0.1 N (154 gr: v 58.375 ×3, Tp 1120.5 ×3, axle 1968.7 / 1968.7 / 1968.6 N); dry fire at brace 149.822 / 149.832 / 149.833 m/s, Tp 1604.5 / 1604.9 / 1604.9 N. The first build read the dry fire at the last step before brace and moved 1586 / 1598 / 1605 N with dt; it is now interpolated to s = 0.
- **Stretch-table s grid 1/2 → 0.5/1 → 0.25/0.5 mm** (draw step 0.5): bolt runs hold to 0.003 m/s and 0.3 N (154 gr: v 58.375 / 58.376 / 58.378, Tp 1120.5 / 1120.5 / 1120.3, axle 1968.7 / 1968.6 / 1968.4, clamp 1429.5 / 1429.5 / 1429.3). The dry fire at brace does not hold: Tp 1604.9 / 1612.0 / 1625.8 N, axle 2816 / 2828 / 2852 N (+1.3 %, increments growing). The reason is in the geometry: at the brace crossing the nock passes the point where the primary leg is square to the rail, and δ(s) has a slope kink there (dδ/ds jumps from −0.025 to 0, scratch check against draw_force's `_primary_wrap`). A bicubic spline rounds the kink by about one grid cell. **Quote the dry fire at brace as Tp 1600–1650 N, axle 2800–2900 N.** The bolt-run stop peaks lie 3–4 mm past the kink and are not affected.
- **draw_force's draw step 0.5 / 0.25 / 0.125 mm with the elastica steps 60 / 120 / 240** (wrap grid refined with it): speeds hold (58.375 / 58.368 / 58.366); the stop peaks rise and converge: 154 gr Tp 1120.5 / 1124.7 / 1126.1 N, axle 1968.7 / 1981.3 / 1985.7 N, Ts 1313.0 / 1319.9 / 1322.2 N, clamp 1429.5 / 1442.6 / 1447.1 N; 250 gr Tp 705.6 / 709.5 / 710.9 N; 400 gr 440.2 / 443.4 / 444.4 N. The increments shrink by 3×: the limit is about +0.6 % above the nominal for Tp, +0.9 % for the axle load and +1.3 % for the clamp load. The finest draw step with the finest wrap grid together changes nothing further (convergence file, last block). **For design, add 1 % to the stop peaks (1.5 % to the clamp load).** The cause is the bow mass held below 3.5 mm of draw: 63.035 / 63.726 / 63.974 g with the step (the first family point at or above 3.5 mm moves with the step, and μ(s) is steep there).
- **The held bow mass also makes a jolt before brace.** Between 3.5 and 5 mm of draw, BAL-01's ±2 mm derivative window is one-sided and μ(s) falls from about 64 to 62.3 g in 0.06 mm of β; at the hold the slope μ′ jumps, and the term −½ μ′ β̇² (β̇ about 22 m/s in a dry fire) gives the bow a jolt. It is energy-consistent (speeds and residuals hold) but it shows in every load that carries the bow's acceleration, and it grows as the draw step shrinks: the dry fire's pre-brace clamp maximum 3989 / 8325 / 9375 N with the cable going to −538 N; at 154 gr the pre-brace clamp maximum 1430 / 1843 / 2064 N at 7.90 ms. These are not loads. That is why section 4 quotes the stop peaks (bow at or past brace), which converge (above). A smooth μ(β) near brace needs BAL-01's referred mass computed from the brace-family kinematics (audit BAL-03.1 estimated about 64 g at brace); request to the BAL owner of BAL-01 is in the report.

## 8. Sensitivities

Study §5. Bolt KE in J at 154 / 250 / 400 gr; nominal 17.003 / 18.233 / 18.795.

| change | 154 gr | 250 gr | 400 gr |
|---|---|---|---|
| rail μ 0 / 0.4 | 17.005 / 17.000 | 18.238 / 18.229 | 18.808 / 18.782 |
| ζ 0.02 / 0.2 | 16.996 / 17.092 | 18.221 / 18.225 | 18.895 / 18.775 |
| limb hysteresis 0.02 / 0.05 | 16.689 / 16.217 | 17.882 / 17.352 | 18.420 / 17.857 |
| tip +5 g per side (63.06 → 68.06 g) | 16.856 | 18.160 | 18.768 |
| EA 75 / 150 / 600 kN | 14.011 / 15.723 / 17.836 | 16.149 / 17.452 / 18.624 | 17.657 / 18.442 / 18.954 |
| bow mass held below 5.0 mm instead of 3.5 (μ at brace 63.035 → 62.346 g) | 17.007 | 18.236 | 18.796 |

EA and limb hysteresis are the two inputs that matter; rail friction and damping do not. Holding the bow mass from 5.0 mm instead of 3.5 mm barely moves the speeds and lowers the stop peaks by 0.4 % (Tp) to 0.7 % (axle) at 154 gr: the opposite direction to the draw-step drift of section 7, and no better founded, so the nominal stays at 3.5 mm. ζ 0.02 at 400 gr shows ringing from the release (Tp 458 N at 26 mm of draw, before exit).

**Bore friction on the axle pin, first order** (study `--axle-friction`): μ·|axle load|·r·|ω_rel| integrated over the run, both cams, the cam bore on the Ø6 pin (no bearing in the CAD, BAL-01 §1), ω_rel the cam's rate relative to the tip. μ 0.05 / 0.15 / 0.30 (`assumed`; lubricated to dry steel on 6061, no source): **0.07 / 0.22 / 0.43 J at 154 gr, 0.4 / 1.1 / 2.2 % of E**; 0.4–2.3 % at 250 gr, 0.4–2.4 % at 400 gr (to the end of the run). Not fed back into the dynamics. It sits inside BAL-06's assumed 0–3 % for axles.

**Tip mass.** Every run uses BAL-01's tip assembly, 63.06 g per side: the CAD's limb clamp hardware for a **25 mm** limb. The frozen preset has 20 mm limbs. A 20 mm build needs a LimbClampSpacer 5 mm deeper (SUP 06:55, `limb_tip_clamp` of `2026-12-01_asbuilt_2.json`), and that spacer's mass is not in the CAD. The +5 g per side row brackets it: −0.15 J at 154 gr (−0.9 %).

## 9. Efficiency against the evidence, and what one chronograph reading calibrates

**Every efficiency in this file is an upper estimate.** The model has no limb vibration modes, hysteresis 0 in the nominal, no bore friction in the dynamics, and rail friction on the bolt's weight only.

Against BAL-06's band (`docs/ballistics/efficiency_evidence.md` §6, merged; published and literature figures, `assumed`):

| bolt | BAL-06 low / mid / high (ceiling) | BAL-03 (upper estimate) | BAL-03 less nominal assumed losses (hysteresis 1.2 %, bore 1.1 %) |
|---|---|---|---|
| 154 gr | 0.35 / 0.54 / 0.86 | **0.869, above the ceiling** | about 0.85 |
| 230–260 gr | 0.55 / 0.70 / 0.86 | **0.932 at 250 gr, above the ceiling** | about 0.91 |

BAL-03 sits above the evidence ceiling at 154 and at 250 gr. The ceiling is the top of the compound-bow range with arrows four times heavier per lbf; nothing published supports more for a light bolt. Either the cam really hands back what a recurve cannot (the referred mass falls to 0.49 g at brace, BAL-06 §3), or the losses the model leaves out are larger than their assumed shares. The model cannot tell which. In bolt speed at 154 gr: BAL-06 mid 0.54 → 46.0 m/s, low 0.35 → 37.1 m/s, against the model's EA band 52.99 (75 kN) to 60.55 m/s (1200 kN).

**What a chronograph reading means**, in this order:

1. A draw-force reading at the latch (spring scale on the nut; 506.6 N simulated on the build string) pins limb E first; E moves both readings through the stored energy.
2. One reading at 154 gr:
   - **inside the model's EA band (53.0–60.5 m/s)**: read it as EA (52.99 / 56.14 / 58.38 / 59.79 / 60.55 m/s at 75 / 150 / 300 / 600 / 1200 kN), but only after a static pull test of the chosen string gives EA directly. Without that test a reading in the band cannot separate a softer string from losses: 2 % hysteresis costs 0.54 m/s, the same as EA 300 → 250 kN.
   - **below the band (under 53 m/s, where the evidence expects it: 46 m/s at the mid)**: the losses are outside this model (limb modes, hysteresis, friction), not a string softer than 75 kN. Do not fit EA to it. With EA from a pull test, the energy missing at the bolt, E − ½ (m_b + m_0) v² less this model's left-in-bow at that EA, is the size of the missing terms. BAL-04's limb modes are then the model to compare.
   - **above the band**: E is higher than assumed (step 1) or the speed reading is wrong.
3. A second reading at 400 gr separates losses that scale with speed (string stretch: 2.0 → 0.25 J from 154 to 400 gr) from those that do not (hysteresis, friction): at 400 gr EA hardly matters above 150 kN (37.72 / 38.08 / 38.24 m/s at 150 / 300 / 600 kN) and 2 % hysteresis costs 0.38 m/s.

## 10. Recoil and crossbow mass

Free recoil of the whole crossbow (bolt momentum / crossbow mass): 0.310 / 0.409 / 0.525 m/s at 154 / 250 / 400 gr; free recoil energy 0.090 / 0.157 / 0.259 J. Crossbow mass **1880.79 g, assumed** (CAD volume × database density). Export 2026-11-30_v1 gives 1889.32 g, but that counts the stray part A. Riser-1/TopCylLimbRetainer-2 (8.535 g, a duplicate confirmed by audit CAD-09.1; SUP 05:00). With 1889.32 g the recoil would be 0.45 % lower. The stray part is not in BAL-01's moving masses.

## 11. Plugin and interfaces

- **Plugin** `shot_dynamics` (requires `draw_force`, `latch_contact`, `shot_energy`). Latched x from latch_contact's first trigger_pull frame (fallback: draw_force's full-draw point, not the over-travel end). E nut-held (section 2), `E_shot_basis`, `E_shot_nut_held`, `nut_kink_y_B`, `nut_kink_source`; shot_energy's E beside it as `E_energy_balance_J`. Rows: 154 / 250 / 400 gr and a dry fire, at EA 300 kN.
- **Row fields**: `Tp_peak_N`, `Ts_peak_N` (dynamic cable), `axle_peak_N` (cam on its pin), `cam_load_peak_N`, `clamp_peak_N`, `limb_end_peak_N` (run maxima, pre-brace jolt included); `stop_peaks` and `stop_peaks_t_ms` (keys Tp, Ts, cam, pin, clamp, limb_end: **the after-shot loads to quote**); `at_brace` (every load at the nock's brace crossing); `release_loads`; `Ts_min_N`; `exit_partition_J` at exit and `end_partition_J` at the end of the run; `bal02_diff_pct` and `bal02_diff_same_E_pct`.
- **Checks**: `shot_dynamics_energy_conserved` (≤ 0.1 % of E: PASS, else FAIL; 2.8 mJ against 18.7 mJ on the frozen preset); `shot_dynamics_vs_energy_balance` (≤ 5 %: PASS, else WARN; the note splits the energy term from the model term).
- **Calibration**: `calibration_namespace = "shot_energy"`; `run(..., calibration=items)` passes the items to BAL-01's `load_mass_model(overrides=items)` before the solve; an unknown item or a negative mass raises `ValueError`.
- **Timeline** for the cycle contract (CORE-31): `timeline`, 50 µs samples of the 250 gr shot, `time_s` from sear release. Each sample: nock position (frame B), bolt x, contact, Tp, Ts, `pin_load_xy_N`, `strings_on_cam_xy_N`, `clamp_load_xy_N`, axle position, cam φ, tip angle, β, one limb's plan-view shape. `axle_force_xy_N` of the first build is replaced by the three (request CORE-1796137333).
- **Engine cost**: the nock-path family (3–8 s), the stretch table (about 5 s), the nut probe (3–8 s), four shots: about 25 s per frozen run on Winder under load.

## 12. Audit BAL-03.1 observations

1. String strain at release under the loaded convention: section 1.
2. The 5.352 rows on the build string: called non-physical, section 3.
3. Rail friction on the bolt's weight only: section 1 and 9; the string-on-rail normal force is not modelled.
4. Limb modes: BAL-04 (decision BAL 2026-12-01), section 3.
5. Tp range at 250 gr over EA 75–1200 kN: section 4 table, now with 1200 kN.
6. CAD-09's "6.0 mm tang" wording: CAD-09's, not changed here.
