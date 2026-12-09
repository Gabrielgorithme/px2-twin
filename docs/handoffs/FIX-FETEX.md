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

## Decisions
- **Fix the cost, not the wait.** Alternatives: raise the 600 s wait (forbidden, DESIGN_LOCK section 5), or compute
  the cushions only on request (changes TWIN-COCK's answer contract). I chose to make the same computation cheap. It
  disturbs nothing: the poses are bit-identical, with no new key and no version bump.
- **No 53aba6ef9d browser run.** A cold build of each tree costs ~12 min, and the PC was running two other sessions'
  copies of this same browser test at the time, which would have made a timing comparison worthless anyway. The
  profile attributes the added time to TWIN-COCK's code by name.

Targeted: `python -m pytest -q tests/test_line_endings.py tests/test_twin_motion_check.py tests/test_cycle_contract.py`
-> 50 passed, 1 skipped, exit 0 (TWIN-COCK's motion and cycle-contract checks unchanged).
