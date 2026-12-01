# Stow kinematics (`stow_kinematics`), checked against the CAD as built

STOW-01, 2026-12-01. Everything below is `simulated` on CAD geometry unless marked `assumed`. Nothing is measured; nothing here is validated.
Numbers come from `python docs/stow/stow_check.py` (writes `docs/stow/stow_check.json`, about 1 min on Winder). Presets: `frozen_2026_11_29` and `asbuilt_2026_12_01`; they differ in the stow zone only by the lever (crank 85.0 / 86.4 mm, midarm 126.75 / 125.4 mm), so every number below is the same on both unless two values are given (frozen / as-built).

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
| `stow_crank_margin` | crank R + midarm L − \|lever pivot − rear pin\| at stow ≥ 1.0 (distance from the toggle's dead centre) | 1.08, margin 0.08, PASS | 1.13, margin 0.13, PASS |
| `stow_lever_floor` | min over samples with front pin x ≤ lever_tip_x 0.0 of (front pin z − slot/2 − 1.5) ≥ lever_top_z −2.4 | 3.97, margin 6.37, PASS | same |

Outputs that are not checks: the exact outer wall radius of the front curve hypot(17, 1.5) + 2.05 + 0.05 = **19.166** (the CAD's R 19.166 wall, exact match), its widening 0.066 against the legacy sagitta 0.371, and the closer-rod branch radius (13.08 mm at 360 steps; see §4).

What it does **not** model: the y direction (one plate outline stands for both plates at y ±8.1..10.0), the midarm and lever outlines (only the joint point), the body plates and their slots as solids (the path is the slot centreline), slot play, the sliders, any force (string tension on the hook, gravity, the hand on the lever, friction), the drawn string during `stow.tilt`, the return stroke as a separate motion, and the stops (the stow ends where the arc ends; nothing limits it).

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
- The smallest clearance to anything other than the seat is the hook's lower tip passing under the string at the catch: **0.864 mm (Preload z 25.5) / 0.754 mm (Load z 25.389)**, over 0.5 mm in every case run, including slot play (0.806..0.923, §6). Nothing under 0.5 mm except the intended seat contact; no alternatives needed and nothing re-sized.

## 6. Slot play (`assumed`)

The sliders are 4.1 across flats in a 4.2 slot (preset and CAD): each pin centre can sit ±0.05 mm off its path. Nine combinations (rear pin z ±0.05, front pin radius ±0.05), as-built plate:

| Quantity | range | nominal |
|---|---|---|
| check 2 (step-free) | 3.320 .. 3.801 | 3.564 |
| non-seat clearance at catch | 0.806 .. 0.923 | 0.864 |
| stowed top z | 22.782 .. 22.819 (margin to 23.0 ≥ 0.181) | 22.8005 |
| stowed tilt | −55.283 .. −54.935° | −55.109° |
| crank margin, frozen | **0.996** .. 1.154 | 1.075 |
| crank margin, as-built | 1.046 .. 1.204 | 1.125 |

The crank margin is the tight one. On the frozen lever, play alone takes it 0.004 below the 1.0 limit; on the as-built lever, play plus the CAD arc centre leaves 1.046 − 0.0375 = **1.008**. Reported, not acted on: the 1.0 mm rule is CORE's, and which wall each pin bears on depends on forces the sim does not have (§7).

## 7. The return stroke

Nothing simulates it. `stow_kinematics` is one-degree-of-freedom path geometry: its pose depends only on where the front pin is on the arc, not on the direction of motion, so playing it backwards is exact **under the assumption** that both pins follow the slot centrelines both ways. That is an assumption, and the contract segment `catch.unstow` (stow path reversed) must be labelled `assumed`, never `simulated` (audit VIS-01.1 finding 3). What could make the return differ:

- **Slot play** (above): 0.05 mm per pin moves the stowed tilt by ±0.17° and the check-2 value by −0.24/+0.24 mm. Which wall each pin bears on is set by the direction of the drive and of friction, so it is different going down and coming back.
- **String tension on the plate**: none until the catch, because the plate is clear of the string over the whole return (§5). At the catch the hook meets a string under its brace tension; whether it pushes the carriage off its centreline before the seat takes the string is a force question the sim cannot answer.
- **Gravity**: the carriage weight puts the pins on their lower walls when nothing else loads them. Not modelled.
- **The catch**: nothing in the CAD holds the carriage stowed or detents it at the catch; the start and end of the return are where the hand stops the lever. The crank margin of 1.08 / 1.13 mm from dead centre means the start of the return begins from near the toggle's dead centre.

## 8. Known CAD items at stow

| Item | In the sim? | Number |
|---|---|---|
| Midarm plates vs body MidPlates, 41.87 + 8.65 mm³ at stow (audit CAD-09.1; `asbuilt_2.midarm_stow_interference`) | **Not modelled** (the sim has no midarm or body-plate outline) | The clash rises 2.11 mm (+y plate) / 1.64 mm (−y) above the MidPlate bottom edge z 0, at x −134.28..−106.62. Carried rigidly with the midarm through the stow (`midarm_zone` in the JSON), the zone is lowest at the catch (top z −19.1) and highest at stow (2.11): **stow is the worst pose**. With slot play it is 1.82..2.49. So the fix needs ≥ 2.49 mm of z relief plus the running clearance wanted. Gabriel's decision (2026-12-01): fix cleanly from the CAD history (CAD lane) |
| `RearPin_TravelLimit` lets the rear pin go 1.0 mm past stow (to −18.1797) | Evaluated: the arc extended until the rear pin reaches −18.1797 | Front pin **15.58° (4.62 mm) past the end of its arc**, i.e. through the front curve's end cap (0.9062, −5.5136); tilt −67.90° (−12.79°); crank margin **0.090** (rule 1.0; dead centre at rear x −18.09); stowed top 18.66; midarm clash top **9.18 mm**. Unreachable while the slot end caps exist: the front cap and the rear cap (path end −19.1797) both stop the carriage at the stow pose within 0.002 mm. The mate is 0.998 mm looser than the hardware; a CAD solve dragged to the limit would show a pose the part cannot reach |
| `PinPathsLocal` rear line 1.000 mm longer than the master path (−18.1797 vs −19.1797) | Same as above (it is the length the travel limit uses) | Number needed: shorten to −19.1797 (1.000 mm) and set the limit to 164.342. CAD lane; requested |
| Preload cam and string z 0.12 mm from Load (`cam_and_string_z`) | Evaluated through the string z | String centre 25.5 (Preload, the consistent one) vs 25.389 (Load): check 2 3.564 → 3.633; non-seat clearance 0.864 → 0.754; stowed top margin to the string bottom 1.20 → 1.09. Gabriel: list only, he fixes it |

## 9. Requests filed

- CORE (CORE-18): calibration inputs per stow check (which measured value each check would read: slot widths and slider across-flats for the play, the brace x, the string z); a `stow.arc_centre_x_B` field so a dated preset can carry the CAD front-arc centre (−15.2097) instead of the brace-derived one; the 0.936 mm brace disagreement (draw_force −38.047 vs CAD Preload string −38.983) for the drift detector; the 2° exclusion in `stow_return_clearance` makes the check report the clearance at its window edge, not a geometric minimum (a definition question for CORE; not changed here).
- VIS (VIS-03, own lane): what the timeline may show for stow and return (`catch.unstow` = stow path reversed, `assumed`; `stow.tilt` simulated; string at brace only in `catch.unstow`).
- CAD: `PinPathsLocal` rear line and `RearPin_TravelLimit`, 1.000 / 0.998 mm.

## 10. Tests

`px2_twin/sims/stow_kinematics/test_stow_independent.py`, 17 tests (10 functions, 7 of them run on both presets). Each was run against a named mutation of `sim.py` (`python docs/stow/mutate_sim.py out.json`, then `git checkout -- px2_twin/sims/stow_kinematics/sim.py`; results in `ops/reports/STOW-01.md`). Bit-identity: `PYTHONPATH=. python docs/stow/hash_presets.py out.json`. The existing `test_sim.py` is untouched.

## 11. Bit-identity

`sim.py`, `schema.py`, `test_sim.py` and every preset are unchanged. The sim's outputs and checks (sha256 of `out.model_dump_json()` + checks) on the six presets in `data/presets/` are identical before and after this branch (report).
