# CORE-04 Cycle timeline contract
Branch `task/CORE-04`, 2026-12-01, third submission (rework after audit #2, `ops/audits/CORE-04.2.md`; audit #1 answers are kept below). Commits: `git log origin/main..task/CORE-04`. All numbers below are `simulated` (sim outputs on assumed inputs), frozen preset, unless stated.

## Result
Cycle timeline contract v1.0.0: `docs/core/cycle_contract.md` (spec), `px2_twin/core/cycle.py` (Pydantic schema, `place_rigid`), `px2_twin/core/cycle_adapters.py` (one read-only adapter per sim + composition `CycleModel`), `docs/core/cycle_contract.schema.json`, `POST /api/cycle`, `GET /api/cycle/schema`, `python -m px2_twin.cli cycle`. 27 tests in `tests/test_cycle_contract.py` (23 at the second submission).

`CycleModel.sample(u)` gives, for any u in [0, 1]: poses in frame B of lever, midarm, carriage, nut, sear, trigger, both cams and both limb-tip clamp assemblies; shapes of the 4 limbs, the primary string (two halves), 2 secondary cables and, in the latch window, the 2 carriage bushings; the forces that act and the contacts the sims compute; `missing` entries where no sim covers the point. 1504 native samples.

### Answers to audit #2
| # | Finding | What changed | Numbers | Check |
|---|---|---|---|---|
| 1 | In latch.pull_away, contacts `evaluated: true, 0 N` and a break-away pull of 0 N `simulated` where latch_contact evaluated nothing | `evaluated` is decided from the frame data, not the phase name: true only when the frame carries a contact point or a non-zero `N_ns_N`, `N_st_N`, `F_trigger_N` (`latch_frame_has_force_info`). Otherwise `evaluated: false`, no `trigger_breakaway_force_N`, no finger force, a `missing` entry; when the nut already holds the string the entry says the sear reaction exists and is not computed. Between two frames: evaluated only if both are, and the placeholder 0.0 is never interpolated toward a value. `Contact` docstring and doc §4.6 state the new rule | 46 of 128 latch.pull_away samples now `evaluated: false` (the rear_stop frame, already so before, plus the 45 pull_away frames 1–45, u 0.5008–0.5354); 15 of them with the string on the nut (u 0.5244–0.5354, string x −183.890 → −183.190, nut 4.83° → 0.63°). First evaluated frame u 0.5362: `nut_sear` 937.0 N, `sear_trigger` 592.3 N, break-away 17.4 N. Other presets, unevaluated pull_away frames (nut-held): see table below | `python -m px2_twin.cli cycle --u 0.5307`: `contacts[nut_sear].evaluated` false, no `trigger_breakaway_force_N` in `scalars`, `missing[0]`. Test `test_contacts_not_evaluated_by_the_sim_say_so` (rewritten, see "Tests I changed") |
| 2 | `cad_baseline`: carriage_statics forces on a tilted carriage with no note | Per-sample note whenever a carriage force set is attached and the pose shown is tilted (> 0.001°): the tilt, both front-pin positions and their offset. Doc §4.5 says the set is a tilt-0 solve | `cad_baseline`: 67 samples in latch.close, tilt up to 2.276°, front pin of the pose shown (−0.441, +0.203) mm from carriage_statics' pin. Frozen preset: 0 | `test_carriage_forces_on_a_tilted_carriage_say_so` (note present if and only if force set and tilt, on every native sample of `cad_baseline`) |
| 3 | The bushing that closes the nut is not in the contract | `parts[carriage].geometry_ref.bushings_C`: latch_contact's bushing outlines in frame C, with `bushings_C_max_dev_mm`. Also per sample in the latch segments: shapes `carriage_bushing_0/1`, the sim's own `bushings_B` (`basis: sim`). Doc §5 describes both and §6 lists the bushing-to-nut contact (not exported by the sim) as a limit | bushing 0: 60 points, centroid C (5.730, 10.281), radius about it 2.468–3.377 mm, 0.828 mm from `closer_rod_C` (5.32, 11.0). Bushing 1: 61 points, r 2.999–3.000 on the rear pin. `bushings_C` placed with the contract's carriage pose against the sim's outline, 253 latch frames: ≤ 0.001 mm (rounding). On `cad_baseline` 0.644 mm (finding below) | `test_carriage_bushings_are_in_the_contract` |
| 4 | slider_beam's contacts dropped | `PointResult.line_contacts` (new model `LineContact`): the 8 flanks with pin, y range, load, mean, peak and bore-peak pressure, CAD part. `values` gains `evaluated_C_N`, `_N1_N`, `_N2_N`, `worst_bend_MPa`, per dowel `total_normal_N`, `M_max_Nmm`. Doc §4.7 says the y profiles (4 arrays of about 240 points per dowel) are not copied | D1 136.58, 140.24, 140.24, 136.58 N; D2 163.22, 116.94, 116.94, 163.22 N; peak 27.44 MPa; C 748.19, N1 558.86, N2 −239.80 N | `test_slider_beam_flank_contacts_are_in_the_point_result` (equal to the sim output, field by field) |
| 5 | Test count in the report not that of the submitted commit | Full suite rerun on a clean worktree at the submitted code commit; count below with the collect-only number | see "Full suite" | `python -m pytest --collect-only -q -o addopts=""`, then `python -m pytest -q` |

Unevaluated pull_away frames per preset after the fix (`C:\PX2work\run\CORE.scratch\p2.py`, scratch, not committed):

| Preset | native samples | pull_away frames `evaluated: false` | of which string on the nut | tilt notes | `bushings_C_max_dev_mm` |
|---|---|---|---|---|---|
| frozen_2026_11_29 | 1504 | 45 | 15 | 0 | 0.001 |
| cad_baseline | 1509 | 61 | 21 | 67 | 0.644 |
| frozen_cad_nut_z16 | 1504 | 61 | 35 | 0 | 0.001 |
| trigger_v3_candidate | 1500 | 38 | 15 | 0 | 0.001 |
| asbuilt_2026_11_30 | 1504 | 45 | 15 | 0 | 0.001 |

Audit #2 observations, also done:
- Phase names: doc §3 says that `return` is the rest dwell, that stow_kinematics' "return" is `catch.unstow`, and that the unloaded stroke after latching is `stow.return_cocked`.
- slider_beam point at u 0.447: doc §4.7 gives the contract's 507.54 N against slider_beam's 517.01 N and the cause.
- Finger arrow disappears at the first fire frame while the nut still holds (25 release samples): in doc §6 limits and in the TRIG request.
- `holder: "slider"` in a fire frame: `hook_string` is then not active, no carriage force is listed, and a note says so; `string_holder` keeps the sim's statement. Synthetic test (`test_string_back_on_the_sims_parked_carriage_is_not_placed_on_the_stowed_one`); no preset produces it.
- Empty top view around the rear stop (u 0.465–0.528, 73 native samples): added to doc §6 limits; request `STR-1796081892` stands.

Found while doing this (new):
- **`cad_baseline`: latch_contact's bushings do not move with its own carriage pose.** With the carriage tilted 2.276° at entry, the bushing outlines it exports differ by up to 0.644 mm from the same outlines carried rigidly by the rear pin and tilt it exports (frozen preset: 0.001 mm). That preset's latch config makes each bushing follow its slot separately. The contract gives both (per-sample shapes are the sim's; `bushings_C` is rigid) and the deviation as a number. Whether it is intended is in request `TRIG-1796090772`.
- 5 of the 15 nut-held unevaluated frames also lie beyond draw_force's range (string x below −183.643), so they have neither a string force on the nut nor a sear reaction: the hand-over is the least covered point of the cycle. Same request and `STR-1796081892`.

Request filed in this pass: `TRIG-1796090772` (evaluate or flag the equilibrium from the frame where the nut takes the string and in fire frames; export the bushing-to-nut contact and the friction directions; the `cad_baseline` bushing motion).

### Answers to audit #1 (unchanged since the second submission; audit #2 confirmed all five fixed)
| # | Finding | What changed | Numbers | Check |
|---|---|---|---|---|
| 1 | Finger force shown while nobody touches the trigger | `Force trigger_finger` and scalar `trigger_finger_force_N` exist only in latch_contact's trigger_pull frames. Latched and untouched, the same sim output is scalar `trigger_breakaway_force_N` (not a force) | force present u 0.780–0.860 only (17.67 → 0.95 N); break-away scalar 17.4–17.65 N over u 0.536–0.78, no force on the trigger there | `python -m px2_twin.cli cycle --u 0.64` (and `--u 0.75`): `forces` has no `trigger_finger`. Test `test_trigger_finger_force_only_while_the_trigger_is_pulled` |
| 2 | Carriage force set without friction, contacts at pin centres | The whole set carriage_statics solves is listed: its own string force `F_N` at its seat, midarm, and per pin a normal and friction μ·\|N\| along +X, at the slot flank z = pin z − sign(N)·2.1 | at carriage_statics' full draw (rear pin −180.843): 517.01 − 748.19·0.9045 + 0.2·(558.86 + 239.80) = 0; ΣFx, ΣFz < 1e-9·F at its samples | `test_carriage_force_set_is_complete_and_balances` |
| 3 | Provenance labels not true | Machine-readable `basis` on every value: `sim`, `derived`, `held`, `mirrored`, `adapter`. Only `sim` (and `derived` from sim) is `simulated` | native samples now: 46 499 values `simulated` (44 445 sim, 2 054 derived), 28 144 `assumed` (16 641 held, 9 989 mirrored, 1 514 adapter or derived from it). Against the second submission: +506 bushing shapes, +2 (see note), −45 break-away scalars that were placeholders | `test_provenance_follows_basis_and_nothing_held_is_called_simulated` |
| 4 | latch.close mixes two string forces silently | `carriage_F_N`, `carriage_string_x_B` exported; note on every sample where they differ by > 0.05 N | frame 0: 214.24 vs 219.31 N; frame 60: 496.19 vs 505.26 | `test_latch_close_shows_both_string_forces` |
| 5 | Limb-tip clamp assemblies absent | Poses `limb_tip_left/right`, parts entries, `cad_components` | tip pose + axle offset reproduces the cam axle within 0.007 mm | `test_limb_tip_pose_carries_the_clamp_assembly` |

Note on the count: 44 445 − 43 982 = 463 = 506 − 45 + 2. I did not trace the remaining 2; the count is of labelled values, the per-basis rule is what the test checks.

Findings surfaced by composing the sims (requests filed: `STR-1796081892`, `TRIG-1796081896`, `TRIG-1796090772`):

| Finding | Numbers |
|---|---|
| String seat disagrees between sims at the latch window entry | carriage_statics/draw_force: rear pin + (−2.800, 19.500); latch_contact: rear pin + (−1.921, 18.813); jump +0.879 / −0.687 mm, cam +0.802° |
| draw_force stops short of the rear stop | full draw string x −183.643; rear stop −185.440 (1.797 mm). Force, strain, cams, limbs missing there |
| carriage_statics stops short of the rear stop | ends rear pin −180.843; stop −183.520 (2.677 mm) |
| Latched string position is not draw_force's full draw | latched −183.126: 511.6 N, 19.78 J vs 517.0 N, 20.05 J |
| carriage_statics has a string force where draw_force has none | 0.65 N at the catch position; first 4 draw samples. No lane owns `px2_twin/sims/carriage_statics/`; left for the supervisor |
| latch_contact has the string on the nut with no sear reaction evaluated | 15 frames, u 0.5244–0.5354 (frozen); 21 on `cad_baseline` |
| `cad_baseline` bushings move relative to the carriage pose | up to 0.644 mm |

## Acceptance
| Line | Status | Evidence |
|---|---|---|
| One schema gives, for any time in the cycle, the pose of every moving part in frame B plus the forces and contacts each sim knows | PASS, with these stated exceptions: bolt and launch/after-shot states `missing` (BAL-03/04/05); friction vectors at nut/sear and sear/trigger and the bushing-to-nut contact not listed because latch_contact does not export them; hand and finger force by value only; slider_beam's y profiles not copied (its flank contacts and loads are) | `CycleSample` in `px2_twin/core/cycle.py`; `python -m px2_twin.cli cycle --u 0.43`; exactness tests `test_draw_samples_reproduce_*`, `test_stow_and_catch_*`, `test_latch_samples_*`; `test_carriage_force_set_is_complete_and_balances`; `test_slider_beam_flank_contacts_are_in_the_point_result` |
| Phases: return, catch, draw, latch, stow, trigger pull, release, launch, after-shot | PASS: 9 phases, 11 segments, contiguous u 0→1 | `test_phases_cover_the_cycle_in_order`; CLI segment table |
| Existing sims map onto it without changing their results | PASS: adapters only read outputs; `res.sims` hash and deep copy identical after building the native timeline; every native sample of draw_force (draw segment), carriage_statics, stow_kinematics and every latch_contact frame reproduced bit for bit; nothing under `px2_twin/sims/`, `data/` changed by this task | `test_building_the_timeline_leaves_sim_results_unchanged`, exactness tests; `git diff origin/main...HEAD --stat -- px2_twin/sims data` is empty |
| v1 contract published on main; VIS and BAL can file requests for any missing fields | PASS on merge: doc §1 and §9 say how; JSON Schema committed and tested for staleness | doc |

**Full suite.** `python -m pytest -q` on Winder, 2026-12-01, clean worktree (`git status --short` empty before and after) at commit `622bebf` (code commits `8e8e623`, `94018a6` plus the merge of `origin/main`): 157 collected (`python -m pytest --collect-only -q -o addopts=""`), 157 passed (72 + 72 + 13 dots, no failure or error line), exit 0, 351 s. The commits after `622bebf` change only this report (and, if `origin/main` moved again, merge files under `ops/`); the collected count stays 157 unless main adds tests. `tests/test_cycle_contract.py` alone: 27 passed, 97 s. One pytest at a time, no sweep run.

## Assumptions
- Left/right symmetry of cams, limb tips, limbs, cables and string halves: `assumed`; flagged `mirrored` in the data.
- Held states (list in doc §5.1): `assumed` that a sim state still applies outside its window; flagged `held`.
- Carriage pose in stow.return_cocked (rear pin −143.52 → −35.247): straight rear slot z 6.0, tilt 0, from the handoff slot description; `assumed`, flagged `adapter`; 2 native points.
- Part y positions: not simulated; XZ poses carry y = 0, parts keep their CAD y. Limb-tip and cam poses sit at the CAD cam axle z 23.279. The bushing outlines are XZ only.
- That a latch_contact frame with no contact point and three zero forces was not evaluated: read from its source (`sim.py:1085`, `_snapshot_frame`), not from an exported flag. A frame the sim did evaluate and found entirely unloaded would also read as not evaluated; that errs toward a hole, not toward a false value. No trigger_pull frame of the five presets is in that case.
- Bushing names (0 = closer bushing, 1 = rear bushing) are latch_contact's config order on the frozen preset; the output carries no names.
- Default u spans: presentation, not physics.
- All sim inputs keep their own provenance (E 35 GPa `assumed`, μ 0.2 slots and 0.15 latch `assumed`).

## Alternatives considered
| Question | Options | Pick and reason |
|---|---|---|
| How to decide `evaluated` (audit 2 finding 1) | (a) phase name; (b) frame data: contact point or non-zero force; (c) frame data, plus trust every trigger_pull frame | (b), the auditor's rule. (a) is what failed. (c) gives the same result on all five presets and would call a hypothetical all-zero trigger_pull frame evaluated on the strength of the phase name again |
| Unevaluated contact force value | `None`, or the sim's placeholder 0.0 with `evaluated: false` | 0.0 with the flag, as before (keeps the exactness test untouched and "the contract returns the sim's numbers"), with point and normal `None`. For interpolated samples next to an evaluated frame the value is forced to 0.0, not interpolated |
| How to carry the bushings (finding 3) | (a) `bushings_C` in `geometry_ref` only, as the audit suggests; (b) per-sample shapes only; (c) both, with the deviation between them | (c). (a) alone is wrong by 0.644 mm on `cad_baseline`, where the sim does not move its bushings with the carriage pose; (b) alone gives VIS nothing outside the latch window. Cost: 506 more shapes on 1504 samples |
| Carriage forces on a tilted carriage (finding 2) | (a) note per sample, keep `basis: sim`; (b) relabel the set `held`/`assumed` when tilted; (c) drop it | (a), as the audit asks and as for the two string forces: carriage_statics did solve that rear-pin x, the two sims disagree on the pose, and the contract shows the disagreement. (b) is defensible; it would change 67 samples of one preset. Recorded so the auditor can overrule |
| slider_beam detail (finding 4) | flanks and loads; or also the y profiles | flanks and loads. The profiles are 4 × 240 numbers per dowel of one pose and have no place on a timeline; doc says where they are |
| How to make provenance filterable (audit 1) | `basis` beside `provenance` | unchanged |

## What I did not do or check
- **Tests I changed, for the auditor's section F.** `test_contacts_not_evaluated_by_the_sim_say_so` was rewritten: it asserted the phase rule that audit 2 finding 1 shows to be wrong. It now derives "evaluated" from the frame data with its own function, requires approach, rear_stop and fire frames to be unevaluated and trigger_pull frames evaluated, and requires 45 unevaluated pull_away frames of which 15 nut-held on the frozen preset. It is stricter: with the old adapter rule put back it fails (run once by hand: `evaluated` mismatch at pull_away frame 1). Four tests were added. No other test, no threshold and no tolerance was touched; nothing outside `tests/test_cycle_contract.py`.
- Mutation runs for the four new tests other than the one above were not done.
- `POST /api/cycle` only through TestClient and the CLI; no browser, no JavaScript reader.
- No transform from the part references to the CAD Load-pose meshes (VIS-03). `cad_components` is given for cams and limb tips only.
- A real `captured: false` latch run was not produced; the fallback is exercised with truncated frames only.
- `frozen_cad_nut_z16`, `trigger_v3_candidate`, `asbuilt_2026_11_30` were run through a scratch script for the table above, not through the test suite (frozen and `cad_baseline` are in it).
- The bushing outlines were compared with latch_contact's own output only, not with the CAD parts.
- Interpolated carriage forces between carriage_statics samples balance to about 0.01 N, not 1e-9; exact at its samples.
- The continuity test bounds (2 mm, 5°) were left as they were.
- draw_force fields `dp_mm`, `ds_mm`, `u_secondary`, latch_contact's `trigger_curve` and slider_beam's y profiles are not mapped.
- Timing claims in doc §2 (25 s, 0.4 ms per sample) were not remeasured. This session: twin run of two presets 38 s, `tests/test_cycle_contract.py` 97 s.
- The old web viewer is untouched; it still uses its own `computeCycleSnapshot`.

## For the next lane
- VIS-01/03: read `POST /api/cycle` (`n` for a scrubber, `u` for one pose) or `docs/core/cycle_contract.schema.json`. Pose rule `origin_B + R(axis_B, angle_deg)·p_ref`; `cycle.place_rigid` is the reference. Filter or style on `basis` (doc §5.1). Draw a force vector for every entry of `forces` and for nothing else; `trigger_breakaway_force_N` is a number to print, not an arrow, and is absent where the sim did not evaluate it. Show nothing, or a badge, for `missing` and for contacts with `evaluated: false`; in particular u 0.524–0.535, where the nut holds the string and no sear reaction is computed. Draw the carriage bushings from `geometry_ref.bushings_C` with the carriage pose, or from the shapes `carriage_bushing_<i>` in the latch window (use the shapes when `bushings_C_max_dev_mm` is not about 0.001). Hang the limb clamps and the cam axle on `limb_tip_left/right`. Do not smooth `seams`. slider_beam's flank loads along y are in `point_results[0].line_contacts`.
- BAL-03/04: launch and after_shot exist with `simulated: false`; send CORE a request when your output exists, with `time_s` as native coordinate (doc §8). Start state: latched string x −183.126 (latch_contact), not draw_force's −183.643.
- TRIG: request `TRIG-1796090772`.
- STR/TRIG: earlier requests stand.
