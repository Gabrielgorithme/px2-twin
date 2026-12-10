# FIX-FETEX: main red on test_fe_tex.py since TWIN-COCK

## What failed
- `px2_twin/web/3d/test_fe_tex.py::test_fe_tex_browser_selftest`, on main 87a9cf1c (= 7345adb09e plus the queue
  and the grey-colour commit), run alone in this session (log `scratch/fetex_main.log`): the 13 other tests pass, the
  browser self-test fails with `TimeoutError` on its 600 s wait for `#va-fe-check`. No `fe_check` key is false: the
  check never finished.
- The background full suite saw the same thing: its two Edge profiles (`wt2/full/scratch/px2fe_qxjbcqmi`,
  `px2fe_yr13oqai`) span 17:48 -> 17:58 and 18:04 -> 18:16, i.e. each ran the full 600 s and more before the file was
  declared red at 18:16:53. Not the load-sensitive `sample_step_ratio` / `fallback_ok` pair.

## Cause (measured)
TWIN-COCK's cushion poses (`CycleModel._sm_cushions` -> `cycle_smooth.cushion_poses`) run at every smooth sample of
every timeline, and each call rebuilt the ~400-point closer-rod path from the stow rows as a Python list and searched
it with a pure-Python nearest-segment loop. cProfile of one uncached timeline on main (p2_pick, n 241, smooth, effort,
fe, warm build; `scratch/tl_prof.log`, simulated):

| timeline | total | `_sm_cushions` (new in TWIN-COCK) | all other smoothing (`_smooth_parts`) | calls |
|---|---|---|---|---|
| 300 gr | 93.6 s | 21.0 s (22 %) | 9.9 s | 3088 |
| 154 gr | 56.6 s | 6.6 s (12 %) | 2.7 s | 2964 |

The FE self-test asks the server for several uncached timelines (bolt 300, the old-server fallback, the
revisited-setting round trips), so the timeline time it adds piles up in the 600 s window. The fe_check run took
250 s on an idle PC and 303-321 s under load before TWIN-COCK (FE-COCK handoff, decision 12). Not measured: the same
run on 53aba6ef9d. A cold p2_pick build there takes 704 s (measured here on main's code), which did not fit the
session, so the full-suite comparison 53aba6ef9d vs main was not run. The evidence is the profile above. That code did
not exist at 53aba6ef9d.

## Fix (code, no test, wait or threshold touched)
- `px2_twin/core/cycle_adapters.py`: the closer-rod path is built once per CycleModel as an (n, 2) array
  (`_sk_closer_path`), not at every smooth sample.
- `px2_twin/core/cycle_smooth.py` `cushion_poses`: the nearest-segment search is vectorised with numpy, with the same
  rule (first segment on a tie, zero-length segments skipped). Still accepts a list (tests/test_twin_motion_check.py
  passes one).
- Same answers: over 3000 random poses, max |angle new - old| = 0 deg exactly (simulated). Search: 0.18 s vs 2.06 s
  per 3000 calls (11x). The path rebuild that was dropped was the other ~6 s of `_sm_cushions` at 300 gr.
- `cycle_smooth.VERSION` not bumped: the answers are bit-identical, so cached answers stay valid.

## Test output
`python -m pytest -q -s px2_twin/web/3d/test_fe_tex.py` on c744d33f, alone (19:21-19:40; two other sessions' browser
tests were running): 15 dots, exit 0. Extract of `va-fe-check`:

```
"phase_s": {"ready": 35.3, "before_3": 143.7, "before_8": 259.6, "before_9": 353.6, "end": 525.7},
"dmesh": {"sample_step_ratio": 1.111, ...},
"fe_live": {"fallback_scale_calls": 1, "fallback_ok": true, ...},
"moving": {"frame_ratio": 1.045, ..., "pass": true},
"console_errors": [],
"pass": true
```

The check finished in 525.7 s, inside the 600 s wait, under load. Caveat: the build and the answers of this run were
partly on disk from the failing run before it, so this run does not prove that a cold merge run fits. The profile
above is the proof that the TWIN-COCK cost is gone. If a cold run under load is still slow, the next thing to look at
is the 90 s in section 2 (`before_2` -> `before_3`).

## Second cause (coordinator addendum 12-10): `moving.hot_spot_ok`, after FE-EXPORT's re-export
Session 2 (12-10, branch rebased on main 19528999). Scripts in the session scratchpad; every number below is
`simulated` (computed from the committed field files), checked against the page's own numbers.

**Reproduced offline, exactly.** The check (`ws_v/a/fe_check.js` 9a, GPU-MOVE Decision 2) takes the highest-u vertex
within 5 mm of the front pin's point on the lower wall (|x - x_pin| <= 5, |z - 14.9| <= 5) at samples 82, 92 and 107,
and requires its travel between samples to match the pin's within one station (0.95 mm). From
`_check/moving_5samples.f32` and `dmesh_77e3592d0e12.pos.f32`:

| data | sample 82 | 92 | 107 | diff 82->92 | diff 92->107 |
|---|---|---|---|---|---|
| main now (FE-EXPORT v3 field, dmesh 77e3592d0e12) | hot - pin -0.642 mm | +0.155 | -0.911 | 0.798 | **1.066** (> 0.95) |
| before FE-EXPORT (6450b136^, field mv_9dc8ef79c64d, dmesh 944c0ad69b2c) | -0.700 | -1.122 | -0.201 | 0.422 | 0.921 |

The 0.422 / 0.921 row is GPU-MOVE's own measured pass, so the offline method matches the page.

**Not the mapping, not the rear pin.** The check file equals `live_u` recomputed from the moving textures to 0.0; the
card already matches it (probe max |err| 1.2e-7). Inside the window the field is the front pin's alone: rear-pin-only
u <= 0.002 against 0.06-0.13 at the hot vertex, and the front-pin-only argmax is the same vertex at all three samples.

**The cause: the argmax is a mesh-point pick on a flat top, and it passed before by 0.029 mm.** Sweeping the front
pin over stations 95-155 (every 0.25 station) and taking the check's argmax each time:
- the hot vertex sits -4.1 to +1.3 mm from the pin (sd 0.63 mm) on the new data, -5.0 to +1.0 mm (sd 1.03 mm) on the
  old; it hops between display-mesh vertices (new wall-face spacing 0.62 mm median, 0.71 mm max; old 0.23 / 0.56);
- over every pair of pin positions 15-40 mm apart (the check's pairs are 18.8 and 33.7 mm apart), the 0.95 mm rule
  fails for **27.2 % of pairs on the new data and 29.5 % on the old**. With 2.5 mm it fails 0.8 % (new) / 9.0 % (old).
- At sample 92 the top three wall values are within 0.6 % of each other over 2.1 mm (0.12337 at x -126.865,
  0.12278 at -125.621, 0.12265 at -124.914): which of them wins decides the result.

So FE-EXPORT's re-solve on the final CAD (new mesh, the tie to OutPlateV2, a coarser wall face in the display mesh)
moved the pick at sample 92 by 1.28 mm and at 107 by 0.71 mm. Neither the old nor the new field is wrong there; the
check is a coin toss at roughly 3 to 1 in favour on either data, and the old data drew a pass. I tried two steadier
measures offline to have one ready: the centre of the top-10 % band (fails, 1.6-2.0 mm on both data) and a fitted shift
of the whole wall profile (fails 68-77 % of pairs: the profile changes shape as the pin moves, not only place). Neither
is a better check.

**Browser run on the rebased branch** (`python -m pytest -q -s px2_twin/web/3d/test_fe_tex.py`, 12-10 01:01-01:30,
log `scratch/fetex_run1.log`): 14 passed, 1 failed (`test_fe_tex_browser_selftest`). The only false keys are
`moving.hot_spot_ok` (and the `pass` flags above it): hot_spot diff 0.798 / **1.066** mm, the same as the offline
numbers. Everything else is true: `dmesh.sample_step_ratio` **1.116** (<= 1.15), `fe_live.fallback_scale_calls` 1
with `fallback_ok` true, 0 console errors, self-test `end` at 705.3 s on the page clock (`before_9` 412.1 s), finished
inside the test's wait. So the TWIN-COCK timeline cost (cause 1) is gone and hot_spot is the only thing left.

**Not changed:** no data re-export or re-pick of the display mesh to land a pass (that would be tuning the data to
three fixed samples: on the old, finer wall mesh the rule fails just as often), and no change to the check or its
0.95 mm. DESIGN_LOCK section 1 forbids redefining a check and the addendum forbids moving 0.95 mm, so this part goes
to Gabriel (see the result block's decision card).

## Decisions
- **Hot-spot failure: stop for Gabriel, change nothing.** Alternatives: re-pick the display mesh or the five samples
  until the argmax passes (gaming three fixed points; fails ~28 % of pin positions anyway), relax the tolerance or
  replace the argmax (a check change, section 1). The evidence above shows the check, not the twin, is what fails, so
  the choice between keeping, loosening or dropping this one sub-check is his (or the coordinator's under section 5).
- **Fix the cost, not the wait.** Alternatives: raise the 600 s wait (forbidden, DESIGN_LOCK section 5), or compute
  the cushions only on request (changes TWIN-COCK's answer contract). I chose to make the same computation cheap. It
  disturbs nothing: the poses are bit-identical, with no new key and no version bump.
- **No 53aba6ef9d browser run.** A cold build of each tree costs ~12 min, and the PC was running two other sessions'
  copies of this same browser test at the time, which would have made a timing comparison worthless anyway. The
  profile attributes the added time to TWIN-COCK's code by name.

Targeted: `python -m pytest -q tests/test_line_endings.py tests/test_twin_motion_check.py tests/test_cycle_contract.py`
-> 49 passed, 1 skipped, exit 0 (TWIN-COCK's motion and cycle-contract checks unchanged).
