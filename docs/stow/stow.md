# Stow kinematics (`stow_kinematics`), checked against the CAD as built

STOW-01, 2026-12-01, rework after audit STOW-01.1. Everything below is `simulated` on CAD geometry unless marked `assumed`. Nothing is measured; nothing here is validated.

**Correction (audit STOW-01.1 finding 1).** The slot-play figures of the first submission held the front pin at the end of its arc in every play case and so pushed the rear pin up to 0.094 mm (sim arc) / 0.131 mm (CAD arc) through its own slot end cap. They are withdrawn: stowed top 22.782..22.819, crank margin 0.996 (frozen lever) / 1.046 (as-built), midarm clash top 2.49. With the three slot end caps as stops (§6, `stops.py`) the figures are: **stowed top 22.777..23.228, 3 of 9 play cases over the 23.0 rule**; crank margin **≥ 1.0397 frozen / ≥ 1.0897 as-built** (the rear cap protects the toggle); midarm clash top **≤ 2.103** (CAD arc) / ≤ 2.27 (sim arc: 2.267 as-built, 2.268 frozen lever). The height exceedance is a finding with alternatives (§6.3); nothing is re-sized.

Numbers come from `python docs/stow/stow_check.py` (writes `docs/stow/stow_check.json`, about 5 min on Winder). Presets: `frozen_2026_11_29` and `asbuilt_2026_12_01`; they differ in the stow zone only by the lever (crank 85.0 / 86.4 mm, midarm 126.75 / 125.4 mm), so every number below is the same on both unless two values are given (frozen / as-built).

## 1. What the sim computes

`px2_twin/sims/stow_kinematics/sim.py`, plane XZ, frame B, version 1.0.0. One degree of freedom, pure geometry: no force, no mass, no time, no friction.

- **Catch.** The carriage upright (tilt 0) with its string seat C(hx, zs − zR) = C(−2.8, 19.5) on the string at brace: rear pin x = brace_x − hx = −38.047 + 2.8 = **−35.247**. `brace_x` comes from `draw_force` (simulated), not from the CAD.
- **Path.** The front pin leaves the end of the straight front slot (z 17.0) and runs on an arc of radius Rc 17.0 about (catch x + dx, zF − Rc) = (−15.247, 0.0) for 104.0°. The rear pin stays on z 6.0; its x follows from the fixed pin pitch |(20, 11)| = 22.825. Tilt is the rotation of the pin line from upright. 361 samples (`solver.stow_steps` 360, 0.289° of arc per step).
- **Rear-pin path.** −35.247 → **−19.215** (16.03 mm). Stowed tilt **−55.109°**.
- **Per sample.** Front pin, closer rod, string seat, lever joint (crank pin, lower branch of the crank/midarm closure) and the plate-to-string distance.
- **Plate.** Not the as-built carriage plate: the 2026-11-29 baseline snapshot outline `plate_outer_C` (an older plate without the front-pin arm), united with a 9.0 mm wide bar from C(5.32, 11) to the front pin C(20, 11) (see §3.2).
- **String.** One circle of radius 1.5 at (brace_x, zs) = (−38.047, 25.5). It is the string **at brace**, so the only phase it applies to is the unstow (contract segment `catch.unstow`: carriage goes from stowed back up to the catch with the bow at rest). During the stow itself (`stow.tilt`) the string is held drawn by the nut and the sim does not look at it (§5).

Its four checks:

| id | Rule as coded | frozen | as-built |
|---|---|---|---|
| `stow_top_height` | highest plate point at stow ≤ zmax 23.0 (the body plates' top), and no plate inside the zone above | 22.80, margin 0.20, PASS | same |
| `stow_return_clearance` | smallest plate-to-string distance over the samples with \|tilt\| > 2°, > 0 | 3.62, PASS | same |
| *report-only, no limit* (not a sim check; `stow_check.json` `report_only_geometric_min`) | smallest distance from the string at brace to any plate outline that is not the string seat, over the **whole** stow motion (no tilt window), step-free | **0.864** at the catch (progress 0, tilt 0, rear pin −35.247): the hook's **lower tip** C(−2.515, 17.153) under the string, Preload z 25.5; **0.754** at Load z 25.389 (as-built plate). Sim's plate: 0.882 / 0.771 | same |
| `stow_crank_margin` | crank R + midarm L − \|lever pivot − rear pin\| at stow ≥ 1.0 (distance from the toggle's dead centre) | 1.08, margin 0.08, PASS | 1.13, margin 0.13, PASS |
| `stow_lever_floor` | min over samples with front pin x ≤ lever_tip_x 0.0 of (front pin z − slot/2 − 1.5) ≥ lever_top_z −2.4 | 3.97, margin 6.37, PASS | same |

Outputs that are not checks: the exact outer wall radius of the front curve hypot(17, 1.5) + 2.05 + 0.05 = **19.166** (the CAD's R 19.166 wall, exact match), its widening 0.066 against the legacy sagitta 0.371, and the closer-rod branch radius (13.08 mm at 360 steps; see §4).

What it does **not** model: the y direction (one plate outline stands for both plates at y ±8.1..10.0), the midarm and lever outlines (only the joint point), the body plates and their slots as solids (the path is the slot centreline), slot play, the sliders, any force (string tension on the hook, gravity, the hand on the lever, friction), the drawn string during `stow.tilt`, the return stroke as a separate motion, and the stops (the stow ends where the arc ends; nothing limits it). The stops and the play are evaluated outside the sim, in §6.

**The windowed check's minimum is its window-edge value on every preset.** `stow_return_clearance` keeps its \|tilt\| > 2° window (not redefined; SUP 14:15). On all seven presets in `data/presets/` the sim's minimum sample is the first sample past 2° (sample 58 of 360; 52 on `cad_baseline`), and the step-free minimum of the independent route lies on the window edge (progress 0.1592; 0.1418 on `cad_baseline`). The clearance falls monotonically toward the catch, so the reported 3.62 (1.77 on `cad_baseline`) is set by where the window ends, not by a geometric minimum. The geometric minimum is the report-only row above. Why the row lives here and not in the sim's check list: `CheckStatus` is PASS / WARN / FAIL only, so a row with no limit would have to carry a status that reads as a pass, and the sim's outputs must stay bit-identical (decision VIS, 2026-12-01).

| preset | `stow_return_clearance` | min sample = first past 2° | step-free min on window edge | report-only row, sim plate (Preload z / Load z) | report-only row, as-built plate |
|---|---|---|---|---|---|
| asbuilt_2026_11_30, asbuilt_2026_12_01, asbuilt_2026_12_01_gabriel_limits, frozen_2026_11_29, frozen_cad_nut_z16, trigger_v3_candidate | 3.62 | yes (58 = 58) | yes (0.1592) | 0.882 / 0.771, catch, hook lower tip | 0.864 / 0.754, catch, hook lower tip |
| cad_baseline | 1.77 | yes (52 = 52) | yes (0.1418) | 0.882 / 0.771, catch, hook lower tip | not applicable (old carriage, front pin C(5.32, 11)) |

## 2. The independent route

`px2_twin/sims/stow_kinematics/independent.py`; it does not import `sim.py`. Closed form for the pose (rear pin = intersection of |F − R| = pitch with z = zR; tilt from the cross and dot product with the upright pin vector; its own rotation matrix), exact point-to-segment distances to a true circle (the sim uses shapely and a 64-gon string), and a step-free minimum (2001-point scan then golden-section refinement).

Sim vs independent, both presets, on the sim's own plate:

| Pose | progress | rear pin x | tilt (deg) | front pin | closer rod | pose diff | clearance sim / indep |
|---|---|---|---|---|---|---|---|
| catch | 0 | −35.2473 | 0.000 | (−15.2473, 17.0000) | (−29.9273, 17.0000) | 0 | −0.039 / −0.009 (see note) |
| mid-stow | 0.5 | −24.2353 | −17.527 | (−1.8511, 10.4662) | (−15.8496, 14.8872) | 0 | 14.8964 / 14.8959 |
| stowed | 1 | −19.2152 | −55.109 | (1.2477, −4.1127) | (−7.1495, 7.9285) | 0 | 22.1132 / 22.1127 |
| sim's minimum | 0.1611 | −30.7267 | −2.048 | (−10.3464, 16.2782) | (−25.0170, 16.8029) | 0 | 3.6243 / 3.6225 |

Pose differences are below 1e-9 mm and 1e-9°. Clearance differs by 0.0005–0.0018 mm, the 64-gon (bounded by 1.5 × (1 − cos(π/64)) = 0.0018). At the catch the string overlaps the hook wall; the sim reports penetration as −√(overlap area) (−0.039), the independent route as depth (−0.009): two definitions of a negative number, both "touching".

Checks re-derived (independent, step-free):

| Check | sim (360 steps) | independent, sim plate | independent, as-built plate | as-built plate + CAD arc centre |
|---|---|---|---|---|
| `stow_top_height` | 22.797 | 22.7971 | 22.8005 | 22.8005 |
| `stow_return_clearance` | 3.624 | **3.5670** | 3.5641 | 3.5938 |
| `stow_crank_margin` | 1.0752 / 1.1252 | 1.0752 / 1.1252 | same | **1.0377 / 1.0877** |
| `stow_lever_floor` | 3.9706 | **3.9180** (φ 63.75°) | 3.9180 | 3.9937 |

The last column is the CAD arc-end pose (φ 104.0001°, the CAD saved pose), 0.002 mm past the rear-cap stop; with the caps as stops the crank margin is 1.0397 / 1.0897 (§6.1).

## 3. Inputs against the as-built snapshot (`data/cad_snapshots/2026-12-01_asbuilt.json`, CAD-02; plate from CAD-09)

### 3.1 Scalar inputs

| Input | sim | CAD as built | sim − CAD | Source of the sim value |
|---|---|---|---|---|
| brace x (string centre), sets the catch | −38.0473 | −38.9833 (Preload string Line10, `asbuilt_2` strings) | **+0.936** | `draw_force`, simulated |
| front arc centre x (= brace − hx + dx) | −15.2473 | −15.2097 (`pin_paths.front.arc.c`, R 14.9 wall centre) | **−0.0376** | derived from the simulated brace |
| front arc centre z, radius, sweep | 0.0, 17.0, 104.0° | 0.0, 17.0, 104.0001° | 0, 0, −0.0001° | preset `stow` |
| rear path z / front straight z | 6.0 / 17.0 | 6.0 / 17.0 | 0 | preset `carriage` |
| pin pitch / front pin C | 22.8254 / (20, 11) | 22.8254 / (20.0, 11.0) | 0 | preset |
| closer rod C | (5.32, 11.0) | (5.3225, 11.0) | −0.0025 | preset |
| string seat C | (−2.8, 19.5) | (−2.7851, 19.3888) no-sliding seat (µ > 0.18); (−2.6559, 18.6693) low-friction seat | −0.015, +0.111 | preset `hx`, `zs` |
| string centre z at brace | 25.5 | 25.5 Preload band 24.0..27.0 (Load band 23.889..26.889, centre 25.389) | 0 (Load: +0.111) | preset `zs` |
| string radius | 1.5 | 1.5 (band width 3.0) | 0 | baseline snapshot `hook_pin_r_mm` |
| lever pivot | (−229.89, 6.0) | (−229.8867, 6.0) | −0.0033 | preset |
| crank R / midarm L | 85.0 / 126.75 (frozen); 86.4 / 125.4 (as-built) | 86.4 / 125.4 | −1.4 / +1.35 (frozen); 0 | preset `lever` |
| slot width | 4.2 | 4.2 | 0 | preset |
| lever tip x / lever top z (floor check) | 0.0 / −2.4 | the presets' own CAD notes: 1.9 / −0.65 (frozen), −3.042 / −1.743 (as-built) | see text | preset `stow` |
| rear-pin end of stow | −19.2152 (where the arc ends) | −19.1777 (saved stow pose), path end −19.1797 | −0.0375 | derived |
| plate outline | baseline outline + 9.0 mm bar | PlateSliderV3 face (§3.2) | Hausdorff 3.75 mm | baseline snapshot |

None of these is adopted. Reading of each difference:

- **Brace, 0.936 mm.** The CAD's front slot is laid out for a brace at −38.010 (arc centre − 20 + 2.8), 0.037 mm from `draw_force`; the CAD's own Preload string is drawn 0.936 mm further rearward. With the CAD string the hook reaches the catch 0.92 mm in front of the string (clearance at catch +0.916 instead of 0) and every stow clearance grows (check value 4.33 instead of 3.56). Which one is right is a string-length / limb question for STR and CORE (drift), not a stow input: requested (§9).
- **Arc centre, −0.0376 mm.** The sim derives the arc from the simulated brace; the CAD has it 0.0376 mm forward. Taking the CAD centre puts the stowed pose on the CAD pose exactly (rear pin −19.1777, front (1.2853, −4.1127), tilt −55.1091°: 0 mm, 0° difference) and costs the crank margin 0.0375 mm: **1.0377 (frozen) / 1.0877 (as-built)**, both still ≥ 1.0. There is no preset field for the arc centre (it is computed), so a dated preset cannot carry it; a request to CORE asks for one (§9).
- **String seat z, +0.111 mm, and string z (Load vs Preload), 0.111 mm.** The preset's seat C z 19.5 is the handoff value; CAD-09 puts the no-sliding seat at 19.3888 and the low-friction seat at 18.6693. The catch is defined by the seat, so the sim's catch moves with it. Effect on the clearance: §5.
- **Lever tip / top for the floor check.** The rule values (0.0, −2.4) are not the CAD's. With the as-built CAD values (−3.042, −1.743) the floor value is 8.233 (closed form, φ* 45.88°) against −1.743: PASS by 9.98. Rule values not touched.
- **Frozen lever** (85.0 / 126.75) is the pre-CAD-02 lever; the as-built preset carries the CAD values. Not a wrong input in a frozen preset: it is what was frozen.

### 3.2 The plate

The sim's plate is `plate_outer_C` of `2026-11-29_baseline.json` (99 points, 265.6 mm², no front-pin arm) united with a 9.0 mm wide bar to the front pin: 398.0 mm². The as-built PlateSliderV3 (CAD-09 raw `part2_PlateSliderV3.json`, face at part z 1.9, 194 triangles, 352.35 mm², placed in C by its three Ø3.0 holes on the CAD pins, residual 3e-5 mm, no mirror): `asbuilt_plate.py`.

| | sim plate | as-built | 
|---|---|---|
| area | 398.0 mm² | 352.35 mm² |
| top z in C | 26.906 | 26.891 |
| sim plate not in CAD / CAD not in sim plate | 49.0 mm² | 29.2 mm² |
| Hausdorff distance of the outlines | 3.75 mm | |
| stowed top z (check 1) | 22.797 | 22.8005 (margin 0.1995) |
| check 2 (step-free) | 3.5670 | 3.5641 |

The difference is large in shape and small where it matters: the hook (seat, wall, lip) is the same feature in both to < 0.02 mm, and the stowed top differs by 0.0035 mm. The plate input is wrong (it is not the part), the checks barely move. Kept as a documented difference; a CadSnapshot that carries the as-built outline belongs to CAD/CORE (requested, §9).

## 4. Convergence: step halved twice

Sim run with `solver.stow_steps` 360, 720, 1440 (in memory; presets untouched):

| Check | 360 | 720 | 1440 | step-free | spread | smallest margin | moves more than its margin? |
|---|---|---|---|---|---|---|---|
| `stow_top_height` | 22.80 | 22.80 | 22.80 | 22.7971 | 0 | 0.20 | no |
| `stow_return_clearance` | 3.62 | 3.58 | 3.58 | 3.5670 | 0.04 | 3.58 | no |
| `stow_crank_margin` | 1.08 / 1.13 | same | same | 1.0752 / 1.1252 | 0 | 0.08 / 0.13 | no |
| `stow_lever_floor` | 3.97 | 3.93 | 3.93 | 3.9180 | 0.04 | 6.33 | no |

No check moves by more than its margin. Two move only one way, the unsafe way (sample minimum above the true minimum): return clearance +0.057 mm and lever floor +0.053 mm at 360 steps. Both are less than 2 % of their margins.

Outputs that are not checks:
- `closer_branch_min_radius_mm`: 13.0809 (360), 13.0545 (720), **None** (1440). Independent (20 001 points): **13.0293 mm at φ 103.99°**, the end of the arc. At 1440 steps the sim returns None because `_curvature_min_radius` rejects points with absolute thresholds (`num > 1e-6`) on finite differences that shrink as step³. A sim defect at fine steps, invisible at the shipped 360; not fixed here (it would change no shipped output but is a code change to a sim I was asked to keep bit-identical; listed for the next sim version). `closer_branch_max_widening_mm` 0.0857 → 0.0859 → None.

## 5. Plate-to-string clearance over the stow: which string, where

Two different strings can meet the carriage in this zone:

| Phase (contract) | String | Where it is | Smallest clearance to the plate |
|---|---|---|---|
| `stow.tilt` (carriage tilts down, bow cocked) | **Load** string, drawn, held by the nut | CAD Load span from the nut kink (−182.27, y 5.02) to the cam (−66.84, y 14.96), z 25.389; at the plate's y band 8.1..10.0 it is at x −146.5..−124.4 | **83.5 mm** (y 10.0), 105.5 (y 8.1). No interaction |
| `catch.unstow` (carriage rises back to the catch, bow at rest) | string **at brace** (CAD: Preload string) | x −38.047 (sim) or −38.983 (CAD Preload), z 25.5 (Preload) or 25.389 (Load z) | below |

String at brace, as-built plate (sim plate within 0.03 mm, both in `stow_check.json`):

| String position | Check as defined (\|tilt\| > 2°) | Whole motion, any feature | Non-seat features (everything but the hook wall and its two R 1.5 arcs) |
|---|---|---|---|
| sim brace −38.047, z 25.5 | 3.564 at progress 0.159 (tilt −2.0°), the upper lip C(−4.06, 22.48) | **−0.005 at the catch**: the string on the hook's front wall C(−1.33, 19.76) | **0.864 at the catch**, the hook's lower tip C(−2.515, 17.153), under the string |
| sim brace x, Load z 25.389 | 3.633 | +0.015 at the catch | **0.754** at the catch, same point |
| CAD Preload brace −38.983, z 25.5 | 4.331 | +0.916 at the catch | 1.145 at the catch |

Reading:
- The clearance falls monotonically from the stowed pose (22.1 mm) to the catch. There is no interior minimum anywhere in the motion, for any of the three string positions.
- So the check's minimum is not a geometric minimum: it is the clearance at the edge of its own 2° exclusion window (progress 0.1592, found to 1e-6). The value reported, 3.56–3.62 mm, is set by where the window ends. That is how the rule is written (`abs(s.tilt_deg) > 2.0`), and I have not changed it; §8.
- At the catch the hook touches the string by construction (the catch is defined as the seat on the string). That contact is the intended one.
- The smallest clearance to anything other than the seat is the hook's lower tip passing under the string at the catch: **0.864 mm (Preload z 25.5) / 0.754 mm (Load z 25.389)**, over 0.5 mm in every case run, including slot play (0.806..0.923 on the sim's arc, 0.812..0.927 on the CAD arc, §6; the catch pose does not depend on the stops). Nothing under 0.5 mm except the intended seat contact; no alternatives needed and nothing re-sized.

## 6. Slot play with the slot end caps as stops

### 6.1 What stops the stow

The sim ends the stow where its arc ends (104.0°) and has no stop. In the hardware the carriage stops where the first slider meets the end cap of its slot. Three caps can do it, read from the CAD (`2026-12-01_asbuilt.json` `slots.end_caps_B`, `2026-12-01_asbuilt_2.json` `slots_all_plates`, identical on all four body plates), with the sliders of `asbuilt_2.sliders.stadium` (flat 3.0, end R 2.05, across flats 4.1):

| Cap | Centre B | R | Slider | Contact when |
|---|---|---|---|---|
| rear slot, front end | (−17.7297, 6.0) | 2.1 | rear stadium, axis along x | end-circle centre (rear pin + 1.5) within 2.1 − 2.05 = 0.05 of the cap centre: rear pin x = −17.7297 + √(0.05² − dz²) − 1.5 = **−19.1797** (dz 0, the CAD path end `pin_paths.rear.x_to`) to **−19.2297** (slider on a wall, dz ±0.05) |
| front stow curve, end | (0.9062, −5.5136) | 2.133 | front stadium, axis perpendicular to the radius through the pin | end-circle centre (pin + 1.5 along the tangent, at radius hypot(17 + dr, 1.5)) within 0.083 of the cap centre: φ 104.100° (dr 0), 104.103° (dr −0.05), 103.874° (dr +0.05) on the CAD arc |
| closer branch, end (MidPlates only) | (−6.3507, 6.6837) | 2.1433 | trimmed stadium, flat 1.8 | never: \|rod − cap centre\| − 0.9 − 0.0933 ≥ **0.465 mm** at every stop pose (a bound valid for any slider orientation) |

`px2_twin/sims/stow_kinematics/stops.py` (does not import the sim) advances the closed-form pose of `independent.py` to the first of the rear-cap and front-cap contacts. Play as before (`assumed`): rear pin centre dz ±0.05 normal to its slot, front pin radius dr ±0.05 (4.1 sliders in 4.2 slots).

With no play, on the CAD arc the **rear cap engages first**: φ 103.971°, rear pin −19.1797, tilt −55.086°, stowed top 22.807, crank margin 1.0397 / 1.0897 (frozen / as-built). The CAD saved stow pose (rear pin −19.1777, φ 104.0001°) is 0.002 mm past it. On the sim's brace-derived arc (centre 0.0376 mm rearward, front cap moved with its slot) the front cap engages first: φ 104.100°, rear pin −19.208, top 22.777, crank 1.0682 / 1.1182. The sim's own stowed pose (arc end, φ 104.0°, rear pin −19.2152) is short of both stops, so the sim never reports a pose the hardware cannot reach (`test_sim_stowed_pose_within_cad_stops`).

### 6.2 The nine play cases (as-built plate, CAD arc centre: the hardware)

| rear dz | front dr | stop | φ (deg) | rear pin x | tilt (deg) | stowed top z | crank frozen / as-built | rear pin past its stop in the first submission's pose |
|---|---|---|---|---|---|---|---|---|
| −0.05 | −0.05 | front cap | 104.103 | −19.2496 | −55.018 | 22.777 | 1.1096 / 1.1596 | −0.027 |
| −0.05 | 0 | rear cap | 103.607 | −19.2297 | −54.653 | 22.885 | 1.0897 / 1.1397 | +0.027 |
| −0.05 | +0.05 | rear cap | 102.837 | −19.2297 | −54.065 | **23.056** | 1.0897 / 1.1397 | +0.082 |
| 0 | −0.05 | front cap | 104.103 | −19.2249 | −55.158 | 22.786 | 1.0849 / 1.1349 | −0.052 |
| 0 | 0 | rear cap | 103.971 | −19.1797 | −55.086 | 22.807 | 1.0397 / 1.0897 | +0.002 |
| 0 | +0.05 | rear cap | 103.205 | −19.1797 | −54.501 | 22.979 | 1.0397 / 1.0897 | +0.057 |
| +0.05 | −0.05 | rear cap | 103.686 | −19.2297 | −54.963 | 22.894 | 1.0897 / 1.1397 | +0.022 |
| +0.05 | 0 | rear cap | 102.928 | −19.2297 | −54.386 | **23.063** | 1.0897 / 1.1397 | +0.077 |
| +0.05 | +0.05 | rear cap | 102.184 | −19.2297 | −53.816 | **23.228** | 1.0897 / 1.1397 | +0.131 |

| Quantity, 9 cases | CAD arc (hardware) | sim's brace arc | first submission (withdrawn) |
|---|---|---|---|
| stowed top z | **22.777 .. 23.228, 3 of 9 > 23.0** | 22.768 .. 23.107, 1 of 9 > 23.0 | 22.782 .. 22.819 |
| stowed tilt | −55.158 .. −53.816° | −55.298 .. −54.233° | −55.283 .. −54.935° |
| crank margin, frozen lever | **1.0397** .. 1.1096 | 1.0397 .. 1.1472 | 0.996 .. 1.154 |
| crank margin, as-built lever | **1.0897** .. 1.1596 | 1.0897 .. 1.1972 | 1.046 .. 1.204 |
| midarm clash top z (§8) | 1.842 .. **2.103** | 1.846 .. **2.268** (frozen lever; 2.267 as-built) | 1.82 .. 2.49 |
| check 2 (step-free, window kept) | 3.349 .. 3.832 (nominal 3.594) | 3.320 .. 3.801 (nominal 3.564) | 3.320 .. 3.801 |
| non-seat clearance at catch | 0.812 .. 0.927 | 0.806 .. 0.923 | 0.806 .. 0.923 |

An 11 × 11 grid over the same ±0.05 box puts the extremes on its corners: top 22.770 .. 23.228 (max at dz +0.05, dr +0.05), **17 of 121 points over 23.0**, crank margin ≥ 1.0397 / 1.0897 (`play_grid_11x11_cad_arc`).

Reading:
- **The rear cap protects the toggle.** The rear pin can never pass −19.1797, so the crank margin cannot fall below 1.0397 (frozen) / 1.0897 (as-built), whatever the play. The first submission's 0.996 came from a pose 0.094 mm through the cap.
- **The caps do not protect the height.** A slider on a wall meets the R 2.1 cap 0.05 mm early (−19.2297), and a front pin on the outer wall reaches a given rear-pin x at a smaller tilt. Both lift the stowed top: at the stow the top falls 3.37 mm and the tilt grows 11.4° per mm the rear-pin stop moves forward (central difference ±0.01 mm about −19.1797, CAD arc; audit STOW-01.1 gives 3.3 and 11.3). Worst case dz +0.05, dr +0.05: top **23.228**, 0.228 over the rule, 0.77 under the Preload string underside (24.0) and 0.66 under the Load string underside (23.889).
- **Which walls the pins bear on is a force question the sim does not answer.** Auditor's qualitative reading (not modelled here, `assumed`): the midarm pushes the rear pin up at the stow (the crank pin is 10.5 mm below the slot line, dz → +0.05) and gravity, crossbow upright, pushes the front pin inward (dr → −0.05): top 22.894, inside the rule. The exceedance needs the front slider on its outer wall (dr ≥ 0): crossbow canted or inverted, or the carriage rattling.
- The rule is the handoff's ("whole stowed carriage ≤ 23.0", 3.3 req. 1). It is not changed here. The plate is the highest carriage part at the stow (dowels ≤ z 10, sliders on the pins).

### 6.3 The stowed-height exceedance: alternatives (nothing re-sized)

Same quantities for each: stowed top over the 3 × 3 play box (11 × 11 where said), crank margin on both levers, CAD arc, all caps as stops (`stowed_height_alternatives_cad_arc` in the JSON).

| Alternative | Stowed top | > 23.0 | Crank margin min, frozen / as-built | Cost |
|---|---|---|---|---|
| 0. As built | 22.777 .. 23.228 | 3 / 9 | 1.0397 / 1.0897 | — |
| A. Rear cap moved forward 0.05 | 22.768 .. 23.067 | 1 / 9 | 0.9921 / 1.0421 | frozen lever fails the 1.0 rule |
| A. Rear cap moved forward 0.0705 (smallest shift with all 121 grid points ≤ 23.0) | ≤ 23.000 | 0 | 0.979 / 1.029 | no window on the frozen lever (the crank rule allows ≤ 0.0397, the height needs ≥ 0.0705); on the as-built lever any shift ≥ 0.0705 passes, with ≤ 0.03 of margin to 1.0 |
| A. Rear cap moved forward ≥ 0.15 (front cap the only stop) | 22.768 .. 22.829 | 0 | 0.9674 / **1.0174** | the auditor's alternative: crank 0.017 above its rule on the as-built lever, below it on the frozen lever |
| B. Flat rear end face (stop independent of dz; the dz 0 stop unchanged) | 22.768 .. 23.067 | 1 / 9 | 1.0397 / 1.0897 | does not clear the rule alone |
| C. Sliders 4.15 across flats (play ±0.025), rear cap +0.025 | 22.794 .. 23.021 | 1 / 9 | 1.0397 / 1.0897 | does not clear alone; ±0.025 in a 4.2 slot is under the Genmitsu's ±0.04–0.05 |
| **D. Trim the plate's rear-top corner** (PlateSliderV3, C(−4.25 .. −3.58, 22.91 .. 23.82): the R ≈ 0.85 round above the hook's upper lip): remove what is above z 23.0 at any stop pose of the 11 × 11 box | **≤ 23.000** | 0 | **1.0397 / 1.0897, unchanged** | 0.172 mm² removed, 0.228 mm deep; 0.998 mm from the string surface at the seat, 0.464 mm from the upper-lip vertex C(−4.06, 22.48) |
| D with 0.1 mm margin (top ≤ 22.9) | ≤ 22.900 | 0 | unchanged | 0.297 mm², 0.328 mm deep, region C(−4.25 .. −3.41, 22.78 .. 23.88); 0.872 from the string surface at the seat, 0.335 from the lip vertex |

**Pick: D with the 0.1 mm margin**, for the CAD lane and Gabriel to decide. It is the only alternative that clears the rule over the whole play box without moving the toggle closer to dead centre and without asking for a precision the mill does not hold. A trades toggle margin for height (the rear cap protects the toggle, the front cap the height) and fails the 1.0 rule on the frozen lever. B and C do not clear the rule alone. What D leaves open: the strength of the hook's upper jaw after the trim (no force model on the hook here). The trimmed region is the outer rear corner, away from the seat that carries the string, but the jaw is 1.6 mm deep at C x −3.6 before the trim; that check is not done here. The cut can be a larger corner radius instead of a flat; the region above is what must go. Not evaluated: a detent or spring holding the pins on known walls at the stow (gravity upright with the midarm push gives 22.894); it needs a force model.

## 7. The return stroke

Nothing simulates it. `stow_kinematics` is one-degree-of-freedom path geometry: its pose depends only on where the front pin is on the arc, not on the direction of motion, so playing it backwards is exact **under the assumption** that both pins follow the slot centrelines both ways. That is an assumption, and the contract segment `catch.unstow` (stow path reversed) must be labelled `assumed`, never `simulated` (audit VIS-01.1 finding 3). What could make the return differ:

- **Slot play** (§6): ±0.05 mm per pin, with the caps as stops, moves the stowed tilt by −0.07 / +1.27° (−55.158 .. −53.816° against −55.086°) and the check-2 value by −0.245 / +0.238 mm (3.349 .. 3.832 against 3.594, CAD arc). Which wall each pin bears on is set by the direction of the drive and of friction, so it is different going down and coming back, and so is the stowed pose the return starts from.
- **String tension on the plate**: none until the catch, because the plate is clear of the string over the whole return (§5). At the catch the hook meets a string under its brace tension; whether it pushes the carriage off its centreline before the seat takes the string is a force question the sim cannot answer.
- **Gravity**: the carriage weight puts the pins on their lower walls when nothing else loads them. Not modelled.
- **The catch**: nothing in the CAD holds the carriage stowed or detents it at the catch; the start and end of the return are where the hand stops the lever. The return starts from the pose the first cap stopped (§6.1): crank margin 1.0397 .. 1.1096 (frozen) / 1.0897 .. 1.1596 (as-built) from the toggle's dead centre, never less, because the rear cap bounds the rear pin.

## 8. Known CAD items at stow

| Item | In the sim? | Number |
|---|---|---|
| Midarm plates vs body MidPlates, 41.87 + 8.65 mm³ at stow (audit CAD-09.1; `asbuilt_2.midarm_stow_interference`) | **Not modelled** (the sim has no midarm or body-plate outline) | The clash rises 2.11 mm (+y plate) / 1.64 mm (−y) above the MidPlate bottom edge z 0, at x −134.28..−106.62. Carried rigidly with the midarm through the stow (`midarm_zone` in the JSON), the zone is lowest at the catch (top z −19.1) and highest at stow (2.11): **stow is the worst pose**. With slot play and the caps as stops (§6) it is 1.842 .. **2.103** on the CAD arc (the hardware) and up to **2.268** on the sim's brace arc. So the fix needs ≥ 2.27 mm of z relief (covers both arcs) plus the running clearance wanted (Gabriel's 0.2 mm: 2.47). The first submission's 2.49 came from play poses through the rear cap and is withdrawn; a relief already cut for 2.49 + 0.2 clears more Gabriel's decision (2026-12-01): fix cleanly from the CAD history (CAD lane) |
| `RearPin_TravelLimit` lets the rear pin go 1.0 mm past stow (to −18.1797) | Evaluated: the arc extended until the rear pin reaches −18.1797 | Front pin **15.58° (4.62 mm) past the end of its arc**, i.e. through the front curve's end cap (0.9062, −5.5136); tilt −67.90° (−12.79°); crank margin **0.090** (rule 1.0; dead centre at rear x −18.09); stowed top 18.66; midarm clash top **9.18 mm**. Unreachable while the slot end caps exist: with no play the rear cap stops the rear pin at −19.1797 (φ 103.971°, the CAD saved pose is 0.002 mm past it) and the front cap would stop the front pin at φ 104.100°; the rear cap engages first (§6.1). The mate is 0.998 mm looser than the hardware; a CAD solve dragged to the limit would show a pose the part cannot reach |
| `PinPathsLocal` rear line 1.000 mm longer than the master path (−18.1797 vs −19.1797) | Same as above (it is the length the travel limit uses) | Number needed: shorten to −19.1797 (1.000 mm) and set the limit to 164.342. CAD lane; requested |
| Preload cam and string z 0.12 mm from Load (`cam_and_string_z`) | Evaluated through the string z | String centre 25.5 (Preload, the consistent one) vs 25.389 (Load): check 2 3.564 → 3.633; non-seat clearance 0.864 → 0.754; stowed top margin to the string bottom 1.20 → 1.09. Gabriel: list only, he fixes it |

## 9. Requests filed

- CORE (CORE-18): calibration inputs per stow check (which measured value each check would read: slot widths and slider across-flats for the play, the brace x, the string z); a `stow.arc_centre_x_B` field so a dated preset can carry the CAD front-arc centre (−15.2097) instead of the brace-derived one; the 0.936 mm brace disagreement (draw_force −38.047 vs CAD Preload string −38.983) for the drift detector; the 2° exclusion in `stow_return_clearance` makes the check report the clearance at its window edge, not a geometric minimum (a definition question for CORE; not changed here).
- VIS (VIS-03, own lane): what the timeline may show for stow and return (`catch.unstow` = stow path reversed, `assumed`; `stow.tilt` simulated; string at brace only in `catch.unstow`).
- CAD: `PinPathsLocal` rear line and `RearPin_TravelLimit`, 1.000 / 0.998 mm.

Rework (audit STOW-01.1), filed after §6 was redone:
- CORE-1796138806 (for CORE-18, CORE-32): the withdrawn figures replaced: stowed top with play 22.777 .. 23.228 (3 of 9 over 23.0), crank margin ≥ 1.0397 frozen / ≥ 1.0897 as-built; the cap positions, cap radii and slider end radius are inputs of the play study and would be read from measurements.
- CAD-1796138811 (for CAD-03, CAD-15): midarm relief ≥ 2.27 + 0.2 mm (replaces 2.49 + 0.2); the stowed-height exceedance with alternative D (trim of the PlateSliderV3 rear-top corner) and its alternatives, for Gabriel to decide; jaw strength after the trim to be checked.
- VIS-1796138816 (for VIS-03): the slot-play figures quoted in its line replaced by §7's.

## 10. Tests

Two files next to the untouched `test_sim.py`:
- `test_stow_independent.py` (first submission, unchanged): 17 tests, the sim against the independent route, the CAD as built and the as-built plate.
- `test_stow_checks_fail.py` (rework, audit STOW-01.1 finding 2): 10 tests. Each feeds an input that must make a check FAIL, or sits on both sides of its limit, with the value cross-checked by the independent route: `cad_baseline` (stowed top 23.88 and crank margin −0.72, both FAIL); the string radius 6.0 instead of 1.5 (the plate penetrates it where \|tilt\| > 2°: value negative, FAIL; the true circle agrees on the sign); the plate raised 0.20 / 0.50 mm in C (PASS / FAIL); the crank radius set for a margin of 1.01 / 0.99 (PASS / FAIL); the lever top 0.01 below / above the slot floor (PASS / FAIL). Two more pin the SUP 14:15 statements (window-edge minimum on `frozen_2026_11_29`, `asbuilt_2026_12_01`, `cad_baseline`; the report-only row at the sim's catch pose), and one keeps the sim's stowed pose inside the CAD stops.

Mutations of `sim.py`, each applied alone in a scratch copy (`python docs/stow/mutate_sim.py OUT.json SCRATCH_DIR --tests <paths> --only <names>`; the working tree is not touched). A1..A7 are the auditor's; A1, A2, A3, A4 and A7 survived every test of the first submission.

| Mutation (run on) | Tests that fail |
|---|---|
| A1 stow_return_clearance status always PASS (stow package, 28 tests) | test_return_clearance_penetration_fails |
| A2 penetration reported positive (stow package, 28 tests) | test_return_clearance_penetration_fails |
| A3 stow_top_height status always PASS (stow package, 28 tests) | test_cad_baseline_fails_top_height_and_crank_margin, test_top_height_switches_at_zmax |
| A4 stow_crank_margin status always PASS (stow package, 28 tests) | test_cad_baseline_fails_top_height_and_crank_margin, test_crank_margin_switches_at_limit |
| A5 stowed top only within brace + 20 (stow package, 28 tests) | test_cad_baseline_fails_top_height_and_crank_margin, test_top_height_switches_at_zmax, test_stowed_top_independent[asbuilt_2026_12_01], test_stowed_top_independent[frozen_2026_11_29] |
| A6 tilt window 2 -> 3 deg (stow package, 28 tests) | test_stow_kinematics_frozen, test_return_clearance_penetration_fails, test_windowed_minimum_is_window_edge_value[asbuilt_2026_12_01], test_windowed_minimum_is_window_edge_value[cad_baseline], test_windowed_minimum_is_window_edge_value[frozen_2026_11_29], test_convergence_step_halved_twice, test_return_clearance_against_step_free_minimum[asbuilt_2026_12_01], test_return_clearance_against_step_free_minimum[frozen_2026_11_29] |
| A7 stow_lever_floor status always PASS (stow package, 28 tests) | test_lever_floor_switches_at_lever_top |
| M1 rear-pin branch flipped (`test_stow_checks_fail.py`) | test_cad_baseline_fails_top_height_and_crank_margin, test_report_only_geometric_minimum_at_the_sim_catch, test_return_clearance_penetration_fails, test_sim_stowed_pose_within_cad_stops, test_top_height_switches_at_zmax |
| M4 arc swept to 105 deg (`test_stow_checks_fail.py`) | test_cad_baseline_fails_top_height_and_crank_margin, test_sim_stowed_pose_within_cad_stops, test_top_height_switches_at_zmax |
| M8 tilt exclusion 0.5 deg (`test_stow_checks_fail.py`) | test_return_clearance_penetration_fails, test_windowed_minimum_is_window_edge_value[asbuilt_2026_12_01], test_windowed_minimum_is_window_edge_value[cad_baseline], test_windowed_minimum_is_window_edge_value[frozen_2026_11_29] |
| M9 no tilt exclusion (`test_stow_checks_fail.py`) | test_return_clearance_penetration_fails, test_windowed_minimum_is_window_edge_value[asbuilt_2026_12_01], test_windowed_minimum_is_window_edge_value[cad_baseline], test_windowed_minimum_is_window_edge_value[frozen_2026_11_29] |
| M10 slot half-width left out of floor (`test_stow_checks_fail.py`) | none |
| M11 stow_steps ignored (30) (`test_stow_checks_fail.py`) | none |
| M12 catch = brace + hx (`test_stow_checks_fail.py`) | test_cad_baseline_fails_top_height_and_crank_margin, test_report_only_geometric_minimum_at_the_sim_catch, test_return_clearance_penetration_fails |
| M13 sim plate from as-built outline (`test_stow_checks_fail.py`) | test_top_height_switches_at_zmax |

Every new test of the rework is killed by at least one named mutation: `test_cad_baseline_fails_top_height_and_crank_margin` (A3, A4, A5, M1, M12, M4); `test_crank_margin_switches_at_limit` (A4); `test_lever_floor_switches_at_lever_top` (A7); `test_report_only_geometric_minimum_at_the_sim_catch` (M1, M12); `test_return_clearance_penetration_fails` (A1, A2, A6, M1, M12, M8, M9); `test_sim_stowed_pose_within_cad_stops` (M1, M4); `test_top_height_switches_at_zmax` (A3, A5, M1, M13, M4); `test_windowed_minimum_is_window_edge_value` (A6, M8, M9). The first submission's M1..M13 table for `test_stow_independent.py` is in `ops/reports/STOW-01.md`; that file is unchanged and its results stand.

Not covered by a test: the `stow_zone_clear` term of `stow_top_height`. With `overshoot_zone_mm` 400 the zone covers the whole plate, so the term differs from `stowed_top <= zmax` only for a vertex exactly on z 23.0; a mutation that drops it survives.

## 11. Bit-identity

`sim.py`, `schema.py`, `test_sim.py`, every preset, every snapshot and every file under `px2_twin/core/` are unchanged: outside `ops/`, `git diff origin/main --name-only` lists only new files under `px2_twin/sims/stow_kinematics/` (`independent.py`, `asbuilt_plate.py`, `stops.py`, two test files) and `docs/stow/`, and `sim.py` imports none of them. The sim's outputs and checks (sha256 of `out.model_dump_json()` + checks, `PYTHONPATH=. python docs/stow/hash_presets.py out.json`) on the seven presets in `data/presets/` are in the report.
