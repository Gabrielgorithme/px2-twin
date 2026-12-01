# STOW-01 Stow kinematics: the simulation nobody owned, checked against the CAD as built
Branch `task/STOW-01`, 5 commits (incl. the merge of origin/main), 2026-12-01. Full write-up: `docs/stow/stow.md`; numbers: `docs/stow/stow_check.json` (from `python docs/stow/stow_check.py`). All `simulated` on CAD geometry unless marked `assumed`; nothing measured, nothing validated.

## Result
`stow_kinematics` is now documented, re-derived by an independent route, checked for convergence and set against the as-built CAD. The sim is unchanged (bit-identical on all six presets). Headline, both presets (frozen / as-built where they differ):

| | value | note |
|---|---|---|
| sim vs independent pose (catch, mid, stowed, min sample) | < 1e-9 mm, < 1e-9° | clearance within 0.0018 mm (sim's 64-gon string) |
| stowed pose vs CAD saved pose | rear pin −19.2152 vs −19.1777 (−0.0375) | from the brace-derived arc centre (−15.2473 vs CAD −15.2097); with the CAD centre: 0 mm, 0° |
| `stow_top_height` | 22.80, margin 0.20 | as-built plate 22.8005; slot play 22.782..22.819 |
| `stow_return_clearance` | 3.62 (360 steps), 3.5670 step-free | **minimum sits on the rule's own 2° exclusion edge**; no interior minimum exists |
| `stow_crank_margin` | 1.0752 / 1.1252 | CAD arc centre: 1.0377 / 1.0877; slot play: **0.996** / 1.046 min |
| `stow_lever_floor` | 3.97 (360), 3.918 exact | margin 6.33 |
| smallest plate-to-string clearance, not the seat | **0.864 mm** at the catch, hook lower tip under the string at brace (Preload z 25.5); 0.754 at Load z 25.389; 1.145 with the CAD Preload brace x | ≥ 0.806 with slot play. The drawn Load string during `stow.tilt` is ≥ 83.5 mm away |
| convergence 360/720/1440 | no check moves by more than its margin (max spread 0.04) | closer-branch radius output → None at 1440 steps (sim defect, listed) |

Found and listed (not fixed, not adopted): the sim's plate is the 11-29 outline plus a 9 mm bar, not PlateSliderV3 (Hausdorff 3.75 mm, hook identical to 0.02 mm, checks move ≤ 0.004); the CAD Preload string at brace is 0.936 mm behind the draw_force brace; RearPin_TravelLimit / PinPathsLocal would allow a pose 15.6° past the front arc end with 0.09 mm crank margin (hardware stops it); midarm clash is worst at stow (2.11, 1.82..2.49 with play).

New files: `px2_twin/sims/stow_kinematics/independent.py`, `asbuilt_plate.py`, `test_stow_independent.py` (17 tests), `docs/stow/stow.md`, `docs/stow/stow_check.py`, `docs/stow/stow_check.json`.

## Acceptance
| # | Line | Status | Evidence |
|---|---|---|---|
| 1 | stow.md: what it computes, inputs with sources, not modelled; inputs vs as-built snapshot, differences with numbers | PASS | `docs/stow/stow.md` §1, §3 (26-row table + plate), none adopted |
| 2 | run on frozen and as-built; each check re-derived independently at catch, mid-stow, stowed | PASS | §2; `python docs/stow/stow_check.py` → `presets.*.poses_sim_vs_independent`, `checks_independent_*`; `independent.py` does not import `sim.py` |
| 3 | convergence, step halved twice, both ways; checks moving more than margin listed | PASS | §4: none moves more than its margin; two move only the unsafe way (+0.057, +0.053); closer-radius output defect listed; `test_convergence_step_halved_twice` |
| 4 | known CAD items at stow evaluated or stated not modelled with the number needed | PASS | §8: midarm not modelled, needs ≥ 2.49 mm relief (worst at stow); TravelLimit evaluated (15.6° past arc end, crank 0.09); PinPathsLocal 1.000 mm; string z 0.12 → clearance 0.864 → 0.754 |
| 5 | return stroke: says whether anything simulates it; assumption and what could differ | PASS | §7: nothing simulates it; same path under the slot-centreline assumption; slot play, string tension, gravity, catch listed; request to VIS-03 |
| 6 | smallest clearance, where, which string, both presets; < 0.5 with alternatives | PASS | §5: 0.864 mm (Preload, brace) at the catch, lower hook tip; Load string ≥ 83.5 mm; nothing under 0.5 except the intended seat contact, so no alternatives |
| 7 | outputs bit-identical on shipped presets unless a wrong input found; no check/threshold/test edited | PASS | sha256 table below; `git diff origin/main --stat -- px2_twin/sims/stow_kinematics/sim.py schema.py test_sim.py data/presets` empty. Wrong input found (plate outline, arc centre): no preset field can carry either, so requests to CORE instead of a dated preset |
| 8 | tests where the sim has one file; each fails under a named mutation; pytest green | PASS | 17 tests, mutation table below; `python -m pytest -q`: 425 passed, exit 0 (after merging origin/main; ~30 min under load) |
| 9 | provenance; requests to CORE (CORE-18) and VIS-03 | PASS | CORE-1796127966, VIS-1796127975, CAD-1796127984 |

Bit-identity (sha256 of `out.model_dump_json()` + checks, before on `98c41e4`, after on this branch):

| preset | before | after | |
|---|---|---|---|
| asbuilt_2026_11_30 | fbb5a4458f5b6be5 | fbb5a4458f5b6be5 | identical |
| asbuilt_2026_12_01 | fbb5a4458f5b6be5 | fbb5a4458f5b6be5 | identical |
| cad_baseline | 44555fd26300ccde | 44555fd26300ccde | identical |
| frozen_2026_11_29 | afc3867fd2ce604a | afc3867fd2ce604a | identical |
| frozen_cad_nut_z16 | afc3867fd2ce604a | afc3867fd2ce604a | identical |
| trigger_v3_candidate | afc3867fd2ce604a | afc3867fd2ce604a | identical |

Command: `PYTHONPATH=. python docs/stow/hash_presets.py out.json` on each tree (hashes `out.model_dump_json()` + the checks).

Mutations of `sim.py` (each applied alone, `python docs/stow/mutate_sim.py out.json`, ~3 min per mutation on Winder; test names failed):

| Mutation | New tests that fail |
|---|---|
| M1 rear-pin branch flipped | test_clearance_matches_exact_distance, test_convergence_step_halved_twice, test_crank_margin_closed_form, test_poses_match_closed_form, test_return_clearance_against_step_free_minimum, test_seat_contact_at_catch_is_by_construction, test_stowed_pose_against_cad_as_built, test_stowed_top_independent |
| M2 tilt sign flipped | test_clearance_matches_exact_distance, test_convergence_step_halved_twice, test_poses_match_closed_form, test_return_clearance_against_step_free_minimum, test_stowed_pose_against_cad_as_built, test_stowed_top_independent |
| M3 closer rod placed upright | test_poses_match_closed_form, test_stowed_pose_against_cad_as_built |
| M4 arc swept to 105 deg | test_clearance_matches_exact_distance, test_convergence_step_halved_twice, test_crank_margin_closed_form, test_poses_match_closed_form, test_stowed_pose_against_cad_as_built, test_stowed_top_independent |
| M5 crank margin at catch pose | test_crank_margin_closed_form |
| M6 stowed plate rotated by -tilt | test_stowed_top_independent |
| M7 string centre at zs - zR | test_clearance_matches_exact_distance, test_convergence_step_halved_twice, test_return_clearance_against_step_free_minimum |
| M8 tilt exclusion 0.5 deg | test_convergence_step_halved_twice, test_return_clearance_against_step_free_minimum |
| M9 no tilt exclusion | test_convergence_step_halved_twice, test_return_clearance_against_step_free_minimum |
| M10 slot half-width left out of floor | test_lever_floor_against_exact |
| M11 stow_steps ignored (30) | test_convergence_step_halved_twice, test_lever_floor_against_exact, test_return_clearance_against_step_free_minimum |
| M12 catch = brace + hx | test_clearance_matches_exact_distance, test_convergence_step_halved_twice, test_crank_margin_closed_form, test_lever_floor_against_exact, test_poses_match_closed_form, test_return_clearance_against_step_free_minimum, test_seat_contact_at_catch_is_by_construction, test_stowed_pose_against_cad_as_built |
| M13 sim plate from as-built outline | test_clearance_matches_exact_distance, test_stowed_top_independent |

`test_asbuilt_plate_input` was not killed in the campaign (M13 was caught by two other tests only); I then pinned the area of the sim's plate input in it (397.98 mm²), and M13 now kills it too (re-run alone: FAILED; restored: passed). Every new test is killed by at least one mutation.

## Assumptions
- Slot play ±0.05 mm per pin normal to its path: `assumed` from 4.2 slot − 4.1 slider across flats (preset and CAD), uniform both ways.
- Midarm clash zone carried rigidly with the midarm from its CAD-09.1 box (x −134.28..−106.62, top z 2.11 at stow): `assumed` shape (a box, not the midarm outline); the body MidPlate edge taken flat at z 0.
- Seat / non-seat split: outline segments within 1.55 mm of the CAD seat axis are "seat": a definition of mine.
- As-built plate from tessellated face: chord error of the R 0.5–4 arcs not quantified beyond the area match (352.3494 vs 352.3474 mm²).
- String at brace as one circle r 1.5 at a single x for both plates (y ±8.1..10): the brace string is straight along y there (CAD Line10, y 0..107).

## Alternatives considered
None needed: no check fails and no clearance is under 0.5 mm. For the brace-derived arc centre two inputs were compared (sim rule vs CAD centre): §2 last column.

## What I did not do or check
- No force model: string tension at the catch, gravity, hand load, friction. The return is not simulated (nobody does).
- The midarm and the body plates are not added to the sim; the clash number is a rigid carry of the CAD box, not an interference computation.
- y direction: only XZ. The two carriage plates and the two midarm plates are not distinguished except through the CAD-09.1 numbers.
- The lower-tip clearance 0.864 mm is to the CAD outline without edge breaks (none on that edge in the read).
- I did not fix `_curvature_min_radius` (None at 1440 steps): the brief asks for bit-identity; listed for the next sim version.
- No preset created (no field exists for the arc centre or the plate outline).

## For the next lane
- VIS-03: `catch.unstow` is the stow path reversed: label `assumed`. Draw the CAD plate, not `plate_local_with_bridge_C`.
- CORE: request CORE-1796127966 (calibration inputs, arc-centre field, brace drift, 2° window definition).
- CAD: request CAD-1796127984 (PinPathsLocal / TravelLimit; midarm relief ≥ 2.49 mm).
- `independent.py` is reusable: `pose()`, `signed_clearance()`, `min_clearance_continuous()`, `non_seat_clearance()`, `lever_joint()`.
