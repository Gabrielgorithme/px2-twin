# CORE-04 Cycle timeline contract
Branch `task/CORE-04`, 2026-12-01. Commits: see `git log origin/main..task/CORE-04`.

## Result
Cycle timeline contract v1.0.0 published: `docs/core/cycle_contract.md` (spec), `px2_twin/core/cycle.py` (Pydantic schema, `place_rigid` reference transform), `px2_twin/core/cycle_adapters.py` (one read-only adapter per existing sim + composition `CycleModel`), `docs/core/cycle_contract.schema.json` (JSON Schema for the JS viewer), `POST /api/cycle`, `GET /api/cycle/schema`, `python -m px2_twin.cli cycle`. 14 tests in `tests/test_cycle_contract.py`.

`CycleModel.sample(u)` gives, for any u in [0, 1]: poses in frame B of lever, midarm, carriage, nut, sear, trigger, both cams; shapes of the 4 limbs, primary string, 2 secondary cables; forces and contacts from draw_force, carriage_statics, latch_contact; stow clearances; `missing` entries where no sim covers the point. 0.4 ms per sample after the twin run; 1504 native samples on the frozen preset.

Findings surfaced by composing the sims (frozen preset, all `simulated`):

| Finding | Numbers | Where |
|---|---|---|
| String seat disagrees between sims at the latch window entry | carriage_statics/draw_force seat = rear pin + (−2.800, 19.500); latch_contact = rear pin + (−1.921, 18.813): jump +0.879 / −0.687 mm, cam angle +0.802° | request TRIG-1796081896 |
| draw_force stops short of the rear stop | its full draw string x −183.643; latch rear stop −185.440 (1.797 mm further). Force, strain, cams, limbs missing over the last 1.8 mm, where force and hand force peak | request STR-1796081892 |
| carriage_statics stops short of the rear stop | ends rear pin −180.843; stop −183.520 (2.677 mm) | same root cause |
| Latched string position is not draw_force's full draw | latched −183.126: 511.6 N, limb energy 19.78 J vs 517.0 N, 20.05 J at draw_force's full draw | request STR (same), for BAL |
| Nut after the shot vs latch sim start | −41.718° vs −46.000° (contract angles), cycle-wrap seam | expected (nut stays open), documented |

Requests filed: `STR-1796081892` (extend draw_force to the rear stop; which full-draw state the shot starts from), `TRIG-1796081896` (which string seat is right). Decision logged (CORE): seams kept and listed, not blended; out-of-range values missing, not clamped; latch segments indexed by frame.

Noticed and fixed within the task: the existing JS viewer (`web/app.js computeCycleSnapshot`, VIS-owned) blends the string over 6 mm at the draw→latch hand-over and invents a linear string return to brace after release (u 0.95–1.0) that no sim computes. The contract does neither; VIS-01 should read the contract instead (said in the doc and below). Not edited: web/ is VIS's.

## Acceptance
| Line | Status | Evidence |
|---|---|---|
| One schema gives, for any time in the cycle, the pose of every moving part in frame B plus the forces and contacts each sim knows | PASS, with the bolt and the launch/after-shot states `missing` because no sim computes them (BAL-03/04/05) | `CycleSample` in `px2_twin/core/cycle.py`; `python -m px2_twin.cli cycle --u 0.43`; tests `test_draw_samples_reproduce_*`, `test_stow_and_catch_*`, `test_latch_samples_*`, `test_unsimulated_phases_say_so` |
| Phases: return, catch, draw, latch, stow, trigger pull, release, launch, after-shot | PASS: 9 phases, 11 segments, contiguous u 0→1, in this order | `test_phases_cover_the_cycle_in_order`; CLI segment table |
| Existing sims map onto it without changing their results | PASS: adapters only read outputs; `res.sims` hash and deep copy identical after building the full native timeline; every native sample of draw_force (in the draw segment), carriage_statics, stow_kinematics and every latch_contact frame is reproduced bit for bit; no file under `px2_twin/sims/` changed; golden tests unchanged and green | `test_building_the_timeline_leaves_sim_results_unchanged`, exactness tests; `git diff origin/main --stat -- px2_twin/sims` empty; full suite below |
| v1 contract published on main; VIS and BAL can file requests for any missing fields | PASS on submit/merge: `docs/core/cycle_contract.md` section 1 and 9 say how; JSON Schema committed | doc |

Full suite: `python -m pytest -q` → 53 passed, 0 failed, 4 min 19 s on Winder (2026-12-01). `git diff origin/main --stat -- px2_twin/sims data/presets` is empty.

## Assumptions
- Left/right symmetry of cams, limbs and cables: `assumed`; right side is the mirror of draw_force's left side (source strings say so).
- Part y positions: not simulated; poses carry y = 0 for XZ parts, parts keep their CAD y. String legs run to the hook pins at y ±5.352 (CAD `hook_pin_y_B`), straight, no cam wrap drawn.
- Carriage pose during stow.return_cocked (rear pin −143.52 → −35.247): straight rear slot z 6.0, tilt 0, from the handoff slot description (`simulated` kinematics, no sim samples it; two native points only).
- Default u spans: presentation choice, not physics.
- All sim inputs keep their own provenance (E 35 GPa `assumed`, μ `assumed`).

## Alternatives considered
| Option | For | Against | Pick |
|---|---|---|---|
| Port the JS `computeCycleSnapshot` as is | identical look in the old viewer | blends sims over 6 mm, invents post-release string motion, phases differ from the task's | no |
| Contract composes sims, lists seams, marks gaps missing | nothing displayed that isn't simulated (North Star §2); disagreements become findings | viewer must handle missing values and jumps | **yes** |
| Native coordinate for latch segments: `t_mm` | physical | not strictly ordered (repeats at the stop and during trigger pull) | frame index, physical values in scalars |

## What I did not do or check
- No transform from the part references to the CAD Load-pose meshes (VIS-03 needs it; documented as a request candidate).
- Interpolation error between native samples is not quantified against a finer sim run; native samples are exact.
- Friction force vectors, hand-force direction and trigger-finger direction are not given: their sims do not export them.
- draw_force fields `dp_mm`, `ds_mm`, `u_primary`, `u_secondary` and latch_contact's `bushings_B`, `trigger_curve` are not mapped into samples (derivable or not per-pose); request if needed.
- The old web viewer is untouched; it still uses its own `computeCycleSnapshot`.
- Only the frozen preset was inspected in detail; `cad_baseline` runs through the same code in no test.

## For the next lane
- VIS-01/03: read `POST /api/cycle` (`n` for a scrubber, `u` for one pose) or `docs/core/cycle_contract.schema.json`. Pose rule: `origin_B + R(axis_B, angle_deg)·p_ref`, `cycle.place_rigid` is the reference. Contract angle of nut/sear/trigger = − latch_contact's angle. Handle `missing` (show nothing, or badge) and `seams` (do not smooth).
- BAL-03/04: the launch and after_shot segments exist with `simulated: false`; send CORE a request when your output exists, with `time_s` as native coordinate (doc §8). Start state: latched string x −183.126 (latch_contact), not draw_force's −183.643.
- TRIG/STR: requests above.
