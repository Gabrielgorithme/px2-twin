# Limb root and tip grip in draw_force (STR-10)

Numbers are `simulated` (E `assumed` 30 / 35 / 40 GPa) on preset
`frozen_2026_11_29`, snapshot `2026-11-29_baseline`. Root geometry is nominal CAD geometry: CAD-09, merged,
`data/cad_snapshots/2026-12-01_asbuilt_2.json` key `limb_root` (tip grip: key `limb_tip_clamp`); every value
equals `RootGeometry` (`test_root.py::test_geometry_is_the_merged_cad09_snapshot`). The rear-holder blend comes from export 2026-11-30_v1.
Nothing here is measured or validated.

Reproduce (every table in section 3 is the verbatim output of the second command on the committed JSON,
which the first command wrote with the committed code; run log `docs/strings/root_model_study.log`, 55 cases,
about 20 min with 4 workers on Winder):
```
python -m px2_twin.sims.string_opt.root_study --out docs/strings/root_model_results.json --workers 4
python -m px2_twin.sims.string_opt.root_tables docs/strings/root_model_results.json
python docs/strings/root_geometry.py     # rear-holder profile from the export, checked against root.py
```

A case counts as a result only if its sweep reaches the brace (draw_force's own end test: the string leaves
the cam) and W on the hook = ΔU within STR-01's 10 mJ. Five runs fail that and are listed at the end of
section 3 as "not results"; none of them is used in a finding.

## 1. What changed in draw_force

- `SIM.run(design, cad, upstream)` is unchanged. The default is still the rigid clamp at B(−286.43, 72.74),
  182 mm free and 50 mm rigid, axle offset (40, 7.76). A JSON dump of the whole output, taken before any
  change, is byte-identical after the change (`frozen_2026_11_29` and `cad_baseline`). Test:
  `test_root.py::test_default_is_unchanged`.
- `SIM.run_with(design, cad, root=RootOption(...), tip=TipGrip(...))` returns `(out, checks, probes, extras)`.
  `extras` holds the root diagnostics for the brace, every point, every over-travel point and every probe.
  Code: `px2_twin/sims/draw_force/root.py`. The options are parameters only; no DesignSpec field or preset is
  added. Request `CORE-1796112189` asks for one.

### Two-support root
- **Beam.** The limb runs from its butt (s −58) through the holder to a junction at s 22. That segment is a
  linear Euler–Bernoulli beam-column: Hermite elements, h 0.4 mm in the contact zones and 2.0 mm elsewhere.
  It carries the free limb's axial force over its whole length (geometric stiffness). The axial reaction is
  assumed at the butt.
- **Free limb.** From s 22 to the tip it is the existing large-deflection elastica. It starts from the
  junction's displaced and rotated pose, and the junction moves back by ∫½w′² ds from the butt. The whole
  mechanism (limb, cams, strings) is solved at every draw position as before. Nothing is back-solved from a
  single pose.
- **Supports.** All are one-sided and frictionless.

  | Support | Face | Geometry | Source |
  |---|---|---|---|
  | RearLimbHolder | tension (+n) | flat at n +2.500 over s −56.30…−43.00, R 1.7 at the rear end, then the blend that lifts off (quartic fit through 23 mesh points, z 4.3 slice) | CAD-09 `rear_holder_flat`; blend from the export mesh, printed and checked by `docs/strings/root_geometry.py` |
  | CylLimbRetainer | compression (−n) | crown R 100.0 with apex at s 15.3429, n −2.150; end blends R 1.0 out to s 9.7733 and 20.9126 | CAD-09 `retainer.crown` |
  | LimbCushion (TPU) | tension | flat at n +2.000 over s 8.4345…15.4345 with R 5 fillets; Winkler foundation, E_TPU × width ÷ 7.5 mm. **Off in the base case** | CAD-09 `cushion` |
  | M3x6 head | tension | rigid stop at n +3.000 over s 9.18…14.68. Off in the base case; the gap to it is always reported | CAD-09 `screw` |

- **How contact is solved.** Each rigid support is a point contact at the minimum of the continuous gap
  between the limb face and the part, so the contact walks along the part as the load rises. The face is the
  mid-plane offset by (t/2)√(1+w′²) along n, Newton-linearised. That puts the force on the line of the
  section whose face touches, and gives the force its moment.
- **Moments** are taken by statics: end loads plus contact forces.
- **Squeeze as preload** (Gabriel 2026-12-01). The 0.35 mm crown overlap is geometric. The straight limb has
  to rise 0.35 mm at the crown apex while seating on the rear holder, so the no-load pose is tilted. The
  0.50 mm on the TPU acts only when the cushion has a stiffness (table 5).
- **The CAD limb as drawn is not used as the deformed shape.** It is drawn curved from s = 0 (R 260.6958)
  and passes 0.47 to 1.01 mm through the crown. Here, as in the rigid model, the limb is straight and
  unstressed when unloaded.

### Tip grip
`TipGrip()`: 212 mm free, 20 mm rigid, axle offset (10, 7.76). This is the LimbClamp grip read by CAD-09
(`limb_tip_clamp`) and by audit BAL-01.1 script A. Reproduced here: all four clamp parts span 30.00–50.00 mm of
the 50 mm tip straight, and the M4 screws span 30.5–37.5 and 42.5–49.5.

## 2. Findings

All values `simulated`; E `assumed`. Per limb = one of the two limbs of a cam. Without the cushion,
positions and strains are E-free and forces scale with E (tables 1–2).

1. **The root model barely moves the force, strain or stiffness.** Full draw, E 35, with the tip grip
   (root + tip) against the rigid clamp:
   - peak force at the nut 510.5 N against 517.0 (−1.3 %);
   - stored energy 19.98 J against 19.76 (+1.1 %);
   - fill factor 0.2687 against 0.2625;
   - peak bending strain 0.972 % against 1.000 %.

   The root alone gives 512.7 N, 20.05 J and 0.976 %; the tip grip alone 514.8 N, 19.69 J and 0.996 %
   (the auditor's scratch run gave 514.8 N, 0.996 %, 19.69 J: reproduced). Why so little changes:
   - the free span is shorter: the free limb starts at the loaded section, s 20.2 instead of 0;
   - the root rotates 4.4° toward the draw;
   - the 0.35 mm crown squeeze tilts the unloaded limb 0.34° away from it.

   These nearly cancel. STR-05's "stiffness about unchanged" holds.
2. **The peak strain moves from the clamp point (s 0) to the limb section s 20.2 that bears on the retainer's R1 front blend (contact point on the part s 19.99).** It is
   the largest strain anywhere on the limb, and it is inside the holder: the limb section over the
   retainer contact.
3. **Where the limb bears on the retainer** (table 3):
   - At brace the contact is at s 15.87, 0.5 mm from the crown apex.
   - It walks forward as the root rotates, 100 mm of crown per radian. It reaches the end of the R 100
     crown (s 19.96, where the crown's tangent is 2.6°) at about 110 mm of draw, root rotation 2.8°.
   - From there to the rear stop it bears **on the R 1.0 front blend**: s 19.96 → 19.99 at full draw
     (rotation 4.4°) → 19.995 at the rear stop (4.7°).
   - It never reaches the blend's end at s 20.91. STR-05's "rocks onto its front corner at s 20.7" is not
     what happens; the auditor's point (a 10.9 mm face needs about R ≤ 60 to span 5°) is confirmed: the
     crown spans only 2.6°.
   - Line load on the R 1 blend: 19.6 / 22.9 / 26.1 N/mm at E 30 / 35 / 40 at full draw, 20.2 / 23.5 /
     26.9 at the rear stop. This is a 20 mm limb, the reaction spread over its full width; on the 15 mm
     flat of a stadium section, ×1.33.
   - The rear contact is on the RearLimbHolder's blend, not its flat: s −42.5 at brace, −40.9 at full
     draw, −40.6 at the rear stop, i.e. 2.4 mm past the end of the flat at −43.0.
4. **Reactions**, E 35, full draw: rear holder 423 N per limb, retainer 457 N per limb. At the rear stop:
   452 / 470 N per limb.
5. **The limb lifts toward the M3x6 head.** Over s 9.18–14.68 the tension face rises 0.371 mm at brace,
   0.862 at full draw and 0.909 at the rear stop (E-free). The head as drawn is 0.50 mm from the
   straight-limb face, so the gap closes at about 85 mm of draw: −0.36 mm at full draw, −0.41 at the rear
   stop. In the base case the limb would have to pass through the head. The two physical outcomes are
   bounded in table 5:
   - With the head as a rigid stop: 478.1 / 557.8 / **637.5 N** at E 30 / 35 / 40, 1.067 % (bending;
     1.077 % with membrane) at every E, 18.20 / 21.23 / 24.26 J. At the rear stop 560.1 / 653.5 / **746.8 N**
     and 1.140 / 1.151 %. The head carries 1617 / 1887 / 2156 N per limb, which an M3 thread in 2.5 mm of
     6061 under a TPU-seated head will not hold. Adding the cushion (50 × 5) to the stop changes the force
     by 0.1 N (557.9 / 637.6 N), so the stop alone is the bound.
   - With the cushion stiff (the 0.50 mm squeeze as preload, E_TPU 25–100 MPa, 5–15 mm effective
     width): at E 35, 515.9 to 538.2 N and 0.982 to 1.026 % (25 × 5 to 50 × 15); at E 40, 588.9 to
     **632.0 N** and 0.981 to 1.056 % (25 × 5 to 100 × 15). The lift under the head is still 0.55–0.82 mm.
   - The stiffest cushion, 100 MPa × 15 mm, solves at E 40: 632.0 N at full draw, 1.056 / 1.066 %, rear
     stop 737.1 N and 1.123 / 1.134 %, W − ΔU −1.73 mJ. At E 35 it is **not a result**: the brace lands on
     another equilibrium (brace x −37.42 against −38.01 at E 40), the sweep stops on a solver failure at
     23.5 mm of draw, and W − ΔU is +103.8 mJ. The reason is physical: the stiffer the cushion, the less
     the rear holder carries at brace. Rear reaction at brace per limb, E 35: 65.7 N without cushion,
     57.5 (25 × 5), 49.8 (50 × 5), 36.1 (100 × 5), 24.0 (50 × 15), 2.2 (100 × 15; 1.5 at E 40). At 100 × 15
     the butt is barely held and the brace pose is set by the cushion-to-crown pinch alone, next to a
     contact change, so two brace states are close. Which one is physical was not established; the E 40
     value is used; scaled by E alone the E 35 value would be about 553 N (632.0 × 35 / 40; an estimate, not simulated: with a cushion the force is not exactly ∝ E, 50 × 15 gives 538.2 against 535.2 scaled).

   Gabriel (2026-12-01): the head is meant to seat on metal and the CAD lane is to fix the screw length.
   The gap reported here is against the head as currently drawn. Nothing is fixed here (STR-08).
6. **Geometry sensitivity** (table 6): every ±1 mm shift and every crown radius 85 / 105 / flat moves the
   peak force by at most 2.6 N and the strain by at most 0.004 %. The 0.35 mm crown squeeze matters more:
   - squeeze 0 gives −4.3 N and −0.015 %; doubled to 0.70 mm gives +4.3 N and +0.015 %;
   - the lift under the head is 0.57 mm with squeeze 0 and 1.16 mm with 0.70.

   The contact stays on the front blend in every case. The blend radius moves the contact point (R 0.5:
   s 20.45; R 2.0: 19.06) but not the force: under 2 N.
7. **Left and right sides** (CAD-09: clamp y +72.7404 / −72.8404) differ by 0.1 N and 0.001 %. The right
   side is marginally worse in strain: 0.973 against 0.972 %.
8. **Tip grip, right-side asymmetry.**
   - A 0.09 mm one-sided gap lets the 20 mm grip rotate at most 0.09/20 rad = 0.26°. Running the tip
     rotated ±0.26° (table 8) moves the force at the nut by ±0.09 N and the strain by ±0.0003 %
     (simulated). Bounded by this, the tip rotation is negligible for force and strain.
   - A 0.09 mm interference removes that freedom, so the tip is the rigid grip modelled; its effect is a
     local clamping stress at the slot walls and exit edges, not a change in the draw curve. That is
     assumed, not simulated here (STR-08 sizes the fit).
9. **Limits** (table 9; no limit, check or threshold was changed):
   - Rigid clamp: 517.0 N and 1.000 % at E 35 sit on the 517 N / 1.0 % defaults by construction (the build
     was derated to them). At E 40, 590.9 N is above the 517 N nominal.
   - The rear stop is above 600 N in every model at E 35 and E 40 (STR-09's finding): rigid 611.3 / 698.6 N;
     root + tip 599.6 / 685.2 N.
   - With the cushion stiff or the head as a stop, the full-draw force is above 517 N already at E 35, and
     at E 40 above 600 N: TPU 100 × 5 603.3 N, TPU 50 × 15 611.7 N, TPU 100 × 15 632.0 N, screw stop
     **637.5 N** (the largest full-draw force in the study). Strain above 1.0 % appears at full draw with
     the stiffer cushions (1.006 to 1.056 %) and the screw stop (1.067 %, 1.077 % with membrane, at every
     E), and at the rear stop in every model (1.039 to 1.151 %). The largest rear-stop force is the screw
     stop at E 40: 746.8 N.

**Which model the string pick should be judged on.** Both, and the larger force and strain govern, as
the task says. Today:
- The rigid clamp governs over the two-support root **as long as the cushion carries nothing and the limb
  does not reach the screw head**. The root alone lowers force and strain by about 1–3 %.
- Neither condition holds in the CAD as drawn: the squeeze is an intended preload, and the limb lifts
  0.86 mm into a 0.50 mm gap.
- Until CAD fixes the screw and STR-08 sizes the cushion, STR-03 should take the larger of:
  - the rigid clamp;
  - root + tip with the cushion stiff: TPU 50 MPa × 5 mm as the nominal assumption, and the top of the
    assumed range, 100 × 15, as the upper bound (valid at E 40; at E 35 there is no valid 100 × 15 run:
    take the E-scaled estimate, about 553 N (finding 5), or obtain a valid 100 × 15 run at E 35; not
    50 × 15, which gives 538.2 N, about 15 N under it (audit STR-10.2). Today the screw stop at E 35,
    557.8 N, is larger and governs either way);
  - for the head as drawn, the screw-stop bound, at every E.
- On the frozen build that is the root model. At E 35: +4 to +21 N with the cushion, +41 N with the head
  as a stop. At E 40 (the overload case): rigid 590.9 N, cushion 594.0 (50 × 5) to 632.0 N (100 × 15),
  head as a stop **637.5 N**, i.e. +46.6 N over the rigid clamp and 37.5 N over the 600 N overload; at the
  rear stop 746.8 N. The rigid clamp would understate the force at the nut.

### STR-05's hand estimates against the simulation (E 35, full draw)

| Quantity | STR-05 (assumed, hand statics) | Simulated, root + tip | Why they differ |
|---|---|---|---|
| Free span | 161 mm (182 − 21, limb leaving at the front blend) | free limb from the loaded section s 20.2: 161.8 mm with the 182 / 50 tip, 191.8 mm with the CAD tip grip | agrees; the tip grip adds 30 mm |
| Root rotation | 4.2–5.5° (span 60–78 mm) | 4.41° (4.73° at the rear stop) | the span between the contacts is 60.9 mm (rear contact −40.9 on the holder blend, retainer 19.99), the short end of STR-05's range |
| Reactions per limb | 343–446 N | rear 423 N, retainer 457 N | same moment-over-span; the retainer carries the rear reaction plus the end shear, so it is 11 N above 446 |
| Line load on the retainer | 15–22 N/mm | 22.9 N/mm (20 mm limb) | span at the short end; STR-05 had the corner at s 20.7, the simulation puts the contact at 19.99 on the R1 blend |
| Stiffness | about unchanged | peak force −1.3 %, energy +1.1 % | agrees |

### Convergence and energy (table 7)
- **Root mesh 0.4 / 2.0 mm (default) → 0.2 / 1.0 (refine 2): converged.** The whole sweep (288 points,
  draw 2.1–145.61 mm) is computed at both. Pointwise over all 287 shared points the force at the nut differs
  by ≤ 2.5e-5 N, the root rotation by ≤ 2.2e-5° and the lift by ≤ 5.4e-5 mm. W − ΔU is −1.34 mJ at both.
- **0.1 / 0.5 (refine 4): values agree where computed, but the sweep is incomplete.** The sweep runs from
  full draw toward the brace. With the root at 0.1 mm it stalls: the draw step is halved down to its
  minimum (0.062 mm) and fsolve still fails its 1e-5 residual test, so the sweep stops at **51.5 mm of
  draw** (281 points over 51.5–145.61 mm); with the root alone (`root_refine4`) it stops at **95.0 mm**
  (147 points). The first 49 / 93 mm of draw are not computed, so peak-over-stroke, stored energy and
  W − ΔU over the stroke are not defined for these runs (the −680 / −4320 mJ the code prints are the
  missing interval, not an energy error). On the interval that is computed: W − ΔU closes to −0.54 mJ
  (refine 4, against −0.55 mJ for the default mesh over the full stroke) and +0.06 mJ (root_refine4); the
  force differs from the default mesh by ≤ 2.5e-3 N (≤ 3.2e-3 N for root_refine4), the root rotation by
  ≤ 3.7e-5° and the lift by ≤ 5.7e-5 mm. Full draw and rear stop are identical to every printed digit.
  The stall is numerical conditioning of the finer beam inside fsolve (root response noise about 4e-9 rad
  at 0.1 mm against 5e-11 at 0.4); the solver's 1e-5 was not changed.
- **0.05 / 0.25 (refine 8): failed.** Only 3 points, at 145.86–145.99 mm of draw, none of them at the Load
  pose string position (145.61). It is not a result; table 7 prints it with "–" for the stroke quantities.
- So the discretisation was halved once with a complete, identical result and twice with pointwise
  agreement on 51.5–145.61 mm of draw; a full twice-halved sweep was not obtained.
- Elastica steps 60 → 120 → 240: unchanged to 0.01 N, W − ΔU −1.34 → −0.77 → −0.63 mJ. Draw step 0.5 →
  0.25: unchanged. Penalty ×10: unchanged.
- **W on the hook = ΔU** within −0.6 to −1.7 mJ in every valid case, against STR-01's 10 mJ (the rigid
  clamp gives −0.38 to −0.55 mJ). The diagnostic run without the geometric stiffness in the root segment
  gives +37.8 mJ (listed as not a result): the axial force through the rotating root is needed for the
  energy to close.

### What would move if CAD-09 corrects a value
CAD-09 has since merged (`2026-12-01_asbuilt_2.json`, key `limb_root`) with every value used here, so
nothing moves today. The list below says what would move if a later CAD read or a CAD change (screw
length, cushion, STR-08) changes a value.
- **Crown overlap (0.35 mm)**, i.e. the retainer axis at n −7.00 + 4.85. ±0.35 mm moves the force by ∓4.3 N
  and the strain by ∓0.015 % at E 35, and the lift under the head by about 0.3 mm. It moves the most of any
  input here.
- **Rear holder flat and blend.** The contact sits on the blend, read from the mesh, not on the flat.
  ±1 mm along s gives ±1.5 N and ±0.003 %.
- **Retainer position along s.** ±1 mm gives ±2.6 N and ±0.004 %, and moves the contact point 1 mm with it.
- **Crown R** (85 / 105 / flat) and **blend R** (0.5 / 2.0): under 2 N; the blend radius moves the contact
  point (20.45 / 19.06).
- **M3 head position.** It sets whether the limb reaches the head: lift 0.86 mm against a gap of 0.50 as
  drawn.
- **Cushion geometry and TPU modulus.** E_TPU × effective width sets 5 to 28 N of the force (table 5).

### Not modelled
- No friction at the contacts (the limb slides about 4 mm along the retainer over the draw).
- No contact compliance of the 6061 or the GFRP (penalty only).
- The tangential part of the retainer force is left out of the axial force of the root segment (about 7 %
  of the reaction).
- Section 3D effects: the crown's far end is a sharp edge 0.1 mm inside the limb flat (CAD-09), and the
  20 mm limb's position across the 25 mm holder is not in the CAD.
- The TPU modelled as a Winkler foundation on the flat and R5 profile, while the 6 mm counterbore takes most
  of the flat.
- TPU 100 MPa × 15 mm at E 35: run, not a result (other brace equilibrium, sweep incomplete, W − ΔU
  +103.8 mJ; finding 5). At E 40 it is a valid result and is reported.

## 3. Tables

### 1. Rigid clamp against the two-support root, full draw (string x of the CAD Load pose)

| quantity | rigid E30 | root E30 | tip E30 | root+tip E30 | rigid E35 | root E35 | tip E35 | root+tip E35 | rigid E40 | root E40 | tip E40 | root+tip E40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| peak force at the nut, N | 443.2 | 439.5 | 441.3 | 437.6 | 517.0 | 512.7 | 514.8 | 510.5 | 590.9 | 586.0 | 588.4 | 583.5 |
| stored energy, J | 16.94 | 17.18 | 16.88 | 17.12 | 19.76 | 20.05 | 19.69 | 19.98 | 22.59 | 22.91 | 22.51 | 22.83 |
| fill factor U/(F_peak·stroke) | 0.2625 | 0.2685 | 0.2627 | 0.2687 | 0.2625 | 0.2685 | 0.2627 | 0.2687 | 0.2625 | 0.2685 | 0.2627 | 0.2687 |
| stroke, mm | 145.60 | 145.60 | 145.61 | 145.61 | 145.60 | 145.60 | 145.61 | 145.61 | 145.60 | 145.60 | 145.61 | 145.61 |
| peak strain, bending, % | 1.000 | 0.976 | 0.996 | 0.972 | 1.000 | 0.976 | 0.996 | 0.972 | 1.000 | 0.976 | 0.996 | 0.972 |
| peak strain, bending + membrane, % | 1.010 | 0.985 | 1.005 | 0.981 | 1.010 | 0.985 | 1.005 | 0.981 | 1.010 | 0.985 | 1.005 | 0.981 |
| peak-strain section s, mm | 0.00 | 20.18 | 0.00 | 20.18 | 0.00 | 20.18 | 0.00 | 20.18 | 0.00 | 20.18 | 0.00 | 20.18 |
| strain inside the holder (s ≤ crown contact), % | – | 0.976 | – | 0.972 | – | 0.976 | – | 0.972 | – | 0.976 | – | 0.972 |
| rear holder reaction, N per limb | – | 364.0 | – | 362.2 | – | 424.7 | – | 422.6 | – | 485.4 | – | 483.0 |
| retainer reaction, N per limb | – | 393.8 | – | 391.7 | – | 459.4 | – | 457.0 | – | 525.1 | – | 522.3 |
| retainer line load, N/mm (20 mm limb) | – | 19.7 | – | 19.6 | – | 23.0 | – | 22.9 | – | 26.3 | – | 26.1 |
| retainer contact s, mm | – | 19.99 | – | 19.99 | – | 19.99 | – | 19.99 | – | 19.99 | – | 19.99 |
| rear contact s, mm | – | -40.78 | – | -40.79 | – | -40.78 | – | -40.79 | – | -40.78 | – | -40.79 |
| root rotation at the retainer contact, deg | – | -4.43 | – | -4.41 | – | -4.43 | – | -4.41 | – | -4.43 | – | -4.41 |
| limb lift toward +n under the M3 head (max over s 9.18–14.68), mm | – | 0.865 | – | 0.862 | – | 0.865 | – | 0.862 | – | 0.865 | – | 0.862 |
| gap to the M3 head as drawn, mm (− = would overlap) | – | -0.365 | – | -0.362 | – | -0.365 | – | -0.362 | – | -0.365 | – | -0.362 |
| brace Tp, N | 16.0 | 18.3 | 15.9 | 18.2 | 18.7 | 21.4 | 18.6 | 21.3 | 21.3 | 24.4 | 21.3 | 24.3 |
| brace Ts, N | 21.4 | 24.5 | 21.3 | 24.4 | 25.0 | 28.6 | 24.9 | 28.5 | 28.6 | 32.7 | 28.4 | 32.6 |
| cam rotation brace→full, deg | 85.52 | 85.27 | 85.55 | 85.30 | 85.52 | 85.27 | 85.55 | 85.30 | 85.52 | 85.27 | 85.55 | 85.30 |
| W_hook − ΔU, mJ | -0.38 | -0.69 | -0.85 | -1.15 | -0.45 | -0.80 | -0.99 | -1.34 | -0.51 | -0.92 | -1.14 | -1.53 |

### 2. Same, at the rear-stop string position (STR-09 over-travel, string on the hooks)

| quantity | rigid E30 | root E30 | tip E30 | root+tip E30 | rigid E35 | root E35 | tip E35 | root+tip E35 | rigid E40 | root E40 | tip E40 | root+tip E40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| string x, mm | -186.320 | -186.320 | -186.320 | -186.320 | -186.320 | -186.320 | -186.320 | -186.320 | -186.320 | -186.320 | -186.320 | -186.320 |
| force at the nut (string on the hooks), N | 523.9 | 516.2 | 521.6 | 513.9 | 611.3 | 602.3 | 608.5 | 599.6 | 698.6 | 688.3 | 695.4 | 685.2 |
| strain, bending, % | 1.060 | 1.044 | 1.054 | 1.039 | 1.060 | 1.044 | 1.054 | 1.039 | 1.060 | 1.044 | 1.054 | 1.039 |
| strain, bending + membrane, % | 1.071 | 1.055 | 1.065 | 1.049 | 1.071 | 1.055 | 1.065 | 1.049 | 1.071 | 1.055 | 1.065 | 1.049 |
| peak-strain section s, mm | 0.00 | 20.20 | 0.00 | 20.20 | 0.00 | 20.20 | 0.00 | 20.20 | 0.00 | 20.20 | 0.00 | 20.20 |
| strain inside the holder, % | – | 1.044 | – | 1.039 | – | 1.044 | – | 1.039 | – | 1.044 | – | 1.039 |
| rear reaction, N per limb | – | 389.7 | – | 387.7 | – | 454.7 | – | 452.3 | – | 519.6 | – | 516.9 |
| retainer reaction, N per limb | – | 405.4 | – | 403.1 | – | 473.0 | – | 470.3 | – | 540.6 | – | 537.5 |
| retainer line load, N/mm | – | 20.3 | – | 20.2 | – | 23.6 | – | 23.5 | – | 27.0 | – | 26.9 |
| retainer contact s, mm | – | 20.00 | – | 20.00 | – | 20.00 | – | 20.00 | – | 20.00 | – | 20.00 |
| root rotation, deg | – | -4.76 | – | -4.73 | – | -4.76 | – | -4.73 | – | -4.76 | – | -4.73 |
| lift under the M3 head, mm | – | 0.912 | – | 0.909 | – | 0.912 | – | 0.909 | – | 0.912 | – | 0.909 |
| gap to the M3 head as drawn, mm | – | -0.412 | – | -0.409 | – | -0.412 | – | -0.409 | – | -0.412 | – | -0.409 |

### 3. Contact position against root rotation, root+tip_E35 (positions are E-free)

| draw, mm | force at nut, N | root rotation, deg | retainer contact s | on the R1 blend | rear contact s | retainer N/limb | rear N/limb | lift under M3 head, mm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.1 | 0.7 | -0.30 | 15.869 | no | -42.48 | 84.3 | 65.8 | 0.371 |
| 12.1 | 4.5 | -0.32 | 15.908 | no | -42.47 | 87.1 | 67.9 | 0.373 |
| 22.1 | 9.1 | -0.38 | 16.003 | no | -42.45 | 93.7 | 73.2 | 0.378 |
| 32.1 | 15.3 | -0.47 | 16.158 | no | -42.42 | 104.5 | 81.6 | 0.387 |
| 42.1 | 23.8 | -0.59 | 16.378 | no | -42.37 | 119.5 | 93.5 | 0.399 |
| 52.1 | 35.7 | -0.76 | 16.671 | no | -42.31 | 138.8 | 108.9 | 0.415 |
| 62.1 | 52.2 | -0.97 | 17.042 | no | -42.23 | 162.6 | 128.0 | 0.436 |
| 72.1 | 74.5 | -1.24 | 17.500 | no | -42.13 | 190.5 | 150.8 | 0.462 |
| 82.1 | 103.9 | -1.55 | 18.052 | no | -42.01 | 222.2 | 177.1 | 0.494 |
| 92.1 | 141.6 | -1.93 | 18.705 | no | -41.88 | 256.8 | 206.7 | 0.533 |
| 102.1 | 188.6 | -2.36 | 19.464 | no | -41.73 | 293.4 | 239.3 | 0.579 |
| 112.1 | 245.3 | -2.82 | 19.962 | yes | -41.55 | 331.9 | 275.8 | 0.635 |
| 122.1 | 311.4 | -3.27 | 19.970 | yes | -41.34 | 372.2 | 317.2 | 0.700 |
| 132.1 | 387.9 | -3.75 | 19.978 | yes | -41.11 | 410.8 | 360.9 | 0.767 |
| 142.1 | 476.3 | -4.24 | 19.986 | yes | -40.88 | 445.9 | 406.4 | 0.837 |
| 148.3 | 599.6 | -4.73 | 19.995 | yes | -40.63 | 470.3 | 452.3 | 0.909 |

### 4. Left and right clamp points (CAD-09: y +72.7404 / −72.8404; right run as |y| 72.8404, all else mirrored)

| case | peak N | U J | strain % | strain + membrane % | rear-stop N | rear-stop strain % |
| --- | --- | --- | --- | --- | --- | --- |
| rigid_E30 | 443.2 | 16.94 | 1.000 | 1.010 | 523.9 | 1.060 |
| rigid_right_E30 | 443.1 | 16.97 | 1.001 | 1.011 | 523.7 | 1.061 |
| root+tip_E30 | 437.6 | 17.12 | 0.972 | 0.981 | 513.9 | 1.039 |
| root+tip_right_E30 | 437.5 | 17.15 | 0.973 | 0.982 | 513.7 | 1.040 |
| rigid_E35 | 517.0 | 19.76 | 1.000 | 1.010 | 611.3 | 1.060 |
| rigid_right_E35 | 516.9 | 19.80 | 1.001 | 1.011 | 611.0 | 1.061 |
| root+tip_E35 | 510.5 | 19.98 | 0.972 | 0.981 | 599.6 | 1.039 |
| root+tip_right_E35 | 510.5 | 20.01 | 0.973 | 0.982 | 599.3 | 1.040 |
| rigid_E40 | 590.9 | 22.59 | 1.000 | 1.010 | 698.6 | 1.060 |
| rigid_right_E40 | 590.8 | 22.63 | 1.001 | 1.011 | 698.2 | 1.061 |
| root+tip_E40 | 583.5 | 22.83 | 0.972 | 0.981 | 685.2 | 1.039 |
| root+tip_right_E40 | 583.4 | 22.87 | 0.973 | 0.982 | 684.9 | 1.040 |

### 5. Cushion with a stiffness (squeeze 0.50 mm as preload) and the M3 head as a stop (root+tip)

| case | peak N | U J | fill | strain % | strain + membrane % | cushion N/limb full | retainer contact s | root rot deg | lift under head mm | M3 head N/limb | rear N/limb at brace | brace x | draw range, mm | rear-stop N | rear-stop strain % | rear-stop strain + membrane % | W−ΔU mJ | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| root+tip_E30 | 437.6 | 17.12 | 0.2687 | 0.972 | 0.981 | 0.0 | 19.99 | -4.41 | 0.862 | 0.0 | 56.3 | -38.03 | 2.1–145.61 | 513.9 | 1.039 | 1.049 | -1.15 | yes |
| root+tip_E35 | 510.5 | 19.98 | 0.2687 | 0.972 | 0.981 | 0.0 | 19.99 | -4.41 | 0.862 | 0.0 | 65.7 | -38.03 | 2.1–145.61 | 599.6 | 1.039 | 1.049 | -1.34 | yes |
| root+tip_E40 | 583.5 | 22.83 | 0.2687 | 0.972 | 0.981 | 0.0 | 19.99 | -4.41 | 0.862 | 0.0 | 75.1 | -38.03 | 2.1–145.61 | 685.2 | 1.039 | 1.049 | -1.53 | yes |
| root+tip_tpu25w5_E35 | 515.9 | 20.26 | 0.2697 | 0.982 | 0.991 | 228.3 | 19.99 | -4.19 | 0.824 | 0.0 | 57.5 | -38.03 | 2.1–145.62 | 605.3 | 1.049 | 1.060 | -1.36 | yes |
| root+tip_tpu25w5_E40 | 588.9 | 23.11 | 0.2695 | 0.981 | 0.990 | 229.1 | 19.99 | -4.22 | 0.828 | 0.0 | 66.8 | -38.03 | 2.1–145.62 | 691.0 | 1.048 | 1.058 | -1.56 | yes |
| root+tip_tpu50w5_E35 | 520.9 | 20.52 | 0.2705 | 0.992 | 1.001 | 443.9 | 19.98 | -3.98 | 0.788 | 0.0 | 49.8 | -38.02 | 2.1–145.62 | 610.7 | 1.059 | 1.070 | -1.39 | yes |
| root+tip_tpu50w5_E40 | 594.0 | 23.38 | 0.2703 | 0.990 | 0.999 | 447.0 | 19.98 | -4.03 | 0.796 | 0.0 | 59.1 | -38.02 | 2.1–145.62 | 696.4 | 1.057 | 1.067 | -1.58 | yes |
| root+tip_tpu100w5_E35 | 530.1 | 20.97 | 0.2716 | 1.010 | 1.020 | 842.6 | 19.98 | -3.60 | 0.721 | 0.0 | 36.1 | -38.02 | 2.1–145.63 | 620.3 | 1.077 | 1.088 | -1.42 | yes |
| root+tip_tpu100w5_E40 | 603.3 | 23.84 | 0.2714 | 1.006 | 1.015 | 853.4 | 19.98 | -3.69 | 0.737 | 0.0 | 45.0 | -38.02 | 2.1–145.62 | 706.3 | 1.073 | 1.083 | -1.62 | yes |
| root+tip_tpu50w15_E35 | 538.2 | 21.34 | 0.2722 | 1.026 | 1.036 | 1203.4 | 19.97 | -3.26 | 0.662 | 0.0 | 24.0 | -38.01 | 2.1–145.63 | 628.9 | 1.093 | 1.104 | -1.46 | yes |
| root+tip_tpu50w15_E40 | 611.7 | 24.23 | 0.2720 | 1.021 | 1.030 | 1225.3 | 19.97 | -3.39 | 0.683 | 0.0 | 32.4 | -38.02 | 2.1–145.63 | 715.2 | 1.087 | 1.098 | -1.66 | yes |
| root+tip_tpu100w15_E35 | 555.5 | 21.86 | 0.2692 | 1.062 | 1.072 | 2143.6 | 19.56 | -2.42 | 0.529 | 0.0 | 2.2 | -37.42 | 23.5–146.22 | 649.5 | 1.131 | 1.143 | 103.78 | **NO** |
| root+tip_tpu100w15_E40 | 632.0 | 25.07 | 0.2724 | 1.056 | 1.066 | 2184.5 | 19.89 | -2.60 | 0.550 | 0.0 | 1.5 | -38.01 | 2.1–145.64 | 737.1 | 1.123 | 1.134 | -1.73 | yes |
| root+tip_screwstop_E30 | 478.1 | 18.20 | 0.2614 | 1.067 | 1.077 | 0.0 | 19.26 | -2.24 | 0.502 | 1617.2 | 56.3 | -38.03 | 2.1–145.61 | 560.1 | 1.140 | 1.151 | -1.14 | yes |
| root+tip_screwstop_E35 | 557.8 | 21.23 | 0.2614 | 1.067 | 1.077 | 0.0 | 19.26 | -2.24 | 0.502 | 1886.7 | 65.7 | -38.03 | 2.1–145.61 | 653.5 | 1.140 | 1.151 | -1.33 | yes |
| root+tip_screwstop_E40 | 637.5 | 24.26 | 0.2614 | 1.067 | 1.077 | 0.0 | 19.26 | -2.24 | 0.502 | 2156.2 | 75.1 | -38.03 | 2.1–145.61 | 746.8 | 1.140 | 1.151 | -1.52 | yes |
| root+tip_screwstop_tpu50w5_E35 | 557.9 | 21.36 | 0.2629 | 1.067 | 1.077 | 348.9 | 19.24 | -2.23 | 0.502 | 1621.6 | 49.8 | -38.02 | 2.1–145.62 | 653.6 | 1.140 | 1.151 | -1.37 | yes |
| root+tip_screwstop_tpu50w5_E40 | 637.6 | 24.39 | 0.2627 | 1.067 | 1.077 | 348.9 | 19.24 | -2.23 | 0.502 | 1891.2 | 59.1 | -38.02 | 2.1–145.62 | 747.0 | 1.140 | 1.151 | -1.56 | yes |

### 6. Geometry sensitivity (root+tip, E 35; change from the nominal)

| case | peak N | Δ peak N | U J | strain % | Δ strain % | retainer contact s full | on blend | root rot deg | lift under head mm | rear-stop N | rear-stop strain % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| root+tip_E35 | 510.5 | 0.00 | 19.98 | 0.972 | 0.0000 | 19.99 | yes | -4.41 | 0.862 | 599.6 | 1.039 |
| root+tip_rear_s-1_E35 | 509.0 | -1.54 | 19.90 | 0.968 | -0.0031 | 19.99 | yes | -4.47 | 0.875 | 597.9 | 1.036 |
| root+tip_rear_s+1_E35 | 512.1 | 1.55 | 20.05 | 0.975 | 0.0031 | 19.99 | yes | -4.35 | 0.850 | 601.3 | 1.042 |
| root+tip_crown_s-1_E35 | 508.0 | -2.54 | 19.84 | 0.967 | -0.0042 | 18.99 | yes | -4.31 | 0.807 | 597.1 | 1.034 |
| root+tip_crown_s+1_E35 | 513.1 | 2.56 | 20.12 | 0.976 | 0.0042 | 20.99 | yes | -4.51 | 0.918 | 602.1 | 1.043 |
| root+tip_squeeze0_E35 | 506.2 | -4.34 | 19.45 | 0.957 | -0.0145 | 19.99 | yes | -4.68 | 0.568 | 596.2 | 1.025 |
| root+tip_squeeze0.70_E35 | 514.8 | 4.27 | 20.49 | 0.986 | 0.0146 | 19.98 | yes | -4.14 | 1.156 | 602.9 | 1.052 |
| root+tip_crownR85_E35 | 510.3 | -0.23 | 19.94 | 0.971 | -0.0008 | 19.99 | yes | -4.42 | 0.846 | 599.4 | 1.038 |
| root+tip_crownR105_E35 | 510.6 | 0.06 | 19.98 | 0.972 | 0.0002 | 19.99 | yes | -4.41 | 0.867 | 599.6 | 1.039 |
| root+tip_crown_flat_E35 | 511.8 | 1.29 | 20.16 | 0.976 | 0.0044 | 19.99 | yes | -4.33 | 0.951 | 600.6 | 1.043 |
| root+tip_blendR0.5_E35 | 511.4 | 0.91 | 20.00 | 0.973 | 0.0010 | 20.45 | yes | -4.47 | 0.869 | 600.5 | 1.040 |
| root+tip_blendR2.0_E35 | 508.7 | -1.88 | 19.92 | 0.969 | -0.0023 | 19.06 | yes | -4.29 | 0.843 | 597.7 | 1.036 |

### 7. Convergence (root+tip, E 35 unless named)

Rows marked NO are not results: the sweep stopped on a solver failure before reaching the brace, so peak, energy and W − ΔU over the stroke are not defined; 'W − ΔU on the computed interval' is the closure between the first and last computed points.

| case | root elements | points | draw range, mm | smallest draw step, mm | peak N | U J | strain % | retainer s full | root rot deg | lift mm | rear-stop N | W−ΔU mJ | W−ΔU on the computed interval, mJ | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| root_E35 | 112 | 288 | 2.10–145.60 | 0.500 | 512.72 | 20.047 | 0.9762 | 19.990 | -4.432 | 0.8654 | 602.29 | -0.80 | -0.02 | yes |
| root+tip_E35 | 112 | 288 | 2.11–145.61 | 0.500 | 510.54 | 19.976 | 0.9715 | 19.989 | -4.410 | 0.8623 | 599.58 | -1.34 | -0.55 | yes |
| root+tip_refine2_E35 | 220 | 288 | 2.11–145.61 | 0.500 | 510.54 | 19.976 | 0.9715 | 19.989 | -4.410 | 0.8623 | 599.58 | -1.34 | -0.55 | yes |
| root+tip_refine4_E35 | 440 | 281 | 51.49–145.61 | 0.062 | – | – | 0.9715 | 19.989 | -4.410 | 0.8623 | 599.58 | – | -0.54 | **NO** |
| root+tip_refine8_E35 | 880 | 3 | 145.86–145.99 | 0.062 | – | – | 0.9755 | 19.990 | -4.429 | 0.8650 | – | – | 0.00 | **NO** |
| root+tip_rk120_E35 | 112 | 288 | 2.11–145.61 | 0.500 | 510.54 | 19.975 | 0.9715 | 19.989 | -4.410 | 0.8623 | 599.58 | -0.77 | 0.01 | yes |
| root+tip_rk240_E35 | 112 | 288 | 2.11–145.61 | 0.500 | 510.54 | 19.975 | 0.9715 | 19.989 | -4.410 | 0.8623 | 599.58 | -0.63 | 0.15 | yes |
| root+tip_step0.25_E35 | 112 | 574 | 2.36–145.61 | 0.250 | 510.54 | 19.976 | 0.9715 | 19.989 | -4.410 | 0.8623 | 599.58 | -1.69 | -0.70 | yes |
| root+tip_penalty10_E35 | 112 | 288 | 2.11–145.61 | 0.500 | 510.54 | 19.976 | 0.9715 | 19.989 | -4.410 | 0.8623 | 599.58 | -1.34 | -0.55 | yes |
| root+tip_no_geometric_stiffness_E35 | 112 | 288 | 2.11–145.61 | 0.500 | – | – | 0.9746 | 19.988 | -4.348 | 0.8507 | 601.56 | – | 38.59 | **NO** |
| root_refine4_E35 | 440 | 147 | 95.04–145.60 | 0.062 | – | – | 0.9762 | 19.990 | -4.432 | 0.8655 | 602.29 | – | 0.06 | **NO** |

Pointwise against the default mesh, over each run's computed sweep points (default interpolated in draw):

| case | points compared | max abs Δ force at nut, N | max abs Δ root rotation, deg | max abs Δ lift, mm |
| --- | --- | --- | --- | --- |
| root+tip_refine2_E35 vs root+tip_E35 | 287 | 2.52e-05 | 2.16e-05 | 5.43e-05 |
| root+tip_refine4_E35 vs root+tip_E35 | 280 | 2.48e-03 | 3.21e-05 | 5.64e-05 |
| root+tip_refine8_E35 vs root+tip_E35 | 0 | nan | nan | nan |
| root_refine4_E35 vs root_E35 | 146 | 3.18e-03 | 3.67e-05 | 5.64e-05 |

### 8. Tip grip: bound for a 0.09 mm one-sided gap (tip rotated ±0.26° in the slot), root+tip E 35

| case | peak N | U J | strain % | rear-stop N | rear-stop strain % |
| --- | --- | --- | --- | --- | --- |
| root+tip_E35 | 510.54 | 19.976 | 0.9715 | 599.58 | 1.0387 |
| root+tip_tiprot-0.26_E35 | 510.62 | 19.980 | 0.9713 | 599.69 | 1.0385 |
| root+tip_tiprot+0.26_E35 | 510.45 | 19.971 | 0.9718 | 599.46 | 1.0390 |

### 9. Every value above a limit (517 N nominal, 600 N overload at the nut, 1.0 % strain)

Nominal-geometry cases (groups E, side, tpu, screw); valid results only. Geometry, convergence and tip-asymmetry variants are in tables 6 to 8.

| case | where | value | limit |
| --- | --- | --- | --- |
| rigid_E30 | full draw, strain bending | 1.000 | 1.0 %: exceeded |
| rigid_E30 | full draw, strain + membrane | 1.010 | 1.0 %: exceeded |
| rigid_E30 | rear stop, force | 523.9 | 517 N nominal: exceeded |
| rigid_E30 | rear stop, strain bending | 1.060 | 1.0 %: exceeded |
| rigid_E30 | rear stop, strain + membrane | 1.071 | 1.0 %: exceeded |
| root_E30 | rear stop, strain bending | 1.044 | 1.0 %: exceeded |
| root_E30 | rear stop, strain + membrane | 1.055 | 1.0 %: exceeded |
| tip_E30 | full draw, strain + membrane | 1.005 | 1.0 %: exceeded |
| tip_E30 | rear stop, force | 521.6 | 517 N nominal: exceeded |
| tip_E30 | rear stop, strain bending | 1.054 | 1.0 %: exceeded |
| tip_E30 | rear stop, strain + membrane | 1.065 | 1.0 %: exceeded |
| root+tip_E30 | rear stop, strain bending | 1.039 | 1.0 %: exceeded |
| root+tip_E30 | rear stop, strain + membrane | 1.049 | 1.0 %: exceeded |
| root+tip_right_E30 | rear stop, strain bending | 1.040 | 1.0 %: exceeded |
| root+tip_right_E30 | rear stop, strain + membrane | 1.050 | 1.0 %: exceeded |
| rigid_right_E30 | full draw, strain bending | 1.001 | 1.0 %: exceeded |
| rigid_right_E30 | full draw, strain + membrane | 1.011 | 1.0 %: exceeded |
| rigid_right_E30 | rear stop, force | 523.7 | 517 N nominal: exceeded |
| rigid_right_E30 | rear stop, strain bending | 1.061 | 1.0 %: exceeded |
| rigid_right_E30 | rear stop, strain + membrane | 1.072 | 1.0 %: exceeded |
| rigid_E35 | full draw, peak force | 517.0 | 517 N nominal: exceeded |
| rigid_E35 | full draw, strain bending | 1.000 | 1.0 %: exceeded |
| rigid_E35 | full draw, strain + membrane | 1.010 | 1.0 %: exceeded |
| rigid_E35 | rear stop, force | 611.3 | 600 N overload: EXCEEDED |
| rigid_E35 | rear stop, strain bending | 1.060 | 1.0 %: exceeded |
| rigid_E35 | rear stop, strain + membrane | 1.071 | 1.0 %: exceeded |
| root_E35 | rear stop, force | 602.3 | 600 N overload: EXCEEDED |
| root_E35 | rear stop, strain bending | 1.044 | 1.0 %: exceeded |
| root_E35 | rear stop, strain + membrane | 1.055 | 1.0 %: exceeded |
| tip_E35 | full draw, strain + membrane | 1.005 | 1.0 %: exceeded |
| tip_E35 | rear stop, force | 608.5 | 600 N overload: EXCEEDED |
| tip_E35 | rear stop, strain bending | 1.054 | 1.0 %: exceeded |
| tip_E35 | rear stop, strain + membrane | 1.065 | 1.0 %: exceeded |
| root+tip_E35 | rear stop, force | 599.6 | 517 N nominal: exceeded |
| root+tip_E35 | rear stop, strain bending | 1.039 | 1.0 %: exceeded |
| root+tip_E35 | rear stop, strain + membrane | 1.049 | 1.0 %: exceeded |
| root+tip_right_E35 | rear stop, force | 599.3 | 517 N nominal: exceeded |
| root+tip_right_E35 | rear stop, strain bending | 1.040 | 1.0 %: exceeded |
| root+tip_right_E35 | rear stop, strain + membrane | 1.050 | 1.0 %: exceeded |
| rigid_right_E35 | full draw, strain bending | 1.001 | 1.0 %: exceeded |
| rigid_right_E35 | full draw, strain + membrane | 1.011 | 1.0 %: exceeded |
| rigid_right_E35 | rear stop, force | 611.0 | 600 N overload: EXCEEDED |
| rigid_right_E35 | rear stop, strain bending | 1.061 | 1.0 %: exceeded |
| rigid_right_E35 | rear stop, strain + membrane | 1.072 | 1.0 %: exceeded |
| rigid_E40 | full draw, peak force | 590.9 | 517 N nominal: exceeded |
| rigid_E40 | full draw, strain bending | 1.000 | 1.0 %: exceeded |
| rigid_E40 | full draw, strain + membrane | 1.010 | 1.0 %: exceeded |
| rigid_E40 | rear stop, force | 698.6 | 600 N overload: EXCEEDED |
| rigid_E40 | rear stop, strain bending | 1.060 | 1.0 %: exceeded |
| rigid_E40 | rear stop, strain + membrane | 1.071 | 1.0 %: exceeded |
| root_E40 | full draw, peak force | 586.0 | 517 N nominal: exceeded |
| root_E40 | rear stop, force | 688.3 | 600 N overload: EXCEEDED |
| root_E40 | rear stop, strain bending | 1.044 | 1.0 %: exceeded |
| root_E40 | rear stop, strain + membrane | 1.055 | 1.0 %: exceeded |
| tip_E40 | full draw, peak force | 588.4 | 517 N nominal: exceeded |
| tip_E40 | full draw, strain + membrane | 1.005 | 1.0 %: exceeded |
| tip_E40 | rear stop, force | 695.4 | 600 N overload: EXCEEDED |
| tip_E40 | rear stop, strain bending | 1.054 | 1.0 %: exceeded |
| tip_E40 | rear stop, strain + membrane | 1.065 | 1.0 %: exceeded |
| root+tip_E40 | full draw, peak force | 583.5 | 517 N nominal: exceeded |
| root+tip_E40 | rear stop, force | 685.2 | 600 N overload: EXCEEDED |
| root+tip_E40 | rear stop, strain bending | 1.039 | 1.0 %: exceeded |
| root+tip_E40 | rear stop, strain + membrane | 1.049 | 1.0 %: exceeded |
| root+tip_right_E40 | full draw, peak force | 583.4 | 517 N nominal: exceeded |
| root+tip_right_E40 | rear stop, force | 684.9 | 600 N overload: EXCEEDED |
| root+tip_right_E40 | rear stop, strain bending | 1.040 | 1.0 %: exceeded |
| root+tip_right_E40 | rear stop, strain + membrane | 1.050 | 1.0 %: exceeded |
| rigid_right_E40 | full draw, peak force | 590.8 | 517 N nominal: exceeded |
| rigid_right_E40 | full draw, strain bending | 1.001 | 1.0 %: exceeded |
| rigid_right_E40 | full draw, strain + membrane | 1.011 | 1.0 %: exceeded |
| rigid_right_E40 | rear stop, force | 698.2 | 600 N overload: EXCEEDED |
| rigid_right_E40 | rear stop, strain bending | 1.061 | 1.0 %: exceeded |
| rigid_right_E40 | rear stop, strain + membrane | 1.072 | 1.0 %: exceeded |
| root+tip_tpu25w5_E35 | rear stop, force | 605.3 | 600 N overload: EXCEEDED |
| root+tip_tpu25w5_E35 | rear stop, strain bending | 1.049 | 1.0 %: exceeded |
| root+tip_tpu25w5_E35 | rear stop, strain + membrane | 1.060 | 1.0 %: exceeded |
| root+tip_tpu25w5_E40 | full draw, peak force | 588.9 | 517 N nominal: exceeded |
| root+tip_tpu25w5_E40 | rear stop, force | 691.0 | 600 N overload: EXCEEDED |
| root+tip_tpu25w5_E40 | rear stop, strain bending | 1.048 | 1.0 %: exceeded |
| root+tip_tpu25w5_E40 | rear stop, strain + membrane | 1.058 | 1.0 %: exceeded |
| root+tip_tpu50w5_E35 | full draw, peak force | 520.9 | 517 N nominal: exceeded |
| root+tip_tpu50w5_E35 | full draw, strain + membrane | 1.001 | 1.0 %: exceeded |
| root+tip_tpu50w5_E35 | rear stop, force | 610.7 | 600 N overload: EXCEEDED |
| root+tip_tpu50w5_E35 | rear stop, strain bending | 1.059 | 1.0 %: exceeded |
| root+tip_tpu50w5_E35 | rear stop, strain + membrane | 1.070 | 1.0 %: exceeded |
| root+tip_tpu50w5_E40 | full draw, peak force | 594.0 | 517 N nominal: exceeded |
| root+tip_tpu50w5_E40 | rear stop, force | 696.4 | 600 N overload: EXCEEDED |
| root+tip_tpu50w5_E40 | rear stop, strain bending | 1.057 | 1.0 %: exceeded |
| root+tip_tpu50w5_E40 | rear stop, strain + membrane | 1.067 | 1.0 %: exceeded |
| root+tip_tpu100w5_E35 | full draw, peak force | 530.1 | 517 N nominal: exceeded |
| root+tip_tpu100w5_E35 | full draw, strain bending | 1.010 | 1.0 %: exceeded |
| root+tip_tpu100w5_E35 | full draw, strain + membrane | 1.020 | 1.0 %: exceeded |
| root+tip_tpu100w5_E35 | rear stop, force | 620.3 | 600 N overload: EXCEEDED |
| root+tip_tpu100w5_E35 | rear stop, strain bending | 1.077 | 1.0 %: exceeded |
| root+tip_tpu100w5_E35 | rear stop, strain + membrane | 1.088 | 1.0 %: exceeded |
| root+tip_tpu100w5_E40 | full draw, peak force | 603.3 | 600 N overload: EXCEEDED |
| root+tip_tpu100w5_E40 | full draw, strain bending | 1.006 | 1.0 %: exceeded |
| root+tip_tpu100w5_E40 | full draw, strain + membrane | 1.015 | 1.0 %: exceeded |
| root+tip_tpu100w5_E40 | rear stop, force | 706.3 | 600 N overload: EXCEEDED |
| root+tip_tpu100w5_E40 | rear stop, strain bending | 1.073 | 1.0 %: exceeded |
| root+tip_tpu100w5_E40 | rear stop, strain + membrane | 1.083 | 1.0 %: exceeded |
| root+tip_tpu50w15_E35 | full draw, peak force | 538.2 | 517 N nominal: exceeded |
| root+tip_tpu50w15_E35 | full draw, strain bending | 1.026 | 1.0 %: exceeded |
| root+tip_tpu50w15_E35 | full draw, strain + membrane | 1.036 | 1.0 %: exceeded |
| root+tip_tpu50w15_E35 | rear stop, force | 628.9 | 600 N overload: EXCEEDED |
| root+tip_tpu50w15_E35 | rear stop, strain bending | 1.093 | 1.0 %: exceeded |
| root+tip_tpu50w15_E35 | rear stop, strain + membrane | 1.104 | 1.0 %: exceeded |
| root+tip_tpu50w15_E40 | full draw, peak force | 611.7 | 600 N overload: EXCEEDED |
| root+tip_tpu50w15_E40 | full draw, strain bending | 1.021 | 1.0 %: exceeded |
| root+tip_tpu50w15_E40 | full draw, strain + membrane | 1.030 | 1.0 %: exceeded |
| root+tip_tpu50w15_E40 | rear stop, force | 715.2 | 600 N overload: EXCEEDED |
| root+tip_tpu50w15_E40 | rear stop, strain bending | 1.087 | 1.0 %: exceeded |
| root+tip_tpu50w15_E40 | rear stop, strain + membrane | 1.098 | 1.0 %: exceeded |
| root+tip_tpu100w15_E40 | full draw, peak force | 632.0 | 600 N overload: EXCEEDED |
| root+tip_tpu100w15_E40 | full draw, strain bending | 1.056 | 1.0 %: exceeded |
| root+tip_tpu100w15_E40 | full draw, strain + membrane | 1.066 | 1.0 %: exceeded |
| root+tip_tpu100w15_E40 | rear stop, force | 737.1 | 600 N overload: EXCEEDED |
| root+tip_tpu100w15_E40 | rear stop, strain bending | 1.123 | 1.0 %: exceeded |
| root+tip_tpu100w15_E40 | rear stop, strain + membrane | 1.134 | 1.0 %: exceeded |
| root+tip_screwstop_E30 | full draw, strain bending | 1.067 | 1.0 %: exceeded |
| root+tip_screwstop_E30 | full draw, strain + membrane | 1.077 | 1.0 %: exceeded |
| root+tip_screwstop_E30 | rear stop, force | 560.1 | 517 N nominal: exceeded |
| root+tip_screwstop_E30 | rear stop, strain bending | 1.140 | 1.0 %: exceeded |
| root+tip_screwstop_E30 | rear stop, strain + membrane | 1.151 | 1.0 %: exceeded |
| root+tip_screwstop_E35 | full draw, peak force | 557.8 | 517 N nominal: exceeded |
| root+tip_screwstop_E35 | full draw, strain bending | 1.067 | 1.0 %: exceeded |
| root+tip_screwstop_E35 | full draw, strain + membrane | 1.077 | 1.0 %: exceeded |
| root+tip_screwstop_E35 | rear stop, force | 653.5 | 600 N overload: EXCEEDED |
| root+tip_screwstop_E35 | rear stop, strain bending | 1.140 | 1.0 %: exceeded |
| root+tip_screwstop_E35 | rear stop, strain + membrane | 1.151 | 1.0 %: exceeded |
| root+tip_screwstop_E40 | full draw, peak force | 637.5 | 600 N overload: EXCEEDED |
| root+tip_screwstop_E40 | full draw, strain bending | 1.067 | 1.0 %: exceeded |
| root+tip_screwstop_E40 | full draw, strain + membrane | 1.077 | 1.0 %: exceeded |
| root+tip_screwstop_E40 | rear stop, force | 746.8 | 600 N overload: EXCEEDED |
| root+tip_screwstop_E40 | rear stop, strain bending | 1.140 | 1.0 %: exceeded |
| root+tip_screwstop_E40 | rear stop, strain + membrane | 1.151 | 1.0 %: exceeded |
| root+tip_screwstop_tpu50w5_E35 | full draw, peak force | 557.9 | 517 N nominal: exceeded |
| root+tip_screwstop_tpu50w5_E35 | full draw, strain bending | 1.067 | 1.0 %: exceeded |
| root+tip_screwstop_tpu50w5_E35 | full draw, strain + membrane | 1.077 | 1.0 %: exceeded |
| root+tip_screwstop_tpu50w5_E35 | rear stop, force | 653.6 | 600 N overload: EXCEEDED |
| root+tip_screwstop_tpu50w5_E35 | rear stop, strain bending | 1.140 | 1.0 %: exceeded |
| root+tip_screwstop_tpu50w5_E35 | rear stop, strain + membrane | 1.151 | 1.0 %: exceeded |
| root+tip_screwstop_tpu50w5_E40 | full draw, peak force | 637.6 | 600 N overload: EXCEEDED |
| root+tip_screwstop_tpu50w5_E40 | full draw, strain bending | 1.067 | 1.0 %: exceeded |
| root+tip_screwstop_tpu50w5_E40 | full draw, strain + membrane | 1.077 | 1.0 %: exceeded |
| root+tip_screwstop_tpu50w5_E40 | rear stop, force | 747.0 | 600 N overload: EXCEEDED |
| root+tip_screwstop_tpu50w5_E40 | rear stop, strain bending | 1.140 | 1.0 %: exceeded |
| root+tip_screwstop_tpu50w5_E40 | rear stop, strain + membrane | 1.151 | 1.0 %: exceeded |

### Not results (run, but invalid)

- root+tip_tpu100w15_E35: sweep stopped on a solver failure at draw 23.5 mm, not at the brace; W - dU = +103.8 mJ, outside STR-01's 10 mJ
- root+tip_refine4_E35: sweep stopped on a solver failure at draw 51.5 mm, not at the brace; W - dU = -679.6 mJ, outside STR-01's 10 mJ
- root+tip_refine8_E35: sweep stopped on a solver failure at draw 145.9 mm, not at the brace; W - dU = -20103.5 mJ, outside STR-01's 10 mJ
- root+tip_no_geometric_stiffness_E35: W - dU = +37.8 mJ, outside STR-01's 10 mJ
- root_refine4_E35: sweep stopped on a solver failure at draw 95.0 mm, not at the brace; W - dU = -4319.5 mJ, outside STR-01's 10 mJ
