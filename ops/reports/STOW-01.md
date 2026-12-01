# STOW-01 Stow kinematics: the simulation nobody owned, checked against the CAD as built
Branch `task/STOW-01`, 12 commits since the base (first submission 6, this rework 6, merges of origin/main included), 2026-12-01, rework 1 (answers audit STOW-01.1). Full write-up: `docs/stow/stow.md`; numbers: `docs/stow/stow_check.json` (from `python docs/stow/stow_check.py`, ~5 min on Winder). All `simulated` on CAD geometry unless marked `assumed`; nothing measured, nothing validated.

## Result
Audit STOW-01.1, answered:

| Finding | Answer |
|---|---|
| 1. The slot-play study pushed the rear pin through its end cap; stowed-height margin, crank 0.996 and midarm 2.49 came from unreachable poses | **Fixed.** New `stops.py`: the three slot end caps from the CAD as stops (rear R 2.1 at x −17.7297; front R 2.133 at (0.9062, −5.5136); closer branch R 2.1433, never reached, ≥ 0.465 mm), sliders end R 2.05, flat 3.0. With no play the rear cap engages first (rear pin −19.1797, φ 103.971°; CAD saved pose 0.002 past it). With ±0.05 play (assumed), CAD arc: **stowed top 22.777..23.228, 3 of 9 cases over the 23.0 rule** (17 of 121 on an 11 × 11 grid), confirming the auditor's figures; **crank margin ≥ 1.0397 frozen / ≥ 1.0897 as-built** (the rear cap protects the toggle); **midarm clash top ≤ 2.103** (CAD arc) / 2.268 (sim arc) → relief ≥ 2.27 + 0.2. §6, §7, §8, the headline and the three requests corrected (CORE-1796138806, CAD-1796138811, VIS-1796138816). The height exceedance is reported with alternatives (below); nothing re-sized. |
| 2. No test could see a stow check fail (A1, A2, A3, A4, A7 survived) | **Fixed.** `test_stow_checks_fail.py`, 10 tests, each on an input that must FAIL or on both sides of the limit: `cad_baseline` (top 23.88, crank −0.72, both FAIL), string r 6.0 (penetration at \|tilt\| > 2°, value negative, FAIL), plate raised 0.20 / 0.50 mm (PASS / FAIL), crank margin 1.01 / 0.99, lever top ±0.01 around the floor. Each of A1..A7 is now killed (table below). |
| SUP 14:15 line (report-only row) | Done. Next to `stow_return_clearance` (not redefined, window kept): geometric minimum over the whole stow, seat excluded, **0.864 mm (Preload z 25.5) / 0.754 mm (Load z 25.389) at the catch, the hook's lower tip C(−2.515, 17.153) under the string** (as-built plate; sim plate 0.882 / 0.771), on all seven presets. The windowed check's minimum is its window-edge value on every preset (sample 58 of 360 = first sample past 2°; 52 on `cad_baseline`). Lives in `stow.md` §1 and `stow_check.json`, not in the sim: decision VIS logged. |
| Notes | Commit count corrected; `hash_presets.py` now covers all seven presets. |

Headline numbers (frozen / as-built where they differ):

| | value | note |
|---|---|---|
| sim vs independent pose (catch, mid, stowed, min sample) | < 1e-9 mm, < 1e-9° | unchanged |
| `stow_top_height` (sim, nominal) | 22.80, margin 0.20, PASS | **with play and the caps as stops: 22.777..23.228, 3 of 9 over 23.0** |
| `stow_return_clearance` | 3.62 (360 steps), 3.567 step-free | = its window-edge value on all 7 presets |
| report-only geometric minimum | **0.864** / 0.754 (Load z) at the catch, hook lower tip | no limit |
| `stow_crank_margin` | 1.0752 / 1.1252 | caps as stops, any play: ≥ 1.0397 / ≥ 1.0897 |
| `stow_lever_floor` | 3.97 (360), 3.918 exact | margin 6.33 |
| midarm clash top at stow (CAD-09.1 box carried, assumed) | 2.11 nominal | ≤ 2.103 (CAD arc) / ≤ 2.268 (sim arc) with play and caps |
| convergence 360/720/1440 | no check moves by more than its margin | unchanged |

New in this rework: `px2_twin/sims/stow_kinematics/stops.py`, `test_stow_checks_fail.py` (10 tests), `independent.non_seat_min_continuous`, study sections in `docs/stow/stow_check.py`, `docs/stow/mutate_sim.py` now mutates a scratch copy.

## Acceptance
| # | Line | Status | Evidence |
|---|---|---|---|
| 1 | stow.md: what it computes, inputs with sources, not modelled; inputs vs as-built snapshot, differences with numbers | PASS | `docs/stow/stow.md` §1, §3 (26 rows + plate), §6.1 (slot end caps and sliders from `slots.end_caps_B` / `asbuilt_2`); none adopted |
| 2 | run on frozen and as-built; each check re-derived independently at catch, mid-stow, stowed | PASS | §2; `stow_check.json` `poses_sim_vs_independent`, `checks_independent_*`; `independent.py` and `stops.py` do not import `sim.py` |
| 3 | convergence, step halved twice, both ways; checks moving more than margin listed | PASS | §4: none moves more than its margin; `test_convergence_step_halved_twice` |
| 4 | known CAD items at stow evaluated or not modelled, with the number needed | PASS | §8: midarm not modelled, relief ≥ 2.27 + 0.2 (play with caps); TravelLimit evaluated (15.6° past arc end, crank 0.09; unreachable, rear cap first); PinPathsLocal 1.000 mm; string z 0.12 → 0.864 → 0.754. Stops evaluated: §6 |
| 5 | return stroke: whether simulated; assumption; what could differ | PASS | §7: nothing simulates it; reversed path `assumed`; play with caps (check 2 −0.245/+0.238, tilt −0.07/+1.27°), string tension, gravity, the catch |
| 6 | smallest clearance, where, which string, both presets; < 0.5 with alternatives | PASS | §5 and §1 report-only row: 0.864 (Preload) / 0.754 (Load z) at the catch, hook lower tip; Load string drawn ≥ 83.5 mm; nothing under 0.5 mm but the intended seat contact |
| 7 | outputs bit-identical on shipped presets; no check/threshold/test edited | PASS | `git diff origin/main --name-only` outside `ops/`: only new files under `px2_twin/sims/stow_kinematics/` and `docs/stow/` (none imported by `sim.py`); hash table below on all 7 presets |
| 8 | tests where the sim has one file; each new test fails under a named mutation; pytest green | PASS | 27 new tests (17 + 10); mutation table below; `python -m pytest -q` on the merged tree: 467 passed, 0 failed (exit 0, 32 min 24 s on Winder; the stow package alone: 28 passed) |
| 9 | provenance; requests to CORE (CORE-18) and VIS-03 | PASS | first submission: CORE-1796127966, VIS-1796127975, CAD-1796127984; rework: CORE-1796138806, VIS-1796138816, CAD-1796138811 |
| 10 | SUP 14:15: window kept; report-only row next to it; window-edge on every preset said plainly | PASS | `stow.md` §1 (row and 7-preset table), `stow_check.json` `report_only_geometric_min`; `test_windowed_minimum_is_window_edge_value`, `test_report_only_geometric_minimum_at_the_sim_catch` |

Bit-identity (sha256 of `out.model_dump_json()` + checks, `PYTHONPATH=. python docs/stow/hash_presets.py out.json`):

| preset | first submission (before = main `98c41e4`) | this rework | |
|---|---|---|---|
| asbuilt_2026_11_30 | fbb5a4458f5b6be5 | fbb5a4458f5b6be5 | identical |
| asbuilt_2026_12_01 | fbb5a4458f5b6be5 | fbb5a4458f5b6be5 | identical |
| asbuilt_2026_12_01_gabriel_limits | not hashed then | fbb5a4458f5b6be5 | same as asbuilt_2026_12_01 |
| cad_baseline | 44555fd26300ccde | 44555fd26300ccde | identical |
| frozen_2026_11_29 | afc3867fd2ce604a | afc3867fd2ce604a | identical |
| frozen_cad_nut_z16 | afc3867fd2ce604a | afc3867fd2ce604a | identical |
| trigger_v3_candidate | afc3867fd2ce604a | afc3867fd2ce604a | identical |

Mutations of `sim.py` (`python docs/stow/mutate_sim.py OUT.json SCRATCH --tests ... --only ...`, applied alone in a scratch copy):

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

Every new test of the rework is killed by at least one named mutation: `test_cad_baseline_fails_top_height_and_crank_margin` (A3, A4, A5, M1, M12, M4); `test_crank_margin_switches_at_limit` (A4); `test_lever_floor_switches_at_lever_top` (A7); `test_report_only_geometric_minimum_at_the_sim_catch` (M1, M12); `test_return_clearance_penetration_fails` (A1, A2, A6, M1, M12, M8, M9); `test_sim_stowed_pose_within_cad_stops` (M1, M4); `test_top_height_switches_at_zmax` (A3, A5, M1, M13, M4); `test_windowed_minimum_is_window_edge_value` (A6, M8, M9).

First submission (unchanged file `test_stow_independent.py`, run then on the stow package; results stand): M1 to M13 each killed at least one of its 10 test functions (17 tests; test functions failed: M1: 8, M2: 6, M3: 2, M4: 6, M5: 1, M6: 1, M7: 3, M8: 2, M9: 2, M10: 1, M11: 3, M12: 8, M13: 2; names in `git show 5b3aa9a:ops/reports/STOW-01.md`).

## Assumptions
- Slot play ±0.05 mm per pin normal to its path: `assumed` from 4.2 slot − 4.1 slider across flats (preset and CAD), uniform both ways.
- Slider orientation: rear stadium along the straight slot; front stadium perpendicular to the radius through its pin (a stadium in an annulus, end circles on the outer wall at dr +0.05). Contact = end circle inside the cap circle (gap R_cap − R_end). Geometry from the CAD; the orientation rule is mine.
- Closer-branch cap: only the bound |rod − cap| − 0.9 − 0.0933 > 0 is evaluated (≥ 0.465 mm), not the slider's orientation.
- Which wall each pin bears on at the stop: not modelled; the auditor's qualitative force directions are quoted as such (`assumed`).
- Midarm clash zone carried rigidly with the midarm from its CAD-09.1 box (top z 2.11 at the nominal stow): `assumed` shape.
- Seat / non-seat split (1.55 mm from the CAD-09 seat axis) and the named features (lower tip, upper lip, rear-top corner): definitions of mine.
- As-built plate from the tessellated CAD face (chord error not quantified beyond the area match 352.3494 vs 352.3474 mm²).

## Alternatives considered
Stowed top over 23.0 with play (CAD arc, all caps as stops; `stow.md` §6.3):

| Alternative | Stowed top | > 23.0 | Crank min frozen / as-built | Cost |
|---|---|---|---|---|
| 0. As built | 22.777 .. 23.228 | 3 / 9 | 1.0397 / 1.0897 | — |
| A. Rear cap forward 0.0705 (smallest that clears the 11 × 11 grid) | ≤ 23.000 | 0 | 0.979 / 1.029 | no window on the frozen lever (crank allows ≤ 0.0397) |
| A. Rear cap forward ≥ 0.15 (front cap only stop, auditor's alternative) | 22.768 .. 22.829 | 0 | 0.967 / 1.017 | toggle margin 0.017 on the as-built lever |
| B. Flat rear end face | 22.768 .. 23.067 | 1 / 9 | 1.0397 / 1.0897 | does not clear alone |
| C. Sliders 4.15 (±0.025), rear cap +0.025 | 22.794 .. 23.021 | 1 / 9 | 1.0397 / 1.0897 | does not clear alone; tolerance under the mill's |
| **D. Trim PlateSliderV3's rear-top corner, 0.328 mm deep (0.297 mm²), top ≤ 22.9** | ≤ 22.900 | 0 | **unchanged** | 0.87 mm from the string at the seat; jaw strength after trim not checked |

Pick: **D**, for the CAD lane and Gabriel (request CAD-1796138811). It clears the rule over the whole play box without moving the toggle toward dead centre or asking for precision the mill does not hold. Not decided here, nothing re-sized.

## What I did not do or check
- No force model: which walls the pins bear on at the stop, string tension at the catch, gravity, hand load, friction. The return is not simulated (nobody does). A detent holding the pins on known walls is not evaluated.
- The strength of the hook's upper jaw after trim D (jaw 1.6 mm deep at C x −3.6 before the trim).
- The sim itself still has no stops and no play: adding them changes its outputs, which this task keeps bit-identical. The play study lives in `docs/stow/` and `stops.py`.
- The `stow_zone_clear` term of `stow_top_height` has no test of its own: with `overshoot_zone_mm` 400 the zone covers the whole plate and the term differs from `stowed_top <= zmax` only for a vertex exactly on z 23.0. A mutation that drops it survives; listed, not tested.
- M1..M13 were not rerun against the unchanged `test_stow_independent.py` (first submission's results stand; the runner reruns them); in this rework M1, M4, M8..M13 were run against the new file only, A1..A7 against the whole stow package. Each run costs 1–3 min on Winder under load; `test_golden.py` was left out of the runs for that reason.
- The y direction (both carriage plates and all four body plates are taken as identical; their caps are, per `asbuilt_2`).
- The auditor's out-of-scope note on `midplate_slot_loops` (spline through the merged front slot) is for CAD; not opened.
- `_curvature_min_radius` still returns None at ≥ 1440 steps (output only; listed for the next sim version).

## For the next lane
- CAD (CAD-03 / CAD-15): relief ≥ 2.27 + 0.2 mm; trim D region C(−4.25 .. −3.41, 22.78 .. 23.88) of PlateSliderV3 (`stow_check.json` `stowed_height_alternatives_cad_arc.D_trim_rear_top_corner_margin_0.1`), with A..C as alternatives; the jaw needs a strength check.
- CORE: a report-only `CheckStatus` (or a `report_only` flag) would let the geometric-minimum row live in the scorecard next to `stow_return_clearance`; with CORE-32's CAD arc centre the sim's arc end becomes the CAD saved pose, 0.002 mm past the rear-cap stop (−19.1777 against −19.1797): `test_sim_stowed_pose_within_cad_stops` checks only the shipped preset; a sim run on that preset should end at the first cap, not at the arc end.
- CAD: the saved stow pose puts the rear slider 0.002 mm into its slot cap (arc sweep 104.0001° ends past the cap); an interference check at stow would show it.
- VIS-03: `catch.unstow` = stow path reversed, `assumed`, starting from the pose the first cap stopped (rear cap with no play).
- Next stow sim version: take the slot play and the caps as inputs (`stops.py` is the reference: `cad_caps()`, `stop_pose()`, `rear_stop_x()`, `front_stop_phi()`), report the stowed top over the play box, fix `_curvature_min_radius`.
