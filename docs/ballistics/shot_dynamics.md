# PX2 launch: time-domain model (BAL-03)

Date 2026-12-01. Lane BAL, task BAL-03. Preset `frozen_2026_11_29` (20 × 5 mm limbs, E 35 GPa assumed), CAD export `2026-11-30_v1` masses through BAL-01. Frame B (mm, N, J, g; speeds in m/s).

- Code: `px2_twin/sims/shot_dynamics/model.py` (the model), `build.py` (its inputs from draw_force and BAL-01), `sim.py` (plugin `shot_dynamics`, requires `draw_force`, `latch_contact`, `shot_energy`), `schema.py`, `study.py` (every table below), `test_sim.py` (11 tests).
- Regenerate, single process each, they can run side by side (Winder this session, side by side: about 8, 6 and 1 min):
  - `python -m px2_twin.sims.shot_dynamics.study docs/ballistics/shot_dynamics_study_frozen_2026_11_29.txt docs/ballistics/shot_dynamics_sweep_frozen_2026_11_29.csv`
  - `python -m px2_twin.sims.shot_dynamics.study --convergence docs/ballistics/shot_dynamics_convergence_frozen_2026_11_29.txt`
  - `python -m px2_twin.sims.shot_dynamics.study --axle-friction docs/ballistics/shot_dynamics_axle_friction_frozen_2026_11_29.txt`

**Provenance.** No measurement exists. Every result is `simulated`, on `assumed` inputs: BAL-01 masses (CAD volume × database density), string EA, string damping ratio ζ, rail friction μ_r, limb E (preset), the nock width, the pin friction μ. The energies 19.567 / 19.458 J and the build string are STR-11's as merged (`docs/strings/cad_string_path.md` §9, `cad_string_path_metrics.json`; simulated, E assumed). Nothing here is validated.

**Revised after audit BAL-03.1 (rework).**
- F1: the plugin (engine, scorecard, timeline) now starts from the nut-held energy of the preset's own string, not from shot_energy's 5.352-kink figure (section 2).
- F2: the cable tension and the axle load now include the cam's inertia, from Newton–Euler on the cam; the load on the limb at the clamp is its own quantity. The first build's "axle load" was the string force on the cam (section 4).
- F3: every efficiency is an upper estimate and is set against BAL-06's evidence band; the chronograph recipe has a branch for readings below the model's band; BAL-02 and BAL-03 share the bow model (sections 3, 9).
- F4: draw_force's step and the stretch table's grid are halved twice as well as dt; the dry fire is read at the exact brace crossing (section 7).
- Found while doing it: the exit partition was taken at the end of the run, not at exit (fixed, section 5); the second derivative of the pose near brace needed a fit (section 1); the bow mass held near brace makes a jolt before brace that the convergence study exposes (section 7; removed in rework 3).

**Revised after audit BAL-03.2 (rework 3).**
- F2: the bow mass μ(β) is now referred to β directly from the kinematics, Σ m |dx/dβ|² over BAL-01's bodies on the family's poses (`model.referred_bow_mass_beta`), instead of BAL-01's m_bow / (dβ/ds)², a 0/0 at brace that had to be held below 3.5 mm of draw. μ is smooth through brace (62.09 g there, not the held 63.04 g) and equals BAL-01's quotient within 0.30 % from 5 mm of draw on. The pre-brace jolt is gone: in the dry fire the clamp run maximum is 2036 N at every draw step (it was 3989 / 8325 / 9375 N), the cable never goes below 3.3 N anywhere in the EA × bolt sweep (it went to −303 N), and the run maxima are loads again (sections 1, 7). The stop peaks moved by −0.3 to −1.3 %, the speeds by +0.02 % (+0.08 % dry fire).
- F1: the run maximum is split into the **stroke peak** (bow before brace: release, the release snap, the power stroke) and the **stop peak** (bow at or past brace), each with its time and nock draw; the quoted after-shot load is the larger of the two. The release snap (string slack 0.909 ms, then taut with the nock 145 mm behind brace) is the largest clamp load from 400 gr at 300 kN and from 300 gr at 1200 kN, and the largest pin load at 600–1200 kN with 350–400 gr (section 4).
- F3: limb modes, string mass and axle friction are BAL-11's (SUP 2026-12-01 15:47), not BAL-04's; the five places that said BAL-04 now say BAL-11, and a new BAL decision supersedes the 16:02 one.

## Result (EA 300 kN, ζ 0.05, rail μ 0.2, nock half-width 1.25, build string, E 19.567 J rigid)

Upper estimates: no limb modes, no hysteresis, no bore friction in the dynamics (section 9).

| bolt | v m/s (fps) | KE J | η (upper est.) | t exit ms | Tp stop peak N/half @ draw mm | Ts N/cable | axle (cam on pin) N | clamp (tip on limb) N | left in bow at exit J |
|---|---|---|---|---|---|---|---|---|---|
| 154 gr (9.98 g) | 58.388 (191.6) | 17.010 | 0.869 | 8.189 | 1114 @ −3.76 | 1303 | 1951 | 1411 | 2.341 |
| 250 gr (16.20 g) | 47.451 (155.7) | 18.237 | 0.932 | 8.618 | 700 @ −2.95 | 820 | 1229 | 892 | 1.125 |
| 400 gr (25.92 g) | 38.084 (124.9) | 18.797 | 0.961 | 9.225 | 436 @ −3.15 | 512 | 768 | **591, release snap** (1.10 ms, nock 145.1 mm behind brace; stop 560) | 0.534 |
| dry fire, at the nock's brace crossing | 149.96 | – | – | 7.311 | 1612 (band 1600–1650, section 7) | 1884 | 2818 | 2036 | 18.849 |

Static at the latch on the same string: Tp 259.8 N per half, Ts 353.4 N per cable, axle 607 N (no inertia at rest). Time zero is sear release. "Draw" is the nock's draw s: 0 at brace, negative past brace. Every load is the run maximum: the larger of the stroke peak (bow before brace, release snap included) and the stop peak (bow at or past brace); all are stop peaks except the one marked (section 4). With a stiffer string the snap takes over more of the table: section 4. Every row also loses 0.1075 J at t = 0 (section 1). All `simulated`.

**The engine run of the frozen preset** (the preset's own handoff string, nut-held 18.712 J on its 6.5 mm nut, nock kink 3.0): 57.191 / 46.496 / 37.347 m/s at 154 / 250 / 400 gr (section 2).

## 1. Model

Two degrees of freedom, both sides symmetric, plan view. The `model.py` docstring has the equations.

- **Bow**: β = string paid out by the cam. Limbs and cams move through draw_force's static family solved **with the string bent at the nock** (`DRAW_SIM.solve_at_string_x(..., kink_y=<nock half width>)`, SUP 05:50). Cam pose, tangent points, limb shape, Tp and Ts are the family's at β. Kinetic energy ½ μ(β) β̇², μ = Σ m |dx/dβ|² over BAL-01's bodies (free limbs distributed, rigid limb tips, tip rests, cams, cables), with the velocities taken as β-derivatives of the family's poses (local quadratic over ±1 mm of β). BAL-01 refers the same bodies to the draw, m_bow(s); its quotient m_bow / (dβ/ds)² is the same μ away from brace (within 0.30 % from 5 mm of draw, median 0.013 %, study §2) and a 0/0 at brace, which the first two builds held below 3.5 mm of draw (audit BAL-03.2 F2, section 7). μ is 62.09 g at brace and 160.0 g at full draw.
- **Nock** at draw s. Mass = BAL-01's primary-string term (0.42 g), plus the bolt while the string pushes it.
- **String**: exact plan-view length of each primary half (nock arc → span → cam wrap) from draw_force's own wrap routine, tabulated on (β, s) and splined. Stretch δ = L(s, β) − L on the family. T = Tp(β) + k(β) δ + c δ̇ ≥ 0, with k = EA / (Lp + (Ts/Tp)² Ls): the primary half in series with its cable through the cam ratio of the state.
- Forces derive from one potential V = U_c(β) + 2 Tp δ + k δ². U_c is rebuilt from the family's equilibrium and matches draw_force's U within 0.30 mJ (`Uc_residual_J`).
- **Internal loads (audit BAL-03.1 F2).** The cam and the limb tip are slaved to β, so their accelerations are known at every step: a = x′(β) β̈ + x″(β) β̇², with x′, x″ from a local quadratic fit over ±1 mm of β on the family (finite differences over the 0.005 mm spacing near brace turned solver noise into kilonewtons; found while building this). Newton–Euler on the cam (BAL-01: 19.168 g, 7 710 g·mm² about the axle, CoM (−2.39, 0.43) mm in the cam frame):
  - cable tension from the moment about the axle: I_A α + m_c (r_c × a_A) = Tp·dp + Ts·ds (dp, ds draw_force's signed lever arms);
  - **axle load** = load of the cam on its axle pin = string + cable force on the cam − m_c a_CoM;
  - **clamp load** = load of the tip assembly on the limb = axle load − m_rest a_rest (tip rest 43.893 g: clamps, spacer, 6X25 pin, screws; CoM 5.18 mm from the axle in the tip frame);
  - limb-end load = clamp load − the inertia of the rigid 50 mm limb tip (18.18 g), at the end of draw_force's free limb.
  These are outputs: the dynamics already carry the cam's inertia in μ, and the stretch split between string and cable stays at the static cam ratio. The cable tension never goes below 3.3 N anywhere in the EA × bolt sweep (75–1200 kN, 154–400 gr and dry fire, both length conventions; sweep CSV `Ts_min_N`), nor at any draw step of the convergence study: the cable stays taut, so the cam-slaved kinematics hold. (The first two builds had it down to −303 N in the 75 kN dry fire and −538 N at the finest draw step: the jolt of the held bow mass, gone with μ(β), section 7.)
- Losses: string damper c = ζ √(2kμ) (as BAL-02); rail friction μ_r m_b g on the bolt; optional limb hysteresis (0 nominal). Bore friction on the axle pin is estimated after the fact (section 8), not fed back.
- **Release**: instant at t = 0. The bow starts at rest where U_c − U_brace = E (the nut-held latched energy, an input); the nock starts at the latched x −183.135. The bolt leaves when the string would pull it back. A re-contact is inelastic. The run ends when the bolt is gone for good, the nock is past brace moving rearward and the bow has turned back (β rising), or 3 ms after the last separation. A dry fire stops at the nock's brace crossing, every value interpolated to s = 0 exactly; past brace is BAL-04's (decision BAL 2026-12-01: after-shot loads).
- RK4, fixed step 0.5 µs.

**The release.** The build string's length is defined on the nut (kink y 3.5236, Lp 184.810, STR-11). The nock is narrower (half-width 1.25), so the string goes slack when the nut lets go: at the latched x the nock-path family holds 18.685 J, not 19.567 J. The bow runs free for **0.909 ms** (EA 300 kN) before the string comes taut. The model's potential puts the string strain Tp²/k inside U_c, so **0.1075 J** leaves the model at t = 0 (term `released_at_release_J`; in reality it goes into string motion, not modelled). Under the unstretched-length convention that is the string's strain energy at the latch (19.458 − 0.1075 = 19.35 J, STR-11's limb energy). Under the loaded convention the limbs hold the full 19.567 J and the strain sits on top, so the model takes the 0.1075 J out of the limbs: about −0.28 % on bolt speed for the rigid rows (audit BAL-03.1 observation 1).

**Not modelled** (limb modes, string mass and axle friction are BAL-11's): limb vibration modes, the string's distributed mass (lumped at the nock), the cam turning relative to the tip, nut and sear dynamics, string transverse waves, string friction on the nock, bore friction in the dynamics, the string-on-rail normal force (rail friction acts on the bolt's weight only, about 0.02 N; audit observation 3), air, motion in y and z.

**Session-1 numbers are void** (a spline bug past brace; regression test `test_past_brace_table_is_bounded`).

## 2. Energy for the shot

**Build case (the study).** draw_force treats Lp and Ls as fixed lengths in every state, and the CAD does not say whether they are loaded or unstretched lengths (STR-11 §9, merged). Both conventions are carried:

| convention (limb E 35 GPa) | E J | 154 gr v / η | 250 gr | 400 gr | dry fire at brace |
|---|---|---|---|---|---|
| rigid = loaded lengths (nominal) | 19.567 | 58.388 / 0.869 | 47.451 / 0.932 | 38.084 / 0.961 | 149.96 |
| unstretched, EA 300 kN | 19.458 | 58.250 / 0.870 | 47.338 / 0.933 | 37.989 / 0.961 | 149.66 |
| unstretched, EA 600 / 150 / 75 kN | 19.512 / 19.351 / 19.140 | sweep CSV | | | |

The convention moves bolt speed by 0.2–0.3 % at EA 300 kN and 0.9 % at 75 kN; efficiency barely moves. Limb E 30 / 40 GPa (16.771 / 22.362 J, STR-11): 54.41 / 62.03 m/s at 154 gr, 44.07 / 50.56 at 250 gr, 35.30 / 40.67 at 400 gr (study §5).

**Engine case: the plugin (audit BAL-03.1 F1).** The plugin starts from the nut-held state of the preset's own string: one `DRAW_SIM.solve_at_string_x(design, cad, [x_latched], kink_y=<nut>, length_kink_y=<the preset's>)`, limb energy above brace. The nut kink is an input with its provenance (`nut_kink_source`): the preset's nut half-width plus the CAD's offset of the kink-arc centre above the NutV2 side face (`2026-12-01_asbuilt.json`: arc 3.5236 on a face at 3.4, offset 0.1236; STR-11's construction). The frozen preset leaves `latch.nut_thickness_mm` None, so latch_contact's legacy rule gives 6.5 mm and kink 3.3736 (the frozen-design nut); the as-built presets carry 6.8 mm, kink 3.5236. A caller can give `nut_kink` or `e_shot_j`; if the probe failed, `E_shot_nut_held` is False and the basis says what was used.

Frozen preset, handoff string (Lp 186.496), latched x −183.135, study §0:

| holder | kink | E J | nut force N | 154 gr | 250 gr | 400 gr | dry fire |
|---|---|---|---|---|---|---|---|
| frozen-design nut (the engine) | 3.3736 | **18.712** | 489.0 | 57.191 | 46.496 | 37.347 | 145.86 |
| today's NutV2 | 3.5236 | 18.770 | 490.6 | 57.266 | 46.558 | 37.395 | 146.02 |
| draw_force's 5.352 kink (BAL-02's path; the first build) | 5.352 | 19.501 | 511.7 | 58.202 | 47.327 | 38.000 | 147.99 |

The as-built preset `asbuilt_2026_12_01` (nut 6.8 mm → kink 3.5236, tang 2.5 → nock 1.25, still the handoff string: no string field in a preset yet, CORE-26) runs through the engine at 18.770 J: 57.293 / 46.514 / 37.307 m/s, dry fire 147.48 m/s at brace, both checks PASS (energy 0.07 mJ against 18.8 mJ; −2.08 % against BAL-02), scratch engine run, 49 s. Its 400 gr clamp load is the release snap, 581 N at 1.11 ms against 534 N at the stop.

STR-11 §0 gives 18.712 / 18.770 / 19.501 J for the same three: the plugin reproduces them (test `test_plugin_starts_from_nut_held_energy`). The first build's engine figures were 1.8 % fast in speed (1.6 % against today's nut) and 0.79 J (4.2 %) high in energy. Nock kink 3.0 is half the frozen preset's 6.0 mm tang (schema default); against a 3.3736 nut the string starts only partly unloaded, not slack.

## 3. Against BAL-02, term by term

BAL-02 (merged) is an energy balance with a first-order closure for what the bow keeps, plus a direct 2-DOF solution of its own idealised system (`reference_2dof`). Both models on the same E (19.501 J, draw_force's path: handoff string bent at 5.352), EA 300 kN, ζ 0.05. Bolt speed, m/s:

| step | 154 gr | 250 gr | 400 gr | dry fire |
|---|---|---|---|---|
| BAL-02 reference_2dof (its own code) | 58.32 | 47.44 | 38.13 | 147.36 |
| a. BAL-02's system in this code (demand G(s) − β, k held at brace, no rail friction) | 58.326 | 47.448 | 38.139 | 147.42 |
| b. + k(β), the cam ratio of the state | 58.302 | 47.438 | 38.137 | 147.35 |
| c. + exact string length from draw_force's wrap routine | 58.168 | 47.394 | 38.127 | 146.06 |
| d. + rail friction μ 0.2 = this model on BAL-02's path | 58.164 | 47.388 | 38.114 | 146.06 |
| BAL-02 result (closure, as merged) | 57.48 | 47.27 | 38.10 | – |
| **d against BAL-02's result** | **+1.19 %** | **+0.25 %** | **+0.04 %** | – |
| build case (Result table) against BAL-02's result | +1.58 % | +0.38 % | −0.04 % | – |

Row (a) reproduces an independently written code to 0.01 % (test `test_reproduces_bal02_reference_system`, 0.2 % allowed; row (a) carries this model's μ(β), BAL-02 the held quotient; they differ near brace only). The terms at 154 gr: k(β) −0.02 m/s; exact geometry −0.13 m/s (the launch Tp peak moves later and higher, 1017 → 1042 N); rail friction −0.004 m/s; the rest of the 1.2 % is BAL-02's closure against its own reference (−1.4 %, `docs/ballistics/shot_energy.md` §3). The build case adds the STR-11 string (19.567 against 19.501 J) and the nock path (+0.04 m/s).

**What the agreement means.** BAL-02 and BAL-03 share the bow model: the same static family, the same BAL-01 masses, the same string springs. Their agreement within 1.6 % checks the code (closure against an exact integration, idealised against exact geometry), not the physics both leave out. Neither has limb vibration modes, hysteresis (0 in both nominals) or bore friction in the dynamics, so neither can answer BAL-06's question of how much of the bow's kinetic energy goes into limb vibration (`docs/ballistics/efficiency_evidence.md` §3, finding 2). That goes to BAL-11 (SUP 2026-12-01 15:40/15:47: limbs with distributed mass and modes, string mass, axle friction and hysteresis, the gap to BAL-06 explained term by term; it hands the after-shot ringing to BAL-04, which depends on it). Decision BAL 2026-12-01 16:02, which had named BAL-04, is superseded (decision BAL, BAL-03 rework 3).

**In the engine** the check `shot_dynamics_vs_energy_balance` compares the plugin with shot_energy at the same bolt. They now start from different energies (18.712 J nut-held against BAL-02's 19.501 J), so its note splits the difference: −1.98 % at 400 gr, of which −2.04 % is the start energy and +0.07 % the models (+1.57 % at 154 gr). PASS (≤ 5 %).

**Force path: nock width.** Same build string and E, nock half-width 1.25 / 3.5236 (the nut) / 5.352:

- 154 gr: 58.388 / 58.351 / 59.95 m/s
- 250 gr: 47.451 / 47.509 / 43.74 m/s
- 400 gr: 38.084 / 38.196 / 37.22 m/s

Between 1.25 and 3.5236, bolt speed moves under 0.3 %. **The 5.352 rows on the build string are non-physical** (audit observation 2): a nock wider than the nut would start the string stretched to 2663 N per half against 260 N static. They bound nothing (η 0.60–0.94 at random; a dry fire that reaches brace in 3.8 ms) and are printed only because SUP 05:50 asks for the value. The physical 5.352 case is the handoff string (row d).

The nock width is `assumed`: half of `latch.bolt_nock_tang_width_mm`. No bolt or nock part exists in the CAD; BAL-08 designs it, CAD-11 or Gabriel gives the width.

## 4. Peak loads against static

Per primary half (Tp), per cable (Ts), per side for the forces. Every load is split by where the bow is (audit BAL-03.2 F1), each part with its time after release and the nock draw where it occurs:

- **Stroke peak**: the bow before its first arrival at brace. It holds the **release snap**: the nock (1.25) is narrower than the nut (3.5236), so the string is slack when the nut lets go, the bow runs free, and after 0.909 ms the string snaps taut with the nock still 145 mm behind brace (β about 81 mm). The snap jerks the cams and tips into the string's direction: a short spike in the cable, pin and clamp loads, not in Tp (snap Tp at most 0.97 of the stop Tp). The rest of the stroke peaks sit near brace at the end of the power stroke and stay below the stop peaks.
- **Stop peak**: the bow at or past brace, while the string stops the limbs and cams, 0.08 ms after exit and 3–4 mm of nock past brace.
- **The load to quote is the larger of the two**, which is the run maximum (`Tp_peak_N`, `Ts_peak_N`, `axle_peak_N`, `clamp_peak_N`, `limb_end_peak_N`; `peak_phase` says which). The first two builds quoted the stop peak only and called every pre-brace maximum an artefact. That was true of the jolt of the held bow mass (gone, section 7) but not of the snap, which is the model's own physics.

The snap's height rests on two things the model does not have: an instant release (nut dynamics, TRIG) and a string whose mass is lumped at the nock, so that it comes taut along its whole length at once (string waves and distributed mass, BAL-11). A real string comes taut over a finite time and the snap is softer; nothing here says by how much. It is reported, not discounted.

Four forces, from the outside in:

| quantity | what it is | for which part |
|---|---|---|
| cam load | string + cable force on the cam (the first build's "axle load") | – |
| **axle load** | cam on its axle pin = cam load − m_cam a_CoM | the 6X25 pin and the cam clamp screws, fix list #14 (sized for about 1.2 kN × 0.49 ≈ 590 N of axle force, handoff §8) |
| **clamp load** | tip assembly on the limb = axle load − tip-rest inertia | the limb where the clamp grips it |
| limb-end load | clamp load − rigid limb tip inertia | the free limb (draw_force's tip) |

Build case, EA 300 kN, run maxima against the static values (string at the latch 259.8 N per half, cable 353.4 N, axle 607 N). All are stop peaks except where marked:

| bolt | Tp / static | Ts / static (static ratio would give) | cam load | axle load / 590 N (#14) | clamp load / 607 N | limb end |
|---|---|---|---|---|---|---|
| 154 gr | 1114 N, 4.3× | 1303 N, 3.7× (1515) | 2273 | **1951 N, 3.3×** | 1411 N, 2.3× | 1310 |
| 250 gr | 700 N, 2.7× | 820 N, 2.3× (952) | 1429 | **1229 N, 2.1×** | 892 N, 1.5× | 826 |
| 400 gr | 436 N, 1.7× | 512 N, 1.4× (593) | 891 | **768 N, 1.3×** | **591 N, 0.97×, snap** at 1.10 ms, nock 145.1 (stop 560) | 590, snap (stop 518) |
| dry fire, at the nock's brace crossing | 1612 N, 6.2× | 1884 N, 5.3× | 3288 | **2818 N, 4.8×** | 2036 N, 3.4× | 1892 |

The cam's inertia takes 14 % off the cable tension against the static ratio at 154 gr (1303 against 1515 N) and 21 % off the axle load against the first build (2460 → 1951 N): the lower cable takes the cam load from 2460 to 2273 N (−8 %), the cam's own inertia takes it to 1951 N (−14 %). The tip rest takes another 28 % between the pin and the limb. **The cam clamp screws (#14) see 3.3× the axle force they were sized for with a 154 gr bolt, 2.1× at 250 gr, 1.3× at 400 gr (2.0× at 400 gr with a 1200 kN string, release snap, below), and 4.8× in a dry fire before the bow is even stopped (after brace: BAL-04).** The limb pockets at the root carry the limb-end load less the free limb's own inertia, not computed here; the clamp load bounds the force at the tip (all accelerations at the stop point along the string force: audit BAL-03.1 sign check). Neither part is re-checked here.

Tp stop peak against bolt mass and EA (sweep CSV, rigid E, column `Tp_stop_N`; `pin_stop_N`, `clamp_stop_N`, `Ts_stop_N` beside it), N per half:

| Tp stop N/half (axle, clamp N) | 75 kN | 150 kN | 300 kN | 600 kN | 1200 kN |
|---|---|---|---|---|---|
| 154 gr | 887 (1554, 1125) | 1029 (1801, 1303) | 1114 (1951, 1411) | 1145 (2005, 1451) | 1170 (2048, 1482) |
| 200 gr | 773 (1356, 982) | 851 (1492, 1080) | 878 (1539, 1115) | 882 (1546, 1120) | 920 (1613, 1169) |
| 250 gr | 668 (1172, 851) | 702 (1233, 894) | 700 (1229, 892) | 706 (1239, 899) | 762 (1338, 970) |
| 300 gr | 580 (1019, 740) | 586 (1030, 748) | 581 (1022, 743) | 598 (1050, 763) | 659 (1159, 841) |
| 350 gr | 507 (893, 650) | 497 (875, 637) | 498 (877, 638) | 523 (920, 669) | 585 (1030, 748) |
| 400 gr | 448 (789, 575) | 430 (759, 554) | 436 (768, 560) | 465 (820, 597) | 532 (937, 682) |
| dry fire at brace | 698 (1224, 888) | 1067 (1867, 1351) | 1612 (2818, 2036) | 2411 (4210, 3040) | 3561 (6215, 4485) |

**Where the release snap is the larger load** (sweep CSV columns `<load>_stroke_N`, `_t_ms`, `_draw_mm` against `<load>_stop_N`; rigid E; every other cell of the sweep peaks at the stop). Snap / stop, N, at t after release and nock draw s:

| EA, bolt | Ts | axle (pin) | clamp | limb end |
|---|---|---|---|---|
| 300 kN, 400 gr | stop | stop | **591 / 560 (1.05)** | 590 / 518 (1.14) |
| 600 kN, 300 gr | stop | stop | stop | 713 / 707 (1.01) |
| 600 kN, 350 gr | stop | stop | **767 / 669 (1.15)** | 759 / 620 (1.22) |
| 600 kN, 400 gr | stop | **841 / 820 (1.03)** | **811 / 597 (1.36)** | 801 / 552 (1.45) |
| 1200 kN, 250 gr | stop | stop | stop | 901 / 900 (1.00) |
| 1200 kN, 300 gr | stop | stop | **986 / 841 (1.17)** | 971 / 779 (1.25) |
| 1200 kN, 350 gr | stop | **1106 / 1030 (1.07)** | **1053 / 748 (1.41)** | 1036 / 693 (1.49) |
| 1200 kN, 400 gr | **689 / 624 (1.10)** | **1173 / 937 (1.25)** | **1114 / 682 (1.63)** | 1096 / 631 (1.74) |

Every snap is at t 1.08–1.11 ms, nock draw 145.1–145.2 mm (the latched x is 148.5 mm behind brace). In the 75 kN dry fire the limb-end stroke peak (869 N at 7.28 ms, 17 mm before brace) passes the stop value at brace (823 N); the dry fire stops at the brace crossing, so its stop column is a value at brace, not a peak (BAL-04). Tp never peaks at the snap. The heavier the bolt and the stiffer the string, the more the snap matters: the stop peak falls with bolt mass, the snap does not (the bow runs free before it, whatever the bolt). **At 400 gr the clamp screws see 1173 N at the pin with a 1200 kN string, 2.0× #14, not the 1.3× of the 300 kN table.**

The Tp range over EA 75–1200 kN is 887–1170 N at 154 gr, 668–762 N at 250 gr, 430–532 N at 400 gr. A stiffer string raises every stop peak; from 600 to 1200 kN the dry fire at brace goes from 2411 to 3561 N per half.

Audit BAL-02.1's scratch model found 1034–1338 N per half, 2–3 mm past brace, at 154 gr and 650–700 N at 250 gr.

## 5. Where the energy goes at exit (for BAL-04)

At the instant the bolt leaves (dry fire: at the nock's brace crossing), J, EA 300 kN, E 19.567 (sweep CSV `left_at_exit_J` and its parts). The first build took this partition at the end of the run (0.1–3 ms later), after the string had already handed some of it back; fixed. The end-of-run partition is in `end_partition_J`.

| bolt | bolt KE | bow KE | bow PE | stretch | nock KE | left total | damping + friction |
|---|---|---|---|---|---|---|---|
| 154 gr | 17.010 | 0.054 | -0.059 | 1.622 | 0.724 | 2.341 | 0.109 |
| 200 gr | 17.764 | 0.009 | -0.048 | 1.056 | 0.582 | 1.599 | 0.096 |
| 250 gr | 18.237 | 0.001 | -0.040 | 0.686 | 0.478 | 1.125 | 0.097 |
| 300 gr | 18.512 | 0.000 | -0.033 | 0.472 | 0.404 | 0.844 | 0.103 |
| 350 gr | 18.681 | 0.000 | -0.028 | 0.339 | 0.350 | 0.661 | 0.113 |
| 400 gr | 18.797 | 0.000 | -0.024 | 0.251 | 0.308 | 0.534 | 0.123 |
| dry fire | 0.000 | 11.412 | -0.074 | 2.740 | 4.772 | 18.849 | 0.610 |

**At exit the bow is already almost stopped** (bow KE 0.05 J at 154 gr, nil from 250 gr up; bow PE slightly negative, i.e. just past brace). What the bolt did not take sits in the string: stretch (1.62 J at 154 gr) and the string's own motion with the nock (0.72 J). In the next 0.1–0.3 ms the string hands it back to the limbs and cams (end of run at 154 gr: bow KE 0.95 J, stretch 1.40 J), which is the stop peak of section 4. For BAL-04 the after-shot energy to absorb is the "left total" column; the dry fire reaches brace with 18.85 J still in the bow, 11.41 J of it bow kinetic energy.

Each row's sum plus losses plus 0.1075 J equals E, to within the energy residual (section 7). "Damping" is the string damper plus rail friction to exit.

## 6. Bolt mass

Gabriel (2026-12-01): 154, 250 and about 400 gr side by side. BAL-08 designs the bolts. Upper estimates (section 9).

| | 154 gr | 250 gr | 400 gr |
|---|---|---|---|
| bolt energy J (upper est.) | 17.01 | 18.24 | 18.80 |
| speed m/s (upper est.) | 58.4 | 47.5 | 38.1 |
| Tp peak N/half, EA 300 kN (75–1200 kN) | 1114 (887–1170) | 700 (668–762) | 436 (430–532) |
| axle load N (#14 at 590), EA 300 kN (75–1200 kN) | 1951 (1554–2048) | 1229 (1172–1338) | 768 (759–1173, the top from the release snap) |
| clamp load N, EA 300 kN (75–1200 kN) | 1411 (1125–1482) | 892 (851–970) | 591 snap (554–1114, snap from 300 kN up) |
| left in the bow at exit J | 2.34 | 1.13 | 0.53 |

**Recommendation: at least 250 gr.**

- From 154 to 250 gr the bolt gains 1.23 J (+7 %) and every after-shot load falls by about 37 %.
- 400 gr gains another 0.56 J and brings the string down to 1.7× static. Its axle and clamp loads fall less than the string's: with a stiff string the release snap sets them (section 4: 1173 N at the pin, 2.0× #14, at 1200 kN), and the snap does not fall with bolt mass. Read 400 gr's pin and clamp loads from the snap table, not from the 300 kN row alone. It is the better choice for the bow if a trajectory at 38 m/s is acceptable (external flight is out of scope).
- 154 gr is the worst case for the string, cams and clamp screws short of a dry fire.
- The losses this model leaves out (limb modes, hysteresis, friction) grow with speed, so the real gap between 154 and 250 gr is larger, not smaller.

**Heavy-bolt limit.** On the nut path (string taut at release), efficiency goes to 1 as the bolt mass grows: 0.9966 / 0.9989 / 0.9997 at 3000 / 10000 / 30000 gr, lossless. On the nock 1.25 path it does not: the string snaps taut after 0.91 ms of slack and rings; at 3000 gr the damper takes 0.472 J (0.077 J on the nut path) on top of the 0.1075 J at release, η 0.968. A nock as wide as the nut recovers about 2 % at heavy bolts and nothing at 154 gr. Decision BAL 2026-12-01 moved the 0.98 heavy-bolt test onto the taut-release path; the threshold is unchanged.

## 7. Conservation and convergence

**Energy.** The residual is kinetic + potential + losses at every recorded instant, minus the start energy. Stated tolerance 0.1 % of E (19.6 mJ); the plugin check `shot_dynamics_energy_conserved` FAILs above it. Nominal runs: at most 0.02 mJ with a bolt, 0.01 mJ in dry fire (the held bow mass of the first two builds gave 0.12 and 0.97 mJ); whole sweep at most 0.93 mJ; 2.98 mJ in the dry fire at dt 1 µs. The exit partition sums to E within the same residual (test `test_energy_conserved_154_and_dry_fire`, 2 mJ).

**The bow mass near brace (audit BAL-03.2 F2).** The first two builds took μ = m_bow(s) / (dβ/ds)² from BAL-01. At brace both vanish (dβ/ds = 0 there: the string pays out to second order), so the quotient was held at its value at 3.5 mm of draw (63.04 g). Between 3.5 and 5 mm BAL-01's ±2 mm derivative window is one-sided and the quotient falls to 62.36 g in 0.06 mm of β (study §2: 65.03 g at 3.28 mm, 62.61 at 4.28, 62.36 at 4.78). The step in μ′ gave the bow a −½ μ′ β̇² jolt before brace: energy-consistent, but it showed in every load carrying the bow's acceleration and grew as draw_force's step shrank (dry-fire clamp maximum 3989 / 8325 / 9375 N, cable to −538 N). μ is now referred to β directly, Σ m |dx/dβ|² over the same bodies with β-derivatives of the family's poses (`referred_bow_mass_beta`), and nothing is divided. It is smooth through brace: 62.09 g at brace, 62.20–62.35 g between 2 and 5 mm of draw, and within 0.30 % of the quotient from 5 mm on (median 0.013 %; at 0.48 % on the 3.52 path). The jolt is gone: the dry-fire run maxima equal the stop values at every draw step, and the cable stays taut over the whole sweep (min 3.3 N). The held mass, against this (study §5): speeds 0.02 % lower (0.08 % in the dry fire), stop peaks 0.5 to 1.3 % higher (154 gr Tp 1120.5 → 1114.2 N, pin 1968.7 → 1950.6 N), i.e. the held mass was 1.5 % heavy at brace and made the stop peaks slightly high. The test `test_bow_mass_referred_to_beta_has_no_jolt` holds both properties.

**Every solver step halved twice** (audit BAL-03.1 F4; study §4 and the convergence file):

- **dt 1 / 0.5 / 0.25 µs** (study §4): bolt runs identical to 0.001 m/s and 0.1 N (154 gr: v 58.388 ×3, Tp 1114.2 ×3, axle 1950.5 / 1950.6 / 1950.5 N); dry fire at brace 149.954 / 149.958 / 149.959 m/s, Tp 1612.4 / 1612.5 / 1612.5 N.
- **Stretch-table s grid 1/2 → 0.5/1 → 0.25/0.5 mm** (draw step 0.5): bolt runs hold to 0.002 m/s and 0.4 N (154 gr: v 58.388 / 58.388 / 58.390, Tp 1114.2 / 1114.2 / 1114.1, axle 1950.6 / 1950.5 / 1950.2, clamp 1411.3 / 1411.2 / 1411.0). The dry fire at brace does not hold: Tp 1612.5 / 1619.6 / 1633.5 N, axle 2818 / 2831 / 2855 N (+1.3 %, increments growing). The reason is in the geometry: at the brace crossing the nock passes the point where the primary leg is square to the rail, and δ(s) has a slope kink there (dδ/ds jumps from −0.025 to 0, scratch check against draw_force's `_primary_wrap`). A bicubic spline rounds the kink by about one grid cell. **Quote the dry fire at brace as Tp 1600–1650 N, axle 2800–2900 N.** The bolt-run stop peaks lie 3–4 mm past the kink and are not affected.
- **draw_force's draw step 0.5 / 0.25 / 0.125 mm with the elastica steps 60 / 120 / 240**: speeds hold (154 gr 58.388 / 58.387 / 58.387); the stop peaks hold to 0.1 %: 154 gr Tp 1114.2 / 1114.7 / 1114.7 N, Ts 1302.9 / 1303.7 / 1303.6 N, axle 1950.6 / 1951.8 / 1951.7 N, clamp 1411.3 / 1412.5 / 1412.4 N; 250 gr Tp 699.8 / 700.2 / 700.2 N; 400 gr Tp 435.6 / 435.9 / 435.9 N, snap clamp 590.9 / 591.1 / 591.1 N; dry fire at brace Tp 1612.5 / 1611.5 / 1611.6 N, clamp 2036.3 / 2036.0 / 2036.0 N. μ at brace 62.094 / 62.143 / 62.142 g. The finest draw step with the finest wrap grid together changes nothing further (convergence file, last block). The first two builds' stop peaks drifted +0.6 % (Tp) to +1.3 % (clamp) with the draw step and the doc asked for 1 % to be added for design: that drift was the held bow mass (63.035 / 63.726 / 63.974 g with the step) and is gone; **no allowance is needed beyond 0.1 %**.
- **What still moves with the draw step**: the stroke peaks near brace at the end of the power stroke, which are never the run maximum. 154 gr pin 1346 / 1334 / 1331 N (stop 1951); dry fire pin 1239 / 1100 / 1071 N, clamp 1089 / 794 / 744 N (stop 2818 / 2036 N), with increments shrinking about 5×. These ride on μ′(β) within 1 mm of brace, where the ±1 mm fit window is one-sided. The release snap (145 mm from brace) does not move.

## 8. Sensitivities

Study §5. Bolt KE in J at 154 / 250 / 400 gr; nominal 17.010 / 18.237 / 18.797.

| change | 154 gr | 250 gr | 400 gr |
|---|---|---|---|
| rail μ 0 / 0.4 | 17.012 / 17.007 | 18.242 / 18.233 | 18.810 / 18.784 |
| ζ 0.02 / 0.2 | 17.004 / 17.099 | 18.225 / 18.228 | 18.896 / 18.777 |
| limb hysteresis 0.02 / 0.05 | 16.696 / 16.224 | 17.886 / 17.356 | 18.421 / 17.858 |
| tip +5 g per side (63.06 → 68.06 g) | 16.864 | 18.164 | 18.770 |
| EA 75 / 150 / 600 kN | 14.021 / 15.732 / 17.841 | 16.157 / 17.458 / 18.626 | 17.663 / 18.445 / 18.955 |
| bow mass of the first two builds, held below 3.5 / 5.0 mm (μ at brace 63.035 / 62.346 g against 62.094 g) | 17.003 / 17.007 | 18.233 / 18.236 | 18.795 / 18.796 |

EA and limb hysteresis are the two inputs that matter; rail friction and damping do not. The bow mass near brace no longer has a choice in it (section 7); the held masses of the first two builds are shown for the record. ζ 0.02 at 400 gr shows ringing from the release (Tp 458 N at 26 mm of draw, before exit).

**Bore friction on the axle pin, first order** (study `--axle-friction`): μ·|axle load|·r·|ω_rel| integrated over the run, both cams, the cam bore on the Ø6 pin (no bearing in the CAD, BAL-01 §1), ω_rel the cam's rate relative to the tip. μ 0.05 / 0.15 / 0.30 (`assumed`; lubricated to dry steel on 6061, no source): **0.07 / 0.22 / 0.43 J at 154 gr, 0.4 / 1.1 / 2.2 % of E**; 0.4–2.3 % at 250 gr, 0.4–2.4 % at 400 gr (to the end of the run). Not fed back into the dynamics. It sits inside BAL-06's assumed 0–3 % for axles.

**Tip mass.** Every run uses BAL-01's tip assembly, 63.06 g per side: the CAD's limb clamp hardware for a **25 mm** limb. The frozen preset has 20 mm limbs. A 20 mm build needs a LimbClampSpacer 5 mm deeper (SUP 06:55, `limb_tip_clamp` of `2026-12-01_asbuilt_2.json`), and that spacer's mass is not in the CAD. The +5 g per side row brackets it: −0.15 J at 154 gr (−0.9 %); it raises the 154 gr stop peaks by 4.5 % (Tp 1164 N, pin 2064 N).

## 9. Efficiency against the evidence, and what one chronograph reading calibrates

**Every efficiency in this file is an upper estimate.** The model has no limb vibration modes, hysteresis 0 in the nominal, no bore friction in the dynamics, and rail friction on the bolt's weight only.

Against BAL-06's band (`docs/ballistics/efficiency_evidence.md` §6, merged; published and literature figures, `assumed`):

| bolt | BAL-06 low / mid / high (ceiling) | BAL-03 (upper estimate) | BAL-03 less nominal assumed losses (hysteresis 1.2 %, bore 1.1 %) |
|---|---|---|---|
| 154 gr | 0.35 / 0.54 / 0.86 | **0.869, above the ceiling** | about 0.85 |
| 230–260 gr | 0.55 / 0.70 / 0.86 | **0.932 at 250 gr, above the ceiling** | about 0.91 |

BAL-03 sits above the evidence ceiling at 154 and at 250 gr. The ceiling is the top of the compound-bow range with arrows four times heavier per lbf; nothing published supports more for a light bolt. Either the cam really hands back what a recurve cannot (the referred mass falls to 0.49 g at brace, BAL-06 §3), or the losses the model leaves out are larger than their assumed shares. The model cannot tell which. In bolt speed at 154 gr: BAL-06 mid 0.54 → 46.0 m/s, low 0.35 → 37.1 m/s, against the model's EA band 53.01 (75 kN) to 60.55 m/s (1200 kN).

**What a chronograph reading means**, in this order:

1. A draw-force reading at the latch (spring scale on the nut; 506.6 N simulated on the build string) pins limb E first; E moves both readings through the stored energy.
2. One reading at 154 gr:
   - **inside the model's EA band (53.0–60.6 m/s)**: read it as EA (53.01 / 56.15 / 58.39 / 59.80 / 60.55 m/s at 75 / 150 / 300 / 600 / 1200 kN), but only after a static pull test of the chosen string gives EA directly. Without that test a reading in the band cannot separate a softer string from losses: 2 % hysteresis costs 0.54 m/s, the same as EA 300 → 250 kN.
   - **below the band (under 53 m/s, where the evidence expects it: 46 m/s at the mid)**: the losses are outside this model (limb modes, hysteresis, friction), not a string softer than 75 kN. Do not fit EA to it. With EA from a pull test, the energy missing at the bolt, E − ½ (m_b + m_0) v² less this model's left-in-bow at that EA, is the size of the missing terms. BAL-11's limb modes, string mass and friction are then the model to compare.
   - **above the band**: E is higher than assumed (step 1) or the speed reading is wrong.
3. A second reading at 400 gr separates losses that scale with speed (string stretch: 2.0 → 0.25 J from 154 to 400 gr) from those that do not (hysteresis, friction): at 400 gr EA hardly matters above 150 kN (37.73 / 38.08 / 38.24 m/s at 150 / 300 / 600 kN) and 2 % hysteresis costs 0.38 m/s.

## 10. Recoil and crossbow mass

Free recoil of the whole crossbow (bolt momentum / crossbow mass): 0.310 / 0.409 / 0.525 m/s at 154 / 250 / 400 gr; free recoil energy 0.090 / 0.157 / 0.259 J. Crossbow mass **1880.79 g, assumed** (CAD volume × database density). Export 2026-11-30_v1 gives 1889.32 g, but that counts the stray part A. Riser-1/TopCylLimbRetainer-2 (8.535 g, a duplicate confirmed by audit CAD-09.1; SUP 05:00). With 1889.32 g the recoil would be 0.45 % lower. The stray part is not in BAL-01's moving masses.

## 11. Plugin and interfaces

- **Plugin** `shot_dynamics` (requires `draw_force`, `latch_contact`, `shot_energy`). Latched x from latch_contact's first trigger_pull frame (fallback: draw_force's full-draw point, not the over-travel end). E nut-held (section 2), `E_shot_basis`, `E_shot_nut_held`, `nut_kink_y_B`, `nut_kink_source`; shot_energy's E beside it as `E_energy_balance_J`. Rows: 154 / 250 / 400 gr and a dry fire, at EA 300 kN.
- **Row fields**: `Tp_peak_N`, `Ts_peak_N` (dynamic cable), `axle_peak_N` (cam on its pin), `cam_load_peak_N`, `clamp_peak_N`, `limb_end_peak_N`: **the run maxima, the after-shot loads to quote** (no jolt since rework 3); `peak_phase` (per load: `stroke` or `stop`, where the run maximum is); `stroke_peaks`, `stroke_peaks_t_ms`, `stroke_peaks_draw_mm` (bow before brace, release snap included) and `stop_peaks`, `stop_peaks_t_ms`, `stop_peaks_draw_mm` (bow at or past brace), keys Tp, Ts, cam, pin, clamp, limb_end; `at_brace` (every load at the nock's brace crossing); `release_loads`; `Ts_min_N`; `exit_partition_J` at exit and `end_partition_J` at the end of the run; `bal02_diff_pct` and `bal02_diff_same_E_pct`.
- **Checks**: `shot_dynamics_energy_conserved` (≤ 0.1 % of E: PASS, else FAIL; 0.16 mJ against 18.7 mJ on the frozen preset); `shot_dynamics_vs_energy_balance` (≤ 5 %: PASS, else WARN; the note splits the energy term from the model term).
- **Calibration**: `calibration_namespace = "shot_energy"`; `run(..., calibration=items)` passes the items to BAL-01's `load_mass_model(overrides=items)` before the solve; an unknown item or a negative mass raises `ValueError`.
- **Timeline** for the cycle contract (CORE-31): `timeline`, 50 µs samples of the 250 gr shot, `time_s` from sear release. Each sample: nock position (frame B), bolt x, contact, Tp, Ts, `pin_load_xy_N`, `strings_on_cam_xy_N`, `clamp_load_xy_N`, axle position, cam φ, tip angle, β, one limb's plan-view shape. `axle_force_xy_N` of the first build is replaced by the three (request CORE-1796137333).
- **Engine cost**: the nock-path family (3–8 s), the stretch table (about 5 s), the nut probe (3–8 s), four shots: about 25 s per frozen run on Winder under load.

## 12. Audit BAL-03.1 observations

1. String strain at release under the loaded convention: section 1.
2. The 5.352 rows on the build string: called non-physical, section 3.
3. Rail friction on the bolt's weight only: section 1 and 9; the string-on-rail normal force is not modelled.
4. Limb modes, string mass, axle friction: BAL-11 (SUP 2026-12-01 15:47), section 3 (audit BAL-03.2 F3).
5. Tp range at 250 gr over EA 75–1200 kN: section 4 table, now with 1200 kN.
6. CAD-09's "6.0 mm tang" wording: CAD-09's, not changed here.

## 13. Audit BAL-03.2

- F1 (the stop-peak window dropped the release snap): stroke and stop peaks, each with time and draw, the run maximum quoted; section 4 has the snap table and the corrected #14 figure at 400 gr (2.0× at 1200 kN); test `test_release_snap_is_a_reported_peak`. The "every bolt run peaks at the stop" and "not loads" sentences are gone.
- F2 (run maxima carried the jolt): the jolt is removed at its source, μ(β) from the kinematics (section 7); the run maxima converge with the draw step and are the quoted loads; the cable-taut claim now holds over the whole sweep (min 3.3 N); test `test_bow_mass_referred_to_beta_has_no_jolt`.
- F3: BAL-11 named (sections 1, 3, 9, 12, `efficiency_evidence.md`, `shot_energy.md`); decision BAL of rework 3 supersedes 16:02:29.
- Observation 1 (BAL-08's R1.25 nock, equivalent kink 0.585, +0.42 mm slack per half): not merged, not run. A narrower kink means more slack and a later, harder snap; rerun the snap rows at 0.585 when BAL-08 lands (`study.py` `NOCK_KY`).
- Observation 2 (axle friction to the end of the run, on a pin load that held the jolt): the load no longer holds the jolt; the friction integral is unchanged to 1 mJ (0.072 / 0.217 / 0.434 J at 154 gr) and still runs to the end of the run, so it stays slightly high as a launch loss. BAL-11 owns the real term.
- Observation 3 (doc §7 wording of the 154 gr pre-brace clamp maximum): section 7 rewritten.
- Observation 4 (load at the #14 screws): both the pin load and the clamp load are given; which one the screws see depends on the clamp's load path, the part owner's call.
