# CORE-04 Cycle timeline contract
Branch `task/CORE-04`, 2026-12-01, second submission (rework after audit #1, `ops/audits/CORE-04.1.md`). Commits: `git log origin/main..task/CORE-04`. All numbers below are `simulated` (sim outputs on assumed inputs), frozen preset, unless stated.

## Result
Cycle timeline contract v1.0.0: `docs/core/cycle_contract.md` (spec), `px2_twin/core/cycle.py` (Pydantic schema, `place_rigid`), `px2_twin/core/cycle_adapters.py` (one read-only adapter per sim + composition `CycleModel`), `docs/core/cycle_contract.schema.json`, `POST /api/cycle`, `GET /api/cycle/schema`, `python -m px2_twin.cli cycle`. 23 tests in `tests/test_cycle_contract.py` (14 before the rework).

`CycleModel.sample(u)` gives, for any u in [0, 1]: poses in frame B of lever, midarm, carriage, nut, sear, trigger, both cams and both limb-tip clamp assemblies; shapes of the 4 limbs, the primary string (two halves) and 2 secondary cables; the forces that act and the contacts the sims compute; `missing` entries where no sim covers the point. 1504 native samples.

### Answers to audit #1
| # | Finding | What changed | Numbers | Check |
|---|---|---|---|---|
| 1 | Finger force shown while nobody touches the trigger | `Force trigger_finger` and scalar `trigger_finger_force_N` exist only in latch_contact's trigger_pull frames. Latched and untouched, the same sim output is scalar `trigger_breakaway_force_N` (not a force) | force present u 0.780–0.860 only (17.67 → 0.95 N); break-away scalar 17.65 N over u 0.50–0.78, no force on the trigger there | `python -m px2_twin.cli cycle --u 0.64` (and `--u 0.75`): `forces` has no `trigger_finger`. Test `test_trigger_finger_force_only_while_the_trigger_is_pulled` |
| 2 | Carriage force set without friction, contacts at pin centres | The whole set carriage_statics solves is listed: its own string force `F_N` at its seat, midarm, and per pin a normal and friction μ·\|N\| along +X, at the slot flank z = pin z − sign(N)·2.1. Contacts carry the flank point, `friction_force_N`, `friction_direction_B` | at carriage_statics' full draw (rear pin −180.843): 517.01 − 748.19·0.9045 + 0.2·(558.86 + 239.80) = 0; over its 223 samples that fall in the draw segment (of 300) ΣFx, ΣFz < 1e-9·F and moment about the rear pin < 1e-8·F N·mm. Contact z 14.9 (front), 8.1 (rear) at full draw | `test_carriage_force_set_is_complete_and_balances`; `python -m px2_twin.cli cycle --u 0.3795`, sum `value_N·direction_B[0]` over `on == "carriage"` |
| 3 | Provenance labels not true | New machine-readable `basis` on every pose, shape, scalar, force, contact: `sim`, `derived`, `held`, `mirrored`, `adapter`. Only `sim` (and `derived` from sim) is `simulated`; the rest is `assumed`. (a) right side: `mirrored`/`assumed`. (b) trigger group in return, catch, draw: `held`/`assumed`, with a note in every such sample. (c) launch, after_shot: everything `held`/`assumed`. (d) stow.return_cocked: segment `simulated: false`, sources `[]`, carriage `adapter`/`assumed`, lever and midarm `derived`/`assumed` | native samples: 46 036 values `simulated` (43 982 sim, 2 054 derived), 28 144 `assumed` (16 641 held, 9 989 mirrored, 1 514 adapter). The same rule applied to what the audit did not list: the latched trigger group, string and limbs during stow are `held`; the stowed carriage during trigger_pull and release is `held`; cams and limbs once the string is `free` are `held` | `--u 0.30`, `--u 0.64`, `--u 0.92`: read `poses.*.provenance` and `basis`. Test `test_provenance_follows_basis_and_nothing_held_is_called_simulated` |
| 4 | latch.close mixes two string forces silently | Scalars `carriage_F_N` and `carriage_string_x_B` exported; `string_on_hooks` is carriage_statics' own force wherever its row exists, so the carriage set stays balanced; every sample where the two differ by > 0.05 N carries a note with both values and both seat x | frame 0: 214.24 vs 219.31 N; frame 36: 460.49 vs 469.03; frame 60: 496.19 vs 505.26. Note on 71 of 126 close frames (the other 55 are beyond carriage_statics' range and have the `missing` entry) and on the first 4 draw samples (see below) | `test_latch_close_shows_both_string_forces` |
| 5 | Limb-tip clamp assemblies absent | Poses `limb_tip_left/right` (origin = last limb point, angle = `tip_deg`), parts entries stating which CAD components ride them, `cad_components` on cams and limb tips | tip pose + `limb.axle_offset_local` (40.0, 7.76) reproduces the cam axle within 0.007 mm on all native samples (limb points are rounded to 0.01 mm) | `test_limb_tip_pose_carries_the_clamp_assembly` |

Audit observations, also done:
- Doc §3 now says what the code does (contact points and normals interpolate; on/off takes the nearer sample).
- Primary string: `string_primary_left/right`, each with the arc on the Ø3 hook pin as draw_force models it (arc points on r 1.5 within 1e-9, leg tangent within 1e-3). While the nut holds the string the kink at y ±5.352 is kept, with a `note` on the shape that the nock zone is not modelled there.
- Release with the string free: per-sample note, values `held`/`assumed`. Release frames also say "quasi-static, no time".
- Tests: seam test now covers origins and string scalars; a `cad_baseline` run is in the suite (builds, native and n = 121, JSON round-trips, tilt seam 2.276° listed); a latch run with no trigger_pull/fire frames is exercised (synthetic: the frozen run's frames truncated). The 2 mm / 5° continuity bounds are unchanged: measured maxima per 1/4000 u are 0.896 mm (pull_away) and 2.344° (close), both latch_contact's own frame steps.
- Seam table: sear +0.376° and trigger +0.251° at the wrap added; limb-tip seam added; `cad_baseline` tilt seam in §7 (it also appears, −2.276°, at pull_away → stow.return_cocked).

Noticed and fixed in this pass (not in the audit):
- latch_contact evaluates the nut/sear/trigger forces only in pull_away and trigger_pull frames; in approach, rear_stop and fire frames it exports 0 N and no contact point. The contract presented that as "contact open". Contacts now carry `evaluated: false` there and the sample a `missing` entry.
- Contact normals had no stated body. `normal_on` names it: carriage for `hook_string` (now +X, the force on the carriage) and the slots; sear for `nut_sear`, trigger for `sear_trigger` (from `_eval_trigger_forces`).

Findings surfaced by composing the sims (unchanged from the first submission, requests already filed: `STR-1796081892`, `TRIG-1796081896`):

| Finding | Numbers |
|---|---|
| String seat disagrees between sims at the latch window entry | carriage_statics/draw_force: rear pin + (−2.800, 19.500); latch_contact: rear pin + (−1.921, 18.813); jump +0.879 / −0.687 mm, cam +0.802° |
| draw_force stops short of the rear stop | full draw string x −183.643; rear stop −185.440 (1.797 mm). Force, strain, cams, limbs missing there |
| carriage_statics stops short of the rear stop | ends rear pin −180.843; stop −183.520 (2.677 mm) |
| Latched string position is not draw_force's full draw | latched −183.126: 511.6 N, 19.78 J vs 517.0 N, 20.05 J |
| carriage_statics has a string force where draw_force has none | 0.65 N at the catch position (it interpolates draw_force's points without the brace row); first 4 draw samples. No lane owns `px2_twin/sims/carriage_statics/`; left for the supervisor |

## Acceptance
| Line | Status | Evidence |
|---|---|---|
| One schema gives, for any time in the cycle, the pose of every moving part in frame B plus the forces and contacts each sim knows | PASS, with these stated exceptions: bolt and launch/after-shot states `missing` (BAL-03/04/05); friction vectors at nut/sear and sear/trigger not listed because latch_contact does not export their direction; hand and finger force by value only | `CycleSample` in `px2_twin/core/cycle.py`; `python -m px2_twin.cli cycle --u 0.43`; exactness tests `test_draw_samples_reproduce_*`, `test_stow_and_catch_*`, `test_latch_samples_*`; `test_carriage_force_set_is_complete_and_balances` |
| Phases: return, catch, draw, latch, stow, trigger pull, release, launch, after-shot | PASS: 9 phases, 11 segments, contiguous u 0→1 | `test_phases_cover_the_cycle_in_order`; CLI segment table |
| Existing sims map onto it without changing their results | PASS: adapters only read outputs; `res.sims` hash and deep copy identical after building the native timeline; every native sample of draw_force (draw segment), carriage_statics, stow_kinematics and every latch_contact frame reproduced bit for bit; nothing under `px2_twin/sims/`, `data/` changed by this task | `test_building_the_timeline_leaves_sim_results_unchanged`, exactness tests; `git diff origin/main...HEAD --stat -- px2_twin/sims data` is empty (the branch adds or changes 9 files, none there) |
| v1 contract published on main; VIS and BAL can file requests for any missing fields | PASS on merge: doc §1 and §9 say how; JSON Schema committed and tested for staleness | doc |

Full suite, `python -m pytest -q` on Winder, 2026-12-01, after merging `origin/main` (CORE-01 drift included): 161 passed, 0 failed, exit 0, 27 min 16 s. Before the merge: 69 passed, exit 0. The run is about 6 times slower than earlier tonight (4 min 19 s for 53 tests) because the PC was at 100 % CPU with about 25 Python workers of other lanes; logged with `event info`.

## Assumptions
- Left/right symmetry of cams, limb tips, limbs, cables and string halves: `assumed`; flagged `mirrored` in the data.
- Held states (list in doc §5.1): `assumed` that a sim state still applies outside its window; flagged `held`.
- Carriage pose in stow.return_cocked (rear pin −143.52 → −35.247): straight rear slot z 6.0, tilt 0, from the handoff slot description; `assumed`, flagged `adapter`; 2 native points.
- Part y positions: not simulated; XZ poses carry y = 0, parts keep their CAD y. Limb-tip and cam poses sit at the CAD cam axle z 23.279.
- Default u spans: presentation, not physics.
- All sim inputs keep their own provenance (E 35 GPa `assumed`, μ 0.2 slots and 0.15 latch `assumed`).

## Alternatives considered
| Question | Options | Pick and reason |
|---|---|---|
| How to make provenance filterable (finding 3) | (a) only switch `provenance` to `assumed`; (b) add `basis` beside it; (c) drop held values and leave gaps | (b). (a) cannot tell a mirrored cam from a held nut; (c) would leave the viewer with no trigger group for 38 % of the cycle. With (b) a viewer can show held parts greyed and still filter on the North Star label |
| How strict is "held" | (i) only the cases the audit listed; (ii) one rule: a value is `sim` only where its own sim solved that point | (ii). Under (i) the latched nut during stow and the stowed carriage during trigger pull would be called simulated although no sim has both in one state |
| Which string force acts on the carriage in latch.close (finding 4) | (a) draw_force at latch_contact's nock; (b) carriage_statics' own `F_N` | (b) for the `Force` (the set then balances to 1e-9), (a) stays as scalar `string_force_N`; both in the note. Which seat is right is TRIG's request |
| Contact force in frames latch_contact does not evaluate | `None`, or the sim's exported 0.0 with `evaluated: false` | the exported 0.0 with the flag: keeps "the contract returns the sim's numbers" exact, and the existing exactness test untouched |

## What I did not do or check
- Tests I changed, for the auditor's section F: `test_phases_cover_the_cycle_in_order` now expects the unsimulated segments to be return_cocked, launch, after_shot (was: phases launch, after_shot), because finding 3d makes return_cocked `simulated: false`; `test_seams_are_reported_not_smoothed` checks more quantities. No threshold or tolerance was loosened; no test outside `tests/test_cycle_contract.py` was touched.
- `POST /api/cycle` only through TestClient and the CLI; no browser, no JavaScript reader.
- No transform from the part references to the CAD Load-pose meshes (VIS-03). `cad_components` is given for cams and limb tips only; I did not map the 52 components of `A. Slider-1` or the 12 of `A. Arm-1` to carriage, lever, midarm, nut, sear, trigger: I cannot tell from the names alone which fasteners and spacers ride which part.
- The mutation side of the new tests (that each fails when its feature is removed) was not run one by one; each asserts on the specific ids, points and flags the finding names.
- Presets `frozen_cad_nut_z16` and `trigger_v3_candidate` not rerun after the rework (the auditor ran them on the first submission; `cad_baseline` is now in the suite).
- A real `captured: false` latch run was not produced; the fallback is exercised with truncated frames only. In that case the trigger_pull and release segments show the last pull_away frame and are still marked `simulated: true`.
- Interpolated carriage forces between carriage_statics samples balance to about 0.01 N, not 1e-9 (linear interpolation of a nonlinear solve); exact at its samples.
- The continuity test bounds (2 mm, 5°) were left as they were.
- draw_force fields `dp_mm`, `ds_mm`, `u_secondary` and latch_contact's `bushings_B`, `trigger_curve` are not mapped into samples.
- The old web viewer is untouched; it still uses its own `computeCycleSnapshot`, which blends the draw→latch hand-over over 6 mm and invents a string return after release.

## For the next lane
- VIS-01/03: read `POST /api/cycle` (`n` for a scrubber, `u` for one pose) or `docs/core/cycle_contract.schema.json`. Pose rule `origin_B + R(axis_B, angle_deg)·p_ref`; `cycle.place_rigid` is the reference. Filter or style on `basis` (doc §5.1): draw `held`, `mirrored` and `adapter` values differently from `sim`. Draw a force vector for every entry of `forces` and for nothing else; `trigger_breakaway_force_N` is a number to print, not an arrow. Hang the limb clamps and the cam axle on `limb_tip_left/right`, only the cam on `cam_left/right`. Primary string is `string_primary_left` + `string_primary_right`. Do not smooth `seams`; show nothing, or a badge, for `missing` and for contacts with `evaluated: false`.
- BAL-03/04: launch and after_shot exist with `simulated: false`; send CORE a request when your output exists, with `time_s` as native coordinate (doc §8). Start state: latched string x −183.126 (latch_contact), not draw_force's −183.643.
- TRIG: exporting the friction direction at the two latch contacts, the finger force direction, and evaluating the contact forces in approach and fire frames would close three stated limits.
- STR/TRIG: earlier requests stand.
