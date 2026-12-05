# BOLT-G handoff: the BoltGuide redesigned from its functions (Gabriel 12-05)

**For Gabriel, in plain words**
- Today the BoltGuide's walls stand 1.4 mm into the string's path. The BoltSpring never touches the bolt (0.68 mm
  gap). It also sits where the carriage passes when you cock: the carriage's middle spacer would hit it. So neither
  part does its job as drawn.
- New guide, two zones. Along the 148 mm the string sweeps, only a 0.15–0.30 mm deep strip of the trough is left
  under the bolt, and the string clears it by 0.29 mm. In the last 8 mm, where the string never reaches (even in a
  dry fire), the walls stay full height and hold the bolt sideways.
- The bolt is held down by a small arm that replaces the BoltSpring. Its foot presses the shaft with 1.5 N just
  ahead of the tang. The bolt stays put muzzle-down or upside down, and the foot lets go after 1 mm of the shot.
  When you cock, the carriage lifts the arm out of its way (about +0.8 N at your hand).
- With either option the bolt keeps the "walls cut" behaviour (nose lift 0.13–0.31 mm, no tail throw, no wall
  friction). The arm changes the shot by under 0.01 mm and 0.001 m/s.
- Recommended, R: a new guide cut from the top in one set-up, with a standard Ø6 ball-nose trough that holds the
  bolt's front twice as tightly. It needs small corner reliefs in the two MidPlateV2 pockets. Simple, S: today's
  guide with one more cut.

Design for CAD-E: `docs/cad/BOLT-G_design.md`. Study:
- `px2_twin/sims/bolt/guide_g.py` and `guide_g_study.py`, giving `docs/ballistics/bolt_guide_g.txt` / `.json`;
- arm and carriage check: `docs/cad/BOLT-G/hold_arm_check.py`, giving `hold_arm_check.json`;
- renders: `docs/cad/BOLT-G/renders.py`, giving `docs/handoffs/BOLT-G/*.png`.

No SolidWorks was touched. Labels: **CAD** (export meshes 2026-11-30_v1, 2026-12-04 mesh set), **simulated**
(BAL-05 rail model, BAL-03 shot), **assumed** (design values, friction, spring rate). Nothing here is measured.
The rail runs use BAL-05's basis (preset frozen_2026_11_29, 19.57 J, BAL-08 bolts), so "today" is BAL-05's
walls-drawn result on the same basis (section 3 explains why not p2_pick).

![options](BOLT-G/bolt_g_options_3d.png)
![sections](BOLT-G/bolt_g_sections.png)
![side](BOLT-G/bolt_g_side.png)

## 1. Functions, why each feature is there, numbers before and after

The bolt is the one the twin carries side by side (DESIGN_LOCK §2: 154, 250, ~400 gr). BAL-05 recommends B250
(Ti, Ø5, 201.9). Numbers are B250 at μ 0.2 unless a range is given.

| # | function (feature today) | today | option S | option R |
|---|---|---|---|---|
| F1 | carry the bolt in z and set its axis (trough floor) | floor z 23.554 + 0.003043 x (CAD); axis 2.5 above; string 0.11–0.57 below the axis (BAL-08) | unchanged | unchanged (trough R3.0, same bottom line) |
| F2 | floor slope 0.174° (0.47 over 156 mm) | **purpose not documented**. It comes from the MidPlateV2 pocket heights, not the part. It matches the string's rise from the latch (24.93) to the plane (25.39) within 0.01, so it probably keeps the axis on the string's path | kept | kept |
| F3 | hold the bolt sideways (trough R3.568, walls 1.84) | front play ±0.93 (radial 1.07); rear in the nut groove ±0.25 (tang 2.5 in 3.0) | zone A: 0.30–0.15 deep strip, rolls out at a side force of 0.54–0.36 × the bolt's weight; zone B (x −24 to −16): ±0.93 as today; nut groove as today | zone A as S; zone B **±0.46** (R3.0) |
| F4 | stay clear of the string over the shot, at brace and while cocking | **−1.375** (walls 1.37 into the Ø3 string at the plane, x −40); −1.86 at the latch (TWIN-1B); CAD 2.02 mm³ per side at brace (CAD-A3) | **+0.290** shot, +0.293 cocking/brace, +0.261 over zone A at the plane; +0.08–0.16 more with the served cord | same as S |
| F5 | keep the bolt in place before the shot, tilted, carried, light knock (BoltSpring) | **0 N** (hump 0.68 above the tang, BAL-05). The BoltSpring overlaps the carriage SliderSpacer by **16.9 mm²** (x-z, |y| ≤ 3.9) at the rear stop, 17.4 at full draw (CAR-W outline, CAD export): it blocks cocking | BoltHold arm: **1.54 N** on the shaft 1 mm ahead of the step. Axial hold 0.32 N level at μ 0.1. Muzzle-down hold over weight at μ 0.1 / 0.15: B154 3.1 / 4.7, B250 1.9 / 2.9, B400 1.2 / 1.8. Upside down: 1.54 N > 0.10–0.25 N weight | same as S |
| F6 | guide the bolt in the shot without lift or pitch | B250 walls drawn (BAL-05): hold bound front 3.47 / rear **6.99** mm, exit −0.09°; rest bound 0.19 / 0.27, exit −0.35° | front **0.239 / 0.130** (hold / rest), rear 0.009 / 0.001, exit +0.44 / +0.22° (section 3) | same as S (the x-z model does not see the trough radius) |
| F7 | low friction | B250 walls drawn: dv **−0.27** (hold) / −0.16 (rest) m/s; wall term 0.129 J | dv **−0.023 / −0.061** m/s (floor 20 / 51 mJ, foot 0.3 mJ) | same as S |
| F8 | fixing to the frame (two tabs in MidPlateV2 pockets) | tabs 3.05 × 0.50, flat bottom with R0.9 corners, in pockets on the MidPlateV2 inner faces (CAD); 0.10 per side in y. **Upward retention: none found.** Every load pushes down | unchanged | square lugs, same size and place. Pocket corners get dog-bone reliefs on MidPlateV2. Optional drop of retaining compound (non-structural) |
| F9 | clear of the carriage | heads at \|y\| 3.90 vs wall 3.40: **0.50** (CAR-W); stow swing 0.48 above the front walls | 0.50 / 0.48 (material only removed) | 0.50 / 0.48 (same envelope) |
| F10 | clear of the nut at every angle (slanted rear face) | 2.73 to the NutV2 swept circle (r 13.44); purpose of the slant **assumed** to be that | 2.73 (kept) | **1.09** (vertical rear end, needed for one set-up) |
| F11 | rear plan-view concave arc R4.68 | **purpose not found** | kept | kept |
| F12 | clear of the safety and the trigger | safety bolt B(−209.5, 4.5) and trigger below z 18, behind x −178; guide x ≥ −172.15, z ≥ 20.4 | unchanged | unchanged; arm bracket on the Tensioner top, 18.5 above the safety bolt |
| F13 | loading: hand lays the bolt in and slides the tang between the nut claws | open top | open top; the shaft rides up the foot's 45° ramp (≈2.3 N push); the tang passes under the foot with 0.15 | same as S |
| F14 | the string climbs the walls' square rear step (BAL-05 §8) | no ramp; step load not quantified | no step under the string | same |
| F15 | dry fire (DESIGN_LOCK §2) | walls in the string's path | nothing in the path: zone A 0.26 below, zone B 1.64 ahead of the farthest dry-fire string (x −27.14 + 1.5, DRY-PAST C), foot 0.82 above | same |

## 2. The two options

| | **R, recommended** | **S, simple / cheap** |
|---|---|---|
| geometry | new BoltGuide. Zone A top plane 0.30 → 0.15 above the trough bottom (x −172.15 to −24.0); zone B walls 1.84 (x −24 to −16); trough R3.0 (Ø6 ball-nose); square lugs 3.05 × 0.50; vertical rear end; plan reliefs R0.6 | today's BoltGuide plus the same zone-A cut. Trough R3.568, rounded tabs, slanted rear end kept |
| material | 6061-T6 (as today), 8.1 g | 6061-T6, 8.1 g |
| fixing | as today, in the MidPlateV2 pockets. The pockets' R0.9 bottom corners become Ø1.8 dog-bones (sketch edit on both plates) | as today, no other part touched |
| hold-down | BoltHold arm (both): 7075 arm 3 mm, 5052 bent bracket on today's 3 BoltSpring screws, Ø2 pivot and stop dowels, M2 set screw, torsion spring Ø1.0 wire (66 N·mm, 3.7 N·mm/deg) | same |
| machining (rule 22a) | **one set-up**, tool along z. Internal plan corners R0.6 at the lug roots only (Ø1.2 tool, R0.6 strict minimum: the MidPlateV2 pocket edges leave no room for R1.1). Trough with a standard Ø6 ball-nose. Arm: one set-up (tool along y), R1.1 corners; holes on the drill press | **two set-ups**, as today's part: tab corners from the side, trough from the top. The R3.568 trough needs a 3D finishing pass (no Ø7.14 ball-nose) |
| effort (assumed estimates) | new guide ≈ 1 h; 8 dog-bones on the plates' existing pocket path; arm ≈ 1 h; bracket ≈ 0.5 h + a bend | guide ≈ 1.5 h (two set-ups and a 3D trough), plus one facing pass; arm and bracket the same |
| what it changes elsewhere | MidPlateV2 pocket corners; BoltSpring suppressed | BoltSpring suppressed |

R is recommended because it is the part made from the functions:
- one set-up with a standard tool;
- half the front play (±0.46 against ±0.93) for the same cost;
- the slanted rear face, whose only clear job was nut clearance, gives way to a vertical end that still clears the nut
  by 1.09.

S is there if Gabriel prefers to change nothing but the guide. Its guide is in fact harder to machine.

## 3. Checks

### 3.1 Rail model re-run (BAL-05's `rail.pitch_run`, taut string, both slack bounds)

Neither option puts anything under the string: the walls-cut law (2T/U both ways) applies over the whole stroke, and
`wall_support` finds no support. Both options have the same floor line and the same foot, so one run covers both.

The BoltHold foot is in the model as `rail.Spring` with a preload against its stop: 1.5 N + 0.11 N/mm, x −162.635.
`preload_N` is new in this task (default 0, so BAL-05's runs are unchanged).

Floor, string-face and foot friction all take the same μ. The second pass reruns BAL-03 with the floor and foot
drag. The results (simulated):

| bolt | μ | front lift hold / rest | rear lift hold / rest | exit angle hold / rest | dv hold / rest m/s | floor+foot work hold / rest | tang root static |
|---|---|---|---|---|---|---|---|
| B154 | 0.1–0.3 | 0.266–0.267 / 0.142–0.144 | 0.017 / 0.002 | +0.50 / +0.25° | −0.012…−0.036 / −0.041…−0.124 | 9–27 / 28–86 mJ | 51 MPa |
| B250 | 0.1–0.3 | 0.238–0.239 / 0.129–0.131 | 0.009 / 0.001 | +0.44 / +0.22° | −0.012…−0.035 / −0.030…−0.091 | 10–30 / 26–77 mJ | 70 MPa |
| B400 | 0.1–0.3 | 0.304–0.305 / 0.173–0.175 | 0.006 / 0.000 | +0.55 / +0.29° | −0.012…−0.037 / −0.023…−0.069 | 13–38 / 24–71 mJ | 92 MPa |

- **Before (today, walls drawn, BAL-05, same basis).** Tail thrown 2.2–8.9 mm under the hold bound at μ_nock
  0.1–0.3, and the string can leave the tang face. Rest bound: front ≤ 0.28, rear ≤ 0.40, exit −0.14 to −0.51°.
  Speed cost −0.12 to −0.76 m/s (hold) and −0.05 to −0.35 (rest).
- **After.** The walls-cut answer of BAL-05, reproduced: B250 hold 0.239 / rest 0.131 against BAL-05's 0.239 /
  0.131 at μ 0.2. The bolt stays on the trough under both bounds.
- **Lift against what holds the bolt.** Front lift at the guide exit is ≤ 0.31 mm. The front cradle walls are
  1.84 high, so the shaft stays in zone B.
- **Floor force peak.** 3.8–5.2 N at the snap, on the shaft's rear end near the rear lug. 5.8 N (B154, rest) at the
  end of the stroke, 12.5 mm beyond the front lug (section 3.5).
- **Convergence.** BAL-05's: dt 1 / 0.5 / 0.25 µs and contact stiffness ×½ / ×2 move the walls-cut lifts by
  ≤ 2e-4 mm. Not re-run: the floor and the coupling are BAL-05's walls-cut case, and the foot acts for 1 mm.

### 3.2 Sensitivity (B250, μ 0.2; rule 2)

| case (B250, μ 0.2) | front lift hold / rest | rear lift hold / rest | exit angle hold / rest | dv hold / rest m/s |
|---|---|---|---|---|
| base (foot 1.5 N, dx 19, gap 0.15) | 0.239 / 0.130 | 0.009 / 0.001 | +0.436 / +0.220° | −0.023 / −0.061 |
| no hold-down | 0.239 / 0.131 | 0.009 / 0.000 | +0.437 / +0.221° | −0.023 / −0.060 |
| preload 0.75 N / 3.0 N | 0.239 / 0.130, 0.238 / 0.129 | 0.009 / 0.000, 0.009 / 0.004 | +0.436 / +0.220°, +0.435 / +0.219° | −0.023 / −0.060, −0.024 / −0.061 |
| foot over the tang (dx 17.5, BAL-05's hump place) | **0.297 / 0.189** | 0.011 / 0.001 | **+0.520 / +0.303°** | −0.031 / −0.069 |
| foot dx 21 | 0.234 / 0.125 | 0.009 / 0.001 | +0.430 / +0.214° | −0.024 / −0.061 |
| stop gap 0.05 / 0.30 | 0.239 / 0.130 both | 0.009 / 0.001 both | +0.436 / +0.220° both | −0.023 / −0.061 both |
| string-face μ 0.02 / 0.3 | 0.239 / 0.130 both | 0.005 / 0.001, 0.009 / 0.001 | +0.437 / +0.220°, +0.436 / +0.220° | −0.023 / −0.055, −0.023 / −0.061 |
| string EA 150 kN / 600 kN | 0.232 / 0.119, 0.242 / 0.134 | 0.009 / 0.000, 0.008 / 0.001 | +0.424 / +0.199°, +0.442 / +0.230° | −0.021 / −0.060, −0.025 / −0.061 |

Inputs moving the answer by more than 5 %:
- the foot's place (over the tang: +24 % / +45 % front lift);
- the slack bound (hold against rest, as in BAL-05);
- the EA band, on the rest bound: −8 / +3 %.

Negligible, checked: preload 0.75–3 N (≤ 0.001 mm), stop gap (0), string-face μ (0 on the front lift), foot
dx +2 (−0.005).

The hold-down moves nothing that matters (≤ 0.001 mm, ≤ 0.001 m/s), across preload 0.75–3 N, stop gap 0.05–0.30
and foot ±2 mm. One placement matters: a foot **over the tang** (BAL-05's hump place, dx 17.5) raises the nose lift
by 0.06 mm and the exit angle by 0.08°. That is why the foot bears on the shaft, 1 mm ahead of the step. There, its
force goes straight into the shaft's rear floor contact and it lets go after 1 mm.

**Not run:** p2_pick's own shot (15.07 J, cam D). The rail chain on the pick preset gives an E_shot of 3.59 J, a
seam outside this task (ideas). `simulate` with another energy on the frozen fields is not valid: it starts the bow
and the nock at inconsistent places (it gave a faster bolt at lower energy, so that row was dropped). The lifts come
from the string's offset at the snap, which the pick does not change (latched z 24.952 against 24.928).

### 3.3 Bolt held before the shot (simulated by hand, assumed μ)
- Foot 1.54 N on the shaft (preload 1.50 + 0.11 × 0.35). Axial hold
  (μ_foot + μ_floor) P + μ_floor m g:

  | | level, μ 0.1 | level, μ 0.2 | muzzle down, μ 0.1 |
  |---|---|---|---|
  | hold force | 0.32–0.33 N | 0.65 N | |
  | B154 | 3.2 g | | hold 3.1 × weight |
  | B250 | 2.0 g | | hold 1.9 × weight |
  | B400 | 1.3 g | | hold 1.2 × weight |

  The g figures are the knock it takes along the bolt to move it.
- Upside down, the net force keeps the bolt in the trough: 1.28–1.44 N.
- Sideways: tang in the nut groove (±0.25), shaft in zone B (±0.46 R / ±0.93 S), foot friction.
- Today: 0 N. The bolt slides at 6–11° muzzle-down tilt (μ 0.1–0.2) and falls out upside down.

### 3.4 Clearances, from the 12-04 mesh set and CAR-W's carriage kinematics

| pair | today | S | R |
|---|---|---|---|
| guide vs string over the shot (free z at the nock, BAL-08 plan path) | −1.375 | +0.290 | +0.290 |
| guide vs string on the carriage while cocking, and at brace | −1.371 | +0.293 | +0.293 |
| zone B vs the dry-fire string (x) | — | 1.64 | 1.64 |
| guide vs carriage heads (\|y\|) / spacer stow swing (z) | 0.50 / 0.48 | 0.50 / 0.48 | 0.50 / 0.48 |
| guide vs NutV2 swept circle | 2.73 | 2.73 | 1.09 |
| arm on its stop vs SliderSpacer top, full draw and rear stop | (BoltSpring −16.9 mm² overlap) | 0.42 | 0.42 |
| arm foot vs string top (free and on the carriage), after the step has passed | — | 0.82 | 0.82 |
| foot vs tang top after the step | — | 0.15 | 0.15 |
| arm vs NutV2 swept circle | — | 10.49 | 10.49 |
| arm/bracket zone (x −228 to −150, z 33–38.5, \|y\| ≤ 4) vs any other 12-04 part; vs the cocking lever over ±140° | — | none; lever ≥ 117 | same |
| bracket vs carriage plates at the rear stop (plates reach x −188.26) | — | 14.8 | 14.8 |

- **Carriage passing the arm.** Swept on the straight stroke every 0.25 mm from the rear stop to the stow arc.
  - The spacer meets only the foot's ramps; the arm body never touches.
  - Largest lift 6.85° at the arm, 5.25 mm at the foot. Foot force then 2.08 N.
  - Push on the carriage 3.1 N (45° ramp, μ 0.2 assumed). At the hand that is ≈ +0.75 N, using the rear-stop ratio
    hand / carriage 105.6 / 442.8 N (E 40, STR-03 / STR-SEAT; assumed to hold mid-stroke). Against the 120 N limit,
    the margin is 13.6 N.

### 3.5 Strength where loaded

**Guide bar** (6061-T6). Second moment in zone A:

| | today | S | R |
|---|---|---|---|
| zone A, I | 23.9 mm⁴ | 12.3 mm⁴ | 12.3 mm⁴ |
| zone B, I | 23.9 mm⁴ | 23.9 mm⁴ | 27.4 mm⁴ |
| mid-span sag between the lugs | 29 µm/N | 56 µm/N | 56 µm/N |

- Cutting the walls halves the bar's stiffness in zone A. The floor force peaks sit near the lugs: 4.3 N at 3.5 mm
  from the rear lug, and 5.8 N on the front overhang 12.5 mm beyond the front lug.
- Sag there is 4.4 µm and stress 8.1 MPa (S, R; today 2.2 µm, 5.0 MPa). That is a cantilever from the front lug using the zone A section (a lower bound on stiffness). The bolt's weight sags it 0.01 mm. None of this is near
  anything.
- **Lugs:** floor friction ≤ 0.3 × 5.8 = 1.7 N in x on two lugs, under 1 MPa bearing.

**Arm** (7075-T6):
- bending 20 MPa at 2.08 N;
- pivot dowel about 25 MPa (Ø2, 5 mm overhang, 4 N);
- foot contact on the shaft (pad R3, crossed cylinders): p0 400 / 460 / 518 MPa on B154 / B250 / B400, τmax 124 /
  143 / 161 MPa against 7075 τy ≈ 228 (0.5 × 455). SF ≥ 1.4, static, 1 mm of sliding per shot.

**Torsion spring:** 0.94 GPa at 92 N·mm in Ø1.0 music wire. Pick a stock spring rated for it.

**Dry fire:** neither the guide nor the arm is in the string's path, so they take no load. The only nearby part is
zone B, 1.64 ahead of the farthest dry-fire string.

## Decisions

- **D1. Retention by a carriage-lifted arm on the shaft, not a fixed spring.**
  - Anything fixed above the bolt is in the carriage's cocking path. The SliderSpacer sweeps z 27.40–32.88 over
    |y| ≤ 3.9 along the whole stroke, and today's BoltSpring overlaps it by 16.9 mm².
  - Anything beside the bolt at z ≥ 23.4 is in the string's path behind x −25.6.
  - A side pinch below the shaft's equator lifts the bolt. In zone B the walls must stay under z 25.34 (stow swing),
    which is below the axis (25.99).
  - Alternatives: a magnet works for the steel bolt only; a snap nock is the rigid-string case, nose lift 2–3 mm
    (BAL-05); a manual clip risks being left down when cocking.
  - So the arm is pushed down by a spring and cammed up by the spacer.
  - The foot bears on the shaft 1 mm ahead of the tang step. Over the tang, BAL-05's hump place, it costs
    +0.06 mm of nose lift.
- **D2. Zone A lid 0.30 → 0.15 and zone B from x −24.0.** The lid is the deepest strip that leaves ≥ 0.25 to the
  string at the plane (Ø3 CAD), following the floor slope as BAL-05 advised. Zone B starts at x −24.0, 1.64 ahead
  of the farthest dry-fire string front (nock x −27.14 + 1.5 = −25.64, DRY-PAST case C, EA 300 kN), and 8 mm short
  of the guide front so that it still holds the shaft. Alternatives: the zone A lid all the way to the front (no
  side hold at the front at all), or zone B from −30 (in the dry-fire reach). A ramp from zone A to zone B would
  put metal in the dry-fire reach, so the step is square. DRY-PAST ran EA 300 only, so the dry-fire reach over the
  EA band is not known: 1.64 is the margin (ideas).
- **D3. R over S** (section 2): one set-up, a standard tool, tighter front. The cost is a sketch edit on the
  MidPlateV2 pockets. The plates' own set-up does not change.
- **D4. Fixing kept as today.** Upward retention is optional glue only, because every load on the guide pushes it
  down. The run2 rule "no rule may rely on glue" concerns the trigger's loaded joints; here the glue only holds the
  part's 0.08 N weight.
- **D5. Rail basis kept at BAL-05's preset, frozen_2026_11_29**, not p2_pick, so "today" and "after" compare on one
  basis. The chain on the pick preset gives E_shot 3.59 J (a seam). The sensitivity uses the string EA band instead
  of the energy.
- **D6. F2 (floor slope) and F11 (rear arc) kept** although their purpose was not found (spec item 1). F10's slanted
  rear face goes in R: its job, clearing the nut, is still done (1.09).
